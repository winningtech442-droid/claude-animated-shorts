"""EP22 Beer Minutes: the sound. Original bed (music_pluck.py, WIB variant: 92 bpm, vi-IV-I-V, its own melody),
effects on every chart beat, voice ducking the bed, master -14 LUFS / -1.5 dBTP.
  python3 what-if-britain/audio/ep22_sound.py  -> what-if-britain/audio/ep22/mix.wav
"""
import os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
EP = os.path.join(HERE, "..", "src", "episodes", "ep22"); OUT = os.path.join(HERE, "ep22")
KIT = os.path.join(ROOT, "phoneverse_3d_studio", "build", "sfxkit"); MT = os.path.join(ROOT, "drafts", "motion-test")
PY = os.path.join(ROOT, "phoneverse_3d_studio", ".venv_kokoro", "bin", "python")
W = json.load(open(os.path.join(EP, "words.json"))); L = json.load(open(os.path.join(EP, "lines.json")))
S = {l["line"]: l["start"] for l in L}; E = {l["line"]: l["end"] for l in L}; T_END = E[23] + 0.15
def at(line, txt):
    for w in W:
        if w["line"] == line and w["text"].rstrip(".,?!").lower().startswith(txt.lower()): return w["start"]
    raise KeyError((line, txt))

cues = [{"type": "bed", "file": "WIB Bed", "at": 0, "to": T_END, "db": -4, "fade_in": 0.05, "fade_out": 0.2},
        {"at": 0.0, "file": "Whoosh 3", "db": -15, "align": "start"},
        {"at": at(1, "£4.77") - 0.7, "file": "Riser", "db": -22, "align": "end"},           # the glass rising
        {"at": at(1, "£4.77"), "file": "Soft Hit", "db": -12, "align": "peak"},
        {"at": at(1, "£4.77"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.2},
        {"at": at(3, "£1.81"), "file": "Pop", "db": -14, "align": "peak", "pitch": 0.8},     # the 1997 glass pops up
        {"at": at(4, "£7.83") - 0.2, "file": "Whoosh 1", "db": -19, "align": "end"},          # the payslip
        {"at": at(4, "£7.83") + 0.15, "file": "Shutter", "db": -16, "align": "peak", "pitch": 0.7}]
cues += [{"at": at(5, "14") - 0.1 + i * 0.05, "file": "Tick", "db": -20, "align": "peak", "pitch": 1.0 + 0.03 * i} for i in range(0, 14, 2)]
cues += [{"at": at(6, "15") - 0.1 + i * 0.045, "file": "Tick", "db": -20, "align": "peak", "pitch": 1.0 + 0.03 * i} for i in range(0, 15, 2)]
cues += [{"at": at(7, "one"), "file": "Pop", "db": -13, "align": "peak", "pitch": 1.5},            # the extra minute glows
         {"at": S[9] - 0.05, "file": "Whoosh 2", "db": -14, "align": "start"},                       # whip to the street
         {"at": at(10, "three"), "file": "Soft Hit", "db": -14, "align": "peak", "pitch": 0.9}]
cues += [{"at": at(10, "three") + i * 0.17, "file": "Soft Hit", "db": -20, "align": "peak", "pitch": 1.1} for i in range(1, 4)]
cues += [{"at": at(11, "7.6") - 0.15 + i * 0.11, "file": "Soft Hit", "db": -17, "align": "peak", "pitch": 0.75} for i in range(8)]
cues += [{"at": S[12], "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.5},                  # Alfie's shock
         {"at": S[13] + 0.3, "file": "Riser", "db": -24, "align": "end"},                            # crane up the tower
         {"at": S[14] - 0.05, "file": "Whoosh 1", "db": -20, "align": "end"},
         {"at": S[16] + 0.1, "file": "Whoosh 1", "db": -17, "align": "start", "pitch": 1.3},         # the phone with the charts
         {"at": S[16] + 0.35, "file": "Pop", "db": -15, "align": "peak"},
         {"at": at(17, "Homes"), "file": "Soft Hit", "db": -13, "align": "peak"},
         {"at": S[19], "file": "Pop", "db": -14, "align": "peak", "pitch": 0.9},                     # You're not.
         {"at": S[20] + 0.2, "file": "Whoosh 1", "db": -19, "align": "start", "pitch": 1.4},         # the share sheet
         {"at": at(20, "dad"), "file": "Tick", "db": -14, "align": "peak", "pitch": 1.2},
         {"at": at(21, "Classic"), "file": "Pop", "db": -12, "align": "peak", "pitch": 0.9},         # the eye-roll pop
         {"at": S[22] + 0.2, "file": "Whoosh 2", "db": -20, "align": "start", "pitch": 0.7},         # the rent letter slides in
         {"at": S[23] - 0.05, "file": "Whoosh 3", "db": -15, "align": "end"},
         {"at": S[23] + 0.4, "file": "Riser", "db": -22, "align": "start"}]

os.makedirs(OUT, exist_ok=True)
lib = os.path.join(OUT, "lib"); os.makedirs(lib, exist_ok=True)
for f in os.listdir(KIT):
    if f.startswith("Synth"): os.path.exists(os.path.join(lib, f)) or os.symlink(os.path.join(KIT, f), os.path.join(lib, f))
bed = os.path.join(lib, "WIB Bed.wav")
if not os.path.exists(bed): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "bed.wav"), "-ar", "48000", "-ac", "2", bed], check=True)
cj = os.path.join(OUT, "cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(OUT, "sfx.wav")
subprocess.run([PY, os.path.join(MT, "mix.py"), cj, sfx, "--lib", lib, "--len", str(T_END)], check=True)
mixw = os.path.join(OUT, "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", sfx, "-filter_complex",
                f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[o]", "-map", "[o]", mixw], check=True)
print("->", mixw, round(T_END, 2))
