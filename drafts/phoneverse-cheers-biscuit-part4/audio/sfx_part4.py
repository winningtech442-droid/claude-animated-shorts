# Sound effects for "Cheers, Biscuit" Part 4, "Aeroplane Mode": same rules and generators as Parts 1-3, plus what this
# episode needs (a sleigh-bell hit on the hook, phones slapped on a counter, mugs, a scooter, the swipe, a generic
# Aeroplane Mode chime, two dull "nope" thunks, watch taps, settings toggles, a map-zoom dive, a bag tipped out, a
# mince-pie crunch, an emergency-call tone, a UK two-tone siren swelling in, and the knock on the hard cut).
# Placed on the voice timeline (out/timeline.json + out/words.json), mixed with the voice and the ducked music into
# out/final_mix.wav.
#
# Level rules (effects never louder than the voices): events are set relative to the voice ("big" -13 dB, "normal"
# -17 dB, "subtle" -22 dB), ambience beds sit 27 dB under it, and the whole stem drops 4 dB while anyone talks.
#   python sfx_part4.py        (after make_audio.py)
import json
import os
import sys

import numpy as np
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "templates", "audio"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "phoneverse-found-text", "audio"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "phoneverse-cheers-biscuit-part2", "audio"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "phoneverse-cheers-biscuit-part3", "audio"))
sys.path.insert(0, HERE)
from dsp import (SR, TAU, ns, tt, rng, dbg, lp, hp, bp, pan, st, place, fades, make_ir, convolve_st,  # noqa: E402
                 integrated, momentary, momentary_max, modal, read_wav, write_wav, phase)
import sfx_gen as G  # noqa: E402
from sfx_phoneverse import whip, low_boom, room_tone, street_bed, rustle, screen_taps  # noqa: E402
from sfx_part2 import heartbeat, trackpad_click, pop  # noqa: E402
from sfx_part3 import pigeons  # noqa: E402
from music_part4 import sleigh  # noqa: E402

OUT = os.path.join(HERE, "out")
LEVEL = {"big": -13.0, "normal": -17.0, "subtle": -22.0}
BED_DB = -27.0
DUCK_DB = -4.0


# ================================================================ new generators (mono unless noted)
def plane_chime(r):
    """Aeroplane Mode switching on: a soft two-note rising chime (generic, not any phone maker's sound)"""
    y = np.zeros(ns(0.6))
    for tm, f in ((0.0, 880.0), (0.09, 1318.5)):
        t = tt(0.45)
        G._place_mono(y, (np.sin(TAU * f * t) + 0.25 * np.sin(TAU * 2 * f * t)) * np.exp(-t / 0.12) * 0.6, tm)
    return fades(y, 0.002, 0.06)


def nope_thunk(r):
    """a swipe that does nothing: a dull, muted knock with a tiny low buzz"""
    t = tt(0.16)
    y = np.sin(phase(150 * (1 + 0.5 * np.exp(-t / 0.01)))) * np.exp(-t / 0.035)
    y += 0.25 * np.sign(np.sin(TAU * 95 * t)) * np.exp(-t / 0.05)
    return fades(lp(y, 900, 2), 0.001, 0.03)


def counter_slap(r, heavy=False):
    """a phone (or a mug) put down hard on a wooden counter"""
    t = tt(0.2)
    y = np.sin(phase(220 if heavy else 320)) * np.exp(-t / (0.05 if heavy else 0.03))
    y[: ns(0.012)] += bp(r.standard_normal(ns(0.012)), 900, 5000, 2) * 0.6
    return fades(lp(y, 3500, 1), 0.0005, 0.04)


def mug_clink(r):
    """two ceramic mugs touching"""
    return fades(modal(0.5, [(2350, 0.5, 0.25), (3620, 0.3, 0.15), (5100, 0.15, 0.06)], r), 0.0005, 0.05)


