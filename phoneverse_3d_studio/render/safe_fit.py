"""safe_fit.py: lay the Chatterbox Puck lines (cast_voice.py output) on one timeline for EP4, with tight gaps,
so the video lands at 61-68 s. Lines are sped up only if the total is too long (never past 1.25x).
  python3 render/safe_fit.py   (reads drafts/phoneverse-safe-account/audio/{voice.txt,lines.json,words.json,out/vo.wav};
                                writes audio/fit/{vo_full.wav, words.json, timeline.json, visemes.json})
"""
import json, os, re, subprocess, tempfile, sys
import numpy as np, soundfile as sf

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drafts", "phoneverse-safe-account", "audio")
FIT = os.path.join(A, "fit"); os.makedirs(FIT, exist_ok=True); SR = 48000
L = json.load(open(os.path.join(A, "lines.json"))); Wd = json.load(open(os.path.join(A, "words.json")))
SPOKEN = {m.group(1): m.group(2) for m in re.finditer(r"\{([^|}]*)\|([^}]*)\}", open(os.path.join(A, "voice.txt")).read())}
x, sr = sf.read(os.path.join(A, "out", "vo.wav"), dtype="float32")
if x.ndim > 1: x = x.mean(1)
assert sr == SR
GAP = float(os.environ.get("GAP", "0.12")); LEAD = 0.1; TAIL = 0.45; TARGET = (61.3, 67.5)

def trim(seg, th=0.01):
    env = np.abs(seg); idx = np.where(env > th)[0]
    if not len(idx): return seg, 0
    a, b = max(0, idx[0] - int(0.02 * SR)), min(len(seg), idx[-1] + int(0.06 * SR)); return seg[a:b], a / SR
def tempo(seg, k):
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".wav"); sf.write(a, seg, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"atempo={k:.4f}", b], check=True)
    y, _ = sf.read(b, dtype="float32"); os.remove(a); os.remove(b); return y
segs = []
for n in L:
    s0, e0 = int(n["start"] * SR), int(n["end"] * SR); seg, off = trim(x[s0:e0]); segs.append((seg, n["start"] + off))
speech = sum(len(s) for s, _ in segs) / SR
total = LEAD + speech + GAP * (len(segs) - 1) + TAIL
K = 1.0; gap = GAP
if total > TARGET[1]: K = min(1.25, (speech) / (TARGET[1] - LEAD - TAIL - GAP * (len(segs) - 1)))
elif total < TARGET[0]: gap = min(0.3, (TARGET[0] - LEAD - TAIL - speech) / (len(segs) - 1))
print(f"speech {speech:.2f}s  raw total {total:.2f}s  -> tempo x{K:.3f}, gap {gap:.2f}s")
out = np.zeros(int(80 * SR), np.float32); t = LEAD; tl, words = [], []
for i, ((seg, src0), n) in enumerate(zip(segs, L)):
    lid = f"L{i + 1:02d}"
    if K > 1.001: seg = tempo(seg, K)
    a_ = int(t * SR); out[a_:a_ + len(seg)] += seg; dur = len(seg) / SR
    for w in Wd:
        if w["line"] != n["i"]: continue
        t0, t1 = t + (w["start"] - src0) / K, t + (w["end"] - src0) / K
        sp = SPOKEN.get(w["text"].rstrip(".,!?")); parts = sp.split() if sp else [w["text"]]
        if sp and w["text"][-1] in ".,!?": parts[-1] += w["text"][-1]
        d = (t1 - t0) / len(parts)
        for j, p_ in enumerate(parts):
            words.append({"line": lid, "who": "NARR", "word": p_, "start": round(max(t, t0 + j * d), 3), "end": round(min(t + dur, t0 + (j + 1) * d), 3)})
    tl.append({"id": lid, "who": "NARR", "text": n["text"], "start": round(t, 3), "end": round(t + dur, 3), "lips": "OFF"})
    t += dur + gap
T_END = round(tl[-1]["end"] + TAIL, 2)
sf.write(os.path.join(FIT, "vo_full.wav"), out[: int(T_END * SR)], SR)
json.dump(words, open(os.path.join(FIT, "words.json"), "w"), indent=1); json.dump(tl, open(os.path.join(FIT, "timeline.json"), "w"), indent=1)
json.dump({"chars": {}}, open(os.path.join(FIT, "visemes.json"), "w"))
print(f"T_END {T_END}s ->", FIT)
