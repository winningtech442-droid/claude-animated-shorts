"""EP24 Out of Gas: effects, an original score and the mix (STUDIO-RULES v3, section 8). Cold open (0:00-0:20) so far.

usage: python3 -I audio/ep24_sound.py out/ep24/vo.wav src/episodes/ep24/lines.json out/ep24/mix.wav LEN
Every effect sits on something that happens on screen (times match src/ep/ep24/ep24.tsx). The score is synthesized
here: a perky pizzicato explainer bed under the bait that tape-stops at the spit, a tense pulse in the Booth, an icy
pad and a cold wind after the switch. A bed runs under everything. Master: -14 LUFS, LRA 5-7 LU, true peak <= -1 dBTP.
"""
import json, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, 'audio')
from sfxcore import SR, n_of, tvec, bpf, lpf, hpf, noise, blip, place, sweep, riser

VO, LINES, OUT, LEN = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
_L = json.load(open(LINES))
S = lambda n: _L[n - 1]['start']
E = lambda n: _L[n - 1]['end']
CUT = LEN                           # test render: no cut to black yet
N = n_of(LEN + 0.5)
sfx = np.zeros((2, N)); mus = np.zeros((2, N))
def cue(sig, t, g=1.0, pan=0.0): place(sfx, sig, t, g, pan)
def mcue(sig, t, g=1.0, pan=0.0): place(mus, sig, t, g, pan)
env = lambda n, a, d: np.minimum(1, tvec(n) / a) * np.exp(-tvec(n) / d)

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
def creak(d=0.5, f0=320, f1=190):
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [f0, f1]) * (1 + 0.04 * np.sin(2 * np.pi * 31 * t))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return bpf(saw, 250, 2400) * np.sin(np.pi * t / d) ** 2 * 0.6
def flutter(d=1.0):
    n = n_of(d); t = tvec(n); return bpf(noise(n), 900, 4200) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 7 * t))) * np.sin(np.pi * t / d)
def spring_out(d=0.32):
    """the meter's mechanism firing: a ratchet then a spring 'thwong'"""
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [600, 140])
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * (1 + 0.5 * np.sin(2 * np.pi * 35 * t))
    rat = sum(np.roll(bpf(noise(n), 2000, 6000) * np.exp(-t / 0.004), n_of(0.018 * k)) for k in range(4)) * 0.5
    return add(s, rat)
def slurp(d=0.6):
    n = n_of(d); t = tvec(n); return bpf(noise(n), 600, 2400) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t / d) * 0.6
def wind(d):
    n = n_of(d); t = tvec(n); g = 0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t) * np.sin(2 * np.pi * 0.13 * t + 1)
    return (bpf(noise(n), 300, 1400) * g + 0.3 * bpf(noise(n), 1800, 3200) * g ** 3) * np.minimum(1, t / 0.6)
def chatter(d=0.8):
    n = n_of(d); s = np.zeros(n)
    for k in range(int(d / 0.06)):
        c = bpf(noise(n_of(0.02)), 2500, 7000) * env(n_of(0.02), 0.0005, 0.004); a = n_of(0.06 * k); s[a:a + len(c)] += c[:max(0, n - a)]
    return s
def tinkle():
    return sum(np.roll(clink(4200 + 700 * k) * 0.3, n_of(0.07 * k)) for k in range(5))

# ---------- 0:00 bait: ramming the roll into the meter ----------
cue(add(clunk(230), thump(110, 0.25, 0.4)), 0.0, 0.7)                  # frame 1: the pin hits the roll
for k in range(16):
    t = 0.1 + 0.42 * k + 0.19
    if t > 6.75: break
    cue(add(clunk(200 + 25 * (k % 3)) * 0.6, rustle(0.15, 1.2) * 0.4), t, 0.35, 0.35)   # each shove
cue(blip(1568, 0.1, 0.03), 1.05, 0.18, 0.4); cue(blip(1175, 0.1, 0.03), 1.18, 0.15, 0.4)  # the meter beeps
cue(whoosh(0.3), 3.15, 0.2)                                        # cut to wide
cue(slurp(0.55), 4.85, 0.35, -0.4)                                 # Mate sips his tea
# ---------- 0:06.8 the redirection: the meter spits the roll back ----------
T_SPIT, T_HIT = 6.8, 6.9
cue(spring_out(0.32), T_SPIT - 0.02, 0.9, 0.4)
cue(whoosh(0.18), T_SPIT + 0.02, 0.5, 0.2)
cue(slap(), T_HIT, 1.0); cue(thump(140, 0.3, 0.6), T_HIT, 0.6)    # the roll in the face
cue(whoosh(0.35), T_HIT + 0.05, 0.4, -0.4)                         # he tips back
cue(thump(75, 0.6, 1.1), T_HIT + 0.32, 0.9, -0.5)                  # into the coats
for k in range(6): cue(clink(2400 + 300 * k), T_HIT + 0.34 + 0.04 * k, 0.12, -0.5)   # coat hooks rattle
cue(rustle(0.6, 0.7), T_HIT + 0.34, 0.45, -0.5)
cue(clunk(260), T_HIT + 0.55, 0.4, 0.1); cue(clunk(300), T_HIT + 0.72, 0.25, 0.1)    # the rolling pin bounces
cue(flutter(1.6), T_HIT + 0.1, 0.25, 0.0)                          # notes in the air (the stillness)
# ---------- 0:07.85 Mate peers in ----------
cue(whoosh(0.25), 7.75, 0.2)
cue(creak(0.45, 300, 210), 7.95, 0.3, 0.3)                         # the cupboard door
# ---------- 0:09.15 the Booth ----------
cue(whoosh(0.3), 9.05, 0.25)
for t in (S(3) - 0.12, S(5) - 0.12): cue(squelch(), t, 0.35, 0.5)  # talkback clicks before the producer
cue(whoosh(0.3), 10.9, 0.2); cue(rustle(0.4, 0.9), 11.05, 0.3)     # the narrator throws his arms up
cue(whoosh(0.3), 12.75, 0.2)
cue(riser(1.2, 600, 950) * 0.6, 14.3, 0.4)                         # the pin wakes up -> crack
cue(whoosh(0.3), 15.12, 0.25)
# ---------- 0:15.5 the switch ----------
T_SW = 15.5
cue(crack(), T_SW, 0.8); cue(whoomph(1.0), T_SW, 0.9); cue(shimmer(1.8), T_SW + 0.02, 0.5)
cue(tinkle(), T_SW + 0.45, 0.35, -0.5)                             # the radiator ices over
cue(whoosh(0.25), 15.95, 0.18)
cue(rustle(0.4, 0.6), 16.3, 0.25, -0.2)                            # Alfie stirs in the coats
cue(whoosh(0.25), 17.9, 0.18)
cue(chatter(0.7), 17.95, 0.3, 0.2)                                 # Mate's teeth
cue(add(clink(1800) * 0.6, thump(300, 0.2, 0.3)), 18.25, 0.35, 0.2)    # the mug flips: the tea doesn't move
cue(chatter(0.6), E(7) + 0.05, 0.25, 0.2)

