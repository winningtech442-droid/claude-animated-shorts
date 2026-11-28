"""EP23 Pay Later (global edition): effects, an original score and the mix (STUDIO-RULES v3, section 8).

usage: python3 -I audio/ep23_sound.py out/ep23/vo.wav src/episodes/ep23/lines.json out/ep23/mix.wav LEN [--test]
Every effect sits on something that happens on screen: the anchors below are the same as src/ep/ep23/ep23.tsx and
act2.tsx (line starts and ends from lines.json plus the shot constants copied here; keep them in step). --test ends on
a short fade instead of the cut to black (the cold-open test render). The score is synthesized here (no stock music):
a bouncy E major shopping bed under the bait that tape-stops on the rip, a tight pulse in the Booth, an eerie pad and a
music box after the switch, an A minor groove up the ladder, a slow rainy pulse at the car boot sale, the dropout under
the twist, then a tender pad, and a swelling pulse into the cut. Master: -14 LUFS, loudness range 5-7 LU, true peak at
or below -1 dBTP; the voice stays on top (music ducks 6 dB under every line).
"""
import json, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, 'audio')
from sfxcore import SR, n_of, tvec, bpf, lpf, hpf, noise, blip, place, sweep, riser

VO, LINES, OUT, LEN = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
TEST = '--test' in sys.argv
_L = json.load(open(LINES))
S = lambda n: _L[n - 1]['start']
E = lambda n: _L[n - 1]['end']
W = json.load(open(LINES.replace('lines.json', 'words.json')))
word_at = lambda txt, line: next(w['start'] for w in W if w['line'] == line and w['text'].replace('*', '').startswith(txt))
N = n_of(LEN + 0.5)
sfx = np.zeros((2, N)); mus = np.zeros((2, N))
def cue(sig, t, g=1.0, pan=0.0): place(sfx, sig, t, g, pan)
def mcue(sig, t, g=1.0, pan=0.0): place(mus, sig, t, g, pan)
env = lambda n, a, d: np.minimum(1, tvec(n) / a) * np.exp(-tvec(n) / d)
fit = lambda x, n: x[:n] if len(x) >= n else np.pad(x, (0, n - len(x)))

# ---------- shot anchors (keep in step with src/ep/ep23/ep23.tsx and act2.tsx) ----------
A_T1, THUD, B_T1, C_T1 = 2.0, 0.32, 3.85, 5.45
TAP = B_T1 + 0.75; RIP = E(1); D_T1 = E(1) + 0.3
F_T1 = S(2) - 0.05; G_T1 = S(3) - 0.1; H_T1 = S(4) - 0.15; I_T1 = S(5) - 0.15; J_T1 = E(5) + 0.05
CRACK = J_T1 + 0.42; K_T1 = S(6) - 0.05; M_T1 = S(7) - 0.1; N_T1 = E(7) + 0.3; O_T1 = S(8) - 0.05
TITLE = word_at("Britain's", 8); T1_T1 = TITLE + 0.9
B1_T0 = S(9) - 0.25; STOP = B1_T0 + 0.9; PRESS = B1_T0 + 1.15; B1_T1 = E(9) + 0.15; FOOT = B1_T1 + 0.55
H1_T0 = E(10) + 0.5; H1_T1 = S(11) + 0.25; H2_T1 = E(11) + 0.15; H3_T1 = E(12) + 0.2; H4_T1 = E(13) + 0.1
STICK = H4_T1 + 0.55; C1_T0 = S(15) - 0.2; C1_T1 = S(15) + 0.9; C5_T1 = E(18) + 0.25; O1_T0 = S(19) - 0.3
REAL = (S(19) - 0.05, S(19) + 0.3); O1_T1 = E(19) - 0.2; REC_T1 = S(20) + 0.9; O6_T1 = E(23) + 0.15
X1_T0 = S(24) - 0.1; SCAN = X1_T0 + 0.75; X1_T1 = S(25) + 0.3; CUT = E(25)

