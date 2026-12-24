"""EP23 Rent vs Pay: the sound. Original bed (music_pluck.py, WIB variant), a synthesized tape REWIND whirr + click on
every past year and a FF chirp back to today (numpy, nothing ripped), the bed goes lo-fi (filtered, a little crackle)
while we're in the past, effects on every chart beat, voice ducking the bed, master -14 LUFS / -1.5 dBTP.
  python3 what-if-britain/audio/ep23_sound.py  -> what-if-britain/audio/ep23/mix.wav
"""
import os, json, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
EP = os.path.join(HERE, "..", "src", "episodes", "ep23"); OUT = os.path.join(HERE, "ep23")
KIT = os.path.join(ROOT, "phoneverse_3d_studio", "build", "sfxkit"); MT = os.path.join(ROOT, "drafts", "motion-test")
PY = os.path.join(ROOT, "phoneverse_3d_studio", ".venv_kokoro", "bin", "python")
W = json.load(open(os.path.join(EP, "words.json"))); L = json.load(open(os.path.join(EP, "lines.json")))
S = {l["i"]: l["start"] for l in L}; E = {l["i"]: l["end"] for l in L}; N = max(S); T_END = E[N] + 0.15
SR = 48000
def at(line, txt):
    for w in W:
        if w["line"] == line and w["text"].replace("*", "").rstrip(".,?!").lower().startswith(txt.lower()): return w["start"]
    raise KeyError((line, txt))
# must match src/ep/ep23/timeTravel.tsx (REW_PRE 0.1, REW_LEN 0.8, FF 0.4 starting 0.1 before "today")
T16, T23, TODAY = at(4, "2016"), at(7, "2023"), at(10, "today")
REW = [T16 - 0.1, T23 - 0.1]; FF = TODAY - 0.1

def save(path, x):
    x = np.clip(x, -1, 1); s = np.stack([x, x], 1) if x.ndim == 1 else x
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()
def tape_rewind(dur=0.8):
    """Tape whirr: a warbling, rising squeal of a fast-spooling cassette (two detuned saw-ish partials + hiss), then a click."""
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(7)
    f = 300 + 1500 * (t / dur) ** 0.7 + 60 * np.sin(2 * np.pi * 23 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph * (1 + 0.004 * k)) / k for k in range(1, 7)) * 0.5
    hiss = rng.standard_normal(n) * 0.25; hiss = np.convolve(hiss, np.ones(6) / 6, "same")
    env = np.minimum(t / 0.04, 1) * np.minimum((dur - t) / 0.05, 1)
    y = (x + hiss) * env * 0.6
    c = int(0.03 * SR); click = rng.standard_normal(c) * np.exp(-np.arange(c) / (0.003 * SR)) * 0.9
    return np.concatenate([y, click, np.zeros(int(0.05 * SR))])
def tape_ff(dur=0.4):
    n = int(dur * SR); t = np.arange(n) / SR; rng = np.random.default_rng(9)
    f = 900 + 2600 * (t / dur); ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) * 0.4 + np.sin(2.01 * ph) * 0.2 + rng.standard_normal(n) * 0.15) * np.sin(np.pi * t / dur) * 0.6
    c = int(0.02 * SR); click = rng.standard_normal(c) * np.exp(-np.arange(c) / (0.002 * SR)) * 0.7
    return np.concatenate([y, click])

cues = [{"type": "bed", "file": "WIB Bed", "at": 0, "to": T_END, "db": -4, "fade_in": 0.05, "fade_out": 0.2},
        {"at": 0.0, "file": "Whoosh 3", "db": -15, "align": "start"},
        {"at": S[1] + 0.4, "file": "Shutter", "db": -15, "align": "peak", "pitch": 0.6},          # the letter handed over
        {"at": at(2, "£1,415") - 0.8, "file": "Riser", "db": -22, "align": "end"},               # the rent tower rising
        {"at": at(2, "£1,415"), "file": "Soft Hit", "db": -11, "align": "peak"},
        {"at": S[3] + 0.2, "file": "Pop", "db": -14, "align": "peak", "pitch": 1.3}]             # the question mark
cues += [{"at": REW[0] + REW_i, "file": "Tape Rewind", "db": -9, "align": "start"} for REW_i in [0]]
cues += [{"at": REW[1], "file": "Tape Rewind", "db": -9, "align": "start"},
         {"at": FF, "file": "Tape FF", "db": -11, "align": "start"}]
