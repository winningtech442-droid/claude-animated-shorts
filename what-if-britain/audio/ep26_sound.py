"""EP26 Golden Britain: effects, an original score and the mix (STUDIO-RULES v3, section 8). The whole episode.

usage: python3 -I audio/ep26_sound.py out/ep26/vo.wav src/episodes/ep26/lines.json out/ep26/mix.wav LEN
Every effect sits on something that happens on screen; the times are computed from lines.json exactly as in
src/ep/ep26/ep26.tsx. Score: a bright, swaggering brass-ish pluck under the bait ("I'm rich") that tape-stops when the
floor goes, a tense pulse in the Booth, a hollow detuned music box after the switch. Shop hum, then chippy fryer hiss.
Master: -14 LUFS, LRA 5-7 LU, true peak <= -1 dBTP.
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

# ---------- the same anchors as ep26.tsx ----------
T_CUT = E(1); T_LIFT = T_CUT - 1.3; T_HOLE0 = T_CUT - 0.12; T_GONE = T_CUT + 0.3; T_STILL = T_GONE + 0.25
T_BOOTH = S(2) - 0.05; T_B2 = S(3) - 0.15; T_SWITCH = E(3) + 0.05; T_MATE = S(4) - 0.1; T_RICH = E(4) + 0.15
T_WHATIF = S(6) - 0.3; T_TITLE = S(6) + 0.36
# ---------- the same anchors as act2.tsx ----------
A0 = E(6) + 0.5
T_TICK1, T_TICK2, T_TICK3, T_CRUMB = A0 + 0.7, S(7) + 0.8, E(8) + 0.4, E(12) + 0.95
T_TWIST = E(13) + 1.05; T_TOSS1, T_TOSS2 = A0 + 0.05, T_TWIST + 0.7
T_HANDS, T_MPT, T_ABOARD, T_VAULT = S(7) - 0.1, S(8) - 0.15, E(8) + 0.3, E(9) + 0.45
T_GUARD, T_ONE, T_SHAKE = E(10) + 0.15, E(11) + 0.15, E(12) + 0.1
T_CRH, T_ALFC = T_SHAKE + 0.75, S(13) - 0.1
T_NAN2, T_ALFQ, T_SCALES, T_QUID, T_ALFUP, T_CENT, T_TURN = E(14) + 0.2, E(15) + 0.2, E(16) + 0.2, E(17) + 0.2, E(18) + 0.3, E(19) + 0.2, E(20) + 0.25
T_SHOUT, T_LAST, BLACK = S(21) - 0.05, S(22) - 0.02, E(22)
FULL = LEN > BLACK - 0.5   # the test render stops at A0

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

# ---------- 0:00 the bait: the jar tips, coins pour onto the glass ----------
for k in range(22):
    cue(clink(2600 + 230 * (k % 7)) * env(n_of(0.5), 0.001, 0.03), 0.04 * k + 0.33, 0.22, 0.3 * ((k % 3) - 1))
cue(rustle(0.4, 1.2), 0.1, 0.25, 0.2)
cue(scrape(0.6), 0.9, 0.5, 0.3)                                     # the bar slides across the counter
cue(bling(), 1.75, 0.6, -0.1)                                       # it lands in his hand
cue(kiss(), 3.5, 0.6, 0.0)                                          # mwah
cue(whoosh(0.3), 2.9, 0.2)                                          # cut to wide
cue(whoosh(0.4), T_LIFT, 0.3); cue(bling(), T_LIFT + 0.4, 0.5)      # bar over his head, it glints
# ---------- the redirection: the floor gives way ----------
cue(add(clunk(110), crack() * 0.8, thump(70, 0.5, 1.0)), T_HOLE0, 1.0, 0.0)
cue(fall_whistle(1.0), T_HOLE0 + 0.08, 0.7)
cue(thump(55, 0.6, 0.8), T_HOLE0 + 1.05, 0.35)                     # a distant thud, far below
cue(add(pop() * 0.3, clink(3800) * 0.4), T_STILL + 0.05, 0.5, 0.3)  # the loupe pops out
cue(roll(0.9), T_STILL + 0.1, 0.5, 0.4)                             # and rolls across the glass
# ---------- the Booth (3 s) ----------
cue(whoosh(0.3), T_BOOTH - 0.08, 0.25)
cue(slap(), S(3) + 0.08, 0.6, 0.5)                                  # the Producer slaps his forehead
cue(riser(max(0.4, T_SWITCH - S(3)), 600, 950) * 0.6, S(3), 0.4)
# ---------- the switch: crack, Alfie crashes onto the bench ----------
cue(crack(), T_SWITCH, 0.8); cue(whoomph(1.0), T_SWITCH, 0.9); cue(shimmer(1.8), T_SWITCH + 0.02, 0.5)
cue(fall_whistle(0.32), T_SWITCH + 0.0, 0.4)
cue(add(thump(80, 0.5, 1.2), clunk(140) * 0.6), T_SWITCH + 0.32, 0.9, -0.3)   # bench crash
cue(bling(), T_SWITCH + 0.5, 0.4, -0.3)
cue(whoosh(0.25), T_MATE - 0.05, 0.2)
cue(add(clink(5200) * 0.4, scrape(0.25)), T_MATE + 0.3, 0.4, 0.2)    # Mate's flake on the counter
cue(whoosh(0.25), T_RICH - 0.05, 0.2); cue(bling(), T_RICH + 1.2, 0.45, -0.2)   # Alfie grins at his bar
cue(whoosh(0.3), T_WHATIF - 0.05, 0.2)
cue(add(thump(60, 0.6, 1.0), whoosh(0.3)), T_TITLE, 0.7)            # the title card slams in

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
if FULL:
    # ---------- 0:21 the street: the toss, the board ticks, the bar shrinks ----------
    cue(whoosh(0.3), T_TOSS1, 0.3); cue(add(thump(200, 0.15, 0.4), clink(3000) * 0.3), T_TOSS1 + 0.55, 0.5, -0.2)
    for tk, g in ((T_TICK1, 1.0), (T_TICK2, 1.0), (T_TICK3, 1.1)):
        cue(flaps(0.3), tk, 0.6, 0.0); cue(squeak(1400, 700), tk + 0.02, 0.7, -0.2)
    cue(add(flaps(0.35), flaps(0.35)), S(8) + 0.05, 0.6, 0.2)           # BREAD, CHIPS, RENT go up
    for t2 in (T_HANDS, T_MPT, T_ABOARD): cue(whoosh(0.25), t2 - 0.05, 0.18)
    # ---------- 0:27 the vault ----------
    cue(crack(), T_VAULT, 0.8); cue(whoomph(1.0), T_VAULT, 0.9); cue(shimmer(1.8), T_VAULT + 0.02, 0.4)
    cue(add(thump(48, 0.9, 1.0), clunk(90) * 0.5), T_VAULT + 0.1, 0.6)   # the vault booms around them
    cue(whoosh(0.25), T_GUARD - 0.05, 0.2)
    cue(add(rustle(0.35, 0.6), thump(60, 0.4, 0.6)), T_GUARD + 0.3, 0.6)  # the huge arm comes up
    cue(bling(), T_GUARD + 0.65, 0.35, 0.3)                              # two fingers: ding
    cue(whoosh(0.25), T_ONE - 0.05, 0.2)
    for k in range(3): cue(whoosh(0.18), T_SHAKE + 0.2 * k, 0.25, 0.4 * (-1) ** k)   # the head shake
    cue(whoosh(0.25), T_CRH - 0.05, 0.2)
    cue(lpf(flaps(0.3), 900), T_CRUMB - 0.1, 0.6)                       # the board ticks upstairs, muffled
    cue(add(squeak(1600, 300, 0.5), slide_down() * 0.6), T_CRUMB, 0.8, -0.1)   # all the way down to a crumb
    cue(thump(45, 0.6, 0.6), T_CRUMB, 0.5)
    cue(whoosh(0.25), T_ALFC - 0.05, 0.18)
    # ---------- 0:37 the twist: the grade flickers back to daylight ----------
    cue(crack(), T_TWIST, 0.5); cue(fizz(0.5), T_TWIST + 0.02, 0.6)
    cue(whoosh(0.3), T_TOSS2, 0.25); cue(add(thump(200, 0.15, 0.4), clink(3000) * 0.3), T_TOSS2 + 0.55, 0.45, -0.2)
    for t2 in (T_NAN2, T_ALFQ, T_SCALES, T_QUID, T_ALFUP, T_CENT): cue(whoosh(0.22), t2 - 0.05, 0.12)
    cue(add(whoosh(0.2), thump(120, 0.2, 0.4)), S(15) + 0.5, 0.4)        # the fact card
    cue(clink(4200) * env(n_of(0.5), 0.001, 0.05), T_SCALES + 0.3, 0.3, 0.3)   # the coin settles on the pan
    cue(bling(), S(19) + 0.3, 0.35, -0.2)                                # Alfie's shuffle
    # ---------- 0:56 the cliffhanger ----------
    cue(add(scrape(0.4) * 0.5, shimmer(1.2)), T_TURN + 0.25, 0.6)        # the coin turns over
    cue(add(thump(70, 0.5, 1.0), crack() * 0.5), T_TURN + 0.78, 0.7)    # the engraving: hit
    cue(buzz(BLACK - T_TURN - 1.0), T_TURN + 1.0, 0.5)
    cue(whoosh(0.3), T_SHOUT - 0.05, 0.25); cue(slap(), T_SHOUT + 0.1, 0.5, 0.5)
    cue(riser(BLACK - T_LAST, 500, 1600) * 0.7, T_LAST, 0.6)

# ---------- ambience: shop hum and a street outside, then the chippy fryers ----------
tt = tvec(N)
booth = (tt > T_BOOTH) & (tt < T_SWITCH)
shop = tt < T_BOOTH
chip = (tt >= T_SWITCH) & (tt < (A0 if FULL else 1e9))
amb = shop * (bpf(noise(N), 200, 900) * 0.035 + 0.01 * np.sin(2 * np.pi * 100 * tt))
for k in np.arange(0.0, T_BOOTH, 1.0):                                # a clock ticking on the shelf
    cue(clink(4800)[:n_of(0.03)] * env(n_of(0.03), 0.001, 0.008), k, 0.12, -0.4)
amb += booth * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
amb += chip * (hpf(noise(N), 3500) * 0.03 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * tt)) + bpf(noise(N), 150, 600) * 0.04)
if FULL:
    st = (tt >= A0) & (tt < T_VAULT); va = (tt >= T_VAULT) & (tt < T_TWIST)
    day = (tt >= T_TWIST) & (tt < T_SHOUT) | (tt >= T_LAST) & (tt < BLACK); bo = (tt >= T_SHOUT) & (tt < T_LAST)
    amb += st * (bpf(noise(N), 250, 2000) * 0.035 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * tt)) + lpf(noise(N), 180) * 0.04)
    amb += va * (lpf(noise(N), 220) * 0.06 + 0.02 * np.sin(2 * np.pi * 55 * tt))
    amb += day * (bpf(noise(N), 300, 1500) * 0.025 + 0.008 * np.sin(2 * np.pi * 100 * tt))
    amb += bo * (0.03 * np.sin(2 * np.pi * 50 * tt) + lpf(noise(N), 300) * 0.03)
    for k in np.arange(T_TWIST, T_TURN, 1.0):                         # the shop clock again, in daylight
        cue(clink(4800)[:n_of(0.03)] * env(n_of(0.03), 0.001, 0.008), k, 0.12, -0.4)
place(sfx, amb, 0, 1.0)

# ---------- the score ----------
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 124; beat = 60 / BPM
def pluck(f, d=0.4, g=1.0):
    n = n_of(d); t = tvec(n)
    return g * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t / 0.12) * np.minimum(1, t / 0.004)
def bass(f, d=0.45):
    n = n_of(d); t = tvec(n); return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) * np.minimum(1, t / 0.005)
bars = [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [60, 64, 67, 72]]   # C, F, G, C: a swagger
bait = np.zeros((2, N)); t = 0.0; i = 0
while t < T_HOLE0 + 0.4:
    ch = bars[int(t / (4 * beat)) % 4]
    pat = [0, 2, 3, 2, 1, 3, 2, 3][i % 8]
    place(bait, pluck(hz(ch[pat]), 0.4, 0.6), t, 1.0, 0.25 if i % 2 else -0.25)
    if i % 2 == 0: place(bait, bass(hz(ch[0] - 24)), t, 0.9)
    t += beat / 2; i += 1
T0, TS = T_HOLE0, 0.35                                               # tape stop as the floor goes
k0 = n_of(T0); kk = np.arange(n_of(TS)); rate = 1 - kk / len(kk); pos = k0 + np.cumsum(rate)
stop = np.vstack([np.interp(pos, np.arange(N), bait[c]) for c in range(2)]) * np.linspace(1, 0.2, len(kk))
bait[:, k0:] = 0; bait[:, k0:k0 + len(kk)] = stop
mus += bait
for j, t2 in enumerate(np.arange(T_BOOTH, T_SWITCH, 60 / 80)):      # the Booth: a tight low pulse
    place(mus, thump(52, 0.5, 0.9) * (0.6 + 0.15 * j), t2, 0.45)
P0 = T_SWITCH - 0.05
P1 = T_VAULT if FULL else LEN   # the music box carries the street and ends at the vault
pt = tvec(n_of(P1 - P0))
pad = sum(np.sin(2 * np.pi * f * pt) + np.sin(2 * np.pi * f * 1.006 * pt) for f in (130.8, 164.8, 196.0)) * np.minimum(1, pt / 0.8) * np.minimum(1, (P1 - P0 - pt) / 0.3) * 0.12
mcue(lpf(pad, 1800), P0, 1.0)
def mbox(m, g=0.3):
    n = n_of(0.9); t2 = tvec(n); f = hz(m) * (1 + 0.012 * np.sin(2 * np.pi * 5 * t2))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(2 * np.pi * 3.01 * np.cumsum(f) / SR)) * np.exp(-t2 / 0.35) * np.minimum(1, t2 / 0.002) * g
tune = [84, 79, 76, 72, 76, 79, 77]
for k, t2 in enumerate(np.arange(P0 + 0.6, P1 - 0.3, 0.62)):
    mcue(mbox(tune[k % len(tune)] - (k // len(tune))), t2, 0.9, 0.3 * (-1) ** k)

if FULL:
    # the vault: a low drone and a slow heavy pulse, cut dead on the crumb
    vt = tvec(n_of(T_CRUMB - T_VAULT))
    drone = (np.sin(2 * np.pi * 55 * vt) + 0.6 * np.sin(2 * np.pi * 82.4 * vt) + 0.3 * np.sin(2 * np.pi * 110.3 * vt)) * np.minimum(1, vt / 0.5) * 0.15
    mcue(lpf(drone, 600), T_VAULT, 1.0)
    for t2 in np.arange(T_VAULT + 0.4, T_CRUMB - 0.2, 60 / 70): mcue(thump(50, 0.6, 0.9), t2, 0.45)
    for t2, m2 in zip(np.arange(T_VAULT + 0.4, T_CRUMB - 0.3, 60 / 35), [57, 60, 59, 55, 57, 53]): mcue(pluck(hz(m2), 0.9, 0.5), t2, 0.6)
    # the crumb: a sad trombone-ish fall
    ct = tvec(n_of(1.1)); cf = np.interp(ct, [0, 0.3, 0.6, 1.1], [hz(58), hz(57), hz(56), hz(53)])
    mcue(lpf(np.sign(np.sin(2 * np.pi * np.cumsum(cf) / SR)) * np.exp(-ct / 0.6) * 0.25, 1400), T_CRUMB + 0.2, 1.0)
    # the twist: a dropout (nothing) from the flicker to Nan, then a warm slow piano in C
    def piano(f, d=1.6, g=0.5):
        n = n_of(d); t2 = tvec(n)
        return g * (np.sin(2 * np.pi * f * t2) + 0.4 * np.sin(4 * np.pi * f * t2) + 0.15 * np.sin(6 * np.pi * f * t2)) * np.exp(-t2 / 0.7) * np.minimum(1, t2 / 0.006)
    prog2 = [[48, 64, 67, 72], [53, 65, 69, 72], [55, 62, 67, 71], [48, 64, 67, 76]]
    for k, t2 in enumerate(np.arange(S(14) - 0.2, T_TURN - 0.4, 0.75)):
        ch = prog2[(k // 4) % 4]
        mcue(piano(hz(ch[0] - 12 if k % 4 == 0 else ch[1 + k % 3]), 1.6, 0.55 if k % 4 == 0 else 0.4), t2, 1.0, 0.2 * (-1) ** k)
    # the cliffhanger: a tense pulse that doubles, cut dead at black
    for k, t2 in enumerate(np.arange(T_TURN + 0.8, BLACK, 0.25)):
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
    gdb = np.interp(tvec(N), [0, T_TWIST - 0.2, T_TWIST + 0.3, T_TURN, T_TURN + 0.4, BLACK, BLACK + 0.001], [0, 0, -4, -4, 2, 2, -120])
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