# ---------- effects kit ----------
def thump(f=70, d=0.45, body=1.0):
    n = n_of(d); t = tvec(n); fr = np.interp(t, [0, 0.12], [f * 1.8, f])
    return body * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.14) + 0.35 * lpf(noise(n), 900) * np.exp(-t / 0.05)
def step(heavy=1.0):
    n = n_of(0.16); t = tvec(n)
    return heavy * (1.2 * np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.035) + 0.5 * bpf(noise(n), 300, 3500) * env(n, 0.004, 0.03))
def whoosh(d=0.5, lo=400, hi=5000):
    n = n_of(d); t = tvec(n); return bpf(noise(n), lo, hi) * np.sin(np.pi * t / d) ** 2
def swish(d=0.3):
    """puffer-jacket nylon rubbing"""
    n = n_of(d); t = tvec(n); return bpf(noise(n), 2500, 9000) * np.sin(np.pi * t / d) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
def squeak(d=0.3, f0=1900, f1=2600):
    """a trainer squeaking on the shiny floor"""
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [f0, f1]) * (1 + 0.03 * np.sin(2 * np.pi * 47 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.7 * 0.5
def rattle(d=0.45, rate=38, lo=300, hi=3000):
    n = n_of(d); t = tvec(n); return bpf(noise(n), lo, hi) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * t))) * np.minimum(1, t / 0.02)
def clank():
    n = n_of(0.7); t = tvec(n)
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t / (0.25 / (i + 1))) * 0.5 ** i for i, f in enumerate((410, 655, 980, 1420))) + 0.5 * hpf(noise(n), 1500) * np.exp(-t / 0.02)
def beep(f=2350, d=0.12):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.minimum(1, np.minimum(t, d - t) / 0.004) * 0.6
def buzz(d=0.45):
    n = n_of(d); t = tvec(n); return (2 * ((140 * t) % 1) - 1) * np.minimum(1, np.minimum(t, d - t) / 0.01) * 0.45
def boop(press=True):
    """the big dome button going down"""
    n = n_of(0.22); t = tvec(n); f = np.interp(t, [0, 0.22], [520, 260] if press else [260, 520])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.08) + 0.3 * lpf(noise(n), 1200) * np.exp(-t / 0.02)
def ding():
    n = n_of(0.8); t = tvec(n); return (np.sin(2 * np.pi * 1760 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t / 0.3)
def stretch(d):
    """fabric straining: a rising, crackling creak"""
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [180, 520])
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    crackle = bpf(noise(n), 1500, 6000) * (np.random.default_rng(5).random(n) > 0.985)
    return (bpf(saw, 200, 2500) * 0.4 + crackle * 1.5) * np.minimum(1, t / 0.2)
def rip(d=0.55):
    """the big fabric tear: a fast ragged burst"""
    n = n_of(d); t = tvec(n)
    am = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.interp(t, [0, d], [95, 35]) * t))
    return (bpf(noise(n), 900, 8000) * am * np.exp(-t / 0.18) * 1.4 + hpf(noise(n), 4000) * np.exp(-t / 0.05) * 0.6)
def poof():
    n = n_of(0.5); t = tvec(n); return bpf(noise(n), 300, 2500) * np.exp(-t / 0.09) * 0.7
def flutter(d=1.5, seed=0):
    """paper bits fluttering: soft irregular flaps"""
    out = np.zeros(n_of(d)); r = np.random.default_rng(seed)
    for k in range(int(d * 9)):
        a = n_of(r.random() * d * 0.95); c = bpf(noise(n_of(0.05)), 1800, 7000) * env(n_of(0.05), 0.003, 0.012) * (0.3 + 0.7 * r.random())
        out[a:a + len(c)] += c[:len(out) - a]
    return out
def paper_slap():
    n = n_of(0.08); return bpf(noise(n), 900, 6000) * env(n, 0.001, 0.015)
def scrape(d=0.5):
    n = n_of(d); t = tvec(n); return bpf(noise(n), 600, 4000) * np.sin(np.pi * t / d) ** 1.2 * (0.8 + 0.2 * np.sin(2 * np.pi * 31 * t))
