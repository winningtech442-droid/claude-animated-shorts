# Sound effects for the Phoneverse standalone "The Ten Minutes" (7 Dec). Same level rules, generators and mix as
# sfx_menu.py (imported from it); only the cue list is this video's: the e-bike snatch, the lock-screen pings, typing,
# the send whoosh, the fake page peeling, Remove / SOLD, the rewind, browser taps, the calls, the phone tossed in the tray.
# Beds follow the cuts between the street (traffic), the bedsit (quiet room, laptop hum) and the cafe (babble, espresso).
#   python sfx_tm.py        (after make_audio.py)
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_menu as M  # noqa: E402
from sfx_menu import (ns, tt, rng, lp, hp, bp, st, fades, phase, G, whip, low_boom, room_tone, rustle, screen_taps,  # noqa: E402
                      text_ping, slap, street_bed, trackpad_click, pop, paper_slide, phone_down, rewind, zip_up, SR)


def ebike(r, dur=1.4, doppler=True):
    """an e-bike tearing past: an electric motor whine with a pitch drop, tyre hiss on wet tarmac"""
    t = tt(dur); k = t / dur
    f = 620 * (1.25 - 0.5 * (1 / (1 + np.exp(-(k - 0.45) * 14)))) if doppler else 600 + 0 * t
    whine = np.sin(phase(f)) + 0.35 * np.sin(phase(2 * f)) + 0.15 * np.sin(phase(3.01 * f))
    env = np.exp(-((k - 0.45) / 0.22) ** 2)
    hiss = bp(r.standard_normal(len(t)), 1500, 7000, 2) * 0.8
    y = (0.35 * whine + hiss) * env
    return fades(y, 0.02, 0.15)


def keys(r, dur):
    """laptop typing: quick soft clicks"""
    y = np.zeros(ns(dur)); tm = 0.0
    while tm < dur - 0.05:
        c = bp(r.standard_normal(ns(0.02)), 1500, 6000, 2) * np.exp(-np.arange(ns(0.02)) / ns(0.004)) * r.uniform(0.5, 1.0)
        i = ns(tm); y[i: i + len(c)] += c[: len(y) - i]; tm += r.uniform(0.06, 0.16)
    return y


def bedsit_bed(d, r):
    """a quiet room: room tone and a faint laptop fan"""
    x = st(room_tone(d, r, False)) * 0.6
    fan = lp(r.standard_normal(ns(d)), 500, 2) * 0.25
    return x + np.stack([fan, fan])


def cafe_bed(d, r):
    """a small cafe: low chatter, the odd cup, a steam wand now and then"""
    x = st(room_tone(d, r, False))
    crowd = np.zeros(ns(d))
    for k in range(3):
        v = G.babble(d, r, base=r.uniform(120, 230), scale=r.uniform(0.9, 1.2))
        v = v.mean(0) if v.ndim == 2 else v
        crowd[: len(v)] += lp(v[: len(crowd)], 2400, 2) * r.uniform(0.12, 0.22)
    y = x + 0.6 * np.stack([crowd, np.roll(crowd, ns(0.011))])
    if d > 2.0:
        s_ = hp(r.standard_normal(ns(1.2)), 2500, 2) * 0.12; s_ = fades(s_, 0.2, 0.4)
        y[:, ns(0.6): ns(0.6) + len(s_)] += s_[: y.shape[1] - ns(0.6)]
    return y


