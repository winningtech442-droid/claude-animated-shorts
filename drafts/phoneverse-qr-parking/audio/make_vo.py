# Full narration for the QR parking short in Puck (Kokoro am_puck), one take per storyboard shot.
#   .venv_kokoro/bin/python make_vo.py <outdir>     -> vo_us.wav, vo_usuk.wav, timings_*.json
import sys, os, json, numpy as np, soundfile as sf
from kokoro import KPipeline
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); SR = 24000; SPEED = 0.88   # about 2.5 words a second
SHOTS = [   # (shot, line, pause after in seconds: room for the action and the transition)
    (1, "You paid for parking with a QR code.", 0.6),
    (2, "It said payment successful.", 0.9),
    (3, "Then a ticket showed up anyway. The city never got a single cent.", 0.9),
    (4, "That code wasn't the city's. It was a sticker, slapped over the real one.", 1.5),
    (5, "But wait. Stop. Don't delete your parking app.", 1.0),
    (6, "Here's the ten-second check. Run your thumb over the code. A sticker has an edge.", 1.2),
    (7, "Before you tap, check the link. If it isn't the city's site or its official app, close it.", 1.2),
    (8, "Never type your card into a page a sticker sent you to.", 1.2),
    (9, "Already paid? Call your bank tonight. Then tell the city, and report it at report fraud dot F T C dot gov.", 1.2),
    (10, ["Don't send this to your mom.", "Actually. Do.", "Follow for one phone trap a day."], 5.0),
]
ALT9 = "Already paid? Call your bank tonight. In America, report it at report fraud dot F T C dot gov. In the U K, councils say they don't use QR codes on machines. Report it to Report Fraud."
pipe = KPipeline(lang_code="a")
def take(text): return np.concatenate([np.asarray(a) for _, _, a in pipe(text, voice="am_puck", speed=SPEED)])
for tag, alt in (("us", None), ("usuk", ALT9)):
    parts, tim, t = [np.zeros(int(SR * 0.25), np.float32)], [], 0.25
    for shot, line, gap in SHOTS:
        if shot == 9 and alt: line = alt
        a = take(line) if isinstance(line, str) else np.concatenate(sum([[take(x), np.zeros(int(SR * 0.55), np.float32)] for x in line], [])[:-1])
        line = line if isinstance(line, str) else " ".join(line); tim.append({"shot": shot, "line": line, "t0": round(t, 3), "t1": round(t + len(a) / SR, 3)})
        parts += [a, np.zeros(int(SR * gap), np.float32)]; t += len(a) / SR + gap
    full = np.concatenate(parts); sf.write(f"{OUT}/vo_{tag}.wav", full, SR)
    json.dump({"total": round(len(full) / SR, 3), "shots": tim}, open(f"{OUT}/timings_{tag}.json", "w"), indent=1)
    words = sum(len(x["line"].split()) for x in tim); print(tag, f"{len(full)/SR:.1f}s", f"{words/(len(full)/SR):.2f} wps overall")
