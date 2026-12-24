"""make_timeline.py: cast_voice output -> the scene/compose inputs in audio/fit/ (same shape as QR Parking v4/fit).
No slot fitting here: the picture is cut to this voice (every line at 1.0x). Adds a 0.15 s lead-in so frame 0 is not mid-word.
  python3 make_timeline.py
"""
import json, os, re, subprocess
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "fit"); os.makedirs(OUT, exist_ok=True)
LEAD = 0.15
lines = json.load(open(os.path.join(D, "lines.json"))); words = json.load(open(os.path.join(D, "words.json")))
SPOKEN = {m.group(1): m.group(2) for m in re.finditer(r"\{([^|}]*)\|([^}]*)\}", open(os.path.join(D, "voice.txt")).read())}
tl, ws = [], []
for L in lines:
    lid = f"L{L['i']:02d}"; cap = L["text"]
    spoken = cap
    for k, v in SPOKEN.items(): spoken = spoken.replace(k, v)
    tl.append(dict(id=lid, who="NARR", text=spoken, caption=cap, start=round(L["start"] + LEAD, 3), end=round(L["end"] + LEAD, 3), lips="OFF"))
for w in words:
    t0, t1 = w["start"] + LEAD, w["end"] + LEAD; disp = w["text"]
    sp = SPOKEN.get(disp.rstrip(".,!?"))
    parts = sp.split() if sp else [disp]
    if sp and disp[-1] in ".,!?": parts[-1] += disp[-1]
    d = (t1 - t0) / len(parts)
    for j, p in enumerate(parts):
        ws.append(dict(line=f"L{w['line']:02d}", who="NARR", word=p, start=round(t0 + j * d, 3), end=round(t0 + (j + 1) * d, 3)))
json.dump(tl, open(os.path.join(OUT, "timeline.json"), "w"), indent=1); json.dump(ws, open(os.path.join(OUT, "words.json"), "w"), indent=1)
json.dump({"chars": {}}, open(os.path.join(OUT, "visemes.json"), "w"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(D, "out", "vo.wav"), "-af", f"adelay={int(LEAD*1000)}:all=1", "-ar", "48000", os.path.join(OUT, "vo_full.wav")], check=True)
print(len(tl), "lines,", len(ws), "words; ends", tl[-1]["end"])
