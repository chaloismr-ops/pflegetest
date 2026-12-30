"""Baut aus vorlage.html und den Dateien in inhalt/ die fertige Seite in _site/.
Eingaben aus der Pflegemaske werden immer als reiner Text behandelt. Fotos werden verkleinert, Aufnahmeort und Gerätedaten entfernt."""
import datetime, json, pathlib, shutil, sys
from html import escape
from PIL import Image, ImageOps
H = pathlib.Path(__file__).resolve().parent; Z = H/"_site"
def lies(n):
    try: d = json.loads((H/"inhalt"/n).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e: sys.exit(f"FEHLER in inhalt/{n}: {e}. Die bisherige Webseite bleibt online.")
    if not isinstance(d, dict): sys.exit(f"FEHLER in inhalt/{n}: falscher Aufbau")
    return d
def t(d, k): return escape(str(d.get(k) or "").strip())
def foto(d):
    b = str(d.get("bild") or "").lstrip("/")
    if not b: return ""
    q = (H/b).resolve()
    if (H/"inhalt"/"bilder").resolve() not in q.parents or not q.is_file(): sys.exit(f"FEHLER: Foto {b} nicht gefunden. Die bisherige Webseite bleibt online.")
    try: im = ImageOps.exif_transpose(Image.open(q)).convert("RGB")
    except Exception as e: sys.exit(f"FEHLER: Foto {q.name} ist nicht lesbar ({type(e).__name__}). Die bisherige Webseite bleibt online.")
    im.thumbnail((1600, 1600)); (Z/"bilder").mkdir()
    neu = Image.new("RGB", im.size); neu.paste(im); neu.save(Z/"bilder"/"start.jpg", quality=80, optimize=True, progressive=True)
    return f'<img src="bilder/start.jpg" width="{im.width}" height="{im.height}" alt="{t(d, "beschreibung")}">'
z, a, f = lies("oeffnungszeiten.json"), lies("aktuelles.json"), lies("foto.json")
shutil.rmtree(Z, ignore_errors=True); Z.mkdir()
zeilen = [x for x in z.get("zeilen") or [] if isinstance(x, dict)]
W = dict(FOTO=foto(f), STAND=datetime.date.today().strftime("%d.%m.%Y"),
 ZEITEN="<dl>"+"".join(f"<dt>{t(x, 'tage')}</dt><dd>{t(x, 'zeit')}</dd>" for x in zeilen)+"</dl>"+(f"<p>{t(z, 'hinweis')}</p>" if t(z, "hinweis") else ""),
 MELDUNG=f'<section class="meldung"><h2>{t(a, "titel")}</h2><p>{t(a, "text")}</p></section>' if a.get("zeigen") is True and (t(a, "titel") or t(a, "text")) else "")
teile = (H/"vorlage.html").read_text(encoding="utf-8").split("{{")
s = teile[0]+"".join(W[k]+r for k, r in (x.split("}}", 1) for x in teile[1:]))
(Z/"index.html").write_text(s, encoding="utf-8"); print("Seite gebaut:", len(s), "Zeichen")
