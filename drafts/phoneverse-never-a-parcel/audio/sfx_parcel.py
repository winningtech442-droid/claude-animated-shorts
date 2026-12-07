# Sound effects for the Phoneverse standalone "Never a Parcel" (8 Dec). Same level rules, generators and mix as
# sfx_menu.py (imported from it); only the cue list is this video's: her front door banging open, the run and skid,
# the slow-motion boom and the phone tumbling, pings and buzzes, his send whoosh, the rewinds, typing, the shield
# cracking, the tea sip, the sender phones dying, the card flip, the parcel handed over next door.
# Beds follow the cuts between the doorstep (Sunday street, birds), the kitchen (fridge hum) and his box room (laptop fan).
#   python sfx_parcel.py        (after make_audio.py)
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx_menu as M  # noqa: E402
from sfx_menu import (ns, tt, rng, lp, hp, bp, st, fades, G, whip, low_boom, room_tone, screen_taps,  # noqa: E402
                      text_ping, slap, street_bed, trackpad_click, pop, paper_slide, phone_down, rewind)
from sfx_phoneverse import door_slam, pavement_step, cardboard, typing  # noqa: E402
from sfx_part2 import screen_crack, error_buzz, glitch  # noqa: E402

SLO0, SLO_T = 0.4, 1.4


def real(te):
    """scene time (slowed) -> clock time, the inverse of parcel_scene.eff()"""
    return te if te < SLO0 else SLO0 + (te - SLO0) / 0.35


def buzz(r, dur=0.6):
    """a phone buzzing on a worktop: a 170 Hz motor rattling the surface, two pulses"""
    t = tt(dur)
    y = np.sin(2 * np.pi * 170 * t) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 85 * t)))
    y = y + 0.3 * bp(r.standard_normal(len(t)), 300, 2500, 2)
    gate = ((t % 0.32) < 0.22).astype(float)
    return fades(lp(y * gate, 3000, 2), 0.01, 0.05)


def skid(r, dur=0.45):
    """trainers skidding on a tiled step"""
    t = tt(dur); k = t / dur
    y = bp(r.standard_normal(len(t)), 900, 4500, 2) * (1 - k) ** 1.5
    y += 0.4 * np.sin(2 * np.pi * (1400 - 600 * k) * t) * (1 - k) ** 2 * (r.random(len(t)) > 0.3)
    return fades(y, 0.005, 0.08)


def sip(r):
    """a slurp of tea"""
    t = tt(0.5); k = t / 0.5
    y = bp(r.standard_normal(len(t)), 600, 3500, 2) * np.exp(-((k - 0.35) / 0.2) ** 2)
    return fades(y, 0.02, 0.1)


def phone_die(r):
    """a phone powering off: a short falling blip"""
    t = tt(0.25)
    y = np.sin(2 * np.pi * (900 - 2400 * t) * t) * np.exp(-t / 0.08)
    return fades(y, 0.002, 0.04)


def kitchen_bed(d, r):
    """a quiet kitchen: room tone and a fridge hum"""
    x = st(room_tone(d, r, False)) * 0.7
    t = tt(d)
    hum = 0.12 * (np.sin(2 * np.pi * 50 * t) + 0.4 * np.sin(2 * np.pi * 100 * t)) + lp(r.standard_normal(len(t)), 200, 2) * 0.1
    return x + np.stack([hum, hum])


def box_bed(d, r):
    """a box room: room tone and a laptop fan"""
    x = st(room_tone(d, r, False)) * 0.6
    fan = lp(r.standard_normal(ns(d)), 500, 2) * 0.25
    return x + np.stack([fan, fan])


def door_bed(d, r):
    """a Sunday morning terrace: light traffic, birds"""
    x = street_bed(d, r) * 0.7
    b = G.bird_chirps(d, r, density=0.6)
    b = b.mean(0) if b.ndim == 2 else b
    b = np.pad(b, (0, max(0, ns(d) - len(b))))[: ns(d)] * 0.35
    return x + np.stack([b, np.roll(b, ns(0.007))])


