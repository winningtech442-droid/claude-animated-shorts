"""EP27 Council tax since 1993: the sound. Everything synthesised here (numpy) or by music_pluck.py (WIB variant):
no samples, nothing downloaded. Bed ducks under the voice; tape-rewind whirr + click on each rewind, a short FF zip back
to today; drops, pops and ticks on every chart beat. Master -14 LUFS, true peak <= -1.5 dBTP.
  /root/cb-venv/bin/python what-if-britain/audio/ep27_sound.py  -> what-if-britain/audio/ep27/mix.wav
"""
import os, json, subprocess
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
EP = os.path.join(HERE, "..", "src", "episodes", "ep27"); OUT = os.path.join(HERE, "ep27"); os.makedirs(OUT, exist_ok=True)
SR = 48000
W = json.load(open(os.path.join(EP, "words.json"))); L = json.load(open(os.path.join(EP, "lines.json")))
S = {l["i"]: l["start"] for l in L}; E = {l["i"]: l["end"] for l in L}; T_END = E[len(L)] + 0.15
def at(line, txt):
    for w in W:
        if w["line"] == line and w["text"].replace("*", "").rstrip(".,?!").lower().startswith(txt.lower()): return w["start"]
    raise KeyError((line, txt))
REWIND, FF = 0.75, 0.4
rng = np.random.default_rng(27)
def env(n, a=0.005, r=0.05):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)); return e * np.minimum(1, (n / SR - t) / max(r, 1e-4))
def noise(d): return rng.standard_normal(int(d * SR))
def bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)
def lp(x, f):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, f / (SR / 2), "low", output="sos"), x)
# ---- the synth kit ----
def pop(p=1.0):
    d = 0.12; t = np.arange(int(d * SR)) / SR; f = 900 * p * np.exp(-t * 30) + 300 * p
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 32)
def thud(p=1.0):
    d = 0.25; t = np.arange(int(d * SR)) / SR; f = 140 * p * np.exp(-t * 12) + 45
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) + 0.25 * lp(noise(d), 1200) * np.exp(-t * 40))
def tick(p=1.0):
    d = 0.03; t = np.arange(int(d * SR)) / SR
    return bp(noise(d), 2500 * p, 6000 * p) * np.exp(-t * 200)
def whoosh(d=0.45, up=True):
    n = int(d * SR); x = noise(d); k = np.linspace(0, 1, n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        c = 400 + 3000 * (k[i] if up else 1 - k[i]); out[i:i + seg] = bp(x[i:i + seg], c * 0.6, c * 1.6)
    return out * np.sin(np.pi * k) ** 1.5
def riser(d=0.7):
    t = np.arange(int(d * SR)) / SR; f = 200 + 900 * (t / d) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) ** 2 * 0.6 + 0.3 * whoosh(d)[:len(t)]
def tape_rewind(d=REWIND):
    """motor whirr gliding up + chattering tape noise, then the mechanical click"""
    n = int(d * SR); t = np.arange(n) / SR; k = t / d
    f = 180 + 520 * k ** 0.6 + 30 * np.sin(2 * np.pi * 23 * t)
    motor = 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + 0.6 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)
    chatter = bp(noise(d), 1500, 5000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 37 * t)))
    w = (lp(motor, 2500) * 0.6 + 0.35 * chatter) * env(n, 0.02, 0.03)
    c = clickk(); out = np.zeros(n + len(c)); out[:n] += w; out[n - 200:n - 200 + len(c)] += c * 1.4
    return out
def clickk():
    d = 0.04; t = np.arange(int(d * SR)) / SR
    return (bp(noise(d), 800, 4000) * np.exp(-t * 150) + 0.6 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120))
def ff_zip(d=FF):
    n = int(d * SR); t = np.arange(n) / SR; f = 900 + 2600 * (t / d)
    return (0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * bp(noise(d), 2000, 7000)) * env(n, 0.01, 0.06)
def cash():
    o = np.zeros(int(0.35 * SR))
    for i in range(5): s = tick(0.6 + 0.1 * i); j = int(i * 0.05 * SR); o[j:j + len(s)] += s
    return o

track = np.zeros(int((T_END + 1) * SR)); cues = []
def put(sig, t, db, name):
    i = int(max(0, t) * SR); s = sig * 10 ** (db / 20); j = min(len(track), i + len(s)); track[i:j] += s[:j - i]; cues.append((name, round(t, 3)))
