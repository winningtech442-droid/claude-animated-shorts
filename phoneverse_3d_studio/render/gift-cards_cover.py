"""EP5 cover: raw render frame + 2-line hook bar (QR cover style). Usage: python3 render/gift-cards_cover.py [frame]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fr = int(sys.argv[1]) if len(sys.argv) > 1 else 900
im = Image.open(f"{ROOT}/build/gift-cards/{fr:04d}.png").convert("RGB").resize((1080, 1920), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))
F = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
L1, L2 = "HE SAID HURRY.", "$500 GONE IN SECONDS"
def fit(t, maxw, start):
    s = start
    while ImageFont.truetype(F, s).getlength(t) > maxw: s -= 2
    return ImageFont.truetype(F, s)
f1, f2 = fit(L1, 900, 120), fit(L2, 940, 110)
y0, y1 = 1300, 1640
ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rounded_rectangle((40, y0, 1040, y1), 40, fill=(20, 20, 24, 190))
im = Image.alpha_composite(im.convert("RGBA"), ov); d = ImageDraw.Draw(im)
for t, f, col, cy in ((L1, f1, "white", y0 + 95), (L2, f2, (255, 214, 0), y0 + 240)):
    d.text((540, cy), t, font=f, fill=col, anchor="mm", stroke_width=8, stroke_fill="black")
out = f"{ROOT}/../drafts/phoneverse-gift-cards/gift-cards_cover.png"
im.convert("RGB").save(out); print(out)
