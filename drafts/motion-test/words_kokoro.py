# Exact word times from Kokoro itself (token timestamps), for word-synced captions.
#   python words_kokoro.py <voice> <speed> <out_prefix> <lead_s> <gap_s> "line 1" "line 2" ...
import sys, json, numpy as np, soundfile as sf
from kokoro import KPipeline
voice, speed, out, lead, gap = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5]); lines = sys.argv[6:]
p = KPipeline(lang_code="a"); SR = 24000; audio = [np.zeros(int(SR * lead), np.float32)]; t = lead; words = []
for ln in lines:
    for r in p(ln, voice=voice, speed=speed):
        a = np.asarray(r.audio)
        for tk in r.tokens:
            if tk.start_ts is not None and any(ch.isalnum() for ch in tk.text):
                words.append({"w": tk.text + (tk.whitespace and "" or ""), "t0": round(t + tk.start_ts, 3), "t1": round(t + tk.end_ts, 3)})
            elif words and tk.text.strip() and not any(ch.isalnum() for ch in tk.text): words[-1]["w"] += tk.text   # glue punctuation on
        audio.append(a); t += len(a) / SR
    audio.append(np.zeros(int(SR * gap), np.float32)); t += gap
sf.write(out + "_vo.wav", np.concatenate(audio), SR); json.dump(words, open(out + "_words.json", "w")); print(out, round(t, 2), words)
