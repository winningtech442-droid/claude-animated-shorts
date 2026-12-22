"""EP22 Beer Minutes: the voice track. Narrator = Kokoro am_michael (US, as in the approved 20 Dec sample).
Alfie and Nan keep British voices (Kokoro, the approved cast settings in voices/cast.json; Chatterbox is not installed in
this container, so this is the Kokoro fallback the rules allow, and the user is told).
  phoneverse_3d_studio/.venv_kokoro/bin/python what-if-britain/src/episodes/ep22/make_vo.py
-> vo.wav, words.json ({text, start, end, speaker, line}) and lines.json in this folder.
"""
import os, json, numpy as np, soundfile as sf
from kokoro import KPipeline

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 24000
# (speaker, text, gap after in s). Numbers are written the way they should show in the captions.
LINES = [
    ("narrator", "You buy a beer in Britain today, and it costs £4.77.", 0.15),
    ("narrator", "And you think, beer got way too expensive.", 0.3),
    ("narrator", "But back in 1997, that same beer was £1.81,", 0.1),
    ("narrator", "and people earned £7.83 an hour.", 0.25),
    ("narrator", "So one beer took about 14 minutes of work.", 0.35),
    ("narrator", "And today? About 15.", 0.3),
    ("narrator", "That's just one minute more.", 0.3),
    ("narrator", "So beer is not the reason you feel broke.", 0.45),
    ("narrator", "But wait. Look at this.", 0.35),
    ("narrator", "In 1997, a home cost three and a half years of pay.", 0.3),
    ("narrator", "Today it costs 7.6.", 0.15),
    ("alfie", "Seven point six years?!", 0.3),
    ("narrator", "That's more than double, and that's where your money is going.", 0.2),
    ("nan", "Told you, love. It's the house.", 0.4),
    ("narrator", "So when someone tells you to stop buying beer to afford a home,", 0.1),
    ("narrator", "show them this chart.", 0.3),
    ("narrator", "Beer didn't really get expensive. Homes did.", 0.4),
    ("narrator", "Your friends are still blaming the beer.", 0.2),
    ("narrator", "You're not.", 0.45),
    ("narrator", "Send this to your dad who says beer was cheaper in his day, and tell him to follow me.", 0.2),
    ("narrator", "He's right about the price, and wrong about everything else. Classic dad.", 0.4),
    ("narrator", "Next, why your rent goes up faster than your pay.", 0.3),
    ("narrator", "Next time you buy a beer,", 0.0),
]
VOICE = {"narrator": ("a", "am_michael", 1.12), "alfie": ("b", "bm_fable", 1.05), "nan": ("b", "bf_alice", 0.86)}
SPOKEN = {"£4.77": "four seventy-seven", "£1.81": "one pound eighty-one", "£7.83": "seven eighty-three"}
# the first line says "almost five pounds" in the script; with the exact figure on screen it reads "almost £4.77" -> say "four seventy-seven"

pipes = {}
def pipe(lang):
    if lang not in pipes: pipes[lang] = KPipeline(lang_code=lang)
    return pipes[lang]

audio = [np.zeros(int(SR * 0.12), np.float32)]; t = 0.12; words = []; lines = []
for li, (spk, text, gap) in enumerate(LINES, 1):
    lang, voice, speed = VOICE[spk]
    say = text
    for k, v in SPOKEN.items(): say = say.replace(k, v)
    shown = text.split(); toks = []; seg = []
    for r in pipe(lang)(say, voice=voice, speed=speed):
        a = np.asarray(r.audio, np.float32)
        for tk in r.tokens:
            if tk.start_ts is not None and any(ch.isalnum() for ch in tk.text): toks.append((t + tk.start_ts, t + tk.end_ts))
        seg.append(a); t += len(a) / SR
    a = np.concatenate(seg); nz = np.nonzero(np.abs(a) > 0.01)[0]
    keep = (nz[-1] + int(0.06 * SR)) if len(nz) else len(a); t -= (len(a) - min(len(a), keep)) / SR; a = a[:keep]
    t0 = t - len(a) / SR
    # map spoken tokens onto the shown words: spread evenly when the counts differ (money figures)
    n = len(shown)
    if len(toks) == n: tw = toks
    else:
        s0, s1 = toks[0][0], toks[-1][1]; d = (s1 - s0) / n; tw = [(s0 + i * d, s0 + (i + 1) * d - 0.02) for i in range(n)]
    for (a0, a1), w in zip(tw, shown): words.append({"text": w, "start": round(a0, 3), "end": round(min(a1, t), 3), "speaker": spk, "line": li})
    lines.append({"line": li, "speaker": spk, "text": text, "start": round(t0, 3), "end": round(t, 3)})
    audio.append(a); audio.append(np.zeros(int(SR * gap), np.float32)); t += gap
sf.write(os.path.join(HERE, "vo.wav"), np.concatenate(audio), SR)
json.dump(words, open(os.path.join(HERE, "words.json"), "w"), indent=1); json.dump(lines, open(os.path.join(HERE, "lines.json"), "w"), indent=1)
nw = len(words); print(f"total {t:.2f} s, {nw} words, {nw / t:.2f} w/s")