def flap():
    """the brass letterbox flap snapping"""
    n = n_of(0.2); t = tvec(n); return (np.sin(2 * np.pi * 1300 * t) + 0.5 * np.sin(2 * np.pi * 2210 * t)) * np.exp(-t / 0.03) + 0.4 * hpf(noise(n), 2000) * np.exp(-t / 0.01)
def wheels(d, rate=14):
    n = n_of(d); t = tvec(n); return lpf(noise(n), 900) * 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * rate * t)) * np.minimum(1, np.minimum(t, d - t) / 0.08)
def door_bang():
    n = n_of(0.6); t = tvec(n); return fit(thump(95, 0.5, 1.0), n) * 0.9 + bpf(noise(n), 200, 2500) * np.exp(-t / 0.06)
def slap():
    n = n_of(0.12); return hpf(noise(n), 1500) * env(n, 0.001, 0.02) + 0.4 * fit(thump(220, 0.12, 0.6), n)
def crunch():
    n = n_of(0.35); t = tvec(n); return bpf(noise(n), 400, 4000) * (np.random.default_rng(9).random(n) > 0.6) * np.exp(-t / 0.08) * 1.6 + fit(thump(80, 0.3, 0.8), n)
def tap_stick():
    n = n_of(0.12); t = tvec(n); return np.sin(2 * np.pi * 950 * t) * np.exp(-t / 0.02) + bpf(noise(n), 1500, 6000) * np.exp(-t / 0.01)
def key_click():
    n = n_of(0.05); return bpf(noise(n), 1800, 6500) * env(n, 0.001, 0.008)
def tear_paper(d=0.35):
    n = n_of(d); t = tvec(n); return bpf(noise(n), 1500, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 60 * t))) * np.sin(np.pi * t / d)
def crack():
    n = n_of(0.5); t = tvec(n)
    return hpf(noise(n), 2500) * np.exp(-t / 0.025) + sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.12) for f in (3100, 4270, 5650)) * 0.15
def shimmer(d=1.6):
    n = n_of(d); t = tvec(n)
    return sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((1318.5, 1975.5, 2637.0, 3322.4))) * np.minimum(1, t / 0.25) * np.exp(-t / 0.6) * 0.25
def whoomph(d=0.9):
    n = n_of(d); t = tvec(n); return lpf(noise(n), 400) * np.exp(-t / 0.3) + np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [90, 40])) / SR) * np.exp(-t / 0.35)
def squelch():
    n = n_of(0.09); s = 0.5 * bpf(noise(n), 1500, 4000) * env(n, 0.002, 0.03)
    b = blip(2200, 0.05, 0.02); s[:len(b)] += 0.3 * b; return s
def thunder(d=2.5):
    n = n_of(d); t = tvec(n); return lpf(noise(n), 160) * np.exp(-t / 0.9) * (1 + 0.6 * np.sin(2 * np.pi * 2.3 * t)) * np.minimum(1, t / 0.08)
def zap(d=0.35):
    n = n_of(d); t = tvec(n); return (bpf(noise(n), 2000, 9000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 60 * t))) + 0.3 * np.sign(np.sin(2 * np.pi * 120 * t))) * np.minimum(1, np.minimum(t, d - t) / 0.01)

