# 3-voice preview for the QR parking short: same lines, three American male Kokoro voices.
#   .venv_kokoro/bin/python voice_preview.py <outdir>
import sys, os, json, numpy as np, soundfile as sf
from kokoro import KPipeline
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
LINES = [
    "You scanned a QR code to pay for parking.",
    "Then a ticket showed up anyway. The city never got a cent.",
    "That code wasn't the city's. It was a sticker, slapped over the real one.",
    "But wait. Stop. Don't delete your parking app.",
    "Run your thumb over the code. A sticker has an edge.",
    "Follow for one phone trap a day. And send this to whoever pays for parking.",
]
VOICES = {"michael": "am_michael", "fenrir": "am_fenrir", "puck": "am_puck"}
SPEEDS = {"michael": 1.04, "fenrir": 0.88, "puck": 0.88}   # evened out to about 2.5 words a second
pipe = KPipeline(lang_code="a")
for name, vid in VOICES.items():
    parts = []; starts = []
    for ln in LINES:
        audio = np.concatenate([np.asarray(a) for _, _, a in pipe(ln, voice=vid, speed=SPEEDS[name])])
        starts.append(sum(len(x) for x in parts) / 24000)
        parts += [audio, np.zeros(int(24000 * 0.45), dtype=np.float32)]
    full = np.concatenate(parts); sf.write(f"{OUT}/{name}.wav", full, 24000); json.dump({"starts": starts, "dur": len(full) / 24000}, open(f"{OUT}/{name}.json", "w"))
    words = sum(len(l.split()) for l in LINES); print(name, f"{len(full)/24000:.1f}s", f"{words/(len(full)/24000):.2f} wps")
