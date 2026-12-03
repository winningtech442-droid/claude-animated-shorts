"""EP25 The Present That Never Came: effects, an original score and the mix (STUDIO-RULES v3, section 8). Full episode.

usage: python3 -I audio/ep25_sound.py out/ep25/vo.wav src/episodes/ep25/lines.json out/ep25/mix.wav LEN
Every effect sits on something that happens on screen; the times are computed from lines.json exactly as in
src/ep/ep25/ep25.tsx. Score: a jaunty sleigh-bell explainer bed under the bait that tape-stops on the hatch slam, a
tense pulse in the Booth, a hollow detuned music-box after the switch. Rain and market murmur under everything.
Master: -14 LUFS, LRA 5-7 LU, true peak <= -1 dBTP.
"""
import json, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.ndimage import uniform_filter1d
sys.path.insert(0, 'audio')
from sfxcore import SR, n_of, tvec, bpf, lpf, hpf, noise, blip, place, riser

VO, LINES, OUT, LEN = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
_L = json.load(open(LINES))
S = lambda n: _L[n - 1]['start']
E = lambda n: _L[n - 1]['end']
N = n_of(LEN + 0.5)
sfx = np.zeros((2, N)); mus = np.zeros((2, N))
def cue(sig, t, g=1.0, pan=0.0): place(sfx, sig, t, g, pan)
def mcue(sig, t, g=1.0, pan=0.0): place(mus, sig, t, g, pan)
env = lambda n, a, d: np.minimum(1, tvec(n) / a) * np.exp(-tvec(n) / d)

# ---------- the same anchors as ep25.tsx ----------
T_CUT = E(1); T_SLAM = T_CUT - 0.06; T_FOLD0 = T_SLAM + 0.2; T_FOLD1 = T_SLAM + 0.62
T_BOOTH = S(2) - 0.05; T_SWITCH = E(3) + 0.05; T_MATE = S(4) - 0.35; T_ALF = S(5) - 0.25
T_SELL = S(6) - 0.45; T_GONE = E(6) + 0.1
N_FLING = int((T_SLAM - 0.4) // 0.55)

# ---------- effects kit ----------
def add(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs: out[:len(x)] += x
    return out
def rustle(d=0.4, bright=1.0):
    n = n_of(d); t = tvec(n); e = np.sin(np.pi * t / d) ** 1.5 * (0.6 + 0.4 * np.abs(np.sin(t * 37)))
    return bpf(noise(n), 1200, 5500 * bright) * e
def thump(f=70, d=0.45, body=1.0):
    n = n_of(d); t = tvec(n); fr = np.interp(t, [0, 0.12], [f * 1.8, f])
    return body * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.14) + 0.35 * lpf(noise(n), 900) * np.exp(-t / 0.05)
def clunk(f=180):
    n = n_of(0.35); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.07) + 0.4 * bpf(noise(n), 200, 2500) * np.exp(-t / 0.02)
def clink(f=2900):
    n = n_of(0.5); t = tvec(n); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.48 * t)) * np.exp(-t / 0.09)
def whoosh(d=0.5):
    n = n_of(d); t = tvec(n); return bpf(noise(n), 400, 5000) * np.sin(np.pi * t / d) ** 2
def crack():
    n = n_of(0.5); t = tvec(n)
    return hpf(noise(n), 2500) * np.exp(-t / 0.025) + sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.12) for f in (3100, 4270, 5650)) * 0.15
def shimmer(d=1.6):
    n = n_of(d); t = tvec(n)
    return sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((1318.5, 1975.5, 2637.0, 3136.0))) * np.minimum(1, t / 0.25) * np.exp(-t / 0.6) * 0.25
def whoomph(d=0.9):
    n = n_of(d); t = tvec(n); return lpf(noise(n), 400) * np.exp(-t / 0.3) + np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [90, 40])) / SR) * np.exp(-t / 0.35)
def slap():
    n = n_of(0.3); t = tvec(n); return 1.2 * hpf(noise(n), 900) * np.exp(-t / 0.018) + thump(120, 0.3, 0.7)
