"""EP26 Shrinkflation: the sound. Original bed (music_pluck.py, WIB variant), synthesized effects on every chart beat,
a synthesized VHS tape-rewind whirr + click on the year word and a fast-forward whirr on "today" (numpy, nothing ripped),
voice ducking the bed, master -14 LUFS / -1.5 dBTP. The bed goes thin and lo-fi through the past section.
  /root/cb-venv/bin/python what-if-britain/audio/ep26_sound.py  -> what-if-britain/audio/ep26/mix.wav
"""
import os, json, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
EP = os.path.join(HERE, "..", "src", "episodes", "ep26"); OUT = os.path.join(HERE, "ep26")
KIT = os.path.join(ROOT, "phoneverse_3d_studio", "build", "sfxkit"); MT = os.path.join(ROOT, "drafts", "motion-test")
PY = "/root/cb-venv/bin/python"
SR = 48000
W = json.load(open(os.path.join(EP, "words.json"))); L = json.load(open(os.path.join(EP, "lines.json")))
S = {l["i"]: l["start"] for l in L}; E = {l["i"]: l["end"] for l in L}; NL = len(L); T_END = E[NL] + 0.2
def at(line, txt):
    for w in W:
        if w["line"] == line and w["text"].replace("*", "").rstrip(".,?!:").lower().startswith(txt.lower()): return w["start"]
    raise KeyError((line, txt))
RW, RW_LEAD, FF = 0.8, 0.15, 0.4
T_2015, T_TODAY = at(6, "2015"), at(12, "today")
R0, F0 = T_2015 - RW_LEAD, T_TODAY - 0.05

os.makedirs(OUT, exist_ok=True)
lib = os.path.join(OUT, "lib"); os.makedirs(lib, exist_ok=True)

def save(path, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.9; s = np.stack([x, np.roll(x, 9)], 1)
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()
def band(x, lo, hi): return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)
def tape(dur, f0, f1, seed, click=True):
    """a tape transport whirr: a motor whine sweeping f0 -> f1 with fast warble, hiss with a moving band, squeal, end click"""
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur; rng = np.random.default_rng(seed)
    f = f0 + (f1 - f0) * u ** 0.7; warble = 1 + 0.04 * np.sin(2 * np.pi * 23 * t) + 0.02 * np.sin(2 * np.pi * 61 * t)
    ph = 2 * np.pi * np.cumsum(f * warble) / SR
    whine = 0.5 * np.sin(ph) + 0.25 * np.sin(2 * ph + 0.3) + 0.12 * np.sign(np.sin(3 * ph))
    hiss = np.zeros(n); seg = 1024; x = rng.standard_normal(n)
    for i in range(0, n - seg, seg // 2):
        fc = 900 + 3500 * (i / n); hiss[i:i + seg] += band(x[i:i + seg], fc * 0.6, min(fc * 1.6, 20000)) * np.hanning(seg)
    env = np.minimum(u / 0.06, 1) * np.minimum((1 - u) / 0.05, 1)
    y = (whine * 0.6 + hiss * 0.5) * env
    if click:
        k = int(0.03 * SR); c = rng.standard_normal(k) * np.exp(-np.arange(k) / (0.004 * SR)) * 1.6
        y = np.concatenate([y, c + 0.3 * np.sin(2 * np.pi * 180 * np.arange(k) / SR) * np.exp(-np.arange(k) / (0.01 * SR))])
    return y
save(os.path.join(lib, "Tape Rewind.wav"), tape(RW, 260, 1250, 3))
save(os.path.join(lib, "Tape FF.wav"), tape(FF, 500, 1600, 5, click=False))
for f in os.listdir(KIT):
    if f.startswith("Synth"): os.path.exists(os.path.join(lib, f)) or os.symlink(os.path.join(KIT, f), os.path.join(lib, f))
bed_raw = os.path.join(OUT, "bed.wav"); bed = os.path.join(lib, "WIB Bed.wav")
if not os.path.exists(bed_raw):
    subprocess.run([PY, os.path.join(ROOT, "phoneverse_3d_studio", "render", "music_pluck.py"), bed_raw, str(T_END + 1)], check=True,
                   env={**os.environ, "PLUCK_PROG": "wib", "PLUCK_BPM": "96", "PLUCK_TRANSPOSE": "2"})
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bed_raw, "-ar", "48000", "-ac", "2", bed], check=True)

