"""EP24 Energy Bill: the sound. Everything synthesised here (numpy): no samples, nothing downloaded.
Original bed (music_pluck.py, WIB variant), effects on every chart beat, the VHS rewind whirr + click and the FF chirp
for the time travel, voice ducking the bed, master -14 LUFS / -1.5 dBTP.
  python3 what-if-britain/audio/ep24_sound.py  -> what-if-britain/audio/ep24/mix.wav
"""
import os, json, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
EP = os.path.join(HERE, "..", "src", "episodes", "ep24"); OUT = os.path.join(HERE, "ep24")
MT = os.path.join(ROOT, "drafts", "motion-test"); PLUCK = os.path.join(ROOT, "phoneverse_3d_studio", "render", "music_pluck.py")
PY = os.path.join(ROOT, "phoneverse_3d_studio", ".venv_kokoro", "bin", "python")
SR = 48000
W = json.load(open(os.path.join(EP, "words.json"))); L = json.load(open(os.path.join(EP, "lines.json")))
S = {l["i"]: l["start"] for l in L}; E = {l["i"]: l["end"] for l in L}; N = max(S); T_END = E[N] + 0.2
def at(line, txt):
    for w in W:
        if w["line"] == line and w["text"].rstrip(".,?!").lower().startswith(txt.lower()): return w["start"]
    raise KeyError((line, txt))
RW, FF = 0.75, 0.4
A19, A22, B_NOW = at(3, "2019") - 0.1, at(4, "2022") - 0.1, S[6] - 0.05

