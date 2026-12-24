"""gift-cards_qc.py: measured QC for the EP5 MP4 + a frame sheet at each line's midpoint (the show audit) and a phone-size sheet.
  python3 render/gift-cards_qc.py [mp4]      (from phoneverse_3d_studio/)  -> build/gift-cards_qc/{mid_sheet.jpg, report.json}
"""
import os, sys, json, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EPD = os.path.join(ROOT, "..", "drafts", "phoneverse-gift-cards"); EP = os.path.join(EPD, "audio", "fit")
MP4 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(EPD, "gift-cards_v1.mp4")
OD = os.path.join(ROOT, "build", "gift-cards_qc"); os.makedirs(OD, exist_ok=True)
run = lambda *a: subprocess.run(a, capture_output=True, text=True)

def dur(stream):
    r = run("ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration", "-of", "csv=p=0", MP4)
    return float(r.stdout.strip().splitlines()[0])
rep = {"video_s": dur("v:0"), "audio_s": dur("a:0")}
r = run("ffmpeg", "-hide_banner", "-i", MP4, "-af", "ebur128=peak=true", "-f", "null", "-")
tail = r.stderr[r.stderr.rfind("Summary:"):]
rep["lufs"] = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)); rep["true_peak_db"] = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
r = run("ffmpeg", "-hide_banner", "-i", MP4, "-vf", "blackdetect=d=0.05:pix_th=0.10", "-an", "-f", "null", "-")
rep["blackdetect"] = r.stderr.count("black_start")
# mean luma of every 6th frame
r = subprocess.run(["ffmpeg", "-v", "error", "-i", MP4, "-vf", "select='not(mod(n\\,6))',scale=108:192,format=gray", "-vsync", "0", "-f", "rawvideo", "-"], capture_output=True)
fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, 192, 108); lum = fr.reshape(len(fr), -1).mean(1)
rep["min_luma"] = float(lum.min()); rep["min_luma_t"] = float(lum.argmin() * 6 / 24); rep["frames_below_25"] = int((lum < 25).sum())
# frames at each line's midpoint
TL = json.load(open(os.path.join(EP, "timeline.json"))); tiles = []
F = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 22) if os.path.exists("/usr/share/fonts/opentype/inter/Inter-Black.otf") else ImageFont.load_default()
for row in TL:
    t = (row["start"] + row["end"]) / 2; p = os.path.join(OD, f"mid_{row['id']}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", MP4, "-frames:v", "1", "-vf", "scale=270:480", p], check=True)
    im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 270, 28), fill=(0, 0, 0)); d.text((6, 3), f"{row['id']} {t:.1f}s", font=F, fill=(255, 255, 0)); tiles.append(im)
cols = 6; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new("RGB", (270 * cols, 480 * rows), (40, 40, 40))
for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
sheet.save(os.path.join(OD, "mid_sheet.jpg"), quality=85)
rep["pass"] = {"duration_61_68": 61 <= rep["video_s"] <= 68, "lufs_-14": abs(rep["lufs"] + 14) <= 0.5, "peak_le_-1": rep["true_peak_db"] <= -1.0,
               "no_black": rep["blackdetect"] == 0 and rep["frames_below_25"] == 0, "av_same_len": abs(rep["video_s"] - rep["audio_s"]) <= 1 / 24 + 0.03}
json.dump(rep, open(os.path.join(OD, "report.json"), "w"), indent=1); print(json.dumps(rep, indent=1))