cues = [{"type": "bed", "file": "WIB Bed", "at": 0, "to": T_END, "db": -4, "fade_in": 0.05, "fade_out": 0.2,
         "env": [[R0, 0], [R0 + RW, -9], [F0, -9], [F0 + FF, 0]]},   # the bed drops back under the past section
        {"at": 0.0, "file": "Whoosh 3", "db": -15, "align": "start"},
        {"at": at(1, "smaller") - 0.1, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},      # the ghost outline
        {"at": at(1, "same"), "file": "Tick", "db": -16, "align": "peak", "pitch": 1.1},              # SAME PRICE flash
        {"at": at(2, "shrinkflation") - 0.1, "file": "Soft Hit", "db": -11, "align": "peak"},       # the stamp
        {"at": at(2, "shrinkflation") - 0.1, "file": "Shutter", "db": -15, "align": "peak", "pitch": 0.6},
        {"at": S[3] - 0.05, "file": "Whoosh 2", "db": -16, "align": "start"},
        {"at": at(3, "85g") - 0.2, "file": "Pop", "db": -16, "align": "peak", "pitch": 0.9},          # scale reads 85g
        {"at": at(3, "80g") - 0.5, "file": "Riser", "db": -24, "align": "end"},                      # the bar shrinks
        {"at": at(3, "80g") + 0.1, "file": "Tick", "db": -14, "align": "peak", "pitch": 0.8},
        {"at": at(3, "same"), "file": "Tick", "db": -16, "align": "peak", "pitch": 1.2},
        {"at": at(4, "6%"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.1},            # the +6% slice drops on
        {"at": at(4, "6%"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.4},
        {"at": S[5] - 0.05, "file": "Whoosh 1", "db": -18, "align": "start", "pitch": 1.2},
        {"at": S[5], "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.5},                    # Alfie's shock
        {"at": R0, "file": "Tape Rewind", "db": -9, "align": "start"},                                # ◀◀ REWIND + click
        {"at": S[7] - 0.05, "file": "Whoosh 1", "db": -20, "align": "start"}]
cues += [{"at": at(7, "206") - 0.25 + i * 0.012 * 12, "file": "Tick", "db": -22, "align": "peak", "pitch": 0.9 + 0.02 * i} for i in range(0, 17)]  # packs rain in
cues += [{"at": at(8, "79") - 0.25 + i * 0.018 * 8, "file": "Tick", "db": -21, "align": "peak", "pitch": 1.2 + 0.02 * i} for i in range(0, 10)]
cues += [{"at": at(9, "2.6"), "file": "Soft Hit", "db": -12, "align": "peak"},                     # 2.6x card
         {"at": at(9, "2.6"), "file": "Pop", "db": -14, "align": "peak", "pitch": 0.8},
         {"at": S[10] - 0.05, "file": "Whoosh 2", "db": -18, "align": "start", "pitch": 0.9},
         {"at": at(10, "chocolate") - 0.1, "file": "Soft Hit", "db": -14, "align": "peak", "pitch": 0.8}]  # spotlight
cues += [{"at": S[11] + 0.15 + i * 0.06 * 3, "file": "Tick", "db": -21, "align": "peak", "pitch": 0.7 + 0.03 * i} for i in range(9)]  # bars shrink
cues += [{"at": at(11, "1.2%") - 0.15, "file": "Pop", "db": -13, "align": "peak", "pitch": 1.1},
         {"at": F0, "file": "Tape FF", "db": -10, "align": "start"},                                   # ▶▶ FF back to colour
         {"at": at(12, "ignore") + 0.1, "file": "Whoosh 1", "db": -18, "align": "start", "pitch": 1.6},  # strike-through
         {"at": at(12, "tiny") - 0.4, "file": "Whoosh 1", "db": -18, "align": "end", "pitch": 1.2},     # magnifier
         {"at": at(13, "pack"), "file": "Riser", "db": -25, "align": "start"},
         {"at": at(13, "hide"), "file": "Pop", "db": -12, "align": "peak", "pitch": 1.3},
         {"at": S[14] - 0.05, "file": "Whoosh 3", "db": -20, "align": "start", "pitch": 0.8},
         {"at": S[15] - 0.05, "file": "Whoosh 2", "db": -19, "align": "start"},
         {"at": at(16, "mostly") - 0.1, "file": "Soft Hit", "db": -13, "align": "peak", "pitch": 1.2},  # crumbs everywhere
         {"at": at(16, "mostly") - 0.1, "file": "Pop", "db": -15, "align": "peak", "pitch": 0.7},
         {"at": S[17] + 0.2, "file": "Whoosh 1", "db": -19, "align": "start", "pitch": 1.4},            # share sheet
         {"at": at(17, "mum"), "file": "Tick", "db": -14, "align": "peak", "pitch": 1.2},
         {"at": at(17, "follow"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.2},
         {"at": S[18] + 0.1, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.0},                  # Mum's bubble
         {"at": at(18, "Classic"), "file": "Pop", "db": -12, "align": "peak", "pitch": 0.9},             # eye-roll
         {"at": S[19] + 0.2, "file": "Whoosh 2", "db": -20, "align": "start", "pitch": 0.7},            # the letter slides in
         {"at": S[20] - 0.05, "file": "Whoosh 3", "db": -15, "align": "end"}]

cj = os.path.join(OUT, "cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(OUT, "sfx.wav")
subprocess.run([PY, os.path.join(MT, "mix.py"), cj, sfx, "--lib", lib, "--len", str(T_END)], check=True)
mixw = os.path.join(OUT, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", sfx, "-filter_complex",
                f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[o]", "-map", "[o]", mixw], check=True)
print("->", mixw, round(T_END, 2), "rewind at", round(R0, 2), "ff at", round(F0, 2))
