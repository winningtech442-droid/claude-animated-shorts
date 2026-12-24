"""EP25 cover: one frame of the final MP4 with a solid 2-line hook bar over the caption band.
usage: python src/episodes/ep25/cover.py <mp4> <time_s> <out.png>"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont

mp4, t, out = sys.argv[1], sys.argv[2], sys.argv[3]
tmp = out + ".frame.png"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", mp4, "-frames:v", "1", tmp], check=True)
im = Image.open(tmp).convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im)
font = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
try:
    ImageFont.truetype(font, 10)
except OSError:
    font = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
lines = [("TRAINS GREW FASTER", "#FFFFFF"), ("THAN YOUR PAY", "#FFD400")]

def fit(txt, maxw):
    s = 160
    while s > 40:
        f = ImageFont.truetype(font, s)
        if d.textlength(txt, font=f) <= maxw: return f
        s -= 2
    return ImageFont.truetype(font, s)

maxw = W - 2 * 40 - 2 * 44
size = min(fit(l, maxw).size for l, _ in lines)
f = ImageFont.truetype(font, size)
lh = int(size * 1.12)
top, pad = 840, 50
bh = pad * 2 + lh * 2
d.rounded_rectangle([40, top, W - 40, top + bh], radius=44, fill="#111114")
for i, (txt, col) in enumerate(lines):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, top + pad + i * lh), txt, font=f, fill=col)
im.save(out)
print(out, im.size, "font", size)
