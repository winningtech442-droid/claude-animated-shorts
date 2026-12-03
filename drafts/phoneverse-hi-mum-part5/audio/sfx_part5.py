# Sound effects for "Cheers, Biscuit" Part 5, "Hi Mum, new number": same rules and generators as Parts 1-4, plus what this
# episode needs (burner typing, text pings, the counter ticking up, the tag's blink and its BEEP, the hold-to-send tone,
# a video-call ring and the decline, a glass crack on CANCELLED, the back door bang, a present thudding down, the kettle
# boiling and clicking off, a mince-pie crunch). Kitchen bed: room tone + birds outside; den: room tone.
# Placed on the voice timeline (out/timeline.json + out/words.json), mixed with the voice and the ducked music into
# out/final_mix.wav.
#
# Level rules (effects never louder than the voices): events are set relative to the voice ("big" -13 dB, "normal"
# -17 dB, "subtle" -22 dB), ambience beds sit 27 dB under it, and the whole stem drops 4 dB while anyone talks.
#   python sfx_part5.py        (after make_audio.py)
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
from sfx_phoneverse import whip, low_boom, room_tone, rustle, screen_taps, text_ping, typing, door_slam  # noqa: E402
from sfx_part2 import heartbeat, trackpad_click, pop, counter_tick  # noqa: E402

OUT = os.path.join(HERE, "out")
LEVEL = {"big": -13.0, "normal": -17.0, "subtle": -22.0}
BED_DB = -27.0
DUCK_DB = -4.0


# ================================================================ new generators (mono unless noted)
def crunch(r):
    """a bite of mince pie: a short crumbly crunch"""
    y = np.zeros(ns(0.35))
    for _ in range(18):
        k = ns(0.012)
        G._place_mono(y, bp(r.standard_normal(k), 900, 6000, 2) * np.exp(-np.arange(k) / SR / 0.004) * r.uniform(0.3, 0.9), r.uniform(0, 0.22))
    return fades(y, 0.001, 0.05)


def tag_blink(r):
    """the ankle tag's tiny blink tick"""
    t = tt(0.04); return fades(np.sin(TAU * 3200 * t) * np.exp(-t / 0.006) * 0.4, 0.0005, 0.01)


def tag_beep(r):
    """the tag's loud electronic BEEP-BEEP (cuts 'Cheers, Bisc-')"""
    y = np.zeros(ns(0.6))
    for tm in (0.0, 0.22):
        t = tt(0.16); G._place_mono(y, np.sign(np.sin(TAU * 2700 * t)) * 0.5 * fades(np.ones(len(t)), 0.003, 0.01), tm)
    return lp(y, 7000, 2)


def send_tone(d, r):
    """the hold-to-send bar filling: a soft rising tone"""
    n = ns(d); t = np.arange(n) / SR; f = 300 + 500 * (t / d) ** 1.5
    y = (np.sin(phase(f)) + 0.3 * np.sin(phase(2 * f))) * 0.4
    return fades(lp(y, 2500, 1), 0.05, 0.03)


def video_ring(r, dur=1.0):
    """an app video-call ringing out: soft two-note warble, generic"""
    y = np.zeros(ns(dur))
    for tm in (0.0, 0.5):
        t = tt(0.35)
        G._place_mono(y, (np.sin(TAU * 660 * t) + np.sin(TAU * 880 * t) * (t > 0.17)) * 0.3 * fades(np.ones(len(t)), 0.01, 0.04), tm)
    return y


def decline_blip(r):
    """the call declined: a falling two-note blip"""
    y = np.zeros(ns(0.4))
    for tm, f in ((0.0, 880.0), (0.12, 587.0)):
        t = tt(0.14); G._place_mono(y, np.sin(TAU * f * t) * np.exp(-t / 0.06) * 0.6, tm)
    return y


def glass_crack(r):
    """CANCELLED: a sharp crack with tinkly shards"""
    y = np.zeros(ns(0.8))
    t = tt(0.05); G._place_mono(y, bp(r.standard_normal(len(t)), 1500, 9000, 2) * np.exp(-t / 0.01), 0.0)
    for _ in range(14):
        G._place_mono(y, modal(0.25, [(r.uniform(3000, 7500), 0.3, 0.06)], r) * r.uniform(0.2, 0.6), r.uniform(0.02, 0.5))
    return fades(y, 0.0005, 0.1)