# ---------- 0:00 bait: Alfie's skid into the till (frame 1), the jacket swishing, Mate's trolley ----------
for k in range(2): cue(step(0.6), 0.0 + 0.12 * k, 0.3, -0.2); cue(swish(0.25), 0.02 + 0.12 * k, 0.35, -0.1)
cue(squeak(0.3), 0.02, 0.55, -0.1); cue(thump(90, 0.4, 1.0), THUD, 0.7, 0.1); cue(swish(0.35), THUD, 0.4)
cue(whoosh(0.3), A_T1 - 0.15, 0.2)
cue(rattle(1.5, 26, 400, 4000) * np.minimum(1, (1.5 - tvec(n_of(1.5))) / 0.2), A_T1 + 0.05, 0.4, -0.4)   # the trolley rolling in
for k in range(5): cue(step(1.2), A_T1 + 0.05 + 0.3 * k, 0.28, -0.3)                                     # Mate's steps
cue(clank() * 0.4, A_T1 + 1.45, 0.4, -0.3)
cue(whoosh(0.3), B_T1 - 0.15, 0.2)
cue(beep(), TAP, 0.6); cue(beep(2800, 0.09), TAP + 0.16, 0.5); cue(beep(3500, 0.12), TAP + 0.3, 0.5)     # "$25 TODAY"
cue(whoosh(0.3), C_T1 - 0.15, 0.2)
# ---------- 0:05.4 the tug of war and the rip on "that-" ----------
cue(swish(0.4), C_T1 + 0.3, 0.4); cue(stretch(RIP - C_T1 - 0.4), C_T1 + 0.4, 0.45)
cue(rip(0.6), RIP, 1.0); cue(poof(), RIP + 0.05, 0.6, -0.3); cue(poof(), RIP + 0.1, 0.6, 0.3)
cue(thump(60, 0.6, 1.2), RIP + 0.3, 0.8, -0.4); cue(thump(55, 0.6, 1.3), RIP + 0.33, 0.85, 0.4)          # both land on their backsides
cue(flutter(F_T1 - RIP, 1), RIP + 0.2, 0.35); cue(paper_slap(), F_T1 - 0.06, 0.3)                          # the torn tag drifts down
cue(whoosh(0.3), G_T1 - 0.12, 0.2)
# ---------- the Booth ----------
for t in (S(3) - 0.12, S(5) - 0.12): cue(squelch(), t, 0.35, 0.5)
cue(whoosh(0.3), H_T1 - 0.12, 0.18); cue(whoosh(0.3), I_T1 - 0.12, 0.18)
cue(riser(1.1, 600, 950) * 0.6, CRACK - 1.1, 0.45)                                                         # the pin wakes up
cue(whoosh(0.3), J_T1 - 0.12, 0.22)
# ---------- the switch ----------
cue(crack(), CRACK, 0.85); cue(whoomph(1.0), CRACK, 0.9); cue(shimmer(1.8), CRACK + 0.02, 0.5)
cue(whoosh(0.3), K_T1 - 0.12, 0.22)
# ---------- the what-if store: the PAY LATER button boops, shoppers trudge off with a TV and a sofa ----------
for t in np.arange(K_T1 + 0.1, O_T1 + 0.5, 0.8): cue(boop(), t, 0.22, 0.2)
for k in range(int((M_T1 - K_T1) / 0.34)): cue(step(0.7), K_T1 + 0.34 * k, 0.2, 0.5 - 0.15 * k)
cue(whoosh(0.3), M_T1 - 0.12, 0.2)
cue(scrape(N_T1 - M_T1), M_T1 + 0.1, 0.3, -0.3)                                                            # the sofa bumping past
cue(whoosh(0.3), N_T1 - 0.12, 0.2)

