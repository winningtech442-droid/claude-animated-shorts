"""code_sale_cover.py: EP3 cover = one raw render frame (no burned caption) + a 2-line hook bar.
  python3 render/code_sale_cover.py <raw_frame.png>      (from phoneverse_3d_studio/)
-> drafts/phoneverse-code-sale/code_sale_cover.png (1080x1920)
"""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "..", "drafts", "phoneverse-code-sale", "code_sale_cover.png")
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
W, H = 1080, 1920
LINES = [("A BUYER WANTS YOUR CODE", (255, 255, 255)), ("DON'T READ IT", (255, 214, 0))]

img = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
d = ImageDraw.Draw(img, "RGBA")
fonts = []
for text, _ in LINES:                       # biggest size that fits 960 px
    s = 120
    while ImageFont.truetype(BLACK, s).getlength(text) > 960: s -= 2
    fonts.append(ImageFont.truetype(BLACK, s))
hs = [f.getbbox(t)[3] - f.getbbox(t)[1] for (t, _), f in zip(LINES, fonts)]
pad, gap = 34, 22; bh = sum(hs) + gap + 2 * pad; y0 = 250       # top third, clear of the phone and faces
bar = Image.new("RGBA", (W, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(bar)
bd.rounded_rectangle((40, 0, W - 40, bh), 36, fill=(200, 30, 45, 238))
img.paste(bar, (0, y0), bar)
y = y0 + pad
for (text, col), f, h in zip(LINES, fonts, hs):
    x = W / 2 - f.getlength(text) / 2; top = f.getbbox(text)[1]
    d.text((x + 4, y - top + 5), text, font=f, fill=(0, 0, 0, 120))
    d.text((x, y - top), text, font=f, fill=col)
    y += h + gap
img.save(OUT); print("->", os.path.abspath(OUT))
