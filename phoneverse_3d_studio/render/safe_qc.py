"""EP4 QC: measured checks on the final MP4 + a contact sheet of each line's midpoint frame (show audit)."""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EPD = os.path.join(ROOT, "..", "drafts", "phoneverse-safe-account")
MP4 = os.path.join(EPD, "safe_account_v1.mp4")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "safe_qc")
os.makedirs(OUT, exist_ok=True)

def dur(stream):
    return float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration", "-of", "csv=p=0", MP4],
                                capture_output=True, text=True).stdout.strip())
res = {}
res["video_s"], res["audio_s"] = dur("v:0"), dur("a:0")
e = subprocess.run(["ffmpeg", "-hide_banner", "-i", MP4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
res["lufs"] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); res["true_peak"] = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
b = subprocess.run(["ffmpeg", "-hide_banner", "-i", MP4, "-vf", "blackdetect=d=0.05:pix_th=0.10", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
res["black_segments"] = len(re.findall(r"black_start", b))
# per-frame mean luma, every frame
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MP4, "-vf", "scale=54:96,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
lum = np.frombuffer(raw, np.uint8).reshape(-1, 96 * 54).mean(1)
res["frames"] = int(len(lum)); res["min_luma"] = round(float(lum.min()), 1); res["min_luma_frame"] = int(lum.argmin())
res["dark_frames_lt25"] = int((lum < 25).sum())
# line midpoints
tl = json.load(open(os.path.join(EPD, "audio", "fit", "timeline.json")))
tiles = []
for r in tl:
    t = (r["start"] + r["end"]) / 2; p = os.path.join(OUT, f"{r['id']}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", MP4, "-frames:v", "1", "-vf", "scale=270:480", p])
    tiles.append((r["id"], p))
cols = 7; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 270, rows * 500), "white"); d = ImageDraw.Draw(sheet)
for i, (k, p) in enumerate(tiles):
    x, y = (i % cols) * 270, (i // cols) * 500; sheet.paste(Image.open(p), (x, y + 20)); d.text((x + 4, y + 4), k, fill="black")
sheet.save(os.path.join(OUT, "midpoints.jpg"), quality=85)
res["pass"] = {"length_61_68": 61 <= res["video_s"] <= 68, "lufs_-14": abs(res["lufs"] + 14) <= 0.5, "tp_le_-1": res["true_peak"] <= -1.0,
               "no_black": res["black_segments"] == 0, "luma_ge_25": res["min_luma"] >= 25, "av_sync_len": abs(res["video_s"] - res["audio_s"]) < 0.1}
print(json.dumps(res, indent=1))