def squelch():
    n = n_of(0.09); s = 0.5 * bpf(noise(n), 1500, 4000) * env(n, 0.002, 0.03)
    b = blip(2200, 0.05, 0.02); s[:len(b)] += 0.3 * b; return s
def flick():  # a single note flicked off the fingers
    n = n_of(0.12); t = tvec(n); return bpf(noise(n), 2000, 7000) * np.exp(-t / 0.025)
def canvas(d=0.6):  # the stall's canvas collapsing
    n = n_of(d); t = tvec(n); return lpf(noise(n), 1600) * np.sin(np.pi * t / d) ** 0.7 * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t))
def fizz(d=0.5):  # fairy lights shorting out
    n = n_of(d); t = tvec(n); return hpf(noise(n), 3000) * (np.random.default_rng(7).random(n) > 0.85) * np.exp(-t / 0.2)
def roll(d=0.9):  # the star rolling on wet cobbles
    n = n_of(d); t = tvec(n); return bpf(noise(n), 1500, 5000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.exp(-t / 0.5) * 0.6
def rattle(d=1.0):  # an empty box shaken hard: a hollow cardboard knock
    n = n_of(d); s = np.zeros(n)
    for k in range(int(d / 0.08)):
        c = add(bpf(noise(n_of(0.05)), 300, 1500) * env(n_of(0.05), 0.001, 0.012), thump(160, 0.05, 0.25)); a = n_of(0.08 * k); s[a:a + len(c)] += c[:max(0, n - a)]
    return s
def pop():  # the Seller springing up
    n = n_of(0.25); t = tvec(n); return np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.25], [300, 1200])) / SR) * np.exp(-t / 0.08)
def slide_down():
    n = n_of(0.35); t = tvec(n); return np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.35], [900, 160])) / SR) * np.exp(-t / 0.15) * 0.7
def card_flop():
    return add(thump(95, 0.4, 0.8), lpf(noise(n_of(0.3)), 1200) * env(n_of(0.3), 0.002, 0.06))
def sleigh(d=0.18):
    n = n_of(d); t = tvec(n); return sum(np.sin(2 * np.pi * f * t) for f in (5200, 6100, 7300)) * np.exp(-t / 0.04) * 0.25 + hpf(noise(n), 6000) * np.exp(-t / 0.02) * 0.4

# ---------- 0:00 the bait: notes flicked through the hatch ----------
cue(add(flick(), thump(140, 0.2, 0.3)), 0.0, 0.6)
for k in range(N_FLING):
    cue(flick(), 0.05 + 0.55 * k + 0.2, 0.45, 0.35)
    cue(rustle(0.2, 1.2), 0.05 + 0.55 * k + 0.45, 0.25, 0.5)
cue(whoosh(0.3), 2.9, 0.2)                                         # cut to wide
# ---------- the redirection: the hatch slams, the stall folds over him ----------
cue(add(clunk(150), slap() * 0.8), T_SLAM, 1.0, 0.3)
cue(whoosh(0.4), T_FOLD0, 0.45, 0.2)
cue(canvas(0.6), T_FOLD0 + 0.05, 0.6, 0.0)
cue(add(thump(60, 0.7, 1.2), canvas(0.3) * 0.6), T_FOLD1, 1.0, -0.2)
cue(fizz(0.6), T_FOLD1 + 0.02, 0.35, 0.4)
cue(roll(0.9), T_FOLD1 + 0.4, 0.5, -0.4)                            # the gold star rolls away
cue(clink(3600) * 0.5, T_FOLD1 + 1.25, 0.3, -0.6)                     # ...and topples
# ---------- the Booth (3 s) ----------
cue(whoosh(0.3), T_BOOTH - 0.08, 0.25)
cue(squelch(), S(3) - 0.12, 0.35, 0.5)
cue(riser(max(0.4, T_SWITCH - S(3)), 600, 950) * 0.6, S(3), 0.4)
# ---------- the switch ----------
cue(crack(), T_SWITCH, 0.8); cue(whoomph(1.0), T_SWITCH, 0.9); cue(shimmer(1.8), T_SWITCH + 0.02, 0.5)
cue(add(rustle(0.4, 0.5), thump(110, 0.25, 0.4)), T_SWITCH + 0.3, 0.5, -0.2)   # Alfie shoves the cardboard off
# ---------- Mate's empty present ----------
cue(whoosh(0.25), T_MATE - 0.05, 0.2)
cue(rattle(1.0), T_MATE + 0.15, 0.6, -0.2)
cue(add(pop() * 0.4, rustle(0.25, 1.4)), T_MATE + 1.15, 0.5, -0.2)   # the lid pops: nothing
cue(whoosh(0.25), T_ALF - 0.05, 0.2)
cue(rustle(0.35, 0.8), T_ALF + 0.05, 0.3, 0.2)                       # Alfie spins
# ---------- the Seller ----------
cue(whoosh(0.25), T_SELL - 0.05, 0.2)
cue(pop(), T_SELL + 0.05, 0.6, 0.0); cue(add(*[np.roll(clink(3800 + 600 * k) * 0.35, n_of(0.04 * k)) for k in range(4)]), T_SELL + 0.3, 0.35, 0.3)  # ding! the grin
cue(slide_down(), T_GONE - 0.15, 0.5, 0.0)
cue(card_flop(), T_GONE + 0.35, 0.8, 0.0)
cue(whoosh(0.25), T_GONE + 0.5, 0.18)