# ======================= act 2 =======================
if not TEST:
    cue(thump(50, 0.9, 1.4), TITLE, 0.9); cue(whoomph(0.8), TITLE, 0.6)
    cue(whoosh(0.3), T1_T1 - 0.12, 0.2); cue(whoosh(0.3), B1_T0 - 0.12, 0.2)
    # beat 1: the giant trolley rolls in and clanks to a stop; PAY LATER; it rolls onto Alfie's foot
    cue(rattle(0.95, 30, 250, 3500) * 1.2, B1_T0, 0.6, -0.4); cue(clank(), STOP, 0.6, -0.1); cue(thump(80, 0.4, 0.9), STOP, 0.5)
    cue(boop(), PRESS, 0.7); cue(ding() * 0.7, PRESS + 0.18, 0.45)
    cue(whoosh(0.3), B1_T1 - 0.12, 0.2)
    cue(wheels(0.55, 18), B1_T1, 0.5); cue(crunch(), FOOT, 0.8); cue(thump(70, 0.3, 0.9), FOOT + 0.3, 0.4); cue(thump(70, 0.3, 0.9), FOOT + 0.6, 0.35)
    # beat 2: the letterbox fires letters non-stop; shovels; the Rep bangs in on his scooter; the sticker
    cue(whoosh(0.3), H1_T0 - 0.12, 0.25); cue(flap(), H1_T0 + 0.05, 0.6)
    for t in np.arange(H1_T0 + 0.1, H3_T1, 0.065): cue(paper_slap(), t, 0.22 + 0.08 * np.sin(t * 13), 0.3 * np.sin(t * 7))
    for t in np.arange(H1_T0 + 0.1, H3_T1, 0.85): cue(flap(), t, 0.25)
    for t in (H1_T1 + 0.4, H1_T1 + 1.2): cue(scrape(0.4), t, 0.45, -0.2)
    cue(whoosh(0.3), H2_T1 - 0.12, 0.2); cue(whoosh(0.3), H3_T1 - 0.12, 0.2)
    cue(door_bang(), H3_T1 + 0.05, 0.7); cue(wheels(0.7, 22), H3_T1 + 0.25, 0.5); cue(flutter(0.7, 7), H3_T1 + 0.4, 0.4)
    cue(whoosh(0.3), H4_T1 - 0.12, 0.2); cue(slap(), STICK, 0.8); cue(ding() * 0.4, STICK + 0.05, 0.25)
    # beat 3: rain and a roll of thunder; Nan's stick on the tarmac and on the jet ski
    cue(whoosh(0.3), C1_T0 - 0.12, 0.25); cue(thunder(2.6), C1_T0 + 0.05, 0.6)
    for k in range(4): cue(tap_stick(), C1_T0 + 0.25 + 0.42 * k, 0.4, 0.5)
    cue(tap_stick() * 0.9, C1_T1 - 0.15, 0.55, 0.4); cue(thump(240, 0.12, 0.5), C1_T1 - 0.14, 0.4, 0.4)
    for t in (S(16) - 0.1, S(17) - 0.1, S(18) - 0.1, C5_T1): cue(whoosh(0.25), t - 0.1, 0.15)
    # the twist: the adding machine, the receipt tearing off, the split second of the real world
    cue(whoosh(0.3), O1_T0 - 0.12, 0.2)
    for t in np.arange(O1_T0 + 0.05, O1_T0 + 0.35, 0.07): cue(key_click(), t, 0.5, 0.3)
    cue(tear_paper(0.3), O1_T0 + 0.38, 0.55)
    for t in (O1_T1, REC_T1, S(21) - 0.1, S(22) - 0.1, S(23) - 0.1, O6_T1): cue(whoosh(0.25), t - 0.1, 0.15)
    # the cliffhanger: the scooter, the scan, the reader's error buzz, the pin crackling, a riser into the cut
    cue(whoosh(0.3), X1_T0 - 0.12, 0.25); cue(wheels(0.5, 22), X1_T0, 0.55, 0.4)
    cue(beep(1500, 0.08), SCAN, 0.6); cue(buzz(0.5), SCAN + 0.08, 0.6)
    for t in (SCAN + 0.25, SCAN + 0.7, X1_T1 + 0.3, X1_T1 + 1.0): cue(zap(0.3), t, 0.45)
    cue(riser(CUT - X1_T0, 300, 1200) * 0.7, X1_T0, 0.5)

# ---------- room tone under everything ----------
tt_ = tvec(N)
if TEST: H1_T0, C1_T0, O1_T0 = 1e9, 1e9, 1e9
booth = (tt_ >= G_T1) & (tt_ < J_T1)
hall = (tt_ >= H1_T0) & (tt_ < C1_T0)
rain_ = (tt_ >= C1_T0) & (tt_ < O1_T0)
office = tt_ >= O1_T0
store = ~booth & ~hall & ~rain_ & ~office
murmur = bpf(noise(N), 250, 1800) * 0.05 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.37 * tt_))
room = (store * (murmur + lpf(noise(N), 180) * 0.04)
        + booth * (0.03 * np.sin(2 * np.pi * 50 * tt_) + lpf(noise(N), 300) * 0.03)
        + hall * (lpf(noise(N), 400) * 0.045)
        + rain_ * (bpf(noise(N), 1500, 9000) * 0.09 + lpf(noise(N), 400) * 0.04)
        + office * (0.025 * np.sin(2 * np.pi * 100 * tt_) + lpf(noise(N), 350) * 0.035))   # the strip light's hum