def build_cues(tl, words):
    S = {r["id"]: r["start"] for r in tl}
    E = {r["id"]: r["end"] for r in tl}

    def word(lid, w, nth=0, end=False):
        hits = [(x["end"] if end else x["start"]) for x in words if x["line"] == lid and w.lower() in x["word"].lower()]
        return hits[nth] if len(hits) > nth else (E[lid] if end else S[lid])

    r = rng(2107)
    C = []

    def ev(t, name, fn, lvl="normal", p=0.0, room=None):
        C.append(dict(t=t, name=name, x=fn(), lvl=lvl, p=p, room=room, bed=False))

    def bed(t0, t1, name, fn, extra=0.0):
        C.append(dict(t=t0, name=name, x=fn(t1 - t0), lvl="bed", extra=extra, p=0.0, room=None, bed=True))

    # the same anchors as tm_scene.py / compose_tm.py
    SLO0, SLO_T = 0.4, 1.4
    T_REW = S["L12"] + 0.2
    T_TAP_SEND = word("L06", "found") - 0.05
    T_PEEL = word("L08", "that") - 0.15
    T_SOLD = word("L09", "sold") - 0.15
    T_LOST = S["L15"] - 0.35
    T_TOSS = word("L17b", "opened") - 0.1
    T_BIKE2 = S["L19"] + 0.5
    END = E["L19"] + 0.6
    # ---- beds, cut with the picture
    cuts = [(0.0, "street"), (S["L05"] - 0.05, "bedsit"), (S["L07"] - 0.1, "cafe"), (S["L08"] - 0.1, "bedsit"), (S["L10"] - 0.1, "cafe"),
            (T_REW, "street"), (S["L15"] - 0.1, "bedsit"), (S["L16"] - 0.1, "cafe"), (S["L16b"] - 0.1, "bedsit"), (S["L17"] - 0.1, "cafe"),
            (S["L17b"] - 0.1, "bedsit"), (S["L18"] - 0.1, "street")]
    fns = {"street": (lambda d: street_bed(d, r), 0), "bedsit": (lambda d: bedsit_bed(d, r), -3), "cafe": (lambda d: cafe_bed(d, r), 0)}
    for (t0, k), nxt in zip(cuts, cuts[1:] + [(END, None)]):
        bed(t0, nxt[0], k, fns[k][0], extra=fns[k][1])
    # ---- beat 1: the snatch
    ev(0.0, "the e-bike tears up the pavement edge", lambda: ebike(r, 1.6), "big", p=-0.5)
    ev(SLO0, "slow motion: low boom", lambda: low_boom(r), "big")
    ev(0.66, "the phone ripped out of her hand", lambda: whip(r, 0.35), "normal", p=0.3)
    ev(SLO_T - 0.05, "whip-pan after the bike", lambda: whip(r, 0.3, bright=False), "normal")
    ev(SLO_T, "the bike speeds off (motor)", lambda: ebike(r, 1.8), "normal", p=0.4)
    ev(word("L02", "bank") - 0.05, "lock screen ping: Bank", lambda: text_ping(r), "subtle")
    ev(word("L02", "email") - 0.05, "ping: Mail", lambda: text_ping(r), "subtle")
    ev(word("L02", "photos") - 0.05, "ping: Messages", lambda: text_ping(r), "subtle")
    ev(S["L03"] - 0.1, "STEP 1 label", lambda: pop(r), "subtle")
    ev(S["L03"], "riding: motor under the line", lambda: lp(ebike(r, 2.4, doppler=False), 2500, 2), "subtle", p=0.2)
    ev(S["L04"] + 0.1, "her boots: three running steps", lambda: screen_taps(0.9, r, 4.0), "subtle")
    # ---- beats 3-5: the den, the fake text, the twist
    ev(S["L05"] - 0.05, "snap zoom", lambda: whip(r, 0.25), "subtle")
    ev(S["L05"] + 0.1, "typing the fake text", lambda: keys(r, T_TAP_SEND - S["L05"] - 0.2), "subtle")
    ev(T_TAP_SEND, "send", lambda: whip(r, 0.3), "normal")
    ev(S["L06"] + 0.6, "STEP 2 label", lambda: pop(r), "subtle")
    ev(S["L07"] - 0.35, "the found text arrives", lambda: text_ping(r), "normal")
    ev(word("L07", "thank"), "typing her password", lambda: screen_taps(0.9, r, 6.0), "subtle")
    ev(T_PEEL, "the fake page peels away", lambda: paper_slide(r, 0.5), "normal")
    ev(T_PEEL + 0.05, "the peel: low hit", lambda: low_boom(r), "normal")
    ev(S["L09"] - 0.1, "STEP 3 label", lambda: pop(r), "subtle")
    ev(word("L09", "gone") - 0.1, "click: Remove", lambda: trackpad_click(r), "normal")
    ev(T_SOLD, "SOLD stamp", lambda: slap(r), "normal")
    # ---- follow ask, rewind, fix 1
    ev(word("L11", "follow"), "the follow button pops", lambda: pop(r), "subtle")
    ev(word("L11", "follow") + 0.35, "tap: follow", lambda: trackpad_click(r), "subtle")
    ev(T_REW - 0.15, "tape rewind to the pavement", lambda: rewind(r, 0.8), "normal")
    ev(word("L13", "eye-cloud"), "typing the address", lambda: screen_taps(1.4, r, 7.0), "subtle")
    ev(word("L13", "lost"), "tap: Mark As Lost", lambda: trackpad_click(r), "subtle")
    ev(word("L13", "needed"), "tap: Activate", lambda: trackpad_click(r), "subtle")
    ev(word("L14", "dot"), "typing the address", lambda: screen_taps(1.0, r, 7.0), "subtle")
    ev(word("L14", "mark"), "tap: Mark as lost", lambda: trackpad_click(r), "subtle")
    ev(T_LOST, "her phone on his desk locks", lambda: low_boom(r), "normal")
    # ---- fix 2, the found-text rule, the toss, report, share
    ev(word("L16", "call"), "dialling the bank", lambda: screen_taps(0.6, r, 8.0), "subtle")
    ev(word("L16", "network"), "dialling the network", lambda: screen_taps(0.5, r, 8.0), "subtle")
    ev(S["L16b"] + 0.1, "jabbing a dead phone", lambda: screen_taps(1.6, r, 5.0), "subtle")
    ev(word("L17", "him"), "red cross stamped on the text", lambda: slap(r), "normal")
    ev(T_TOSS, "her phone clatters into the tray", lambda: phone_down(r), "normal")
    ev(T_TOSS + 0.08, "clatter 2", lambda: phone_down(r), "subtle")
    ev(S["L18"] - 0.1, "out of the cafe door", lambda: whip(r, 0.2, bright=False), "subtle")
    ev(T_BIKE2 - 0.6, "another bike rips past behind her", lambda: ebike(r, 1.3), "normal", p=-0.6)
    ev(S["L19"] - 0.05, "share label", lambda: pop(r), "subtle")
    return C


M.build_cues = build_cues
if __name__ == "__main__":
    M.main()