# ==================== act 2 (anchors exactly as src/ep/ep25/act2.tsx) ====================
T0 = E(7) + 0.6; T_CHASE = E(8) + 0.3; T_COAT = S(9) - 0.1; T_MONEY = E(9) + 0.25; T_NOREF = S(11) - 0.1
T_DEPOT = E(11) + 0.5; T_TAG = E(12) + 0.3; T_BRICK = E(13) + 0.2; T_NAN = E(14) + 0.45
T_FLICK = E(18) + 0.4; T_REAL = S(19) - 0.1; T_SHOUT = S(25) - 0.05; T_READ = S(26) - 0.02; BLACK = E(26)
T_TITLE = S(8) + 0.36
cue(add(thump(60, 0.6, 1.0), whoosh(0.3)), T_TITLE, 0.7)                 # the title card slams in
ROWZ = [-0.6, -1.5, -2.4, -3.3, -4.2]
for i, z in enumerate(ROWZ):                                              # the fronts fall like dominoes
    tp = T_CHASE + ((-1.2 - z) / 4.0) * (T_COAT - T_CHASE)
    if tp + 0.3 < T_COAT: cue(card_flop(), tp + 0.3, 0.45 + 0.08 * i, 0.3)
for k in range(int((T_COAT - T_CHASE) / 0.14)):                           # running feet
    cue(thump(140 + 20 * (k % 3), 0.08, 0.5), T_CHASE + k * 0.14, 0.18, 0.2 * (-1) ** k)
cue(add(whoosh(0.3), rustle(0.4, 0.6)), T_COAT, 0.6)                      # Mate grabs the coat: empty
cue(add(*[np.roll(clink(2400 - 300 * k) * 0.35, n_of(0.05 * k)) for k in range(3)]), T_COAT + 0.6, 0.4, 0.2)  # the badge flips
cue(whoosh(0.25), T_MONEY - 0.05, 0.18); cue(whoosh(0.25), T_NOREF - 0.05, 0.18)
cue(add(*[np.roll(sleigh(0.2), n_of(0.09 * k)) for k in range(5)]), S(11) + 0.1, 0.4, 0.5)  # "Merry Christmas!" from nowhere
cue(whoosh(0.4), T_DEPOT - 0.1, 0.3)
cue(rustle(1.2, 0.6), T_DEPOT + 0.1, 0.35, 0.3)                           # Mate sliding down the boxes
cue(thump(90, 0.3, 0.8), T_DEPOT + 1.35, 0.5, 0.3)                        # and landing
cue(whoosh(0.25), T_TAG - 0.05, 0.18); cue(clink(2100), T_TAG + 0.45, 0.4, 0.3)   # the tag goes on its hook
cue(whoosh(0.25), T_BRICK - 0.05, 0.18)
cue(add(rustle(0.3, 1.5), hpf(noise(n_of(0.2)), 3000) * env(n_of(0.2), 0.002, 0.05)), T_BRICK + 0.02, 0.6, 0.3)  # tape ripped
cue(thump(160, 0.25, 0.9), T_BRICK + 0.4, 0.55, 0.0)                     # a brick, not a telly
cue(whoosh(0.4), T_NAN - 0.1, 0.25)
cue(add(rustle(0.5, 1.2), pop() * 0.3), T_NAN + 0.35, 0.5, -0.2)          # ribbon off, lid off: nothing
cue(crack(), T_FLICK, 0.35); cue(crack(), T_FLICK + 0.18, 0.25); cue(whoomph(0.8), T_FLICK + 0.46, 0.6)
cue(whoosh(0.3), T_SHOUT - 0.05, 0.3)
cue(add(rustle(0.4, 0.4), clunk(120)), E(24) + 0.05, 0.5, -0.1)           # Nan tips the box; the note slides out
cue(rustle(0.5, 1.4), T_READ + 0.05, 0.5)                                 # Alfie unfolds it