def build_cues(tl, words):
    S = {r["id"]: r["start"] for r in tl}
    E = {r["id"]: r["end"] for r in tl}

    def word(lid, w, nth=0, end=False):
        k = lambda x: x["word"].lower().strip(".,!?'\"…–:")
        hits = [(x["end"] if end else x["start"]) for x in words if x["line"] == lid and k(x) == w]
        return hits[nth] if len(hits) > nth else (E[lid] if end else S[lid])

    r = rng(812)
    C = []

    def ev(t, name, fn, lvl="normal", p=0.0, room=None):
        C.append(dict(t=max(0.0, t), name=name, x=fn(), lvl=lvl, p=p, room=room, bed=False))

    def bed(t0, t1, name, fn, extra=0.0):
        C.append(dict(t=t0, name=name, x=fn(t1 - t0), lvl="bed", extra=extra, p=0.0, room=None, bed=True))

    # the same anchors as parcel_scene.py / compose_parcel.py
    T_CARD = word("L02", "card")
    T_REW = E["L03"] - 0.05
    T_SEND = word("L04", "phones") - 0.05
    T_BUZZ = S["L05"] - 0.45
    T_GRAB = word("L05", "that'll") - 0.05
    T_YSEND = S["L09"] - 0.25
    T_SHIELD = word("L09", "safe")
    T_BOOTS = word("L11", "boots") - 0.1
    T_BUY = word("L12b", "spent") - 0.1
    T_REW2 = S["L15"] - 0.2
    T_DARK0, T_DARK1 = S["L18"] + 0.3, E["L18"] + 0.1
    T_FLIP = word("L19b", "back") - 0.25
    T_HAND = S["L20"] + 1.7
    END = E["L21"] + 0.6
    # ---- beds, cut with the picture (the shot list in parcel_scene.py)
    cuts = [(0.0, "door"), (S["L04"] - 0.2, "box"), (T_BUZZ - 0.05, "kitchen"), (S["L07"] - 0.1, "box"), (S["L08"] - 0.25, "kitchen"),
            (S["L10"] - 0.1, "box"), (S["L11"] - 0.2, "kitchen"), (S["L12b"] - 0.15, "box"), (S["L13"] - 0.1, "kitchen"),
            (S["L16"] - 0.1, "box"), (S["L17"] - 0.1, "kitchen"), (S["L18"] - 0.1, "box"), (S["L19b"] - 0.15, "kitchen"),
            (S["L20"] - 0.2, "door")]
    fns = {"door": (lambda d: door_bed(d, r), 0), "box": (lambda d: box_bed(d, r), -3), "kitchen": (lambda d: kitchen_bed(d, r), -2)}
    for (t0, k), nxt in zip(cuts, cuts[1:] + [(END, None)]):
        bed(t0, nxt[0], k, fns[k][0], extra=fns[k][1])
    # ---- beat 1: the door, the run, the phone in the air
    ev(0.0, "her front door flung open", lambda: whip(r, 0.2), "normal")
    ev(0.14, "the door bangs the hall wall", lambda: door_slam(r), "big", p=0.2)
    for i, te in enumerate([0.06, 0.2, 0.33]):
        ev(te, f"running step {i + 1}", lambda: pavement_step(r, 1.0), "normal")
    ev(real(0.42), "she skids on the step", lambda: skid(r), "normal")
    ev(SLO0, "slow motion: low boom", lambda: low_boom(r), "big")
    ev(real(0.45), "the phone flies out of her hand", lambda: G.whoosh(0.9, r, peak=0.5), "normal", p=-0.2)
    ev(real(0.72) - 0.02, "she catches it", lambda: slap(r), "normal")
    ev(SLO_T, "back to speed: whip", lambda: whip(r, 0.3, bright=False), "subtle")
    ev(S["L01"] + 0.6, "the missed-delivery text pings", lambda: text_ping(r), "subtle")
    ev(T_CARD - 0.05, "the fee page: card digits filling", lambda: screen_taps(1.2, r, 9.0), "subtle")
    ev(T_REW - 0.15, "tape rewind to Sunday 9:14", lambda: rewind(r, 0.8), "normal")
    # ---- beat 2: his side, her side
    ev(S["L04"] + 0.1, "typing the blast", lambda: typing(T_SEND - S["L04"] - 0.2, r, 9.0), "subtle")
    ev(T_SEND, "send to 10,000", lambda: whip(r, 0.35), "normal")
    ev(T_SEND + 0.2, "a row of phones pinging", lambda: text_ping(r), "subtle", p=0.4)
    ev(T_BUZZ, "her phone buzzes on the worktop", lambda: buzz(r), "normal")
    ev(T_GRAB, "she grabs it", lambda: phone_down(r), "subtle")
    ev(S["L06"] - 0.05, "snap zoom to the text", lambda: whip(r, 0.25), "subtle")
    ev(S["L07"] + 0.2, "STEP 2 label", lambda: pop(r), "subtle")
    ev(S["L08"] - 0.2, "thumb types Y", lambda: screen_taps(0.3, r, 6.0), "subtle")
    ev(T_YSEND, "Y sent", lambda: whip(r, 0.2), "subtle")
    ev(T_YSEND + 0.35, "Y lands on his laptop", lambda: text_ping(r), "subtle", p=0.3)
    ev(T_SHIELD, "the shield cracks off the link", lambda: screen_crack(r), "normal")
    ev(S["L10"] + 0.1, "card details typing", lambda: typing(E["L10"] - S["L10"] - 0.2, r, 8.0), "subtle")
    ev(S["L10"] - 0.1, "STEP 3 label", lambda: pop(r), "subtle")
    # ---- the twist and the spend
    ev(T_BOOTS, "pan to the boots", lambda: whip(r, 0.3, bright=False), "subtle")
    ev(T_BOOTS + 0.35, "the boot box tapped", lambda: cardboard(r, 0.6), "subtle")
    ev(S["L12"] - 0.05, "the drop: low hit", lambda: low_boom(r), "normal")
    ev(S["L12b"] + 0.1, "a tea sip", lambda: sip(r), "subtle")
    ev(T_BUY, "click: Buy gift cards", lambda: trackpad_click(r), "normal")
    ev(T_BUY + 0.15, "card declined... no: approved", lambda: text_ping(r), "subtle")
    # ---- follow ask, rewind, the fixes
    ev(word("L13", "follow"), "the follow button pops", lambda: pop(r), "subtle")
    ev(word("L13", "follow") + 0.35, "tap: follow", lambda: trackpad_click(r), "subtle")
    ev(T_REW2 - 0.15, "rewind to 9:14", lambda: rewind(r, 0.7), "normal")
    ev(S["L15"] + 0.1, "1. label", lambda: pop(r), "subtle")
    ev(word("L15", "open"), "tap: the courier's app", lambda: trackpad_click(r), "subtle")
    ev(S["L16"] + 0.1, "refreshing the inbox", lambda: trackpad_click(r), "subtle")
    ev(S["L17"] + 0.1, "2. label", lambda: pop(r), "subtle")
    ev(word("L17", "hold"), "long press", lambda: screen_taps(0.3, r, 3.0), "subtle")
    ev(word("L17", "forward"), "tap: Forward", lambda: trackpad_click(r), "subtle")
    ev(word("L17", "six", end=True), "sent to 7726", lambda: whip(r, 0.2), "subtle")
    n = 6
    for i in range(n):
        ev(T_DARK0 + (T_DARK1 - T_DARK0 - 0.3) * i / (n - 1), f"sender phone {i + 1} dies", lambda: phone_die(r), "subtle",
           p=-0.5 + i * 0.2)
    ev(S["L19"] + 0.1, "jabbing a dead phone", lambda: screen_taps(1.1, r, 6.0), "subtle")
    ev(S["L19"] + 0.3, "error buzz", lambda: error_buzz(r), "subtle")
    ev(S["L19b"] + 0.05, "3. label", lambda: pop(r), "subtle")
    ev(T_FLIP, "she flips her card over", lambda: paper_slide(r, 0.25), "subtle")
    ev(word("L19b", "now"), "dialling", lambda: screen_taps(0.6, r, 8.0), "subtle")
    # ---- the real parcel, share
    ev(S["L20"] - 0.2, "cut outside", lambda: whip(r, 0.2, bright=False), "subtle")
    ev(T_HAND, "the parcel handed over next door", lambda: cardboard(r, 1.0), "normal", p=0.5)
    ev(S["L21"] - 0.05, "share label", lambda: pop(r), "subtle")
    ev(E["L21"] - 0.95, "crane down to the doormat", lambda: G.whoosh(0.8, r, peak=0.5), "subtle")
    return C


M.build_cues = build_cues
if __name__ == "__main__":
    M.main()
