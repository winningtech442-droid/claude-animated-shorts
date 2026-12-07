"""EP27 Lights or Servers: effects, an original score and the mix (STUDIO-RULES v3, section 8). The whole episode.

usage: python3 -I audio/ep27_sound.py out/ep27/vo.wav src/episodes/ep27/lines.json out/ep27/mix.wav LEN
Every effect sits on something that happens on screen; the times are computed from lines.json exactly as in
src/ep/ep27/ep27.tsx. Score: a jingly sleigh-bell bounce under the bait that dies with the fuse, a tense pulse in the
Booth, a cold humming synth pad in the what-if street and the data hall, rain and a ticking pulse at the substation,
a dropout before the twist, a warm piano for Nan, a doubling pulse on the cliffhanger. Master: -14 LUFS, LRA 5-7 LU,
true peak <= -1 dBTP.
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

# ---------- the same anchors as ep27.tsx ----------
T_CUT = E(1); T_TOSS = T_CUT - 1.35; T_CATCH = T_TOSS + 0.6; T_PLUG = T_CUT - 0.08; T_LAND = T_CUT + 0.5
T_STILL = T_LAND + 0.45; T_BOOTH = S(2) - 0.05; T_B2 = S(3) - 0.1; T_SWITCH = E(3) + 0.05
T_MATEK = S(4) - 0.1; T_ALFWHO = E(4) + 0.15; T_THEM = S(6) - 0.15; T_WHATIF = S(7) - 0.3; T_TITLE = S(7) + 0.36
T_FOLLOW = S(8) - 0.2; T_TAG = S(8) + 0.1
T_HALL = E(8) + 0.3; T_OTS = S(9) - 0.05; T_MATEH = S(10) - 0.05; T_SUB = E(10) + 0.55
T_NANQ = S(11) + 0.55; T_ALFPAY = E(11) + 0.15; T_BILL = S(13) - 0.1; T_MATEB = S(14) + 0.25; T_LEVER = E(14) + 0.3
T_CLANK = E(14) + 0.85; T_PHONE = S(16) - 0.1; T_BOTH = E(16) + 0.15; T_TWIST = E(17) + 1.0
T_NAN2 = S(19) - 0.1; T_ALFOUT = E(20) + 0.2; T_NAN3 = S(22) - 0.1; T_SCREENS = E(23) + 0.45
T_SHOUT = S(24) - 0.05; T_LAST = S(25) - 0.02; BLACK = E(25)
FULL = True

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

# ---------- 0:00 the bait: stapling lights on the ladder, the meter spinning ----------
# each group of lights pops on with a click of Alfie's remote, a power-up and a shimmer (same times as LIGHT_ON in sets.tsx)
LIGHT_ON = [0.45, 1.0, 1.55, 2.15, 3.95]
for i, k in enumerate(LIGHT_ON):
    cue(clink(4200)[:n_of(0.03)] * env(n_of(0.03), 0.001, 0.008), k - 0.04, 0.35, -0.2)
    cue(powerup(0.3), k, 0.22 + 0.04 * i, 0.15 * (-1) ** i)
    cue(shimmer(0.7), k + 0.02, 0.16 + 0.03 * i, -0.15 * (-1) ** i)
# the sleigh bells speed up with the flashing: twinkle, chase, alternate, all-flash
jt, jn = 0.1, 0
while jt < T_CUT:
    cue(jingle(0.16), jt, 0.12 + 0.03 * (jt > 4.6), 0.3 * (-1) ** jn)
    jt += 0.5 if jt < 2.9 else 0.36 if jt < 4.6 else 0.24
    jn += 1
for k, t2 in enumerate(np.arange(3.0, T_CUT, max(0.05, 0.16))): cue(clink(3200)[:n_of(0.02)] * env(n_of(0.02), 0.001, 0.005), t2 - 0.003 * k * k / 10, 0.12, 0.4)  # the meter's tick, faster and faster
cue(whoosh(0.3), 3.05, 0.2); cue(whoosh(0.3), 3.8, 0.2)
cue(whoosh(0.35), T_TOSS, 0.35); cue(add(slap() * 0.4, thump(200, 0.15, 0.4)), T_CATCH, 0.5, 0.2)   # the catch
cue(add(clunk(520) * 0.5, clink(2400) * 0.2), T_PLUG, 0.6, 0.3)                                       # the plug goes in
# ---------- the redirection: the fuse box blows ----------
cue(zap(0.7), T_CUT, 1.0, 0.2)
cue(fall_whistle(0.45), T_CUT + 0.02, 0.5, -0.3)
cue(hedge(), T_LAND - 0.05, 0.9, -0.4)
cue(deflate(0.9), T_CUT + 0.15, 0.7, 0.4)
cue(roll(0.9), T_STILL + 0.05, 0.5, 0.2)                                   # the bauble rolls down the path
cue(fizz(0.6), T_STILL, 0.35, 0.5)
# ---------- the Booth (3 s) ----------
cue(whoosh(0.3), T_BOOTH - 0.08, 0.25)
cue(slap(), T_BOOTH + 0.15, 0.6, 0.5)
cue(riser(max(0.4, T_SWITCH - S(3)), 600, 950) * 0.6, S(3), 0.4)
# ---------- the switch: crack, Alfie sits up in the hedge at teatime ----------
cue(crack(), T_SWITCH, 0.8); cue(whoomph(1.0), T_SWITCH, 0.9); cue(shimmer(1.8), T_SWITCH + 0.02, 0.5)
cue(hedge(), T_SWITCH + 0.35, 0.6, -0.3)
cue(whoosh(0.25), T_MATEK - 0.05, 0.2)
for k in range(6): cue(add(clink(1900) * 0.3, thump(300, 0.06, 0.3)), S(4) + 0.05 + 0.11 * k, 0.3, 0.3)   # the kettle rattling
cue(whoosh(0.25), T_ALFWHO - 0.05, 0.2); cue(rustle(0.4), T_ALFWHO, 0.4, -0.3)
cue(whoosh(0.4), T_THEM, 0.3)
cue(whoosh(0.3), T_WHATIF - 0.05, 0.2)
cue(add(thump(60, 0.6, 1.0), whoosh(0.3)), T_TITLE, 0.7)
cue(add(pop() * 0.5, blip(1320, 0.08) * 0.4), T_TAG, 0.6, 0.0)           # the FOLLOW tag pops
cue(whoosh(0.25), T_FOLLOW - 0.05, 0.2); cue(add(thump(110, 0.2, 0.5), rustle(0.3)), T_FOLLOW + 0.05, 0.4)  # grabs the cable
# ---------- 0:24 the data hall: the board flips in ----------
cue(crack(), T_HALL, 0.6); cue(add(hedge() * 0.5, thump(80, 0.3, 0.6)), T_HALL + 0.1, 0.5)          # stumbling in over the cable
cue(flaps(0.35), T_HALL + 0.25, 0.7, 0.0); cue(flaps(0.35), T_HALL + 0.5, 0.7, 0.1)
cue(add(thump(70, 0.5, 0.9), bling() * 0.5), T_HALL + 1.2, 0.6)                                    # the numbers land
cue(whoosh(0.25), T_OTS - 0.05, 0.2); cue(bling(), S(9) + 0.35, 0.35, -0.2)                         # Alfie's shuffle
cue(whoosh(0.25), T_MATEH - 0.05, 0.2)
# ---------- 0:30 the substation ----------
cue(crack(), T_SUB, 0.6); cue(whoomph(0.8), T_SUB, 0.6)
for t2 in (T_NANQ, T_ALFPAY, T_BILL, T_MATEB, T_PHONE, T_BOTH): cue(whoosh(0.22), t2 - 0.05, 0.15)
cue(add(rustle(0.3, 1.3), whoosh(0.2)), S(13) - 0.05, 0.6, 0.3); cue(add(thump(120, 0.2, 0.4), bling() * 0.4), S(13) + 0.1, 0.5, 0.3)  # the bill goes up, the line glows
cue(add(rustle(0.4), thump(90, 0.3, 0.6)), T_LEVER + 0.05, 0.5, -0.3)                                # Alfie leaps onto the lever
cue(clank(), T_CLANK, 1.0, -0.2); cue(powerup(0.9), T_CLANK + 0.05, 0.8)
cue(bling(), S(15) + 0.2, 0.35, -0.2)                                                                   # "Lights are back!" shuffle
cue(powerdown(0.6), S(16) + 0.02, 0.8, 0.3)
# ---------- 0:46 the twist: the grade flickers back to daylight ----------
cue(crack(), T_TWIST, 0.5); cue(fizz(0.5), T_TWIST + 0.02, 0.5)
for t2 in (T_NAN2, T_ALFOUT, T_NAN3): cue(whoosh(0.22), t2 - 0.05, 0.12)
cue(add(whoosh(0.2), thump(120, 0.2, 0.4)), S(20), 0.4)                                                 # the fact card
cue(hedge(), T_ALFOUT - 0.3, 0.5, -0.3)
# ---------- 0:58 the cliffhanger: PIN 2 OF 2 ----------
cue(add(flaps(0.4), thump(70, 0.5, 1.0), crack() * 0.5), T_SCREENS + 0.45, 0.8, 0.3)
cue(buzz(BLACK - T_SCREENS - 0.45), T_SCREENS + 0.5, 0.5)
cue(whoosh(0.3), T_SHOUT - 0.05, 0.25); cue(slap(), T_SHOUT + 0.1, 0.5, 0.5)
cue(riser(BLACK - T_LAST, 500, 1600) * 0.7, T_LAST, 0.6)

# ---------- ambience ----------
tt = tvec(N)
def win(a, b): return (tt >= a) & (tt < b)
amb = np.zeros(N)
st_day = win(0, T_BOOTH) | win(T_TWIST, T_SHOUT) | win(T_LAST, BLACK)
amb += st_day * (bpf(noise(N), 300, 2500) * 0.03 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * tt)))     # a street, birds far off
for k in np.arange(0.4, T_BOOTH, 1.7): cue(blip(3800 + 300 * (int(k) % 3), 0.06), k, 0.05, -0.6)
for k in np.arange(T_TWIST + 0.4, T_SHOUT, 1.9): cue(blip(3600 + 300 * (int(k) % 3), 0.06), k, 0.05, -0.6)
amb += win(T_BOOTH, T_SWITCH) * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
amb += win(T_SHOUT, T_LAST) * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
amb += win(T_SWITCH, T_HALL) * (0.035 * np.sin(2 * np.pi * 60 * tt) + lpf(noise(N), 200) * 0.05)    # the data centre hum down the street
amb += win(T_HALL, T_SUB) * (0.03 * np.sin(2 * np.pi * 120 * tt) + bpf(noise(N), 800, 4000) * 0.03 + lpf(noise(N), 200) * 0.05)  # fans
amb += win(T_SUB, T_TWIST) * (hpf(noise(N), 1500) * 0.06 + 0.025 * np.sin(2 * np.pi * 50 * tt))    # rain and transformer buzz
place(sfx, amb, 0, 1.0)

# ---------- the score ----------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 126; beat = 60 / BPM
def pluck(f, d=0.4, g=1.0):
    n = n_of(d); t = tvec(n)
    return g * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t / 0.12) * np.minimum(1, t / 0.004)
def bass(f, d=0.45):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * np.minimum(1, t / 0.005)
bars = [[67, 71, 74, 79], [64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74]]   # G, Em, C, D: festive
bait = np.zeros((2, N)); t = 0.0; i = 0
while t < T_CUT:
    ch = bars[int(t / (4 * beat)) % 4]
    pat = [0, 2, 3, 2, 1, 3, 2, 3][i % 8]
    place(bait, pluck(hz(ch[pat]), 0.4, 0.6), t, 1.0, 0.25 if i % 2 else -0.25)
    if i % 2 == 0: place(bait, bass(hz(ch[0] - 24)), t, 0.9)
    if i % 4 == 2: place(bait, sleigh(0.15) * 0.6, t, 1.0, 0.4)
    t += beat / 2; i += 1
T0, TS = T_CUT, 0.3                                               # the power dies: the music winds down
k0 = n_of(T0); kk = np.arange(n_of(TS)); rate = 1 - kk / len(kk); pos = k0 + np.cumsum(rate)
stop = np.vstack([np.interp(pos, np.arange(N), bait[c]) for c in range(2)]) * np.linspace(1, 0.2, len(kk))
bait[:, k0:] = 0; bait[:, k0:k0 + len(kk)] = stop
mus += bait
for j, t2 in enumerate(np.arange(T_BOOTH, T_SWITCH, 60 / 80)):
    place(mus, thump(52, 0.5, 0.9) * (0.6 + 0.15 * j), t2, 0.45)
# the what-if: a cold humming pad with a slow arpeggio, through the street and the hall
P0, P1 = T_SWITCH - 0.05, T_SUB
pt = tvec(n_of(P1 - P0))
pad = sum(np.sin(2 * np.pi * f * pt) + np.sin(2 * np.pi * f * 1.005 * pt) for f in (110.0, 130.8, 164.8)) * np.minimum(1, pt / 0.8) * np.minimum(1, (P1 - P0 - pt) / 0.3) * 0.12
mcue(lpf(pad, 1500), P0, 1.0)
arp = [69, 72, 76, 81, 76, 72]
for k, t2 in enumerate(np.arange(P0 + 0.5, P1 - 0.2, 0.36)):
    mcue(pluck(hz(arp[k % 6] + (2 if T_HALL < t2 else 0)), 0.3, 0.35), t2, 0.7, 0.3 * (-1) ** k)
# the substation: a ticking pulse that tightens to the clank, then a big bright chord when HOMES wins
for k, t2 in enumerate(np.arange(T_SUB + 0.2, T_CLANK - 0.05, 0.5 if T_SUB + 0.2 < T_LEVER else 0.25)):
    mcue(thump(55, 0.35, 0.8), t2, 0.4); mcue(pluck(hz(57 + (k % 2) * 3), 0.25, 0.4), t2 + 0.25, 0.5)
for t2 in np.arange(T_LEVER, T_CLANK - 0.05, 0.125): mcue(pluck(hz(69), 0.12, 0.3), t2, 0.5)
for m2 in (55, 67, 71, 74, 79): mcue(pluck(hz(m2), 1.4, 0.5), T_CLANK + 0.05, 0.6)
for k, t2 in enumerate(np.arange(T_CLANK + 0.6, S(16) - 0.05, beat / 2)):
    mcue(pluck(hz([67, 71, 74, 79][k % 4]), 0.3, 0.45), t2, 0.7, 0.25 * (-1) ** k)
# the phone dies: a sad slide, then a quiet unsure pulse to the dropout
ct = tvec(n_of(0.9)); cf = np.interp(ct, [0, 0.9], [hz(67), hz(60)])
mcue(lpf(np.sign(np.sin(2 * np.pi * np.cumsum(cf) / SR)) * np.exp(-ct / 0.5) * 0.25, 1400), S(16) + 0.1, 1.0)
for t2 in np.arange(T_BOTH + 0.1, T_TWIST - 0.6, 0.6): mcue(thump(50, 0.4, 0.6), t2, 0.3)
# the twist: a dropout, then a warm slow piano
def piano(f, d=1.6, g=0.5):
    n = n_of(d); t2 = tvec(n)
    return g * (np.sin(2 * np.pi * f * t2) + 0.4 * np.sin(4 * np.pi * f * t2) + 0.15 * np.sin(6 * np.pi * f * t2)) * np.exp(-t2 / 0.7) * np.minimum(1, t2 / 0.006)
prog2 = [[48, 64, 67, 72], [53, 65, 69, 72], [55, 62, 67, 71], [48, 64, 67, 76]]
for k, t2 in enumerate(np.arange(S(18) - 0.2, T_SCREENS - 0.3, 0.75)):
    ch = prog2[(k // 4) % 4]
    mcue(piano(hz(ch[0] - 12 if k % 4 == 0 else ch[1 + k % 3]), 1.6, 0.55 if k % 4 == 0 else 0.4), t2, 1.0, 0.2 * (-1) ** k)
# the cliffhanger: a tense pulse that doubles, cut dead at black
for k, t2 in enumerate(np.arange(T_SCREENS + 0.45, BLACK, 0.25)):
    mcue(thump(55, 0.3, 0.9) * (0.6 + 0.02 * k), t2, 0.5)
    if t2 > T_LAST: mcue(pluck(hz(74 + (k % 2)), 0.2, 0.4), t2 + 0.125, 0.5)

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
