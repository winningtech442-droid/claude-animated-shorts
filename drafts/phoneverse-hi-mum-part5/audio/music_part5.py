# Part 5 "Hi Mum" (copied from Part 4): the series' F-minor garage theme, dressed for the Christmas market.
#   E_market   Part 1's B_snatch 2-step + sleigh bells (8ths, accented on the off-beat) + a glockenspiel answer phrase
#   F_cheeky   Part 1's C_journey + sleigh bells on the 2 and 4 only + a little glock tag (the fix and the den)
# Part 1's beds (A_hook, B_snatch, C_journey, D_sofa, stings) are rebuilt from music_garage.py if they're missing.
# Usage: python music_part5.py  -> out/E_market.wav, out/F_cheeky.wav (48 kHz stereo 24-bit)
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.join(HERE, "..", "..", "phoneverse-found-text", "audio")
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "templates", "audio"))
sys.path.insert(0, P1)
from dsp import SR, ns, rng, hp, bp, pan, place, integrated, dbg, write_wav  # noqa: E402
import instruments as I  # noqa: E402
import music_garage as G  # noqa: E402

OUT = os.path.join(HERE, "out")


def sleigh(vel, r):
    """one shake of sleigh bells: a cluster of tiny detuned metal pings over a noise burst"""
    n = ns(0.32)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(9):
        f = r.uniform(2400, 6800)
        d = r.uniform(0.0, 0.025)
        e = np.exp(-np.maximum(0, t - d) / r.uniform(0.05, 0.11)) * (t >= d)
        y += np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) * e * r.uniform(0.4, 1.0)
    nz = bp(r.standard_normal(n), 5000, 11000) * np.exp(-t / 0.04) * 0.6
    y = (y / 9 + nz) * vel
    return hp(y, 1800)


def bells_track(bars, pattern, seed):
    r = rng(seed)
    y = np.zeros((2, ns(bars * G.BAR) + ns(0.5)))
    for b in range(bars):
        for s in range(16):
            v = pattern(s)
            if v:
                place(y, pan(sleigh(v, r), r.uniform(-0.25, 0.25)), G.t_of(b, s) + r.uniform(-0.004, 0.004))
    return y


def glock_phrase(bars, phrase, seed):
    r = rng(seed)
    y = np.zeros((2, ns(bars * G.BAR) + ns(2.0)))
    for bar, step, midi, vel in phrase:
        place(y, pan(I.glock(I.m2f(midi), vel, r), 0.3), G.t_of(bar, step))
    return y


def fit(x, n):
    return x[:, :n] if x.shape[1] >= n else np.pad(x, ((0, 0), (0, n - x.shape[1])))


def main():
    os.makedirs(OUT, exist_ok=True)
    p1out = os.path.join(P1, "out")
    if not os.path.exists(os.path.join(p1out, "B_snatch.wav")):
        print("Part 1 beds missing: building them with music_garage.py")
        G.main()
    base_e = G.sec_snatch()
    base_f = G.sec_journey()
    n_e, n_f = base_e.shape[1], base_f.shape[1]
    bars_e = int(round(n_e / ns(G.BAR)))
    bars_f = int(round(n_f / ns(G.BAR)))
    # sleigh bells: steady 8ths, the swung off-beat 8ths a bit louder (the market "jingle")
    e_bells = bells_track(bars_e, lambda s: (0.9 if s % 4 == 2 else 0.55) if s % 2 == 0 else 0.0, 41)
    f_bells = bells_track(bars_f, lambda s: 0.7 if s in (4, 12) else 0.0, 42)
    # glock answers the organ stabs: F minor pentatonic, once every 2 bars (C6 Ab5 F5 / Eb6 C6 Bb5 ...)
    ph = []
    for b in range(1, bars_e, 2):
        ph += [(b, 10, 84, 0.55), (b, 12, 80, 0.5), (b, 14, 77, 0.6)] if (b // 2) % 2 == 0 else \
              [(b, 10, 87, 0.55), (b, 12, 84, 0.5), (b, 14, 82, 0.6)]
    e_glock = glock_phrase(bars_e, ph, 43)
    f_glock = glock_phrase(bars_f, [(b, 14, 89, 0.45) for b in range(3, bars_f, 4)], 44)
    beds = {
        "E_market": base_e + 0.55 * fit(e_bells, n_e) + 0.7 * fit(e_glock, n_e),
        "F_cheeky": base_f + 0.5 * fit(f_bells, n_f) + 0.6 * fit(f_glock, n_f),
    }
    for k, x in beds.items():
        x = x * dbg(-16.0 - integrated(x))
        x = x / max(1.0, np.max(np.abs(x)) / 0.89)
        write_wav(os.path.join(OUT, f"{k}.wav"), x, bits=24)
        print(f"{k:10s} {x.shape[1] / SR:6.2f} s  {integrated(x):6.1f} LUFS")


if __name__ == "__main__":
    main()
