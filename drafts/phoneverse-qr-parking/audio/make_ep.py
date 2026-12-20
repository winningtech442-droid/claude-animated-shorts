# Episode files for the Blender scene and compose (shots 1-4, the 15 s test): timeline.json, words.json, visemes.json, vo.wav
# Re-voices the same lines with the same voice/speed/gaps as make_vo.py to get Kokoro's token times; checks it matches vo_us.wav.
#   .venv_kokoro/bin/python make_ep.py
import os, json, numpy as np, soundfile as sf
from kokoro import KPipeline
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out"); SR = 24000
LINES = [("You paid for parking with a QR code.", 0.6), ("It said payment successful.", 0.9),
         ("Then a ticket showed up anyway. The city never got a single cent.", 0.9),
         ("That code wasn't the city's. It was a sticker, slapped over the real one.", 1.5)]
p = KPipeline(lang_code="a"); t = 0.25; aud = [np.zeros(int(SR * 0.25), np.float32)]; tl, words = [], []
for i, (ln, gap) in enumerate(LINES):
    lid = f"L{i + 1:02d}"; t0 = t
    for r in p(ln, voice="am_puck", speed=0.88):
        a = np.asarray(r.audio)
        for tk in r.tokens:
            if tk.start_ts is not None and any(ch.isalnum() for ch in tk.text):
                words.append({"line": lid, "who": "NARR", "word": tk.text, "start": round(t + tk.start_ts, 3), "end": round(t + tk.end_ts, 3)})
            elif words and tk.text.strip() and not any(ch.isalnum() for ch in tk.text): words[-1]["word"] += tk.text
        aud.append(a); t += len(a) / SR
    tl.append({"id": lid, "who": "NARR", "text": ln, "start": round(t0, 3), "end": round(t, 3), "lips": "OFF"})
    aud.append(np.zeros(int(SR * gap), np.float32)); t += gap
x = np.concatenate(aud); ref, _ = sf.read(os.path.join(H, "vo", "vo_us.wav")); n = min(len(x), len(ref))
print("match vs vo_us.wav: max abs diff", float(np.abs(x[:n] - ref[:n]).max()), "len", len(x) / SR)
sf.write(os.path.join(OUT, "vo.wav"), ref[:int(SR * 18.0)], SR)
json.dump(tl, open(os.path.join(OUT, "timeline.json"), "w"), indent=1); json.dump(words, open(os.path.join(OUT, "words.json"), "w"), indent=1)
json.dump({"fps": 24, "frames": 24 * 20, "chars": {}}, open(os.path.join(OUT, "visemes.json"), "w"))
for r in tl: print(r["id"], r["start"], r["end"], r["text"])
print(" ".join(f'{w["word"]}@{w["start"]}' for w in words))