def scooter(d, r, pass_at=0.5):
    """a kid's scooter whizzing past: wheel roll on cobbles (gated rumble) + a rattle, with a pass-by swell (stereo)"""
    n = ns(d); t = np.arange(n) / SR
    roll = lp(r.standard_normal(n), 380, 2) * 1.3
    gate = 0.6 + 0.4 * np.sign(np.sin(TAU * 26 * t))
    rattle = bp(r.standard_normal(n), 2500, 6500, 2) * (np.sin(TAU * 13 * t) > 0.6) * 0.3
    env = np.exp(-((t - pass_at) / 0.28) ** 2)
    y = (roll * gate + rattle) * env
    out = np.zeros((2, n))
    pn = np.clip((t - pass_at) / 0.35, -1, 1)          # right to left across the frame
    out[0] = y * np.sqrt(0.5 * (1 + pn)); out[1] = y * np.sqrt(0.5 * (1 - pn))
    return out


def watch_tap(r):
    """a little haptic tick on the watch"""
    t = tt(0.05)
    return fades(np.sin(TAU * 1900 * t) * np.exp(-t / 0.012) * 0.6, 0.0005, 0.01)


def toggle_click(r):
    """a settings switch flipping"""
    y = np.zeros(ns(0.12))
    G._place_mono(y, bp(r.standard_normal(ns(0.01)), 2000, 8000, 2) * 0.7, 0.0)
    t = tt(0.06); G._place_mono(y, np.sin(TAU * 1450 * t) * np.exp(-t / 0.015) * 0.25, 0.01)
    return fades(y, 0.0005, 0.02)


def bag_tip(r):
    """the bag tipped out on the bench: fabric rustle, two phones sliding and clacking on wood"""
    y = np.zeros(ns(0.9))
    G._place_mono(y, bp(r.standard_normal(ns(0.5)), 300, 4000, 2) * np.hanning(ns(0.5)) * 0.4, 0.0)
    for tm in (0.35, 0.47):
        c = counter_slap(r); G._place_mono(y, c * 0.8, tm)
        s = bp(r.standard_normal(ns(0.18)), 1500, 6000, 2) * np.linspace(0.3, 0, ns(0.18)); G._place_mono(y, s, tm + 0.02)
    return fades(y, 0.01, 0.08)


def crunch(r):
    """a bite of mince pie: a short crumbly crunch"""
    y = np.zeros(ns(0.35))
    for _ in range(18):
        k = ns(0.012)
        G._place_mono(y, bp(r.standard_normal(k), 900, 6000, 2) * np.exp(-np.arange(k) / SR / 0.004) * r.uniform(0.3, 0.9), r.uniform(0, 0.22))
    return fades(y, 0.001, 0.05)


def call_tone(r, dur=1.4):
    """the emergency call connecting: the UK ring-back cadence (400+450 Hz, 0.4 on, 0.2 off, 0.4 on, 2 s off), softened"""
    y = np.zeros(ns(dur))
    for tm in (0.0, 0.6):
        t = tt(0.4)
        G._place_mono(y, (np.sin(TAU * 400 * t) + np.sin(TAU * 450 * t)) * 0.25 * fades(np.ones(len(t)), 0.01, 0.02), tm)
    return lp(y, 3000, 1)


def siren(d, r):
    """a UK police two-tone siren in the distance, swelling in: alternating ~ 600/800 Hz, about a second each, through
    a street (low-passed, a bit of reverb)"""
    n = ns(d); t = np.arange(n) / SR
    f = np.where((t % 1.2) < 0.6, 610.0, 810.0)
    y = np.sin(phase(f)) + 0.35 * np.sin(phase(2 * f)) + 0.15 * np.sin(phase(3 * f))
    y = lp(y, 2200, 2) * np.clip(t / d, 0, 1) ** 1.4
    return fades(y * 0.6, 0.2, 0.05)


def knock(r):
    """three hard knocks on a door"""
    y = np.zeros(ns(0.7))
    for tm in (0.0, 0.17, 0.34):
        t = tt(0.12)
        k = np.sin(phase(110 * (1 + 0.8 * np.exp(-t / 0.006)))) * np.exp(-t / 0.04)
        k[: ns(0.006)] += bp(r.standard_normal(ns(0.006)), 800, 4000, 2) * 0.9
        G._place_mono(y, k, tm)
    return fades(lp(y, 3000, 2), 0.0005, 0.05)