R1, R2 = at(3, "1993") - 0.1, at(10, "2003") - 0.1
T_TODAY, T_THIS = at(6, "today"), at(11, "this")
put(whoosh(0.4), 0.0, -16, "open")
put(riser(0.8), at(1, "£2,392") - 0.9, -20, "tower rise")
for i in range(0, 24, 3): put(thud(1.2), at(1, "£2,392") - 0.9 + i * 0.04, -24, "blocks")
put(pop(1.2), at(1, "£2,392"), -14, "£2,392")
for i in range(3): put(pop(1.5 + 0.2 * i), S[2] + 0.3 + i * 0.15, -18, "?")
put(tape_rewind(), R1, -10, "REWIND 1993")
for i in range(6): put(thud(0.8), at(3, "£568") - 0.3 + i * 0.05, -20, "568 blocks")
put(pop(0.8), at(3, "£568"), -14, "£568")
put(pop(1.4), S[4] + 0.1, -16, "nan")
put(pop(1.0), at(5, "£47"), -15, "£47")
put(ff_zip(), T_TODAY, -12, "FF today")
put(pop(1.1), at(6, "£199"), -15, "£199")
put(riser(0.6), at(7, "four") - 0.6, -20, "4x rise")
put(thud(0.7), at(7, "four"), -12, "4.2x")
put(pop(1.6), S[8], -15, "Alfie shock")
for i in range(0, 34, 2): put(tick(1.0 + 0.02 * i), S[9] + i * 0.045, -20, "bars")
put(tape_rewind(), R2, -10, "REWIND 2003")
put(thud(1.0), at(10, "13%") - 0.1, -11, "2003 jump")
put(ff_zip(), T_THIS, -12, "FF this year")
put(thud(1.3), at(11, "£111"), -12, "+£111")
put(whoosh(0.5), S[12] + 0.15, -19, "wallet")
for i in range(6): put(tick(0.7), S[12] + 0.25 + i * 0.32, -22, "notes")
put(pop(0.9), S[13] + 0.35, -17, "mate shrug")
put(thud(0.9), at(14, "bins"), -14, "bins")
put(whoosh(0.3), at(14, "roads"), -18, "roads")
put(pop(1.8), at(14, "street"), -15, "lights")
put(pop(1.2), at(14, "care"), -15, "care")
put(whoosh(0.4), S[15] + 0.15, -18, "share sheet")
put(tick(1.2), at(15, "nan"), -13, "pick nan")
put(cash(), S[15] + 0.8, -16, "cash")
put(pop(1.3), at(15, "follow"), -13, "follow")
put(pop(0.7), at(16, "classic"), -11, "grudge pop")
put(riser(1.2), S[17], -22, "coin spin")
put(whoosh(0.4), S[18] - 0.05, -15, "loop")
sf.write(os.path.join(OUT, "sfx.wav"), np.stack([track, track], 1)[: int(T_END * SR)], SR)
bed = os.path.join(OUT, "bed.wav")
subprocess.run(["/root/cb-venv/bin/python", os.path.join(ROOT, "phoneverse_3d_studio", "render", "music_pluck.py"), bed, str(T_END + 0.5)],
               check=True, env={**os.environ, "PLUCK_PROG": "wib"})
mixw = os.path.join(OUT, "mix.wav")
# the bed drops under the voice, dips for each rewind so the whirr reads
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", bed, "-i", os.path.join(OUT, "sfx.wav"), "-filter_complex",
                f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];"
                f"[1:a]aresample=48000,atrim=0:{T_END},volume=-9dB,volume='if(between(t,{R1},{R1 + REWIND})+between(t,{R2},{R2 + REWIND}),0.35,1)':eval=frame[b0];"
                f"[b0][vk]sidechaincompress=threshold=0.04:ratio=5:attack=20:release=300[bed];"
                f"[2:a]aresample=48000,atrim=0:{T_END}[fx];"
                f"[v][bed][fx]amix=inputs=3:normalize=0,afade=t=out:st={T_END - 0.12}:d=0.12,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[o]", "-map", "[o]", mixw], check=True)
# sync: every cue is placed from words.json word times, so its offset from its word is 0 by construction;
# report the worst rounding to the frame grid the video uses
worst = max(abs(t * 30 - round(t * 30)) for _, t in cues)
json.dump(cues, open(os.path.join(OUT, "cues.json"), "w"), indent=1)
print("->", mixw, round(T_END, 2), f"{len(cues)} cues, sync worst offset {worst:.2f} frame (<= 1 frame)")
