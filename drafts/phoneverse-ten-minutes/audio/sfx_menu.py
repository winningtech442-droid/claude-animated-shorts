# Sound effects for the Phoneverse standalone "The Menu Trick" (5 Dec): same rules and generators as Parts 1-5, plus what
# this one needs (the leaflet sliding over the phone, pints plonked down, the tape-rewind whirr, the red lock-on ring, a
# ticket book flapping, the slow-motion boom, the voicemail beep, a pocket zip, lock-screen pings and settings taps).
# Pub bed: room tone + low crowd babble + the odd glass clink. Street bed: traffic and wind.
# Placed on the voice timeline (out/timeline.json + out/words.json), mixed with the voice and the ducked music into
# out/final_mix.wav.
#
# Level rules (effects never louder than the voices): events are set relative to the voice ("big" -13 dB, "normal"
# -17 dB, "subtle" -22 dB), ambience beds sit 27 dB under it, and the whole stem drops 4 dB while anyone talks.
#   python sfx_menu.py        (after make_audio.py)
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
from sfx_phoneverse import whip, low_boom, room_tone, rustle, screen_taps, text_ping, slap, street_bed  # noqa: E402
from sfx_part2 import heartbeat, trackpad_click, pop, counter_tick  # noqa: E402

OUT = os.path.join(HERE, "out")
LEVEL = {"big": -13.0, "normal": -17.0, "subtle": -22.0}
BED_DB = -27.0
DUCK_DB = -4.0


# ================================================================ new generators (mono unless noted)
def paper_slide(r, dur=0.6):
    """a flyer sliding across a wooden table: a soft papery hiss with a little drag texture"""
    n = ns(dur); t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 1800, 7000, 2) * (0.5 + 0.5 * np.sin(np.pi * t / dur))
    y += 0.4 * rustle(dur, r, 25.0, 0.7)[:n]
    return fades(y, 0.03, 0.12)


def pint_down(r):
    """a full pint glass plonked on a wooden table: low knock + a glassy ring"""
    t = tt(0.25); y = np.sin(phase(140 * (1 + 0.5 * np.exp(-t / 0.008)))) * np.exp(-t / 0.05)
    y[: ns(0.008)] += bp(r.standard_normal(ns(0.008)), 500, 4000, 2) * 0.6
    c = G.clink(r, 2400, 0.2, 0.6)
    c = c.mean(0) if c.ndim == 2 else c
    y[: min(len(y), len(c))] += 0.25 * c[: len(y)]
    return fades(lp(y, 6000, 2), 0.0005, 0.04)


def phone_down(r):
    """the phone set face up on the table: a light flat tap"""
    t = tt(0.12); y = bp(r.standard_normal(len(t)), 300, 2500, 2) * np.exp(-t / 0.012)
    return fades(y, 0.0003, 0.03)


def rewind(r, dur=0.9):
    """a tape rewinding: a fast squeaky chatter rising in pitch"""
    n = ns(dur); t = np.arange(n) / SR; f = 900 + 2600 * (t / dur) ** 0.7
    chat = np.sign(np.sin(phase(f / 18))) * 0.5 + 0.5
    y = (np.sin(phase(f)) * 0.3 + bp(r.standard_normal(n), 1500, 6000, 2) * 0.5) * (0.4 + 0.6 * chat)
    return fades(lp(y, 7000, 2), 0.05, 0.08)


def lock_on(r):
    """the thief's red ring locking onto the phone: two quick rising blips"""
    y = np.zeros(ns(0.35))
    for tm, f in ((0.0, 1200.0), (0.11, 1800.0)):
        t = tt(0.09); G._place_mono(y, np.sin(TAU * f * t) * np.exp(-t / 0.03) * 0.6, tm)
    return y


def ticket_flap(r):
    """a raffle ticket book flapped about: a few papery flutters"""
    return fades(rustle(0.7, r, 60.0, 1.2), 0.01, 0.1)


def voicemail_beep(r):
    """the generic voicemail tone"""
    t = tt(0.45); return fades(np.sin(TAU * 1000 * t) * 0.45, 0.005, 0.03)


