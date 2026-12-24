"""code_sale_sheet.py: tile test stills into a contact sheet with names and mean luma. python3 render/code_sale_sheet.py <dir> <out.jpg> [w]"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw
fs = sorted(glob.glob(os.path.join(sys.argv[1], "*.png"))); w = int(sys.argv[3]) if len(sys.argv) > 3 else 180; h = int(w * 16 / 9); cols = 10
sh = Image.new("RGB", (cols * w, ((len(fs) + cols - 1) // cols) * (h + 18)), (0, 0, 0)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); lum = np.asarray(im.convert("L")).mean()
    x, y = (i % cols) * w, (i // cols) * (h + 18); sh.paste(im.resize((w, h)), (x, y))
    d.text((x + 3, y + h + 2), f"{os.path.basename(f)[:-4]} L{lum:.0f}", fill=(255, 80, 80) if lum < 25 else (255, 255, 255))
sh.save(sys.argv[2]); print(sys.argv[2])
