"""Share-preview cards (1200x630) for the blog, in JC's visual style.

Run from the blog folder after adding a post:
    ~/mylab/obsidian-tools/venv/bin/python tools/ogcards.py          # cards only for posts without one
    ~/mylab/obsidian-tools/venv/bin/python tools/ogcards.py --all    # redraw every card

Draws assets/og/<slug>.png for each post and adds "image: /assets/og/<slug>.png" to its header,
so LinkedIn and WhatsApp show the card when the link is shared. Needs Pillow, fontTools and brotli
(all in the obsidian-tools venv). Uses the blog's own Source Serif 4 and the Mac's Helvetica Neue.
"""
import re, sys, pathlib, tempfile
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

site = pathlib.Path(__file__).resolve().parent.parent
redraw_all = "--all" in sys.argv[1:]
out = site / "assets/og"; out.mkdir(parents=True, exist_ok=True)
ttf = pathlib.Path(tempfile.gettempdir()) / "SourceSerif4-Roman.ttf"
if not ttf.exists():
    f = TTFont(site / "assets/fonts/SourceSerif4Variable-Roman.ttf.woff2"); f.flavor = None; f.save(ttf)

BG, NAVY, MUTED, GREEN = "#e8e6e3", "#1e2640", "#4a5068", "#00b764"
SANS = "/System/Library/Fonts/HelveticaNeue.ttc"
W, H, M = 1200, 630, 88

def serif(size, wght):
    f = ImageFont.truetype(str(ttf), size)
    f.set_variation_by_axes([wght, 20]) if len(f.get_variation_axes()) == 2 else f.set_variation_by_axes([wght])
    return f

def wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def card(title, kicker, path):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for size in (68, 60, 52, 46):
        f = serif(size, 640); lines = wrap(d, title, f, W - 2 * M - 40)
        if len(lines) <= 4: break
    y = 110; lh = int(size * 1.18)
    for ln in lines:
        d.text((M, y), ln, font=f, fill=NAVY); y += lh
    d.ellipse([M, H - 96, M + 18, H - 78], fill=GREEN)
    d.text((M + 34, H - 104), "José Cordovilla", font=serif(32, 620), fill=NAVY)
    url = "jcordovilla.github.io/infragob"
    fs = ImageFont.truetype(SANS, 22, index=0)
    d.text((W - M - d.textlength(url, font=fs), H - 98), url, font=fs, fill=MUTED)
    im.save(path, optimize=True)

series_names = {"ingenieros-era-ia": "Los ingenieros en la era de la IA", "PPP Crisis": "PPPs en Crisis · The PPP Crisis"}
n = 0
for p in sorted((site / "_posts").glob("*.md")):
    t = p.read_text(); fm = t.split("\n---", 1)[0]
    if re.search(r"^layout:\s*external", fm, re.M): continue
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', fm, re.M).group(1).replace('\\"', '"')
    slug = re.search(r"^slug:\s*(\S+)", fm, re.M).group(1)
    ser = re.search(r'^series:\s*"?(.*?)"?\s*$', fm, re.M)
    kicker = "Infraestructuras y Gobernanza" + (" · " + series_names.get(ser.group(1), ser.group(1)) if ser else "")
    if redraw_all or not (out / f"{slug}.png").exists():
        card(title, kicker, out / f"{slug}.png")
    if not re.search(r"^image:", fm, re.M):
        t = t.replace("layout: post\n", f"layout: post\nimage: /assets/og/{slug}.png\n", 1); p.write_text(t)
    n += 1
if redraw_all or not (out / "default.png").exists():
  card("Escribo sobre gobernanza en infraestructuras, colaboración público-privada y transparencia.", "Infraestructuras y Gobernanza", out / "default.png")
print(n, "posts checked")
