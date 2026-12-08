"""EP28 Stuck at Sea: TEST sound for the cold open (voice lines 1-6). Effects and a score synthesised in numpy, -14 LUFS.

usage: python3 -I audio/ep28_sound.py out/ep28/vo.wav src/episodes/ep28/lines.json out/ep28/mix.wav LEN
"""
import json, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.ndimage import uniform_filter1d
sys.path.insert(0, 'audio')
from sfxcore import SR, n_of, tvec, bpf, lpf, hpf, noise, blip, place, riser

VO, LINES, OUT, LEN = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
_L = json.load(open(LINES))
S = lambda n: [l for l in _L if l['i'] == n][0]['start']
E = lambda n: [l for l in _L if l['i'] == n][0]['end']
N = n_of(LEN + 0.5)
sfx = np.zeros((2, N)); mus = np.zeros((2, N))
def cue(sig, t, g=1.0, pan=0.0): place(sfx, sig, t, g, pan)
def mcue(sig, t, g=1.0, pan=0.0): place(mus, sig, t, g, pan)
env = lambda n, a, d: np.minimum(1, tvec(n) / a) * np.exp(-tvec(n) / d)

FULL = False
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

def fall_whistle(d=1.0):  # a cartoon falling whistle, high to low
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [1800, 500])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1) * 0.5
def scrape(d=0.5):  # metal sliding on glass
    n = n_of(d); t = tvec(n); return bpf(noise(n), 2500, 7000) * np.sin(np.pi * t / d) * 0.5
def kiss():
    n = n_of(0.12); t = tvec(n); return np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.12], [600, 1800])) / SR) * np.exp(-t / 0.03)
def bling():  # a gold glint
    return add(*[np.roll(clink(3400 + 900 * k) * 0.3, n_of(0.05 * k)) for k in range(3)])

def flaps(d=0.3):  # a departures board row clattering round
    n = n_of(d); s = np.zeros(n)
    for k in range(int(d / 0.025)):
        c = bpf(noise(n_of(0.012)), 1500, 6000) * env(n_of(0.012), 0.0005, 0.003); a = n_of(0.025 * k); s[a:a + len(c)] += c[:max(0, n - a)]
    return s
def squeak(f0=1400, f1=700, d=0.18):  # the bar shrinking
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [f0, f1])
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / d) * 0.6
def buzz(d=1.0):  # strobing shop lights
    n = n_of(d); t = tvec(n); return np.sign(np.sin(2 * np.pi * 100 * t)) * 0.15 * (0.5 + 0.5 * (np.floor(t * 15) % 2)) + hpf(noise(n), 4000) * 0.05
def zap(d=0.6):  # the fuse box blowing: a bang, a crackle and an electric fizz
    n = n_of(d); t = tvec(n); return add(crack() * 0.9, thump(65, 0.6, 1.2), hpf(noise(n), 2500) * (np.random.default_rng(3).random(n) > 0.8) * np.exp(-t / 0.15) * 0.8)
def deflate(d=0.9):  # the inflatable Santa sighing flat
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [420, 90])
    return (lpf(noise(n), 1800) * 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3) * np.sin(np.pi * t / d) ** 0.5
def hedge():  # crashing into the hedge
    return add(rustle(0.6, 0.7) * 1.4, thump(90, 0.4, 0.8))
def hum(d, f=100, g=0.04):
    t = tvec(n_of(d)); return g * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) + lpf(noise(n_of(d)), 250) * g
def clank():  # the giant lever slamming over
    return add(clunk(95) * 1.2, thump(60, 0.6, 1.0), clink(1800) * 0.4)
def powerup(d=0.8):  # floodlights coming on
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [60, 240])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.05) * np.exp(-t / 0.6) * 0.8 + whoosh(d) * 0.5
def powerdown(d=0.6):  # a phone dying
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [900, 120])
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.25) * 0.6
def staple():
    return add(clunk(420) * 0.5, bpf(noise(n_of(0.05)), 1500, 6000) * env(n_of(0.05), 0.001, 0.01))