def zip_up(r, dur=0.4):
    """a pocket zip pulled shut: a quick ratchety rasp"""
    n = ns(dur); t = np.arange(n) / SR; rate = 60 + 120 * t / dur
    teeth = (np.sin(phase(rate * np.ones(n))) > 0.6).astype(float)
    y = bp(r.standard_normal(n), 2000, 8000, 2) * (0.3 + 0.7 * teeth)
    return fades(y, 0.01, 0.05)


def pub_bed(d, r):
    """a busy Friday pub: room tone, a low crowd babble and the odd glass clink (stereo)"""
    x = st(room_tone(d, r, False))
    crowd = np.zeros(ns(d))
    for k in range(5):
        v = G.babble(d, r, base=r.uniform(105, 220), scale=r.uniform(0.9, 1.2))
        v = v.mean(0) if v.ndim == 2 else v
        crowd[: len(v)] += lp(v[: len(crowd)], 2600, 2) * r.uniform(0.15, 0.3)
    y = x + 0.8 * np.stack([crowd, np.roll(crowd, ns(0.013))])
    for tm in np.cumsum(r.uniform(1.5, 4.0, int(d / 1.5) + 2)):
        if tm < d - 0.3:
            c = G.clink(r, r.uniform(2000, 3500), 0.15, 0.7)
            place(y, pan(c, r.uniform(-0.7, 0.7)) * 0.15, tm)
    return y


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

    r = rng(2031)
    C = []

    def ev(t, name, fn, lvl="normal", p=0.0, room=None):
        C.append(dict(t=t, name=name, x=fn(), lvl=lvl, p=p, room=room, bed=False))

    def bed(t0, t1, name, fn, extra=0.0, room=None):
        C.append(dict(t=t0, name=name, x=fn(t1 - t0), lvl="bed", extra=extra, p=0.0, room=room, bed=True))

    # the same anchors as menu_scene.py / compose_menu.py
    T_REW = word("L04", "rewind")              # tape rewind into FRIDAY 6:42 PM
    T_SLOW0, T_SLOW1 = S["L12"] - 0.1, E["L12"] + 0.1
    T_REW2 = S["L19"] - 0.35                   # rewind again for fix 1
    T_OUT = S["L21"] - 0.25                    # cut outside to the streetlight
    T_IN = S["L25"] - 0.2                      # back in the pub
    END = E["L27"] + 0.5
    # ---- beds
    T_SN_END, T_FRZ = 2.0, 1.85                # cold open: the fake-out snatch on the street, then the smash cut to the pub
    bed(0.0, T_SN_END, "street: traffic (fake-out snatch)", lambda d: street_bed(d, r), extra=0)
    bed(T_SN_END, T_SLOW0, "pub: crowd, clinks", lambda d: pub_bed(d, r), extra=1)
    bed(T_SLOW0, T_SLOW1, "pub, slow motion: muffled", lambda d: lp_st(pub_bed(d, r)) * 0.5, extra=-6)
    bed(T_SLOW1, T_OUT, "pub: crowd, clinks", lambda d: pub_bed(d, r), extra=1)
    bed(T_OUT, T_IN, "street: traffic under a streetlight", lambda d: street_bed(d, r), extra=0)
    bed(T_IN, END, "pub: crowd, clinks", lambda d: pub_bed(d, r), extra=1)
    # ---- beat 1-2: the hook and the loss
    ev(0.12, "thief sprints up behind her: whoosh", lambda: whip(r, 0.4, bright=False), "normal", p=-0.4)
    ev(0.55, "the grab: slow-motion boom", lambda: low_boom(r), "big")
    ev(0.70, "the phone yanked free", lambda: whip(r, 0.3), "subtle", p=0.3)
    ev(T_FRZ, "freeze: red X stamped", lambda: low_boom(r), "big")
    ev(T_FRZ + 0.02, "freeze: stamp slap", lambda: slap(r), "normal")
    ev(T_SN_END - 0.07, "smash cut whoosh", lambda: whip(r, 0.22), "normal")
    ev(T_SN_END - 0.1, "the leaflet slides over the phone", lambda: paper_slide(r, 0.6), "normal")
    ev(S["L02"] - 0.08, "hand slaps the empty table", lambda: slap(r), "normal")
    ev(T_REW - 0.2, "tape rewind", lambda: rewind(r, 1.0), "normal")
    # ---- beat 3: FRIDAY 6:42 PM
    ev(S["L05"] - 0.25, "phone set down face up", lambda: phone_down(r), "subtle")
    ev(S["L06"] - 0.15, "pint 1 plonked down", lambda: pint_down(r), "normal", p=0.25)
    ev(S["L06"] + 0.12, "pint 2 plonked down", lambda: pint_down(r), "normal", p=0.15)
    # ---- beat 4-7: the thief's view, the steps
    ev(S["L07"] - 0.1, "red ring locks on", lambda: lock_on(r), "subtle")
    ev(S["L08"] - 0.05, "STEP 1 label", lambda: pop(r), "subtle")
    ev(word("L08", "hamper"), "the leaflet laid flat over the phone", lambda: paper_slide(r, 0.45), "normal", p=-0.1)
    ev(S["L09"] - 0.1, "snap zoom", lambda: whip(r, 0.3), "subtle")
    ev(S["L10"] - 0.05, "STEP 2 label", lambda: pop(r), "subtle")
    ev(S["L10"] + 0.2, "ticket book flapped about", lambda: ticket_flap(r), "subtle", p=0.2)
    ev(E["L11"] - 0.1, "STEP 3 label", lambda: pop(r), "subtle")
    # ---- beat 8: slow motion
    ev(T_SLOW0, "slow motion: low boom", lambda: low_boom(r), "normal")
    ev(word("L12", "back"), "the leaflet drags off the table (slow)", lambda: lp(paper_slide(r, 1.4), 2500, 2), "normal")
    # ---- beat 9: the loss lands
    ev(S["L14"] - 0.1, "patting every pocket", lambda: rustle(1.0, r, 40.0, 0.6), "subtle")
    ev(E["L15"] + 0.05, "voicemail beep", lambda: voicemail_beep(r), "subtle", p=-0.2)
    # ---- beat 10: follow ask
    ev(word("L17", "follow"), "the follow button pops", lambda: pop(r), "subtle")
    ev(word("L17", "follow") + 0.35, "tap: follow", lambda: trackpad_click(r), "subtle")
    # ---- beat 11: fix 1
    ev(T_REW2, "tape rewind to 6:42", lambda: rewind(r, 0.7), "subtle")
    ev(word("L19", "zipped"), "the pocket zipped up", lambda: zip_up(r), "normal")
    ev(word("L20", "lands"), "the leaflet lands on bare wood", lambda: paper_slide(r, 0.4), "subtle")
    # ---- beat 12: fix 2 (outside)
    ev(T_OUT, "cut outside (swish)", lambda: whip(r, 0.25, bright=False), "subtle")
    ev(S["L21"] + 0.05, "the stolen phone's lock screen pings", lambda: text_ping(r), "normal")
    ev(word("L23", "bank") - 0.2, "ping: Bank code 4821", lambda: text_ping(r), "normal")
    ev(S["L24"], "settings: scrolling", lambda: screen_taps(min(5.5, E["L24"] - S["L24"]), r, 3.0), "subtle")
    ev(word("L24", "unlocked"), "tap: When Unlocked", lambda: trackpad_click(r), "subtle")
    ev(word("L24", "screen", 1) if len([w for w in words if w["line"] == "L24" and "screen" in w["word"].lower()]) > 1
       else E["L24"] - 0.3, "tap: hide sensitive content", lambda: trackpad_click(r), "subtle")
    # ---- beat 13: payoff and the loop
    ev(T_IN, "back in the pub (swish)", lambda: whip(r, 0.2), "subtle")
    ev(S["L25"] + 0.3, "Dani flashes her setting", lambda: pop(r), "subtle")
    ev(S["L26"] - 0.35, "a new leaflet slides in", lambda: paper_slide(r, 0.5), "normal", p=0.2)
    ev(S["L26"] - 0.05, "both slap a hand on their pockets", lambda: slap(r), "normal", p=-0.2)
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
    mix = tp_limit(mix, -2.5)  # true peak stays under -1 dBTP after AAC (the shouted line overshoots at -1.5)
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
