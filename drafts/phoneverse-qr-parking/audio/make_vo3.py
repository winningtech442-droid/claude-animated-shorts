# v3 narration (v2 with the user's 20 Dec edit; tight pauses: each take's silent tail trimmed), Puck (am_puck 0.88), one take per line, Kokoro token times.
# Writes v2/vo_full.wav, v2/timeline.json, v2/words.json, v2/visemes.json (narrator off camera: no lip sync).
#   .venv_kokoro/bin/python make_vo2.py
import os, json, numpy as np, soundfile as sf
from kokoro import KPipeline
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "v3"); os.makedirs(OUT, exist_ok=True); SR = 24000; SPEED = 0.85
LINES = [   # (spoken text, caption text or None = same, gap after)
    ("You paid twelve dollars to park with a QR code,", "You paid $12 to park with a QR code,", 0.12),
    ("and it shows payment successful.", None, 0.3),
    ("But that's actually a fake sticker,", None, 0.12),
    ("placed over the city's real code.", None, 0.3),
    ("The ticket shows up anyways,", None, 0.12),
    ("and the thief now has your bank card.", None, 0.25),
    ("And you delete your parking app.", None, 0.5),
    ("But wait. Stop.", None, 0.25),
    ("Deleting the app won't peel a sticker off a meter.", None, 0.45),
    ("So when the check is free and takes ten seconds,", "So when the check is free and takes 10 seconds,", 0.12),
    ("run your thumb over the code.", None, 0.2),
    ("Stickers always have an edge.", None, 0.3),
    ("And before you tap, read the link.", None, 0.2),
    ("Not the city's site? Close it.", None, 0.25),
    ("Pay in the city's own app instead.", None, 0.3),
    ("Already paid? Call your bank tonight.", None, 0.2),
    ("Report it at report fraud dot F T C dot gov.", "Report it at reportfraud.ftc.gov", 0.5),
    ("Same meter, same street, same twelve dollars.", "Same meter, same street, same $12.", 0.2),
    ("Your neighbors are still scanning stickers.", None, 0.2),
    ("You're not.", None, 0.5),
    ("Do not send this to your mom. Tell her to like and follow me.", None, 0.25),
    ("The scammers might want her card for their Christmas party too.", None, 0.2),
    ("Gosh, I lost mine last year.", None, 0.45),
    ("Next, the toll road text that empties accounts.", None, 0.25),
    ("Feel for the edge tonight before you", None, 0.0),
]
p = KPipeline(lang_code="a"); t = 0.15; aud = [np.zeros(int(SR * 0.15), np.float32)]; tl, words = [], []
for i, (ln, cap, gap) in enumerate(LINES):
    lid = f"L{i + 1:02d}"; t0 = t; ws = []
    takes = []
    for r in p(ln, voice="am_puck", speed=SPEED):
        a = np.asarray(r.audio); env = np.abs(a) > 0.01; idx = np.nonzero(env)[0]
        cut = min(len(a), idx[-1] + int(0.06 * SR)) if len(idx) else len(a)
        takes.append((a[:cut], r))
    for a, r in takes:
        for tk in r.tokens:
            if tk.start_ts is not None and any(ch.isalnum() for ch in tk.text):
                ws.append({"line": lid, "who": "NARR", "word": tk.text, "start": round(t + tk.start_ts, 3), "end": round(min(t + tk.end_ts, t + len(a) / SR), 3)})
            elif ws and tk.text.strip() and not any(ch.isalnum() for ch in tk.text): ws[-1]["word"] += tk.text
        aud.append(a); t += len(a) / SR
    # cut Kokoro's tail silence so the gaps are what we set
    words += ws; tl.append({"id": lid, "who": "NARR", "text": ln, "caption": cap or ln, "start": round(t0, 3), "end": round(t, 3), "lips": "OFF"})
    aud.append(np.zeros(int(SR * gap), np.float32)); t += gap
x = np.concatenate(aud); sf.write(os.path.join(OUT, "vo_full.wav"), x, SR)
json.dump(tl, open(os.path.join(OUT, "timeline.json"), "w"), indent=1); json.dump(words, open(os.path.join(OUT, "words.json"), "w"), indent=1)
json.dump({"fps": 24, "frames": int(t * 24) + 48, "chars": {}}, open(os.path.join(OUT, "visemes.json"), "w"))
n = sum(len(l[0].split()) for l in LINES); print(f"total {t:.2f}s, {n} words, {n / t:.2f} w/s")
for r in tl: print(r["id"], r["start"], r["end"], r["text"])