if not TEST:
    real = (tt_ >= REAL[0]) & (tt_ < REAL[1])                    # the real world: a bright, busy store for a split second
    room = room * ~real + real * (murmur * 1.6)
    room[n_of(CUT):] = 0
place(sfx, room, 0, 1.0)

# ---------- the score ----------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def mallet(f, d=0.5, g=1.0):
    n = n_of(d); t = tvec(n)
    return g * (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.2) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t / 0.05)) * np.minimum(1, t / 0.002)
def pluck(f, d=0.35):
    n = n_of(d); t = tvec(n); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / 0.09) * np.minimum(1, t / 0.002)
def bass(f, d=0.45):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * np.minimum(1, t / 0.005)
def mbox(m):
    n = n_of(0.9); t2 = tvec(n)
    return (np.sin(2 * np.pi * hz(m) * t2) + 0.3 * np.sin(2 * np.pi * hz(m) * 2 * t2)) * np.exp(-t2 / 0.35) * np.minimum(1, t2 / 0.002)
# bait: a bouncy E major shopping bed at 124 bpm, E - C#m - A - B, staccato mallets, a walking bass, hand claps
BPM = 124; beat = 60 / BPM
bars = [[64, 68, 71, 76], [61, 64, 68, 73], [57, 61, 64, 69], [59, 63, 66, 71]]
bait = np.zeros((2, N)); t = 0.0; i = 0
while t < RIP + 0.4:
    ch = bars[int(t / (4 * beat)) % 4]
    pat = [0, 2, 1, 3, 2, 1, 3, 2][i % 8]
    place(bait, mallet(hz(ch[pat] + 12), 0.35, 0.45), t, 1.0, 0.3 if i % 2 else -0.3)
    if i % 2 == 0: place(bait, bass(hz(ch[(i // 2) % 2 * 2] - 24)), t, 0.9)
    if i % 4 == 2: place(bait, bpf(noise(n_of(0.1)), 900, 6000) * env(n_of(0.1), 0.001, 0.03), t, 0.3)
    if i % 2 == 1: place(bait, hpf(noise(n_of(0.04)), 7000) * env(n_of(0.04), 0.001, 0.01), t, 0.16)
    t += beat / 2; i += 1
# tape stop on the rip
T0, TS = RIP, 0.4
k0 = n_of(T0); kk = np.arange(n_of(TS)); rate = 1 - kk / len(kk); pos = k0 + np.cumsum(rate)
stop = np.vstack([np.interp(pos, np.arange(N), bait[c]) for c in range(2)]) * np.linspace(1, 0.2, len(kk))
bait[:, k0:] = 0; bait[:, k0:k0 + len(kk)] = stop
mus += bait
# the stillness: one low held note while the tag pieces drift down
ht = tvec(n_of(F_T1 - RIP + 0.4)); hold = np.sin(2 * np.pi * hz(40) * ht) * np.minimum(1, ht / 0.3) * np.minimum(1, (ht[-1] - ht) / 0.3)
mcue(hold * 0.4, RIP + 0.1)
# the Booth: a low pulse tightening toward the pin, over a drone
B0, B1 = G_T1, J_T1
gap = 60 / 76; tt = B0; j = 0
while tt < B1:
    place(mus, thump(50, 0.5, 0.9) * (0.5 + 0.1 * j), tt, 0.45); gap = max(0.42, gap * 0.95); tt += gap; j += 1
dt = tvec(n_of(B1 - B0))
drone = (np.sin(2 * np.pi * 61.7 * dt) + 0.6 * np.sin(2 * np.pi * 92.5 * dt)) * np.minimum(1, dt / 0.6) * np.minimum(1, (B1 - B0 - dt) / 0.3) * (0.75 + 0.25 * np.sin(2 * np.pi * 1.1 * dt))
mcue(drone * 0.35, B0)
# after the switch: an eerie pad (C# minor add 9) and a music box tune that never resolves
P0, P1 = CRACK + 0.05, (LEN + 0.4 if TEST else TITLE + 0.1)
pt = tvec(n_of(P1 - P0))
pad = sum(np.sin(2 * np.pi * f * pt) + np.sin(2 * np.pi * f * 1.004 * pt) for f in (277.2, 329.6, 415.3, 622.3)) * np.minimum(1, pt / 0.8) * np.minimum(1, (P1 - P0 - pt) / 0.3) * 0.12
mcue(lpf(pad, 2200), P0, 1.0)
for k, m in enumerate((80, 85, 83, 80, 76, 78, 80, 83, 87, 85)):
    mcue(mbox(m), CRACK + 0.7 + 0.8 * k, 0.3, 0.3 * (-1) ** k)
R0 = N_T1 + 0.2
mcue(riser(max(0.5, O_T1 - R0), 400, 900) * 0.5, R0, 0.6)

if not TEST:
    # the title: a big C# minor add 9 stab
    st = tvec(n_of(2.4))
    stab = sum(np.sin(2 * np.pi * f * st) * a_ for f, a_ in ((138.6, 1.0), (277.2, 0.8), (329.6, 0.6), (415.3, 0.6), (622.3, 0.4), (830.6, 0.3))) * np.exp(-st / 0.8) * np.minimum(1, st / 0.004)
    mcue(lpf(stab, 3000) * 0.5, TITLE)
    # the ladder: an A minor groove at 110 bpm from the till through the hall (Am - F - C - G); the hall adds a kick
    G0, G1 = TITLE + 1.4, C1_T0 + 0.05
    gb = 60 / 110
    prog4 = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    groove = np.zeros((2, N)); tt = G0; i = 0
    while tt < G1:
        ch = prog4[int((tt - G0) / (4 * gb)) % 4]; hall_part = tt >= H1_T0
        if i % 2 == 0: place(groove, bass(hz(ch[0] - 12), 0.4) * 0.9, tt, 1.0)
        if i % 2 == 1: place(groove, mallet(hz(ch[(i // 2) % 3] + 24), 0.35, 0.35), tt, 1.0, 0.3 * (-1) ** i)
        if i % 4 == 3: place(groove, pluck(hz(ch[2] + 12)), tt, 0.35, -0.3)
        if hall_part:
            if i % 4 == 0: place(groove, thump(60, 0.3, 1.0), tt, 0.7)
            if i % 4 == 2: place(groove, bpf(noise(n_of(0.12)), 900, 6000) * env(n_of(0.12), 0.001, 0.035), tt, 0.5)
        tt += gb / 2; i += 1
    fade = np.ones(N); a_, b_ = n_of(G1 - 0.3), n_of(G1); fade[a_:b_] = np.linspace(1, 0, b_ - a_); fade[b_:] = 0; fade[:n_of(G0)] = 0
    mus += groove * fade
    # the car boot sale: a slow, glum pulse in A minor with a falling pluck, under the rain
    D0, D1 = C1_T0, O1_T0
    dbt = 60 / 84; tt = D0; i = 0
    while tt < D1:
        place(mus, thump(48, 0.45, 1.0), tt, 0.35 + (0.15 if i % 4 == 0 else 0))
        if i % 2 == 1: place(mus, pluck(hz([69, 67, 65, 64][(i // 2) % 4]), 0.4), tt, 0.3, 0.2)
        tt += dbt; i += 1
    dt = tvec(n_of(D1 - D0)); mcue(lpf(sum(np.sin(2 * np.pi * f * dt) for f in (55.0, 82.4)) * np.minimum(1, dt / 0.3) * np.minimum(1, (D1 - D0 - dt) / 0.2) * 0.3, 500), D0)
    # the dropout: no music from the back office door until "...that the shop pays them" ends
    # then a tender pad (F, then D minor) with a music box; the cliffhanger takes over at the scooter
    W0, W1 = E(19) + 0.05, X1_T0
    wt = tvec(n_of(W1 - W0)); half = (W1 - W0) / 2
    chord = lambda fs: sum(np.sin(2 * np.pi * f * wt) + np.sin(2 * np.pi * f * 1.003 * wt) for f in fs)
    tender = np.where(wt < half, chord((174.6, 220.0, 261.6, 329.6)), chord((146.8, 174.6, 220.0, 293.7)))
    tender = lpf(tender, 1800) * np.minimum(1, wt / 0.5) * np.minimum(1, (W1 - W0 - wt) / 0.2) * 0.11
    mcue(tender, W0)
    for t2, m_ in ((W0 + 0.5, 77), (W0 + 2.4, 72), (W0 + 3.9, 74), (W0 + 5.7, 69), (W0 + 7.3, 72)):
        if t2 < W1 - 0.4: mcue(mbox(m_), t2, 0.22, -0.2)
    # the cliffhanger: a low pulse that speeds up and a string-like swell, peaking at the cut
    tt3, gap = X1_T0, 0.5
    while tt3 < CUT - 0.05:
        place(mus, thump(46, 0.4, 1.0), tt3, 0.55 + 0.45 * (tt3 - X1_T0) / (CUT - X1_T0)); gap = max(0.17, gap * 0.9); tt3 += gap
    ct = tvec(n_of(CUT - X1_T0))
    swell = sum(lpf(2 * ((np.cumsum(np.full(len(ct), f) * (1 + 0.06 * ct / ct[-1])) / SR) % 1) - 1, 2600) for f in (138.6, 207.7, 277.2, 329.6))
    mcue(swell * ((ct / ct[-1]) ** 1.6) * 0.16, X1_T0)

# ---------- mix ----------
vo, vsr = sf.read(VO, always_2d=True)
assert vsr == SR, f"voice must be {SR} Hz"
vo = vo.T
if vo.shape[0] == 1: vo = np.vstack([vo[0], vo[0]])
vo = vo[:, :N] if vo.shape[1] >= N else np.pad(vo, ((0, 0), (0, N - vo.shape[1])))
m = pyln.Meter(SR)
def to_lufs(x, target):
    l = m.integrated_loudness(x.T); return x * 10 ** ((target - l) / 20)
duck = np.ones(N)
for L in _L:
    a, b = n_of(L['start'] - 0.08), n_of(L['end'] + 0.12)
    duck[max(0, a):b] = 0.5
from scipy.ndimage import uniform_filter1d
duck = uniform_filter1d(duck, n_of(0.08))
mus = to_lufs(mus, -29.0) * duck
sfx = to_lufs(sfx, -24.0)
mix = vo + mus + sfx
if not TEST:   # dynamics that follow the story: the back office is hushed, the cliffhanger is the loudest moment
    ride = np.zeros(N)
    def seg(t0, t1, db, ramp=0.4):
        k = np.clip(np.minimum((tvec(N) - t0) / ramp, (t1 - tvec(N)) / ramp), 0, 1); return k * db
    ride += seg(O1_T0 - 0.2, X1_T0, -2.5) + seg(X1_T0 - 0.1, CUT + 0.3, 3.0, 0.8) + seg(RIP + 0.4, S(2) - 0.1, -2.0, 0.2)
    mix = mix * 10 ** (ride / 20)
if TEST:
    a = n_of(LEN - 0.35); mix[:, a:n_of(LEN)] *= np.linspace(1, 0, n_of(LEN) - a); mix[:, n_of(LEN):] = 0
else:
    mix[:, n_of(CUT):] = 0          # the hard cut to black: silence
mix = to_lufs(mix[:, :n_of(LEN)], -14.0)
tmp = tempfile.mktemp(suffix='.wav')
sf.write(tmp, mix.T.astype(np.float32), SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'alimiter=limit=0.79:attack=2:release=50:level=disabled', '-c:a', 'pcm_f32le', OUT], check=True)
os.remove(tmp)
e = subprocess.run(['ffmpeg', '-i', OUT, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summ = e[e.rfind('Summary'):]
grab = lambda k: summ.split(k)[1].split('\n')[0].strip() if k in summ else '?'
print(f"{OUT}: {LEN:.2f} s | integrated {grab('I:')} | range {grab('LRA:')} | true peak {grab('Peak:')}")