T_PAYW, T_TWO = at(4, "winning"), at(5, "two")
cues += [{"at": T_PAYW - 0.2 + i * 0.32 + 0.18, "file": "Soft Hit", "db": -18, "align": "peak", "pitch": 1.2} for i in range(5)]
cues += [{"at": T_TWO - 1.2 + i * 0.3 + 0.18, "file": "Soft Hit", "db": -19, "align": "peak", "pitch": 0.8} for i in range(5)]
cues += [{"at": at(6, "ahead") - 0.6 + i * 0.13, "file": "Tick", "db": -20, "align": "peak", "pitch": 1.1 + 0.05 * i} for i in range(8)]   # notes into the jar
T_JUMP, T_SIX = at(8, "jumped"), at(8, "six")
cues += [{"at": T_JUMP - 0.15 + i * 0.55 + 0.18, "file": "Soft Hit", "db": -10, "align": "peak", "pitch": 0.6} for i in range(3)]          # big rent slices slam
cues += [{"at": T_SIX - 0.75 + i * 0.3 + 0.18, "file": "Soft Hit", "db": -18, "align": "peak", "pitch": 1.2} for i in range(3)]
cues += [{"at": S[9], "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.5},                    # Alfie: two years in a row?!
         {"at": at(10, "3.6%"), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.9},
         {"at": at(10, "3.4%"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.2}]
cues += [{"at": at(11, "four") + i * 0.18, "file": "Pop", "db": -15, "align": "peak", "pitch": 0.8 + 0.1 * i} for i in range(4)]
cues += [{"at": at(12, "bigger"), "file": "Whoosh 1", "db": -17, "align": "start", "pitch": 0.8},       # the slice slides off
         {"at": S[13] - 0.05, "file": "Whoosh 1", "db": -20, "align": "end"},
         {"at": S[14], "file": "Riser", "db": -24, "align": "start", "pitch": 1.2},
         {"at": at(14, "nine"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.4},
         {"at": at(14, "nine") + 0.15, "file": "Whoosh 2", "db": -18, "align": "start", "pitch": 0.7},   # the ball slides down
         {"at": at(15, "catching"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.1},
         {"at": at(16, "boiler"), "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.4},          # boiler clunk
         {"at": S[17] + 0.2, "file": "Whoosh 1", "db": -19, "align": "start", "pitch": 1.4},             # share sheet
         {"at": at(17, "flatmate"), "file": "Tick", "db": -14, "align": "peak", "pitch": 1.2},
         {"at": at(17, "follow"), "file": "Pop", "db": -13, "align": "peak", "pitch": 1.1}]
cues += [{"at": at(18, "straight") - 0.3 + i * 0.08 + 0.55, "file": "Tick", "db": -18, "align": "peak", "pitch": 1.4 + 0.04 * i} for i in range(12)]  # coins into the bag
cues += [{"at": at(18, "Classic"), "file": "Pop", "db": -12, "align": "peak", "pitch": 0.9},
         {"at": S[19] + 0.15, "file": "Whoosh 2", "db": -20, "align": "start", "pitch": 0.8},           # the energy letter falls
         {"at": S[19] + 1.2, "file": "Soft Hit", "db": -17, "align": "peak", "pitch": 1.3},
         {"at": S[20] - 0.05, "file": "Whoosh 3", "db": -15, "align": "end"}]

os.makedirs(OUT, exist_ok=True)
lib = os.path.join(OUT, "lib"); os.makedirs(lib, exist_ok=True)
for f in os.listdir(KIT):
    if f.startswith("Synth"): os.path.exists(os.path.join(lib, f)) or os.symlink(os.path.join(KIT, f), os.path.join(lib, f))
save(os.path.join(lib, "Tape Rewind.wav"), tape_rewind()); save(os.path.join(lib, "Tape FF.wav"), tape_ff())
# the bed: an original pluck piece, lo-fi (band-limited, crackle) inside the past section
raw = os.path.join(OUT, "bed_raw.wav")
subprocess.run([PY, os.path.join(ROOT, "phoneverse_3d_studio", "render", "music_pluck.py"), raw, str(T_END + 1)], check=True,
               env={**os.environ, "PLUCK_PROG": "wib", "PLUCK_BPM": "92", "PLUCK_TRANSPOSE": "2"})
p0, p1 = REW[0] + 0.55, FF + 0.25
bed = os.path.join(lib, "WIB Bed.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-filter_complex",
                f"[0:a]aresample=48000,asplit[a][b];[b]highpass=f=350,lowpass=f=2800,volume=-2dB[lo];"
                f"[a]volume='if(between(t,{p0},{p1}),0,1)':eval=frame[hi];[lo]volume='if(between(t,{p0},{p1}),1,0)':eval=frame[lo2];"
                f"anoisesrc=d={T_END + 1}:c=pink:a=0.012:r=48000,highpass=f=2500,volume='if(between(t,{p0},{p1}),1,0)':eval=frame[cr];"
                f"[hi][lo2][cr]amix=inputs=3:normalize=0,aformat=channel_layouts=stereo[o]", "-map", "[o]", "-ar", "48000", bed], check=True)
cj = os.path.join(OUT, "cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(OUT, "sfx.wav")
subprocess.run([PY, os.path.join(MT, "mix.py"), cj, sfx, "--lib", lib, "--len", str(T_END)], check=True)
mixw = os.path.join(OUT, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", sfx, "-filter_complex",
                f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[o]", "-map", "[o]", mixw], check=True)
print("->", mixw, round(T_END, 2))
