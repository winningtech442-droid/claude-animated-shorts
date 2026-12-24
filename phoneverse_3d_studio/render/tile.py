"""tile.py DIR OUT [width]: contact sheet of the PNGs in DIR, labelled, plus mean luma per still."""
import sys, os, glob
from PIL import Image, ImageDraw, ImageStat
fs = sorted(glob.glob(os.path.join(sys.argv[1], "*.png"))); w = int(sys.argv[3]) if len(sys.argv) > 3 else 180; h = w * 16 // 9; n = 8
sh = Image.new("RGB", (n * w, ((len(fs) + n - 1) // n) * (h + 22)), (40, 40, 40)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); L = ImageStat.Stat(im.convert("L")).mean[0]
    x, y = (i % n) * w, (i // n) * (h + 22); sh.paste(im.resize((w, h)), (x, y))
    d.text((x + 3, y + h + 4), f"{os.path.basename(f)[:-4]} L{L:.0f}", fill=(255, 255, 0) if L > 25 else (255, 60, 60))
sh.save(sys.argv[2]); print(len(fs), "stills ->", sys.argv[2])