def thud(r):
    """a present dropped on the tiled floor"""
    t = tt(0.3); y = np.sin(phase(90 * (1 + 0.6 * np.exp(-t / 0.01)))) * np.exp(-t / 0.07)
    y[: ns(0.01)] += bp(r.standard_normal(ns(0.01)), 400, 3000, 2) * 0.5
    return fades(lp(y, 2500, 2), 0.0005, 0.05)


def kettle_click(r):
    """the kettle switching itself off"""
    t = tt(0.08); y = bp(r.standard_normal(len(t)), 1500, 6000, 2) * np.exp(-t / 0.008)
    t2 = tt(0.06); y[: len(t2)] += np.sin(TAU * 1100 * t2) * np.exp(-t2 / 0.01) * 0.4
    return fades(y, 0.0003, 0.02)


def kettle_boil(d, r):
    """a kettle coming to the boil: low rumble rising to a hiss"""
    n = ns(d); t = np.arange(n) / SR; k = (t / d) ** 2
    y = lp(r.standard_normal(n), 300, 2) * (0.6 + 0.4 * k) + bp(r.standard_normal(n), 2500, 7000, 2) * 0.5 * k
    return fades(y, 0.5, 0.02)


def kitchen_bed(d, r):
    """a bright kitchen: soft room tone and birds outside the window"""
    x = st(room_tone(d, r, False))
    b = G.bird_chirps(d, r, density=0.35)
    b = st(b) if b.ndim == 1 else b
    return x + 0.5 * lp_st(b)


def lp_st(x):
    return np.stack([lp(x[c], 6000, 1) for c in range(2)])


