"""code_sale_vo.py: turn cast_voice.py output (drafts/phoneverse-code-sale/audio/{lines,words}.json + out/vo.wav) into the episode
files the scene and compose read: audio/ep/{timeline.json, words.json, visemes.json, vo_full.wav, meta.json}.
Voice timings are kept as performed (no re-timing). "$150" etc. are expanded to their spoken words so the scene can look them up.
  python3 render/code_sale_vo.py
"""
import json, os, re
import numpy as np, soundfile as sf
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drafts", "phoneverse-code-sale", "audio")
LEAD, TAIL = 0.05, 0.45
K = float(os.environ.get("CS_TEMPO", "1.1"))   # whole-voice tempo (pitch kept); the rule caps it at 1.25
lines = json.load(open(os.path.join(A, "lines.json"))); words = json.load(open(os.path.join(A, "words.json")))
SPOKEN = {m.group(1): m.group(2) for m in re.finditer(r"\{([^|}]*)\|([^}]*)\}", open(os.path.join(A, "voice.txt")).read())}
import subprocess
_t = os.path.join(A, "out", "vo_tempo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(A, "out", "vo.wav"), "-af", f"atempo={K}", _t], check=True)
x, sr = sf.read(_t, dtype="float32")
if x.ndim > 1: x = x.mean(1)
tl, ws = [], []
for l in lines:
    tl.append({"id": f"L{l['i']:02d}", "who": "NARR", "text": l["text"], "start": round(l["start"] / K + LEAD, 3), "end": round(l["end"] / K + LEAD, 3), "lips": "OFF"})
for w in words:
    t0, t1 = w["start"] / K + LEAD, w["end"] / K + LEAD; sp = SPOKEN.get(w["text"].rstrip(".,!?"))
    parts = sp.split() if sp else [w["text"]]
    if sp and w["text"][-1] in ".,!?": parts[-1] += w["text"][-1]
    d = (t1 - t0) / len(parts)
    for j, p_ in enumerate(parts):
        ws.append({"line": f"L{w['line']:02d}", "who": "NARR", "word": p_, "display": w["text"] if sp else None, "start": round(t0 + j * d, 3), "end": round(t0 + (j + 1) * d, 3)})
t_end = round(tl[-1]["end"] + TAIL, 2)
out = np.zeros(int(t_end * sr), np.float32); a = int(LEAD * sr); n = min(len(x), len(out) - a); out[a:a + n] = x[:n]
E = os.path.join(A, "ep"); os.makedirs(E, exist_ok=True)
sf.write(os.path.join(E, "vo_full.wav"), out, sr)
json.dump(tl, open(os.path.join(E, "timeline.json"), "w"), indent=1); json.dump(ws, open(os.path.join(E, "words.json"), "w"), indent=1)
json.dump({"fps": 24, "frames": int(t_end * 24) + 1, "chars": {}}, open(os.path.join(E, "visemes.json"), "w"))
json.dump({"t_end": t_end, "sr": sr}, open(os.path.join(E, "meta.json"), "w"))
for r in tl: print(r["id"], r["start"], r["end"], r["text"])
gaps = [round(b["start"] - a_["end"], 2) for a_, b in zip(tl, tl[1:])]
print("t_end", t_end, "max gap", max(gaps), "gaps>0.35:", [(tl[i + 1]["id"], g) for i, g in enumerate(gaps) if g > 0.35])