def market_bed(d, r):
    """a Christmas market crowd: the street bed, softened (no traffic up front), plus a few far-off sleigh-bell shakes"""
    x = street_bed(d, r)
    x = np.stack([lp(x[c], 3500, 1) for c in range(2)]) if x.ndim == 2 else lp(x, 3500, 1)
    x = st(x)
    for k in range(int(d / 2.3)):
        place(x, pan(sleigh(0.18, r), r.uniform(-0.7, 0.7)), r.uniform(0.2, d - 0.4))
    return x


# ================================================================ cue list
def build_cues(tl, words):
    S = {r["id"]: r["start"] for r in tl}
    E = {r["id"]: r["end"] for r in tl}

    def word(lid, w, nth=0, end=False):
        hits = [(x["end"] if end else x["start"]) for x in words if x["line"] == lid and w.lower() in x["word"].lower()]
        if len(hits) <= nth:
            raise KeyError((lid, w, nth))
        return hits[nth]

    r = rng(2029)
    C = []

    def ev(t, name, fn, lvl="normal", p=0.0, room=None):
        C.append(dict(t=t, name=name, x=fn(), lvl=lvl, p=p, room=room, bed=False))

    def bed(t0, t1, name, fn, extra=0.0, room=None):
        C.append(dict(t=t0, name=name, x=fn(t1 - t0), lvl="bed", extra=extra, p=0.0, room=room, bed=True))

    # the same anchors as part4_scene.py
    T_END = E["L27"] + 0.45
    T_DOWN = word("L02", "down"); T_MUG = word("L02", "hands", end=True)
    T_SCOOT = S["L03"] + 0.95; T_GIVE1 = S["L04"] + 0.9; T_SWEEP = S["L04"] + 1.45
    T_SWJ = S["L06"] - 1.0; T_PLANE = S["L06"] - 0.4; T_SWY1, T_SWY2 = S["L07"] - 1.15, S["L07"] - 0.55
    T_STUFF = E["L07"] + 0.15; T_WATCH = S["L08"] - 0.55; T_STOPDOT = S["L19"] - 0.35; T_SLAM = S["L19"] + 0.15
    DIVE = E["L22"] + 0.05; T_DEN = S["L23"] - 0.2; T_BACK = S["L25"] - 0.35; T_PAY = E["L26"] + 0.1
    T_BLUE = word("L27", "cheers", end=True); T_KNOCK = E["L27"]; T_FLY = S["L18"] + 0.15
    # ---- beds: the market (cut out in the den), the den's room tone
    bed(0.0, DIVE + 0.6, "Christmas market: crowd, far sleigh bells", lambda d: market_bed(d, r), extra=-1)
    bed(T_BACK - 0.05, T_PAY + 0.05, "market (the call)", lambda d: market_bed(d, r), extra=-2)
    bed(T_DEN - 0.1, T_BACK, "den: room tone", lambda d: room_tone(d, r, False), extra=-2)
    bed(T_PAY, T_END + 0.3, "den: room tone (payoff)", lambda d: room_tone(d, r, False), extra=-2)
    # ---- beat 1: the hook
    ev(word("L01", "swipe"), "sleigh-bell hit on 'swipe'", lambda: sleigh(1.0, r), "subtle")
    ev(1.0, "the thumb slides down the glass", lambda: screen_taps(0.5, r, 3.0), "subtle")
    # ---- beat 2: the stall
    ev(T_DOWN, "phones slapped on the counter", lambda: counter_slap(r), "normal", p=0.1)
    ev(T_DOWN + 0.07, "second phone", lambda: counter_slap(r), "subtle", p=0.15)
    ev(T_MUG + 0.25, "mugs lifted (clink)", lambda: mug_clink(r), "subtle")
    ev(T_SCOOT - 0.5, "the scooter whizzes past", lambda: scooter(1.0, r, 0.5), "normal")
    ev(T_GIVE1 - 0.1, "a mug handed over (clink)", lambda: mug_clink(r), "subtle", p=-0.1)
    ev(T_SWEEP - 0.05, "phones swept off the counter (slide whoosh)", lambda: rustle(0.45, r, 50.0, 0.9), "subtle", p=0.4)
    ev(S["L05"] + 0.3, "snap zoom on the empty counter", lambda: whip(r, 0.3), "subtle")
    # ---- beat 3: one swipe
    ev(T_SWJ, "swipe down on Jess's lock screen", lambda: screen_taps(0.35, r, 3.0), "subtle")
    ev(T_PLANE, "Aeroplane Mode chime", lambda: plane_chime(r), "normal")
    ev(T_PLANE + 0.12, "LAST SEEN counter appears (pop)", lambda: pop(r), "subtle")
    ev(T_SWY1 + 0.3, "swipe on You's phone: nothing (thunk)", lambda: nope_thunk(r), "normal")
    ev(T_SWY2 + 0.3, "again: nothing (thunk)", lambda: nope_thunk(r), "normal")
    ev(T_STUFF + 0.1, "both phones shoved in the bag", lambda: rustle(0.6, r, 35.0, 0.8), "subtle")
    # ---- beat 4: two dots
    ev(T_WATCH + 0.35, "watch tap", lambda: watch_tap(r), "subtle")
    ev(T_WATCH + 0.55, "watch tap", lambda: watch_tap(r), "subtle")
    ev(word("L09", "grey"), "heartbeat on 'grey'", lambda: heartbeat(r, 2), "subtle")
    # ---- beat 6: the fix (the settings inserts)
    ev(S["L16"] - 0.1, "cut to the settings insert (swish)", lambda: whip(r, 0.2), "subtle")
    ev(word("L16", "off", end=True) - 0.1, "Control Centre switched off", lambda: toggle_click(r), "normal")
    ev(word("L17", "lock", end=True) - 0.1, "Offline Device Lock switched on", lambda: toggle_click(r), "normal")
    ev(T_FLY, "pigeons scatter off the stall roof", lambda: pigeons(r), "normal")
    # ---- beat 7: don't go
    ev(T_STOPDOT, "her dot stops (watch tick)", lambda: watch_tap(r), "subtle")
    ev(T_SLAM, "Jess slams her mug down", lambda: counter_slap(r, heavy=True), "normal", p=0.2)
    ev(word("L19", "right"), "sleeves rolled up", lambda: rustle(0.5, r, 40.0, 0.7), "subtle")
    ev(S["L20"], "You grabs her arm", lambda: whip(r, 0.25, bright=False), "subtle", p=-0.2)
    # ---- beat 8: the dive and the den
    ev(DIVE, "dive: whoosh into the green dot", lambda: whip(r, 1.1), "normal")
    ev(DIVE + 0.6, "map zoom", lambda: whip(r, 0.6, bright=True), "subtle")
    ev(T_DEN + 0.4, "bag tipped out: two phones on the bench", lambda: bag_tip(r), "normal", room="warehouse")
    ev(S["L24"] - 0.25, "a bite of mince pie", lambda: crunch(r), "subtle", room="warehouse")
    # ---- beat 9: the call
    ev(T_BACK - 0.05, "hard cut back to the market (swish)", lambda: whip(r, 0.2), "subtle")
    ev(T_BACK + 0.05, "the emergency call connecting", lambda: call_tone(r, 1.2), "subtle")
    # ---- beat 10: the payoff
    ev(T_PAY - 0.05, "hard cut to the den (swish)", lambda: whip(r, 0.2, bright=False), "subtle")
    ev(T_BLUE - 0.9, "siren swelling in outside", lambda: siren(T_END - T_BLUE + 1.0, r), "normal")
    ev(T_KNOCK - 0.04, "three hard knocks: hard cut", lambda: knock(r), "big", room="warehouse")
    return C