# ================================================================ cue list
def build_cues(tl, words):
    S = {r["id"]: r["start"] for r in tl}
    E = {r["id"]: r["end"] for r in tl}

    def word(lid, w, nth=0, end=False):
        hits = [(x["end"] if end else x["start"]) for x in words if x["line"] == lid and w.lower() in x["word"].lower()]
        if len(hits) <= nth:
            raise KeyError((lid, w, nth))
        return hits[nth]

    r = rng(2030)
    C = []

    def ev(t, name, fn, lvl="normal", p=0.0, room=None):
        C.append(dict(t=t, name=name, x=fn(), lvl=lvl, p=p, room=room, bed=False))

    def bed(t0, t1, name, fn, extra=0.0, room=None):
        C.append(dict(t=t0, name=name, x=fn(t1 - t0), lvl="bed", extra=extra, p=0.0, room=room, bed=True))

    # the same anchors as part5_scene.py / compose_part5.py
    T_BLACK = max(E["L23"], E["L23b"]) + 0.05
    T_P1 = S["L02"] - 1.05; T_P2 = S["L04"] - 1.15; T_P3 = S["L05"] - 1.25; T_P4 = S["L07"] - 1.25
    T_BANK = S["L07"] - 0.15; DIVE = E["L10"] + 0.1; T_DEN = S["L11"] - 0.45
    T_BEEP = E["L12"] - 0.08; T_BACK = S["L13"] - 0.45; T_CALL = E["L13"] + 0.1
    DECL0 = T_CALL + 1.05; INS5 = DECL0 + 0.65; CANCEL = E["L14"] + 0.05
    FWD0, FWD1 = S["L16"] - 0.15, S["L17"] - 0.65
    T_DOOR = S["L17"] - 0.35; T_DROP = S["L17"] + 0.45; T_CLICK = E["L18"] - 0.25; T_BITE = S["L19"] + 0.05
    # ---- beds
    bed(0.0, T_P1, "den: room tone (cold open)", lambda d: room_tone(d, r, False), extra=-2)
    bed(T_P1, DIVE + 0.5, "kitchen: room tone, birds outside", lambda d: kitchen_bed(d, r), extra=-1)
    bed(S["L06"] - 0.1, T_P4, "den: room tone (tablet)", lambda d: room_tone(d, r, False), extra=-4)
    bed(T_DEN - 0.1, T_BACK, "den: room tone", lambda d: room_tone(d, r, False), extra=-2)
    bed(T_BACK, T_BLACK, "kitchen: room tone, birds outside", lambda d: kitchen_bed(d, r), extra=-1)
    bed(T_DOOR + 1.0 - 6.0, T_CLICK, "the kettle coming to the boil", lambda d: kettle_boil(d, r), extra=2)
    # ---- beat 1: the hook (the burner)
    ev(0.0, "burner typing", lambda: typing(1.9, r, 9.0), "subtle")
    ev(1.95, "send (whoosh)", lambda: whip(r, 0.25), "subtle")
    for k in range(2): ev(2.3 + k, "tag blink", lambda: tag_blink(r), "subtle", room="warehouse")
    # ---- beats 2-4: the texts land; the counter ticks up
    for i, tp in enumerate((T_P1, T_P2, T_P3, T_P4)):
        ev(tp + 0.05, f"text ping {i + 1}", lambda: text_ping(r), "normal")
        if i: ev(tp + 0.3, f"counter tick up {i + 1}", lambda: counter_tick(r, heavy=(i == 3)), "subtle")
    ev(word("L05", "market"), "heartbeat on 'market'", lambda: heartbeat(r, 2), "subtle")
    ev(S["L06"] - 0.1, "cut to the den (swish)", lambda: whip(r, 0.2, bright=False), "subtle")
    ev(S["L06"] + 0.3, "scrolling her chats", lambda: screen_taps(2.0, r, 3.0), "subtle", room="warehouse")
    ev(T_BANK, "hold to send: the bar filling", lambda: send_tone(min(4.5, DIVE - T_BANK), r), "subtle")
    # ---- beat 5: Oi, camera; the dive; the den
    ev(DIVE, "dive: whoosh into the Mumsie bubble", lambda: whip(r, 1.0), "normal")
    ev(T_DEN + 0.2, "burner typing (den)", lambda: typing(1.6, r, 7.0), "subtle", room="warehouse")
    ev(T_BEEP, "his tag BEEPS over 'Bisc-'", lambda: tag_beep(r), "big", room="warehouse")
    # ---- beat 6: the check
    ev(T_BACK - 0.05, "hard cut back: frozen at 99% (low boom)", lambda: low_boom(r), "normal")
    ev(T_CALL - 0.12, "tap: video call", lambda: trackpad_click(r), "subtle")
    ev(T_CALL, "video call ringing", lambda: video_ring(r, 1.0), "normal")
    ev(DECL0 + 0.25, "the burner buzzes in his glove", lambda: rustle(0.35, r, 80.0, 0.4), "subtle", room="warehouse")
    ev(DECL0 + 0.35, "declined", lambda: decline_blip(r), "normal")
    ev(INS5 + 0.05, "text ping 5: camera's broken", lambda: text_ping(r), "normal")
    for wd in ("broken", "lost", "urgent"): ev(word("L14", wd), f"finger count: {wd}", lambda: pop(r), "subtle")
    ev(CANCEL + 0.05, "CANCELLED: glass crack", lambda: glass_crack(r), "big")
    # ---- beat 7: the fix
    ev(FWD0, "cut to the forward insert (swish)", lambda: whip(r, 0.2), "subtle")
    ev(FWD1 - 0.45, "sent to 7726", lambda: text_ping(r), "subtle")
    # ---- beat 8: too late
    ev(T_DOOR, "the back door bursts open", lambda: door_slam(r), "big")
    ev(T_DROP + 0.25, "the present thuds down", lambda: thud(r), "normal", p=-0.3)
    ev(T_CLICK, "the kettle clicks off", lambda: kettle_click(r), "normal", p=0.3)
    ev(T_BITE + 0.15, "a bite of mince pie", lambda: crunch(r), "subtle")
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
    mix = tp_limit(mix, -2.5)  # true peak stays under -1 dBTP after AAC (Jess's shout overshoots at -1.5)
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