# ---------- the synth library ----------
rng = np.random.default_rng(24)
def lp(x, f): return sosfilt(butter(2, f / (SR / 2), "low", output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f / (SR / 2), "high", output="sos"), x)
def bp(x, a, b): return sosfilt(butter(2, [a / (SR / 2), b / (SR / 2)], "band", output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
def save(name, x):
    x = np.asarray(x, np.float64); x = x / (np.abs(x).max() + 1e-9) * 0.9
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(os.path.join(LIB, f"Synth {name}.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
def sweep(f0, f1, d):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def make_lib():
    t = tt(0.6); n = rng.standard_normal(len(t))
    save("Whoosh", bp(n, 300, 3000) * np.sin(np.pi * t / 0.6) ** 2)
    t = tt(0.18); save("Pop", sweep(900, 300, 0.18) * np.exp(-t * 28))
    t = tt(0.5); save("Soft Hit", (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + 0.4 * lp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 30)))
    t = tt(1.0); save("Riser", bp(rng.standard_normal(len(t)), 500, 6000) * (t / 1.0) ** 2 + 0.3 * sweep(200, 900, 1.0) * t)
    t = tt(0.05); save("Tick", hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 120))
    # tape rewind: a fast warbling whirr whose pitch climbs, motor hum + chirps, then the mechanical click
    t = tt(RW); f = 900 + 2200 * (t / RW) ** 1.3 + 120 * np.sin(2 * np.pi * 23 * t)
    whirr = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + 0.35 * bp(rng.standard_normal(len(t)), 1500, 7000)
    whirr *= np.minimum(t / 0.04, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 37 * t))
    click = np.zeros(int(0.08 * SR)); ct = tt(0.08); click += hp(rng.standard_normal(len(ct)), 1200) * np.exp(-ct * 90) * 1.6
    save("Rewind", np.concatenate([whirr, click]))
    t = tt(FF); f = 2600 + 1800 * np.sin(np.pi * t / FF); ffx = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + 0.3 * bp(rng.standard_normal(len(t)), 2000, 9000)
    save("FastFwd", np.concatenate([ffx * np.minimum(t / 0.03, 1), click]))
    t = tt(1.2); save("Boom", lp(rng.standard_normal(len(t)), 400) * np.exp(-t * 3.5) + 0.8 * np.sin(2 * np.pi * 45 * t) * np.exp(-t * 4))
    t = tt(0.25); save("Coin", (np.sin(2 * np.pi * 1800 * t) + 0.6 * np.sin(2 * np.pi * 2700 * t)) * np.exp(-t * 14))
    t = tt(0.9); save("Siren", np.sin(2 * np.pi * np.cumsum(700 + 250 * np.sign(np.sin(2 * np.pi * 4 * t))) / SR) * np.minimum(t / 0.05, 1) * np.exp(-t * 1.2))
    t = tt(0.35); save("Flip", bp(rng.standard_normal(len(t)), 800, 5000) * np.exp(-t * 12))
    t = tt(1.6); save("Train", (np.sin(2 * np.pi * 950 * t) + np.sin(2 * np.pi * 1130 * t)) * np.exp(-t * 1.5) * 0.4)

os.makedirs(OUT, exist_ok=True)
LIB = os.path.join(OUT, "lib"); os.makedirs(LIB, exist_ok=True)
make_lib()
bed = os.path.join(LIB, "WIB Bed.wav")
subprocess.run([PY, PLUCK, bed, str(T_END + 1)], check=True, env={**os.environ, "PLUCK_PROG": "wib", "PLUCK_BPM": "92"})

c = lambda at, f, db, align="peak", pitch=1.0: {"at": at, "file": f"Synth {f}", "db": db, "align": align, "pitch": pitch}
cues = [{"type": "bed", "file": "WIB Bed", "at": 0, "to": T_END, "db": -4, "fade_in": 0.05, "fade_out": 0.2},
        c(0.2, "Flip", -16, "start"), c(at(1, "£2,166") - 0.8, "Riser", -22, "end"), c(at(1, "£2,166"), "Soft Hit", -12), c(at(1, "£2,166"), "Coin", -18),
        c(at(2, "26%"), "Pop", -13),
        # the time travel: rewind whirr + click into 2019, a second rewind into 2022, FF back to today
        c(A19, "Rewind", -11, "start"), c(A22, "Rewind", -12, "start", 1.08), c(B_NOW, "FastFwd", -12, "start"),
        c(at(3, "price"), "Soft Hit", -14, "peak", 1.2), c(at(3, "£1,137"), "Pop", -14, "peak", 0.9),
        c(at(4, "exploded"), "Boom", -10), c(at(4, "£3,549") - 0.5, "Riser", -18, "end"), c(at(4, "£3,549"), "Soft Hit", -10, "peak", 0.8),
        c(at(5, "government"), "Whoosh", -18, "start"), c(at(5, "pay"), "Coin", -16),
        c(S[6] + 0.25, "Pop", -16, "peak", 1.3),
        c(at(7, "£1,723"), "Soft Hit", -15), c(at(7, "£2,166"), "Soft Hit", -13, "peak", 0.9), c(S[8] - 0.05, "Whoosh", -18, "start"), c(at(8, "double"), "Pop", -13),
        c(S[9] - 0.05, "Whoosh", -19, "start", 1.3), c(at(9, "17%"), "Tick", -14),
        c(at(10, "less"), "Pop", -15, "peak", 0.7), c(at(10, "more"), "Pop", -13, "peak", 1.4),
        c(S[11] - 0.05, "Whoosh", -20, "start", 0.8),
        c(at(12, "tripled"), "Soft Hit", -15), c(at(12, "tripled") + 0.15, "Soft Hit", -16, "peak", 1.1), c(at(12, "tripled") + 0.3, "Soft Hit", -16, "peak", 1.25),
        c(at(13, "£100") - 0.1, "Whoosh", -20, "end", 1.4), c(at(13, "£443"), "Soft Hit", -12, "peak", 0.75),
        c(at(14, "mate") - 0.35, "Whoosh", -19, "start", 1.4), c(at(14, "mate"), "Tick", -14), c(at(14, "follow"), "Pop", -13),
        c(at(15, "cosy"), "Pop", -15, "peak", 1.2), c(at(15, "bank"), "Siren", -17, "start"),
        c(at(16, "train") - 0.5, "Train", -20, "start"), c(at(16, "wages"), "Pop", -15),
        c(S[17] + 0.2, "Flip", -16, "start"), c(S[17] + 0.4, "Riser", -22, "start")]
cj = os.path.join(OUT, "cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(OUT, "sfx.wav")
subprocess.run([PY, os.path.join(MT, "mix.py"), cj, sfx, "--lib", LIB, "--len", str(T_END)], check=True)
mixw = os.path.join(OUT, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", sfx, "-filter_complex",
                f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[o]", "-map", "[o]", mixw], check=True)
print("->", mixw, round(T_END, 2))
