"""EP4 cover: raw render frame (upscaled to 1080x1920) + 2-line hook bar."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
F = int(sys.argv[1]) if len(sys.argv) > 1 else 150
BLACK = sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True))[0]
img = Image.open(os.path.join(ROOT, "build", "safe", f"{F:04d}.png")).convert("RGB").resize((1080, 1920), Image.LANCZOS)
L1, L2 = "YOUR BANK IS CALLING", "IT'S NOT YOUR BANK"
def fit(txt, maxw, size):
    while True:
        f = ImageFont.truetype(BLACK, size)
        if f.getlength(txt) <= maxw: return f
        size -= 2
f1, f2 = fit(L1, 930, 110), fit(L2, 930, 130)
ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
y0, y1 = 250, 610
d.rounded_rectangle((40, y0, 1040, y1), 40, fill=(20, 20, 24, 190))
img = Image.alpha_composite(img.convert("RGBA"), ov); d = ImageDraw.Draw(img)
for txt, f, y, col in ((L1, f1, y0 + 95, (255, 255, 255)), (L2, f2, y0 + 255, (255, 214, 0))):
    d.text((540, y), txt, font=f, fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
out = os.path.join(ROOT, "..", "drafts", "phoneverse-safe-account", "safe_account_cover.png")
img.convert("RGB").save(out); print("->", os.path.abspath(out))
