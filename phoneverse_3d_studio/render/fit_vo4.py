"""fit_vo4.py: fit the Chatterbox (emotional) Puck lines into the v3 line slots, so the rendered picture stays in sync.
Each line starts where its v3 line started; a line longer than its slot is sped up (pitch kept), at most 1.35x.
  python3 fit_vo4.py   (reads audio/v4/out/{vo.wav, lines.json is next to voice.txt, words.json}; writes audio/v4/{vo_full.wav, words.json, timeline.json})
"""
import json, os, subprocess, tempfile
import numpy as np, soundfile as sf

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drafts", "phoneverse-qr-parking", "audio")
V3, V4 = os.path.join(A, "v3"), os.path.join(A, "v4")
T_END = 60.95; SR = 48000
old = json.load(open(os.path.join(V3, "timeline.json")))
new_l = json.load(open(os.path.join(V4, "lines.json"))); new_w = json.load(open(os.path.join(V4, "words.json")))
import re
SPOKEN = {m.group(1): m.group(2) for m in re.finditer(r"\{([^|}]*)\|([^}]*)\}", open(os.path.join(V4, "voice.txt")).read())}
x, sr = sf.read(os.path.join(V4, "out", "vo.wav"), dtype="float32")
if x.ndim > 1: x = x.mean(1)
assert sr == SR and len(old) == len(new_l), (sr, len(old), len(new_l))

def tempo(seg, k):
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".wav"); sf.write(a, seg, SR)
    f = []; r = k
    while r > 2.0: f.append("atempo=2.0"); r /= 2
    f.append(f"atempo={r:.4f}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", ",".join(f), b], check=True)
    y, _ = sf.read(b, dtype="float32"); os.remove(a); os.remove(b); return y

out = np.zeros(int((T_END + 1) * SR), np.float32); words, tl = [], []
for i, (o, n) in enumerate(zip(old, new_l)):
    seg = x[int(n["start"] * SR): int(n["end"] * SR)]; L = len(seg) / SR
    slot = (old[i + 1]["start"] - o["start"] - 0.06) if i + 1 < len(old) else (T_END - o["start"])
    k = max(1.0, L / slot); over = k > 1.5
    if over: k = 1.5
    if k > 1.001: seg = tempo(seg, k)
    a = int(o["start"] * SR); out[a:a + len(seg)] += seg[: len(out) - a]
    for w in new_w:
        if w["line"] != i + 1: continue
        t0, t1 = o["start"] + (w["start"] - n["start"]) / k, o["start"] + (w["end"] - n["start"]) / k
        sp = SPOKEN.get(w["text"].rstrip(".,!?"))       # "$12" -> "twelve dollars": the scene and compose look up spoken words
        parts = sp.split() if sp else [w["text"]]
        if sp and w["text"][-1] in ".,!?": parts[-1] += w["text"][-1]
        d = (t1 - t0) / len(parts)
        for j, p_ in enumerate(parts):
            words.append({"line": o["id"], "who": "NARR", "word": p_, "start": round(t0 + j * d, 3), "end": round(t0 + (j + 1) * d, 3)})
    tl.append({**o, "end": round(o["start"] + len(seg) / SR, 3)})
    print(f"{o['id']} slot {slot:5.2f}  take {L:5.2f}  x{k:.2f}{'  OVER' if over else ''}")
os.makedirs(os.path.join(V4, "fit"), exist_ok=True); sf.write(os.path.join(V4, "fit", "vo_full.wav"), out[: int(T_END * SR)], SR)
os.makedirs(os.path.join(V4, "fit"), exist_ok=True); json.dump(words, open(os.path.join(V4, "fit", "words.json"), "w"), indent=1); json.dump(tl, open(os.path.join(V4, "fit", "timeline.json"), "w"), indent=1)
print("->", os.path.join(V4, "fit"))
