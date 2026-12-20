"""music_bed.py: a synthesised music bed and a street ambience for the Phoneverse tests (no library, nothing downloaded).
  python3 music_bed.py <folder> <seconds>  -> <folder>/Music Bed.wav, <folder>/Street Bed.wav  (48 kHz stereo)
Music: 100 bpm, A minor (Am - F - C - G a bar each), soft kick on 1 and 3, a filtered off-beat hat, a low pad and bass.
"""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 48000
def lp(x, f): return sosfilt(butter(2, f / (SR / 2), "low", output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f / (SR / 2), "high", output="sos"), x)
def save(path, L, R):
    m = max(np.abs(L).max(), np.abs(R).max()) + 1e-9; s = np.stack([L, R], 1) / m * 0.8
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes()); w.close()
def saw(f, n, ph=0.0):
    t = np.arange(n) / SR; return 2 * ((t * f + ph) % 1.0) - 1
def music(sec):
    n = int(sec * SR); out = np.zeros(n); beat = 60 / 100; bar = beat * 4
    roots = [(55.0, [220.0, 261.63, 329.63]), (43.65, [174.61, 220.0, 261.63]), (65.41, [196.0, 261.63, 329.63]), (49.0, [196.0, 246.94, 293.66])]
    rng = np.random.default_rng(4); i = 0; t0 = 0.0
    while t0 < sec:
        root, chord = roots[i % 4]; a = int(t0 * SR); m = min(int(bar * SR), n - a)
        if m <= 0: break
        env = np.minimum(np.arange(m) / (0.08 * SR), 1) * np.minimum((m - np.arange(m)) / (0.08 * SR), 1)
        pad = sum(saw(f, m, rng.random()) + saw(f * 1.004, m, rng.random()) for f in chord) * 0.08
        bass = (np.sin(2 * np.pi * root * np.arange(m) / SR) * 0.5 + saw(root, m) * 0.15)
        # bass pulses in eighths
        puls = 0.55 + 0.45 * (np.cos(2 * np.pi * (np.arange(m) / SR) / (beat / 2)) * 0.5 + 0.5)
        out[a:a + m] += lp(pad, 1400) * env + lp(bass * puls, 300) * env
        for b in range(4):
            k = a + int(b * beat * SR)
            if b in (0, 2) and k < n:                       # kick
                L = min(int(0.3 * SR), n - k); tt = np.arange(L) / SR
                out[k:k + L] += np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 9) * 0.9
            h = k + int(beat / 2 * SR)
            if h < n:                                       # off-beat hat
                L = min(int(0.06 * SR), n - h); out[h:h + L] += hp(rng.standard_normal(L), 7000) * np.exp(-np.arange(L) / SR * 60) * 0.25
        t0 += bar; i += 1
    fade = np.minimum(np.minimum(np.arange(n) / (0.3 * SR), 1), (n - np.arange(n)) / (1.0 * SR)); out *= np.clip(fade, 0, 1)
    return out, np.roll(out, 240)
def street(sec):
    n = int(sec * SR); rng = np.random.default_rng(9); x = lp(np.cumsum(rng.standard_normal(n)) * 0.02, 500); x -= lp(x, 20)
    car = np.zeros(n)
    for c in (2.5, 9.0, 15.5, 24.0, 33.0, 41.0, 52.0, 63.0):        # distant cars passing
        if c * SR >= n: break
        L = int(4 * SR); a = int((c - 2) * SR); seg = lp(rng.standard_normal(L), 900) * np.sin(np.pi * np.arange(L) / L) ** 3 * 0.6
        car[a:a + L] += seg[: max(0, min(L, n - a))]
    s = x / (np.abs(x).max() + 1e-9) * 0.5 + car
    return s, np.roll(s, 900)
if __name__ == "__main__":
    od, sec = sys.argv[1], float(sys.argv[2]); os.makedirs(od, exist_ok=True)
    save(os.path.join(od, "Music Bed.wav"), *music(sec)); save(os.path.join(od, "Street Bed.wav"), *street(sec)); print("wrote music + street beds to", od)
