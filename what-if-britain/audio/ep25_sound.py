"""EP25 Ticket Minutes: the sound. Original bed (music_pluck.py, PLUCK_PROG=wib), the synth sound kit (synth_sfx.py),
plus a synthesized VHS rewind whirr + click and a fast-forward whirr for the time-travel moments. Nothing downloaded.
Voice ducks the bed; master -14 LUFS / -1.5 dBTP.
  python3 what-if-britain/audio/ep25_sound.py  -> what-if-britain/audio/ep25/mix.wav
"""
import os, json, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
EP = os.path.join(HERE, "..", "src", "episodes", "ep25"); OUT = os.path.join(HERE, "ep25")
MT = os.path.join(ROOT, "drafts", "motion-test"); PLUCK = os.path.join(ROOT, "phoneverse_3d_studio", "render", "music_pluck.py")
PY = "/root/cb-venv/bin/python"
SR = 48000
W = json.load(open(os.path.join(EP, "words.json"))); L = json.load(open(os.path.join(EP, "lines.json")))
S = {l["i"]: l["start"] for l in L}; E = {l["i"]: l["end"] for l in L}; N = len(L); T_END = E[N] + 0.15
def at(line, txt):
    for w in W:
        if w["line"] == line and w["text"].replace("*", "").rstrip(".,?!:").lower().startswith(txt.lower()): return w["start"]
    raise KeyError((line, txt))
# the time-travel windows: must match src/ep/ep25/timeTravel.tsx (RW_LEAD 0.1, RW_LEN 0.75, FF_LEN 0.4)
T97, T_TODAY = at(3, "1997"), at(6, "today") - 0.12
T_DAY, T_BACK = at(14, "In"), S[15] - 0.05
RW = [T97 - 0.1, T_DAY - 0.1]; FF = [T_TODAY, T_BACK]

os.makedirs(OUT, exist_ok=True); lib = os.path.join(OUT, "lib"); os.makedirs(lib, exist_ok=True)
if not os.path.exists(os.path.join(lib, "Synth Pop.wav")): subprocess.run([PY, os.path.join(MT, "synth_sfx.py"), lib], check=True)
def save(name, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.9; s = np.stack([x, np.roll(x, 9)], 1)
    w = wave.open(os.path.join(lib, name + ".wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()
def bp(x, lo, hi): return sosfilt(butter(2, [lo / (SR / 2), hi / (SR / 2)], "band", output="sos"), x)
rng = np.random.default_rng(25)
# tape rewind: a motor whine sweeping up, chattering heads (AM noise), then a mechanical clunk at the end (0.75 s)
n = int(0.75 * SR); t = np.arange(n) / SR
f = 380 + 900 * (t / t[-1]) ** 0.7
whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + 0.25 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR)
chatter = bp(rng.standard_normal(n), 1500, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (30 + 50 * t) * t)))
rew = (whine * 0.6 + chatter * 0.5) * np.minimum(t / 0.03, 1)
m = int(0.06 * SR); clk = bp(rng.standard_normal(m), 300, 4000) * np.exp(-np.arange(m) / SR / 0.012) * 2.2 + np.sin(2 * np.pi * 95 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR / 0.02)
rew[-m:] += clk
save("Tape Rewind", rew)
# fast-forward: a shorter, higher whirr that settles down (0.4 s)
n = int(0.4 * SR); t = np.arange(n) / SR; f = 1400 - 700 * (t / t[-1])
ffw = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(rng.standard_normal(n), 2500, 9000) * 0.35) * np.minimum(t / 0.02, 1) * np.minimum((t[-1] - t) / 0.05 + 0.05, 1)
save("Tape FF", ffw)

bed = os.path.join(lib, "WIB Bed.wav")
if not os.path.exists(bed): subprocess.run([PY, PLUCK, bed, str(T_END + 1)], check=True, env={**os.environ, "PLUCK_PROG": "wib"})

cues = [{"type": "bed", "file": "WIB Bed", "at": 0, "to": T_END, "db": -4, "fade_in": 0.05, "fade_out": 0.2,
         "env": [[RW[0], -10], [RW[0] + 0.75, -3], [FF[0], -3], [FF[0] + 0.4, 0], [RW[1], -10], [RW[1] + 0.75, -3], [FF[1], -3], [FF[1] + 0.4, 0]]},
        {"at": 0.0, "file": "Synth Whoosh 3", "db": -15, "align": "start"},
        {"at": at(1, "£28.18") - 0.8, "file": "Synth Riser", "db": -22, "align": "end"},
        {"at": at(1, "£28.18"), "file": "Synth Soft Hit", "db": -12, "align": "peak"},
        {"at": at(1, "£28.18"), "file": "Synth Pop", "db": -15, "align": "peak", "pitch": 1.2}]
