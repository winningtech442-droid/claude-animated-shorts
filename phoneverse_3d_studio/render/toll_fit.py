"""toll_fit.py: turn cast_voice output (drafts/phoneverse-toll-text/audio/{lines,words}.json, out/vo.wav) into the scene's
timeline.json / words.json (L01.. ids; display tokens like "$12.51" expanded to their spoken words) and vo_full.wav. No tempo change."""
import json, os, re, shutil
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drafts", "phoneverse-toll-text", "audio")
L = json.load(open(os.path.join(A, "lines.json"))); Wd = json.load(open(os.path.join(A, "words.json")))
SPOKEN = {m.group(1): m.group(2).replace(",", "") for m in re.finditer(r"\{([^|}]*)\|([^}]*)\}", open(os.path.join(A, "voice.txt")).read())}
os.makedirs(os.path.join(A, "fit"), exist_ok=True)
tl = [dict(id=f"L{l['i']:02d}", start=l["start"], end=l["end"], text=l["text"]) for l in L]
words = []
for w in Wd:
    core = w["text"].rstrip(".,!?"); sp = SPOKEN.get(core); parts = sp.split() if sp else [w["text"]]
    if sp and w["text"][-1] in ".,!?": parts[-1] += w["text"][-1]
    d = (w["end"] - w["start"]) / len(parts)
    for j, p in enumerate(parts):
        words.append(dict(line=f"L{w['line']:02d}", who="NARR", word=p, start=round(w["start"] + j * d, 3), end=round(w["start"] + (j + 1) * d, 3)))
json.dump(tl, open(os.path.join(A, "fit", "timeline.json"), "w"), indent=1); json.dump(words, open(os.path.join(A, "fit", "words.json"), "w"), indent=1)
shutil.copy(os.path.join(A, "out", "vo.wav"), os.path.join(A, "fit", "vo_full.wav"))
gaps = [round(b["start"] - a["end"], 3) for a, b in zip(tl, tl[1:])]
json.dump({"fps": 24, "frames": int(tl[-1]["end"] * 24) + 20, "chars": {}}, open(os.path.join(A, "fit", "visemes.json"), "w"))
print("lines", len(tl), "end", tl[-1]["end"], "max gap", max(gaps))