# ---------- ambience: rain and a Christmas-market murmur; the switch hollows it out ----------
tt = tvec(N)
rain = hpf(noise(N), 2500) * 0.05 + bpf(noise(N), 600, 2400) * 0.025
murmur = bpf(noise(N), 250, 1600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * tt)) * 0.06
booth = (tt > T_BOOTH) & (tt < T_SWITCH)
after = tt >= T_SWITCH
amb = np.where(booth, 0.0, 1.0) * rain + np.where(after | booth, 0.0, 1.0) * murmur
amb += booth * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
amb += (after & (tt < T_DEPOT)) * bpf(noise(N), 150, 600) * 0.05                       # an empty, hollow wind after the switch
depot = (tt >= T_DEPOT) & (tt < T_NAN)
amb = np.where(depot, 0.0, amb)                                     # indoors: no rain
amb += depot * (0.025 * np.sin(2 * np.pi * 100 * tt) + 0.012 * np.sin(2 * np.pi * 200 * tt) + bpf(noise(N), 80, 400) * 0.04)
roomt = tt >= T_NAN
amb = np.where(roomt, 0.0, amb)
amb += roomt * np.where(tt < T_FLICK + 0.46, 0.035, 0.02) * bpf(noise(N), 120, 500)   # a quiet room; the hollow tone goes at the twist
for k in np.arange(T_NAN, BLACK, 0.5):                                     # the carriage clock
    cue(clink(5200 if int((k - T_NAN) * 2) % 2 else 4600)[:n_of(0.03)] * env(n_of(0.03), 0.001, 0.008), k, 0.12, -0.4)
place(sfx, amb, 0, 1.0)

# ---------- the score ----------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 132; beat = 60 / BPM
def pluck(f, d=0.4, g=1.0):
    n = n_of(d); t = tvec(n)
    return g * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t / 0.09) * np.minimum(1, t / 0.002)
def bass(f, d=0.45):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * np.minimum(1, t / 0.005)
bars = [[67, 71, 74, 79], [64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74]]   # G, Em, C, D: festive and bright
bait = np.zeros((2, N)); t = 0.0; i = 0
while t < T_SLAM + 0.4:
    ch = bars[int(t / (4 * beat)) % 4]
    pat = [0, 2, 1, 3, 2, 3, 1, 2][i % 8]
    place(bait, pluck(hz(ch[pat] + 12), 0.4, 0.6), t, 1.0, 0.25 if i % 2 else -0.25)
    if i % 2 == 0: place(bait, bass(hz(ch[0] - 24)), t, 0.9)
    if i % 2 == 1: place(bait, sleigh(), t, 0.5, 0.4)
    t += beat / 2; i += 1
T0, TS = T_SLAM, 0.35                                               # tape stop on the slam
k0 = n_of(T0); kk = np.arange(n_of(TS)); rate = 1 - kk / len(kk); pos = k0 + np.cumsum(rate)
stop = np.vstack([np.interp(pos, np.arange(N), bait[c]) for c in range(2)]) * np.linspace(1, 0.2, len(kk))
bait[:, k0:] = 0; bait[:, k0:k0 + len(kk)] = stop
mus += bait
for j, t2 in enumerate(np.arange(T_BOOTH, T_SWITCH, 60 / 80)):      # the Booth: a tight low pulse
    place(mus, thump(52, 0.5, 0.9) * (0.6 + 0.15 * j), t2, 0.45)