# ---------- room tone under everything ----------
room = lpf(noise(N), 700) * 0.05 + lpf(noise(N), 140) * 0.04
tt = tvec(N)
booth = np.where((tt > 9.15) & (tt < 15.2), 1.0, 0.0)
room = room * (1 - 0.5 * booth) + booth * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
place(sfx, room, 0, 1.0)
cue(wind(LEN - T_SW), T_SW, 0.35, 0.0)                             # a cold wind through the house after the switch

# ---------- the score ----------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 124; beat = 60 / BPM
def pluck(f, d=0.4, g=1.0):
    n = n_of(d); t = tvec(n)
    return g * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t / 0.09) * np.minimum(1, t / 0.002)
def bass(f, d=0.45):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * np.minimum(1, t / 0.005)
bars = [[65, 69, 72, 77], [62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72]]   # F, Dm, Bb, C
bait = np.zeros((2, N)); t = 0.0; i = 0
while t < 7.2:
    ch = bars[int(t / (4 * beat)) % 4]
    pat = [0, 2, 1, 3, 2, 3, 1, 2][i % 8]
    place(bait, pluck(hz(ch[pat] + 12), 0.4, 0.6), t, 1.0, 0.25 if i % 2 else -0.25)
    if i % 2 == 0: place(bait, bass(hz(ch[0] - 24)), t, 0.9)
    if i % 4 == 2: place(bait, hpf(noise(n_of(0.05)), 5000) * env(n_of(0.05), 0.001, 0.015), t, 0.25)
    t += beat / 2; i += 1
# tape stop on the spit
T0, TS = T_SPIT, 0.35
k0 = n_of(T0); kk = np.arange(n_of(TS)); rate = 1 - kk / len(kk); pos = k0 + np.cumsum(rate)
stop = np.vstack([np.interp(pos, np.arange(N), bait[c]) for c in range(2)]) * np.linspace(1, 0.2, len(kk))
bait[:, k0:] = 0; bait[:, k0:k0 + len(kk)] = stop
mus += bait
# the Booth: a low pulse that tightens toward the pin
for j, t2 in enumerate(np.arange(9.15, 15.2, 60 / 76)):
    place(mus, thump(52, 0.5, 0.9) * (0.5 + 0.1 * j), t2, 0.45)
dt_ = tvec(n_of(6.05))
drone = (np.sin(2 * np.pi * 55 * dt_) + 0.6 * np.sin(2 * np.pi * 82.4 * dt_)) * np.minimum(1, dt_ / 0.6) * np.minimum(1, (6.05 - dt_) / 0.3) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.9 * dt_))
mcue(drone * 0.35, 9.15)
# after the switch: an icy pad (D minor add 9) with glassy high notes
P0, P1 = T_SW - 0.05, LEN
pt = tvec(n_of(P1 - P0))
pad = sum(np.sin(2 * np.pi * f * pt) + np.sin(2 * np.pi * f * 1.004 * pt) for f in (146.8, 220.0, 329.6, 349.2)) * np.minimum(1, pt / 0.8) * 0.12
mcue(lpf(pad, 2000), P0, 1.0)
def glass(m, g=0.3):
    n = n_of(1.2); t2 = tvec(n)
    return (np.sin(2 * np.pi * hz(m) * t2) + 0.4 * np.sin(2 * np.pi * hz(m) * 2.76 * t2)) * np.exp(-t2 / 0.45) * np.minimum(1, t2 / 0.002)
for t2, m in ((15.9, 86), (16.8, 81), (17.7, 84), (18.6, 77), (19.4, 81)):
    mcue(glass(m), t2, 0.25, 0.3)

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
mix[:, n_of(CUT):] = 0
mix = to_lufs(mix, -14.0)
tmp = tempfile.mktemp(suffix='.wav')
sf.write(tmp, mix[:, :n_of(LEN)].T.astype(np.float32), SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'alimiter=limit=0.76:attack=1:release=50:level=disabled', '-c:a', 'pcm_f32le', OUT], check=True)
os.remove(tmp)
e = subprocess.run(['ffmpeg', '-i', OUT, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summ = e[e.rfind('Summary'):]
grab = lambda k: summ.split(k)[1].split('\n')[0].strip() if k in summ else '?'
print(f"{OUT}: {LEN:.1f} s | integrated {grab('I:')} | range {grab('LRA:')} | true peak {grab('Peak:')}")