def tp_limit(mix, ceiling_db=-1.5):
    """true-peak limiter: finds the 4x-oversampled peaks, holds the gain down 2 ms either side, releases over 60 ms"""
    from scipy.ndimage import maximum_filter1d
    up = resample_poly(mix, 4, 1, axis=1)
    pk = np.abs(up).max(0)
    pk = pk[: (len(pk) // 4) * 4].reshape(-1, 4).max(1)
    pk = np.pad(pk, (0, mix.shape[1] - len(pk)), mode="edge")
    need = maximum_filter1d(np.maximum(1.0, pk / dbg(ceiling_db)), size=2 * ns(0.002) + 1)
    g = np.ones_like(need)
    cur, rel = 1.0, 1.0 / ns(0.06)
    for i in range(len(need)):
        cur = max(cur, need[i]) if need[i] > cur else cur + (need[i] - cur) * rel
        g[i] = cur
    return mix / g[None, :]


# ================================================================ render + mix (same as Parts 1-3)
def main():
    tl = json.load(open(os.path.join(OUT, "timeline.json")))
    words = json.load(open(os.path.join(OUT, "words.json")))
    voice, _ = read_wav(os.path.join(OUT, "voice_track.wav"))
    music, _ = read_wav(os.path.join(OUT, "music_ducked.wav"))
    voice, music = st(voice), st(music)
    N = voice.shape[1]
    v_ref = integrated(voice)
    rooms = {"warehouse": make_ir(1.7, 32, hf=1.3)}
    sfx = np.zeros((2, N + ns(1.0)))
    log = []
    for c in build_cues(tl, words):
        x = c["x"]
        x = pan(x, c["p"]) if x.ndim == 1 else x
        if c["room"]:
            x = x + 0.35 * convolve_st(np.pad(x, ((0, 0), (0, ns(1.2)))).mean(0), rooms[c["room"]])[:, : x.shape[1]]
        if c["bed"]:
            g = v_ref + BED_DB + c.get("extra", 0.0) - integrated(x)
        else:
            g = v_ref + LEVEL[c["lvl"]] - momentary_max(np.pad(x, ((0, 0), (0, ns(0.5)))))
        place(sfx, x * dbg(g), c["t"])
        log.append((round(c["t"], 2), c["name"], c["lvl"]))
    sfx = sfx[:, :N]
    env = np.abs(voice.mean(0))
    win = ns(0.05)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    speech = (env > dbg(-45)).astype(float)
    a_, r_ = 1 / ns(0.05), 1 / ns(0.3)
    g = np.zeros(N)
    for i in range(1, N):
        g[i] = g[i - 1] + (speech[i] - g[i - 1]) * (a_ if speech[i] > g[i - 1] else r_)
    sfx *= dbg(DUCK_DB * g)[None, :]
    write_wav(os.path.join(OUT, "sfx_stem.wav"), sfx, bits=24)

    mix = voice + music[:, :N] + sfx
    mix *= dbg(-14.0 - integrated(mix))
    mix = tp_limit(mix, -1.5)  # true peak stays under -1 dBTP after encoding
    write_wav(os.path.join(OUT, "final_mix.wav"), mix, bits=24)

    mv, ms = momentary(voice), momentary(sfx)
    k = min(len(mv), len(ms))
    talking = mv[:k] > v_ref - 10
    diff = (mv[:k] - ms[:k])[talking]
    print(f"voice {v_ref:.1f} LUFS | effects stem {integrated(sfx):.1f} LUFS | music {integrated(music):.1f} LUFS | "
          f"final {integrated(mix):.1f} LUFS")
    print(f"while talking: effects are {np.median(diff):.1f} dB under the voice (median), "
          f"{np.percentile(diff, 5):.1f} dB at the closest 5% of moments")
    with open(os.path.join(OUT, "sfx_cues.txt"), "w") as f:
        for t, name, lvl in log:
            f.write(f"{t:7.2f}  {lvl:7s} {name}\n")
    print(f"{len(log)} cues -> out/sfx_cues.txt, out/sfx_stem.wav, out/final_mix.wav")


if __name__ == "__main__":
    main()
