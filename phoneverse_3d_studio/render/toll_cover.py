"""EP1 cover: raw render frame (no burned caption) + 2-line hook bar.
python3 render/toll_cover.py [frame]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FRAME = int(sys.argv[1]) if len(sys.argv) > 1 else 70
SRC = ROOT / f"phoneverse_3d_studio/build/toll/{FRAME:04d}.png"
DST = ROOT / "drafts/phoneverse-toll-text/toll_text_cover.png"
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
W, H = 1080, 1920
L1, L2 = "YOU OWE $12.51 IN TOLLS?", "IT'S A SCAM"

im = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)


def fit(text, size, maxw):
    f = ImageFont.truetype(BLACK, size)
    while d.textlength(text, font=f) > maxw:
        size -= 2
        f = ImageFont.truetype(BLACK, size)
    return f


f1, f2 = fit(L1, 92, W - 140), fit(L2, 150, W - 140)
y0, y1 = 250, 560                       # bar sits over the sky/wall, above the phone's text bubble
d.rounded_rectangle((40, y0, W - 40, y1), 36, fill=(20, 20, 24, 200))
for text, f, y, col in ((L1, f1, y0 + 40, (255, 255, 255)), (L2, f2, y0 + 150, (255, 214, 0))):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB").save(DST)
print(DST)
