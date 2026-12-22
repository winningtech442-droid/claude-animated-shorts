"""music_pluck.py: an original, fully synthesised music bed for Phoneverse (no samples, nothing downloaded, nothing to license).
Feel brief: warm, curious explainer bed. 81 bpm, C major, marimba-style plucks in eighths, soft sub bass,
light kick and shaker. Sparse intro (pluck + bass), full groove with a melody from bar 5.
  python3 music_pluck.py <out.wav> <seconds>   (48 kHz stereo)
"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
import os
BPM = float(os.environ.get('PLUCK_BPM', 81.0))
BEAT = 60 / BPM
E8 = BEAT / 2


def lp(x, f): return sosfilt(butter(2, f / (SR / 2), "low", output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f / (SR / 2), "high", output="sos"), x)
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def marimba(f, dur, vel):
    """Struck bar: fundamental + 4th harmonic + a short inharmonic click, fast decay."""
    n = int(dur * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 7)
         + 0.35 * np.sin(2 * np.pi * f * 3.99 * t) * np.exp(-t * 22)
         + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60))
    att = np.minimum(t / 0.002, 1)
    return s * att * vel


def pluck(f, dur, vel):
    """Soft nylon-ish pluck: two detuned partial stacks, low-passed by decay."""
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.6 * np.exp(-t * (4 + 3 * k)) for k in range(1, 6))
    return s * np.minimum(t / 0.004, 1) * vel


def add(buf, a, s):
    if a >= len(buf): return
    m = min(len(s), len(buf) - a); buf[a:a + m] += s[:m]


# C - Am - F - G (I vi IV V), one bar each, as MIDI chord tones
PROG = [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62])]
if os.environ.get('PLUCK_PROG') == 'wib':   # What If Britain bed: vi-IV-I-V, so it is not the Phoneverse tune
    PROG = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62])]
TR = int(os.environ.get('PLUCK_TRANSPOSE', 0)); PROG = [(r + TR, [n + TR for n in c]) for r, c in PROG]
# eighth-note arpeggio pattern over the chord (index into chord tones + octave)
ARP = [0, 1, 2, 1, 3, 2, 1, 2]
# original 2-bar melodies per chord pair (MIDI, None = rest), eighths
MEL = [
    [72, None, 76, 74, 72, None, 69, None,  69, None, 72, 71, 69, None, 67, None],
    [65, None, 69, 72, 71, None, 69, 67,    67, None, 71, None, 74, 72, 71, None],
]
if os.environ.get('PLUCK_PROG') == 'wib':
    MEL = [[69, None, 72, None, 76, 74, 72, None,  69, None, 65, 67, 69, None, None, None],
           [67, None, 72, 74, 76, None, 79, 76,    74, None, 71, None, 67, 69, 71, None]]
MEL = [[(n + TR) if n is not None else None for n in m] for m in MEL]


def music(sec):
    n = int(sec * SR); L = np.zeros(n); R = np.zeros(n)
    rng = np.random.default_rng(81)
    bar = BEAT * 4; nb = int(np.ceil(sec / bar)) + 1
    for b in range(nb):
        t0 = b * bar; root, ch = PROG[b % 4]; full = b >= 4
        tones = ch + [ch[0] + 12]
        # arpeggio marimba, panned slightly left
        for i, k in enumerate(ARP):
            a = int((t0 + i * E8) * SR); vel = (0.32 if i % 2 == 0 else 0.22) * (1.0 if full else 0.8)
            s = marimba(hz(tones[k] + 12), 0.9, vel * (0.9 + 0.2 * rng.random()))
            add(L, a, s * 0.62); add(R, a, s * 0.38)
        # sub bass on beats 1 and 3 (+ pickup on the "and" of 4 when full)
        for bt, v in [(0, 0.2), (2, 0.16)] + ([(3.5, 0.11)] if full else []):
            a = int((t0 + bt * BEAT) * SR); f = hz(root - 12 if root > 44 else root)
            d = int(BEAT * 1.6 * SR); t = np.arange(d) / SR
            s = (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.2) * np.minimum(t / 0.01, 1) * v
            add(L, a, s); add(R, a, s)
        if full:
            # soft kick on 1 and 3, shaker on every eighth (accent off-beats)
            for bt in (0, 2):
                a = int((t0 + bt * BEAT) * SR); d = int(0.28 * SR); t = np.arange(d) / SR
                s = np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-t * 35)) / SR) * np.exp(-t * 11) * 0.35
                add(L, a, s); add(R, a, s)
            for i in range(8):
                a = int((t0 + i * E8) * SR); d = int(0.07 * SR)
                s = hp(rng.standard_normal(d), 6000) * np.exp(-np.arange(d) / SR * 55) * (0.035 if i % 2 else 0.018)
                add(L, a, s * 0.4); add(R, a, s * 0.6)
            # melody pluck, panned slightly right, enters bar 5, pattern per bar pair
            mel = MEL[(b // 2) % 2]; half = (b % 2) * 8
            for i in range(8):
                m = mel[half + i]
                if m is None: continue
                a = int((t0 + i * E8) * SR); s = pluck(hz(m), 1.2, 0.42)
                add(L, a, s * 0.4); add(R, a, s * 0.6)
    # warm it: gentle low-pass, short slapback for width
    L = lp(L, 5200); R = lp(R, 5200)
    d = int(0.018 * SR); R[d:] += 0.25 * L[:-d]; L[d:] += 0.25 * R[:-d]
    fade = np.clip(np.minimum(np.arange(n) / (0.2 * SR), (n - np.arange(n)) / (1.5 * SR)), 0, 1)
    return L * fade, R * fade


def save(path, L, R):
    m = max(np.abs(L).max(), np.abs(R).max()) + 1e-9; s = np.stack([L, R], 1) / m * 0.85
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()


if __name__ == "__main__":
    save(sys.argv[1], *music(float(sys.argv[2]))); print("wrote", sys.argv[1])
