# v2 narration (the approved rewrite in the reference skeleton), Puck (am_puck 0.88), one take per line, Kokoro token times.
# Writes v2/vo_full.wav, v2/timeline.json, v2/words.json, v2/visemes.json (narrator off camera: no lip sync).
#   .venv_kokoro/bin/python make_vo2.py
import os, json, numpy as np, soundfile as sf
from kokoro import KPipeline
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "v2"); SR = 24000; SPEED = 0.88
LINES = [   # (spoken text, caption text or None = same, gap after)
    ("You paid twelve dollars to park with a QR code.", "You paid $12 to park with a QR code.", 0.35),
    ("Payment successful.", None, 0.45),
    ("Not your app.", None, 0.3),
    ("It's a sticker, slapped over the city's real code.", None, 0.45),
    ("So the ticket shows up anyway,", None, 0.2),
    ("a stranger has your card,", None, 0.2),
    ("and you delete your parking app.", None, 0.5),
    ("But wait. Stop.", None, 0.3),
    ("Deleting the app won't peel a sticker off a meter.", None, 0.45),
    ("When the check is free and takes ten seconds,", "When the check is free and takes 10 seconds,", 0.3),
    ("run your thumb over the code.", None, 0.25),
    ("A sticker has an edge.", None, 0.45),
    ("Before you tap, read the link.", None, 0.25),
    ("Not the city's site? Close it.", None, 0.35),
    ("Pay in the city's own app instead.", None, 0.45),
    ("Already paid? Call your bank tonight.", None, 0.3),
    ("Report it at report fraud dot F T C dot gov.", "Report it at reportfraud.ftc.gov", 0.5),
    ("Same meter, same street, same twelve dollars.", "Same meter, same street, same $12.", 0.3),
    ("Your neighbors are still scanning stickers.", None, 0.25),
    ("You're not.", None, 0.5),
    ("Do not send this to your mom.", None, 0.2),
    ("The scammers want her card.", None, 0.45),
    ("Next, the toll road text that empties accounts.", None, 0.35),
    ("Feel for the edge tonight before you", None, 0.0),
]
p = KPipeline(lang_code="a"); t = 0.15; aud = [np.zeros(int(SR * 0.15), np.float32)]; tl, words = [], []
for i, (ln, cap, gap) in enumerate(LINES):
    lid = f"L{i + 1:02d}"; t0 = t; ws = []
    for r in p(ln, voice="am_puck", speed=SPEED):
        a = np.asarray(r.audio)
        for tk in r.tokens:
            if tk.start_ts is not None and any(ch.isalnum() for ch in tk.text):
                ws.append({"line": lid, "who": "NARR", "word": tk.text, "start": round(t + tk.start_ts, 3), "end": round(t + tk.end_ts, 3)})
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
