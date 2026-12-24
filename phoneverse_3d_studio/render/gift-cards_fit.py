"""gift-cards_fit.py: lay the Chatterbox Puck lines (cast_voice.py out/) on one timeline at a uniform tempo, small gaps.
Writes drafts/phoneverse-gift-cards/audio/fit/{vo_full.wav, words.json, timeline.json, visemes.json}."""
import json, os, re, subprocess, tempfile
import numpy as np, soundfile as sf
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drafts", "phoneverse-gift-cards", "audio")
K = float(os.environ.get("GC_TEMPO", "1.16")); GAP = 0.12; LEAD = 0.12; TAIL = 0.45; SR = 48000
L = json.load(open(os.path.join(A, "lines.json"))); Wd = json.load(open(os.path.join(A, "words.json")))
SPOKEN = {m.group(1): m.group(2) for m in re.finditer(r"\{([^|}]*)\|([^}]*)\}", open(os.path.join(A, "voice.txt")).read())}
x, sr = sf.read(os.path.join(A, "out", "vo.wav"), dtype="float32"); x = x.mean(1) if x.ndim > 1 else x; assert sr == SR
def tempo(seg):
    a, b = tempfile.mktemp(suffix=".wav"), tempfile.mktemp(suffix=".wav"); sf.write(a, seg, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"atempo={K:.4f}", b], check=True)
    y, _ = sf.read(b, dtype="float32"); os.remove(a); os.remove(b); return y
segs = [tempo(x[int(l["start"] * SR): int(l["end"] * SR)]) for l in L]
T_END = round(LEAD + sum(len(s) for s in segs) / SR + GAP * (len(segs) - 1) + TAIL, 2)
out = np.zeros(int((T_END + 0.5) * SR), np.float32); words, tl, t = [], [], LEAD
for i, (l, seg) in enumerate(zip(L, segs)):
    a = int(t * SR); out[a:a + len(seg)] += seg; lid = f"L{i + 1:02d}"
    for w in Wd:
        if w["line"] != l["i"]: continue
        t0, t1 = t + (w["start"] - l["start"]) / K, t + (w["end"] - l["start"]) / K
        sp = SPOKEN.get(w["text"].rstrip(".,!?")); parts = sp.split() if sp else [w["text"]]
        if sp and w["text"][-1] in ".,!?": parts[-1] += w["text"][-1]
        d = (t1 - t0) / len(parts)
        for j, p_ in enumerate(parts): words.append({"line": lid, "who": "NARR", "word": p_, "start": round(t0 + j * d, 3), "end": round(t0 + (j + 1) * d, 3)})
    tl.append({"id": lid, "who": "NARR", "text": l["text"], "start": round(t, 3), "end": round(t + len(seg) / SR, 3), "lips": "OFF"})
    t += len(seg) / SR + GAP
F = os.path.join(A, "fit"); os.makedirs(F, exist_ok=True)
sf.write(os.path.join(F, "vo_full.wav"), out[: int(T_END * SR)], SR)
json.dump(words, open(os.path.join(F, "words.json"), "w"), indent=1); json.dump(tl, open(os.path.join(F, "timeline.json"), "w"), indent=1)
json.dump({}, open(os.path.join(F, "visemes.json"), "w")); json.dump({"T_END": T_END, "tempo": K}, open(os.path.join(F, "meta.json"), "w"))
print("T_END", T_END, "tempo", K)