def jingle(d=0.25):
    return add(sleigh(d), sleigh(d)[::-1] * 0.3)

# ---------- anchors (same as ep28.tsx) ----------
T_CUT = E(1); T_SNEEZE = T_CUT - 0.55; T_DOORS = T_CUT + 0.03; T_FLUNG = T_CUT + 0.3; T_SPLASH = T_CUT + 0.95
T_BOOTH = S(2) - 0.05; T_B2 = S(3) - 0.1; T_SWITCH = E(3) + 0.05; T_MATE6 = S(6) - 0.15
def creak(d=0.7):
    n = n_of(d); t = tvec(n); f = np.interp(t, [0, d], [210, 330]) * (1 + 0.04 * np.sin(2 * np.pi * 9 * t))
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 * lpf(noise(n), 1200) * 0.5 + 0.12 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
def splash():
    n = n_of(1.1); t = tvec(n)
    return add(lpf(noise(n), 900) * np.exp(-t / 0.35) * 1.0, hpf(noise(n), 2500) * np.exp(-t / 0.12) * 0.6, thump(60, 0.5, 1.0))
def boing(d=0.5):
    n = n_of(d); t = tvec(n); f = 300 + 200 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / 0.2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * 0.5
def achoo():
    n = n_of(0.45); t = tvec(n); f = np.interp(t, [0, 0.12, 0.3], [500, 900, 280])
    return add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((t - 0.15) / 0.12) ** 2) * 0.5, bpf(noise(n), 1500, 6000) * np.exp(-((t - 0.15) / 0.06) ** 2) * 0.6)

# ---------- cues ----------
for k in np.arange(0.8, T_CUT - 0.3, 1.9): cue(creak(0.9), k, 0.22, 0.2)                                  # the crane groans
cue(achoo(), T_SNEEZE, 0.6, 0.3); cue(clink(2200) * 0.5, T_SNEEZE - 0.05, 0.3, 0.3)                      # sneeze on the remote
cue(add(whoosh(0.45), thump(80, 0.5, 1.0)), T_CUT - 0.02, 0.7); cue(zap(0.5) * 0.3, T_CUT, 0.3)            # the whip
cue(add(clunk(110) * 1.2, crack() * 0.4), T_DOORS, 0.8, 0.2)                                              # doors burst
for i in range(14): cue(add(clunk(240 + 25 * (i % 5)) * 0.8, rustle(0.15) * 0.5), T_DOORS + 0.15 + 0.06 * i, 0.35, -0.5 + 0.1 * i)  # the avalanche
cue(boing(0.5), T_CUT + 0.9 - 0.45, 0.3); cue(fall_whistle(0.65), T_FLUNG, 0.4, -0.2)
cue(splash(), T_SPLASH, 0.9, -0.2)
cue(whoosh(0.2), T_BOOTH - 0.1, 0.3); cue(whoosh(0.2), T_B2 - 0.1, 0.3)
cue(crack(), T_SWITCH, 0.5); cue(whoosh(0.4), T_SWITCH - 0.1, 0.3)
cue(add(whoosh(0.3), thump(90, 0.3, 0.8)), T_MATE6 - 0.1, 0.25)

# ---------- ambience ----------
tt = tvec(N)
def win(a, b): return (tt >= a) & (tt < b)
amb = np.zeros(N)
amb += win(0, T_BOOTH) * (lpf(noise(N), 900) * 0.05 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * tt)))        # harbour lap and wind
for k in np.arange(0.5, T_BOOTH, 1.6):                                                                    # gulls
    cue(blip(1900 + 200 * (int(k * 3) % 3), 0.18), k, 0.07, -0.5); cue(blip(1500, 0.2), k + 0.25, 0.06, -0.5)