# after the switch: a detuned music box (the same tune, gone wrong) over a hollow pad
P0 = T_SWITCH - 0.05
pt = tvec(n_of(LEN - P0))
pad = sum(np.sin(2 * np.pi * f * pt) + np.sin(2 * np.pi * f * 1.006 * pt) for f in (98.0, 146.8, 233.1)) * np.minimum(1, pt / 0.8) * 0.12
pad = pad * np.clip((T_FLICK - (P0 + pt)) / 0.15, 0, 1)[None] if pad.ndim == 2 else pad * np.clip((T_FLICK - (P0 + pt)) / 0.15, 0, 1)
mcue(lpf(pad, 1800), P0, 1.0)
# after the twist: a soft warm chord on the real side, then the cliffhanger pulse
wt = tvec(n_of(T_SHOUT - (T_REAL + 0.3)))
warm = sum(np.sin(2 * np.pi * f * wt) for f in (130.8, 164.8, 196.0, 261.6)) * np.minimum(1, wt / 1.5) * np.minimum(1, (wt[-1] - wt) / 0.3) * 0.09
mcue(lpf(warm, 1200), T_REAL + 0.3, 1.0)
t2, gap = T_SHOUT, 0.42
while t2 < BLACK - 0.05:
    mcue(thump(55, 0.35, 1.0), t2, 0.5 + 0.5 * (t2 - T_SHOUT) / (BLACK - T_SHOUT)); t2 += gap; gap = max(0.12, gap * 0.88)
mcue(riser(max(0.5, BLACK - T_READ), 500, 1400) * 0.8, T_READ, 0.6)
def mbox(m, g=0.3):
    n = n_of(0.9); t2 = tvec(n); f = hz(m) * (1 + 0.012 * np.sin(2 * np.pi * 5 * t2))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * 3.01 * np.cumsum(f) / SR)) * np.exp(-t2 / 0.35) * np.minimum(1, t2 / 0.002) * g
tune = [79, 78, 74, 71, 74, 70, 67]
for k, t2 in enumerate(np.arange(P0 + 0.6, T_FLICK - 0.3, 0.62)):
    mcue(mbox(tune[k % len(tune)] - (k // len(tune))), t2, 0.9, 0.3 * (-1) ** k)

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
duck = uniform_filter1d(duck, n_of(0.08))
mus = to_lufs(mus, -29.0) * duck
sfx = to_lufs(sfx, -24.0)
mix = vo + mus + sfx
mix[:, n_of(BLACK):] = 0  # the hard cut to black: dead silence
# dynamics: the twist is quiet and close (-4 dB), the cliffhanger pushes (+2 dB): STUDIO-RULES LRA 5-7 LU
ga = np.ones(mix.shape[1]); tg = tvec(mix.shape[1])
ga = np.where((tg >= T_REAL) & (tg < T_SHOUT), 10 ** (-4 / 20), ga)
ga = np.where(tg >= T_SHOUT, 10 ** (2 / 20), ga)
mix = mix * uniform_filter1d(ga, n_of(0.25))[None]
mix = to_lufs(mix, -14.0)
tmp = tempfile.mktemp(suffix='.wav')
sf.write(tmp, mix[:, :n_of(LEN)].T.astype(np.float32), SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'alimiter=limit=0.68:attack=0.5:release=50:level=disabled', '-c:a', 'pcm_f32le', OUT], check=True)
os.remove(tmp)
e = subprocess.run(['ffmpeg', '-i', OUT, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summ = e[e.rfind('Summary'):]
grab = lambda k: summ.split(k)[1].split('\n')[0].strip() if k in summ else '?'
print(f"{OUT}: {LEN:.1f} s | integrated {grab('I:')} | range {grab('LRA:')} | true peak {grab('Peak:')}")