cues += [{"at": at(2, "everything") + i * 0.12, "file": "Synth Pop", "db": -18, "align": "peak", "pitch": 1.0 + 0.15 * i} for i in range(4)]
cues += [{"at": RW[0], "file": "Tape Rewind", "db": -9, "align": "start"},
         {"at": at(3, "£10"), "file": "Synth Pop", "db": -14, "align": "peak", "pitch": 0.8},
         {"at": at(4, "£7.83") - 0.2, "file": "Synth Whoosh 1", "db": -19, "align": "end"},
         {"at": at(4, "£7.83") + 0.15, "file": "Synth Shutter", "db": -16, "align": "peak", "pitch": 0.7}]
cues += [{"at": at(5, "77") - 0.1 + i * 0.09, "file": "Synth Tick", "db": -18, "align": "peak", "pitch": 1.0 + 0.04 * i} for i in range(8)]
cues += [{"at": FF[0], "file": "Tape FF", "db": -10, "align": "start"},
         {"at": at(6, "£20.81") - 0.2, "file": "Synth Whoosh 1", "db": -19, "align": "end"},
         {"at": at(6, "£20.81") + 0.15, "file": "Synth Shutter", "db": -16, "align": "peak", "pitch": 0.9}]
cues += [{"at": at(7, "81") - 0.1 + i * 0.08, "file": "Synth Tick", "db": -18, "align": "peak", "pitch": 1.0 + 0.04 * i} for i in range(9)]
cues += [{"at": S[8] + 0.45, "file": "Synth Pop", "db": -12, "align": "peak", "pitch": 1.5},        # +4 MIN
         {"at": S[9] + 0.1, "file": "Synth Whoosh 3", "db": -13, "align": "start", "pitch": 0.6},   # trains pull in
         {"at": S[9] + 0.4, "file": "Synth Whoosh 2", "db": -15, "align": "start", "pitch": 0.7},
         {"at": S[10] - 0.05, "file": "Synth Whoosh 2", "db": -13, "align": "start"},                # whip: the twist
         {"at": S[10] + 0.3, "file": "Synth Soft Hit", "db": -12, "align": "peak"},
         {"at": S[11], "file": "Synth Soft Hit", "db": -17, "align": "peak", "pitch": 1.1},
         {"at": at(11, "capped"), "file": "Synth Pop", "db": -15, "align": "peak", "pitch": 0.9},
         {"at": at(11, "slower"), "file": "Synth Tick", "db": -14, "align": "peak", "pitch": 1.3},
         {"at": at(12, "uncapped"), "file": "Synth Riser", "db": -20, "align": "start"},
         {"at": at(12, "ran"), "file": "Synth Whoosh 1", "db": -14, "align": "peak", "pitch": 1.3},
         {"at": at(13, "four"), "file": "Synth Soft Hit", "db": -11, "align": "peak", "pitch": 0.8},
         {"at": RW[1], "file": "Tape Rewind", "db": -9, "align": "start", "pitch": 1.05},
         {"at": FF[1], "file": "Tape FF", "db": -10, "align": "start"},
         {"at": at(15, "book"), "file": "Synth Pop", "db": -15, "align": "peak"},
         {"at": at(15, "off-peak"), "file": "Synth Tick", "db": -14, "align": "peak", "pitch": 1.2},
         {"at": at(15, "show-offs") - 0.3, "file": "Synth Whoosh 1", "db": -18, "align": "start", "pitch": 1.2},
         {"at": S[16] + 0.15, "file": "Synth Whoosh 1", "db": -19, "align": "start", "pitch": 1.4},  # share sheet
         {"at": at(16, "friend"), "file": "Synth Tick", "db": -14, "align": "peak", "pitch": 1.2},
         {"at": at(16, "follow"), "file": "Synth Pop", "db": -13, "align": "peak", "pitch": 1.1},
         {"at": at(17, "late") - 0.1, "file": "Synth Shutter", "db": -14, "align": "peak", "pitch": 0.6},  # board flips
         {"at": at(17, "never"), "file": "Synth Pop", "db": -12, "align": "peak", "pitch": 0.9},
         {"at": S[18] + 0.2, "file": "Synth Whoosh 2", "db": -19, "align": "start", "pitch": 0.8},
         {"at": S[N] - 0.05, "file": "Synth Whoosh 3", "db": -15, "align": "end"},
         {"at": S[N] + 0.3, "file": "Synth Riser", "db": -22, "align": "start"}]

cj = os.path.join(OUT, "cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(OUT, "sfx.wav")
subprocess.run([PY, os.path.join(MT, "mix.py"), cj, sfx, "--lib", lib, "--len", str(T_END)], check=True)
mixw = os.path.join(OUT, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", sfx, "-filter_complex",
                f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[o]", "-map", "[o]", mixw], check=True)
print("->", mixw, round(T_END, 2))