amb += win(T_BOOTH, T_SWITCH) * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
amb += win(T_SWITCH, N / SR) * (0.03 * np.sin(2 * np.pi * 60 * tt) + lpf(noise(N), 250) * 0.05 + bpf(noise(N), 80, 400) * 0.03)  # a foghorn-ish low drone, lapping water
for k in (T_SWITCH + 1.2, T_SWITCH + 4.4): cue(add(sum(np.sin(2 * np.pi * f * tvec(n_of(1.6))) for f in (92, 138)) * env(n_of(1.6), 0.2, 0.8) * 0.4), k, 0.18, 0.5)  # distant ship horns
place(sfx, amb, 0, 1.0)

# ---------- the score ----------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 126; beat = 60 / BPM
def pluck(f, d=0.4, g=1.0):
    n = n_of(d); t = tvec(n)
    return g * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t / 0.12) * np.minimum(1, t / 0.004)
def bass(f, d=0.45):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * np.minimum(1, t / 0.005)
bars = [[67, 71, 74, 79], [64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74]]
bait = np.zeros((2, N)); t = 0.0; i = 0
while t < T_CUT:
    ch = bars[int(t / (4 * beat)) % 4]; pat = [0, 2, 3, 2, 1, 3, 2, 3][i % 8]
    place(bait, pluck(hz(ch[pat]), 0.4, 0.6), t, 1.0, 0.25 if i % 2 else -0.25)
    if i % 2 == 0: place(bait, bass(hz(ch[0] - 24)), t, 0.9)
    if i % 4 == 2: place(bait, sleigh(0.15) * 0.6, t, 1.0, 0.4)
    t += beat / 2; i += 1
k0 = n_of(T_CUT); kk = np.arange(n_of(0.3)); rate = 1 - kk / len(kk); pos = k0 + np.cumsum(rate)
stop = np.vstack([np.interp(pos, np.arange(N), bait[c]) for c in range(2)]) * np.linspace(1, 0.2, len(kk))
bait[:, k0:] = 0; bait[:, k0:k0 + len(kk)] = stop
mus += bait
for j, t2 in enumerate(np.arange(T_BOOTH, T_SWITCH, 60 / 80)): place(mus, thump(52, 0.5, 0.9) * (0.6 + 0.15 * j), t2, 0.45)
P0, P1 = T_SWITCH - 0.05, N / SR - 0.4
pt = tvec(n_of(P1 - P0))
pad = sum(np.sin(2 * np.pi * f * pt) + np.sin(2 * np.pi * f * 1.005 * pt) for f in (110.0, 130.8, 164.8)) * np.minimum(1, pt / 0.8) * np.minimum(1, (P1 - P0 - pt) / 0.3) * 0.12
mcue(lpf(pad, 1500), P0, 1.0)
arp = [69, 72, 76, 81, 76, 72]
for k, t2 in enumerate(np.arange(P0 + 0.5, P1 - 0.2, 0.36)): mcue(pluck(hz(arp[k % 6]), 0.3, 0.35), t2, 0.7, 0.3 * (-1) ** k)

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
if FULL:
    # dynamics: the twist sits back (-4 dB), the cliffhanger comes forward (+2 dB); pure silence after the cut
    gdb = np.interp(tvec(N), [0, T_TWIST - 0.2, T_TWIST + 0.3, T_SCREENS, T_SCREENS + 0.4, BLACK, BLACK + 0.001], [0, 0, -4, -4, 2, 2, -120])
    mix = mix * 10 ** (gdb / 20)
mix = to_lufs(mix, -13.2 if FULL else -14.0)   # the limiter takes ~0.8 dB off the full mix
tmp = tempfile.mktemp(suffix='.wav')
sf.write(tmp, mix[:, :n_of(LEN)].T.astype(np.float32), SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'alimiter=limit=0.68:attack=0.5:release=50:level=disabled', '-c:a', 'pcm_f32le', OUT], check=True)
os.remove(tmp)
e = subprocess.run(['ffmpeg', '-i', OUT, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
summ = e[e.rfind('Summary'):]
grab = lambda k: summ.split(k)[1].split('\n')[0].strip() if k in summ else '?'
print(f"{OUT}: {LEN:.1f} s | integrated {grab('I:')} | range {grab('LRA:')} | true peak {grab('Peak:')}")
