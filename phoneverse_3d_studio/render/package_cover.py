"""package_cover.py: cover for Phoneverse EP2 "The Missed Package Text".
A raw render frame (no burned caption), upscaled, light vignette, plus a 2-line hook bar.
  python3 render/package_cover.py [frame]      (default frame 72: the $1.99 tag beside the scam text)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "build", "package")
OUT = os.path.join(ROOT, "..", "drafts", "phoneverse-package", "package_cover.png")
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
W, H = 1080, 1920
LINES = [("THIS $1.99 PACKAGE TEXT", (255, 255, 255)), ("IS A SCAM", (255, 214, 0))]

f = int(sys.argv[1]) if len(sys.argv) > 1 else 72
img = Image.open(os.path.join(SRC, f"{f:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
img = Image.fromarray((np.asarray(img).astype(np.float32) * np.clip(1 - 0.35 * np.clip(r - 0.55, 0, 1) ** 1.5, 0, 1)[..., None]).astype(np.uint8))

d0 = ImageDraw.Draw(img)
sizes = []
for txt, _ in LINES:                                   # each line as big as fits inside the bar
    s = 150
    while d0.textlength(txt, font=ImageFont.truetype(BLACK, s)) > W - 160: s -= 2
    sizes.append(s)
bar_top, pad = 1270, 40
hts = [int(s * 1.05) for s in sizes]; bar_h = sum(hts) + pad * 2 + 20
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
d.rounded_rectangle((40, bar_top, W - 40, bar_top + bar_h), radius=36, fill=(20, 20, 24, 200))
y = bar_top + pad
for (txt, col), s, h in zip(LINES, sizes, hts):
    F = ImageFont.truetype(BLACK, s)
    d.text((W / 2, y + h / 2), txt, font=F, fill=col + (255,), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0, 255))
    y += h + 20
img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
img.save(OUT); print("wrote", os.path.normpath(OUT), "from frame", f)
