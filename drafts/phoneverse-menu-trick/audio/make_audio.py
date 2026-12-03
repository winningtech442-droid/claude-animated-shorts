# Voices + rough mix for the Phoneverse standalone "The Menu Trick" (5 Dec). Same engine as Parts 1-5.
#
# What it does
#   1. Generates every line with Kokoro (British voices), one WAV per line, with per-line speed, pitch and effects.
#   2. Lays all lines on one timeline (gaps sized for the action; no dead space).
#   3. Writes per-character stems for lip sync, timeline.json, words.json, captions.srt.
#   4. Builds rough_mix.wav: voices + the scene music beds, ducked so the music never fights the voice.
#
# Run (studio venvs):
#   ../../phoneverse-found-text/audio/music_garage.py and music_menu.py   (music beds, once)
#   .venv_kokoro: python make_audio.py --refs        (Kokoro voice samples Chatterbox clones)
#   .venv_cb:     python chatterbox_lines.py
#   .venv_kokoro: python make_audio.py               (everything else + the mix)
#
# Kokoro text rules learned the hard way (checked with Kokoro's British phonemizer):
#   - Never write a word in CAPITALS: "UP" is read "U-P". Use lowercase + "!" and the stress mark [word](+2).
#   - Write numbers as words. Emotion comes from punctuation, speed, pitch, effects and Chatterbox for the big lines.
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "templates", "audio"))
from dsp import SR, ns, dbg, integrated, peq, write_wav, read_wav  # noqa: E402

KSR = 24000  # Kokoro output rate
OUT = os.path.join(HERE, "out")
SPEED = 1.12  # global pace (1.06 in the series; 1.12 keeps this one at 61-65 s) multiplier on top of each line's own speed

# ------------------------------------------------------------------ cast: Kokoro voice + default pitch (semitones)
CAST = {
    "YOU": dict(voice="bf_emma", pitch=0.0),
    "DANI": dict(voice="bf_lily", pitch=0.0),
    "RAFFLE": dict(voice="bm_lewis", pitch=0.0),
}

# ------------------------------------------------------------------ level presets (target loudness per line, LUFS)
LEVEL = {"normal": -16.0, "shout": -14.5, "aside": -18.5, "distant": -18.0, "phone": -16.0}

# ------------------------------------------------------------------ effect presets (ffmpeg filter chains)
FX = {
    None: "",
    "shout": "highpass=f=110,acompressor=threshold=0.08:ratio=5:attack=1:release=90:makeup=2,alimiter=limit=0.7:attack=1:release=40:level=false",
    "close": "highpass=f=70,lowpass=f=7000,acompressor=threshold=0.1:ratio=3:attack=10:release=150:makeup=1.5",
}

L = []


def line(id_, who, scene, text, tts, speed=1.0, pitch=0.0, level="normal", fx=None, gap=0.12, lips="ON", emotion="",
         bleep=None, alts=(), engine="kokoro", pauses=None, cut=None, drag=None):
    # pauses: {word: seconds} = a deliberate silence right after that word. engine="chatterbox": the take comes from
    # chatterbox_lines.py (out/chatterbox/<id>.wav). gap: seconds of air before the line (room for the action),
    # negative = talk over the previous line.
    L.append(dict(id=id_, who=who, scene=scene, text=text, tts=tts, speed=speed, pitch=pitch, level=level, fx=fx,
                  gap=gap, lips=lips, emotion=emotion, bleep=bleep, alts=list(alts), engine=engine, pauses=pauses or {}, cut=cut, drag=drag))


P1 = os.path.join(HERE, "..", "..", "phoneverse-found-text", "audio", "out")
PRE = 0.15  # the leaflet is already sliding on frame 1

VO = dict(lips="OFF")
THINK = dict(level="aside", fx="close", lips="OFF")

# Beat 1: cold open. Frame 1: phone between two pints, the leaflet slides over it
line("L01", "YOU", "pub", "They don't snatch it out your hand. They just lift it off the table.",
     "they don't snatch it out your hand. they just [lift](+2) it off the table.", speed=1.0, gap=0.0,
     pauses={"hand": 0.15}, emotion="voice-over, low and knowing: the hook", **VO)
# Beat 2: the loss, then rewind
line("L02", "YOU", "pub", "Wait. Where's my phone?", "wait. where's my [phone](+2)?", gap=0.16, pauses={"wait": 0.12},
     emotion="hand slaps the empty table, panic rising", engine="chatterbox")
line("L03", "YOU", "pub", "Gone. Before my next sip.", "gone. before my next [sip](+2).", speed=1.0, gap=0.14,
     pauses={"gone": 0.15}, emotion="to camera, deadpan, pint halfway up")
line("L04", "YOU", "pub", "Right. Rewind.", "right. rewind.", gap=0.12, pauses={"right": 0.09},
     emotion="points at the lens; tape-rewind whirr")
# Beat 3: why it's on the table (FRIDAY, 6:42 PM)
line("L05", "YOU", "pub", "Mum's meant to be texting about Sunday dinner.",
     "mum's meant to be texting about sunday [dinner](+2).", speed=1.06, gap=0.41, emotion="sets the phone face up by her pint, chatty")
line("L06", "DANI", "pub", "Your round, by the way.", "your round, by the [way](+2).", speed=1.05, gap=0.12,
     emotion="plonks two pints down, grinning")
# Beat 4: the thief's view
line("L07", "RAFFLE", "pub", "Face up. On the table. Easy.", "face up. on the table. [easy](+2).", speed=0.95, gap=0.23,
     pauses={"up": 0.09, "table": 0.09}, emotion="his thought, smug: red ring locks onto the phone", **THINK)
# Beat 5: step 1, cover it
line("L08", "RAFFLE", "pub", "Christmas raffle! Win a hamper!", "christmas raffle! win a [hamper](+2)!", speed=1.08, gap=0.27,
     emotion="all smiles, lays the leaflet flat over the phone")
# Beat 6: re-hook
line("L09", "YOU", "pub", "But that's not the clever bit.", "but that's not the [clever](+2) bit.", gap=0.12,
     emotion="voice-over over the snap zoom", **VO)
# Beat 7: step 2, make you look up
line("L10", "RAFFLE", "pub", "Only two quid! Go on, it's Christmas!", "only two quid! go on, it's [christmas](+2)!",
     speed=1.08, gap=0.12, emotion="waves a ticket book at eye level")
line("L11", "YOU", "pub", "No, you're alright, mate.", "no, you're alright, [mate](+2).", speed=1.0, gap=0.12,
     emotion="polite British no, a little wave")
# Beat 8: the twist (slow motion, music out)
line("L12", "YOU", "pub", "I said no. So he takes his leaflet back. With my phone stuck under it.",
     "I said no. so he takes his leaflet back. with my phone stuck [under](+2) it.", speed=0.97, gap=0.23,
     pauses={"no": 0.18, "back": 0.15}, emotion="voice-over, slow motion: his thumb pinches the phone under the paper", **VO)
# Beat 9: the loss lands
line("L13", "DANI", "pub", "Where's your phone?", "where's your [phone](+2)?", gap=0.23, emotion="looking round")
line("L14", "YOU", "pub", "It was right f***ing here!", "it was right fucking [here](+2)!", level="shout", fx="shout",
     gap=0.12, bleep="fucking", emotion="patting every pocket; one clean bleep")
line("L15", "DANI", "pub", "Straight to voicemail.", "straight to [voicemail](+2).", gap=0.16, emotion="phone to her ear")
line("L16", "YOU", "pub", "Oh, bloody hell.", "oh, bloody [hell](+2).", gap=0.12, emotion="slumps, deflated",
     engine="chatterbox")
# Beat 10: follow ask (after the twist, before the fix)
line("L17", "YOU", "pub", "Follow, so you know the next trick before they try it on you.",
     "follow, so you know the next trick before they try it on [you](+2).", speed=1.05, gap=0.23,
     emotion="turns to camera; the follow button pops and taps itself")
line("L18", "YOU", "pub", "Here's how to stop it.", "here's how to [stop](+2) it.", gap=0.12, emotion="leans in")
# Beat 11: fix 1
line("L19", "YOU", "pub", "One: phone off the table. Front pocket, zipped up.",
     "one. phone off the table. front pocket, [zipped](+2) up.", gap=0.32, pauses={"one": 0.12, "table": 0.12},
     emotion="rewind to 6:42; she zips the phone into her pocket")
line("L20", "YOU", "pub", "If anything lands on your phone, you pick it up. Not them.",
     "if anything lands on your phone, [you](+2) pick it up. not them.", speed=1.05, gap=0.14, pauses={"up": 0.12},
     emotion="the leaflet lands on bare wood; his smile drops")
# Beat 12: fix 2 (outside under a streetlight)
line("L21", "RAFFLE", "street", "\"Sunday dinner at two, love you.\" Aww.",
     "sunday dinner at two, love you... awww!", speed=0.95, gap=0.41, pauses={"you": 0.18},
     emotion="reading the lock screen of the phone he did get, mock-sweet", **THINK)
line("L22", "YOU", "street", "Two: stop your lock screen grassing on you.",
     "two. stop your lock screen [grassing](+2) on you.", gap=0.23, pauses={"two": 0.12}, emotion="to camera, teacher mode")
line("L23", "YOU", "street", "If previews are on, whoever's got your phone can read your texts. Bank codes too.",
     "if previews are on, whoever's got your phone can read your texts. bank codes [too](+2).", speed=1.06, gap=0.12,
     pauses={"texts": 0.12}, emotion="his lock screen lights up: Bank code 4821")
line("L24", "YOU", "street", "iPhone: Notifications, Show Previews, When Unlocked. Android: hide sensitive content on the lock screen.",
     "iPhone. notifications, show previews, when [unlocked](+2). android. hide sensitive content on the lock screen.",
     speed=1.1, gap=0.14, pauses={"iphone": 0.09, "unlocked": 0.18, "android": 0.09},
     emotion="over the settings inserts, tap by tap", **VO)
# Beat 13: payoff
line("L25", "DANI", "pub", "Done. Sorted.", "done. [sorted](+2).", gap=0.32, pauses={"done": 0.12},
     emotion="back in the pub, flashing her changed setting")
# You and Dani together: "No." short, then "Nooo" dragged (house rule). Two takes laid 0.15 s apart
line("L26", "DANI", "pub", "No. Nooo.", "no!", speed=0.9, gap=0.36, drag=("dup", 0.95),
     emotion="the Raffle Man is back with a new leaflet; both slap a hand on their pockets")
line("L26b", "YOU", "pub", "No. Nooo.", "no!", speed=0.9, gap=-5.0, drag=("dup", 0.95), emotion="in unison with Dani")
line("L27", "YOU", "pub", "Send this to the mate who always leaves their phone on the table.",
     "send this to the mate who always leaves their phone on the [table](+2).", gap=0.27,
     emotion="to camera; tilt down to the table, matching frame 1, for the loop")
END_HOLD = 0.35  # short: the last frame loops back to frame 1

# Kokoro samples Chatterbox clones (same text as Part 1 for You, so the cloned voice matches the series)
REFS = {
    "YOU": "right, so listen. I was walking down the high street the other day, minding my own business, and honestly, "
           "you will not believe what happened next. it was mad. proper mad.",
}

# music: (file, start (line, offset s), end (line, offset s) or None for a one-shot sting)
MUSIC = [
    ("A_hook", ("L01", -0.15), ("L02", -0.2)),           # muffled beat under the hook
    ("E_market", ("L02", -0.2), ("L12", -0.3)),          # festive pub; drops out for the slow motion
    ("F_cheeky", ("L13", -0.3), ("L21", -0.4)),          # the loss, the follow ask, fix 1
    ("sting_biscuit", ("L21", -0.6), None),              # dark low note: outside with the thief
    ("C_journey", ("L22", -0.3), ("L25", -0.4)),         # fix 2
    ("E_market", ("L25", -0.4), ("L27@table", 0.7)),     # back in the pub to the end
]


# ------------------------------------------------------------------ helpers
def ffmpeg_fx(x, sr, chain):
    if not chain or shutil.which("ffmpeg") is None:
        if chain:
            print("  (ffmpeg not found: effect skipped)")
        return x
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        import soundfile as sf
        sf.write(a, x, sr, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(sr), "-ac", "1", b], check=True)
        y, _ = sf.read(b, dtype="float64")
    return y


def pitch_chain(semitones, sr):
    if abs(semitones) < 1e-3:
        return ""
    k = 2 ** (semitones / 12)
    tempo = 1 / k  # asetrate shifts pitch and speed; atempo puts the duration back (timestamps stay valid)
    parts = []
    while tempo < 0.5:
        parts.append("atempo=0.5")
        tempo /= 0.5
    while tempo > 2.0:
        parts.append("atempo=2.0")
        tempo /= 2.0
    parts.append(f"atempo={tempo:.6f}")
    return f"asetrate={sr * k:.3f},aresample={sr}," + ",".join(parts)


def loudness(x48):
    y = x48 if len(x48) >= ns(0.8) else np.pad(x48, (0, ns(0.8) - len(x48)))
    v = integrated(y)
    if not np.isfinite(v) or v < -69:
        rms = np.sqrt(np.mean(x48 ** 2)) + 1e-12
        v = 20 * np.log10(rms) - 0.7
    return v


def bleep(x, sr, t0, t1, ref_rms):
    i0, i1 = max(0, int((t0 - 0.02) * sr)), min(len(x), int((t1 + 0.02) * sr))
    n = i1 - i0
    if n <= 0:
        return x
    t = np.arange(n) / sr
    tone = np.sin(2 * np.pi * 1000 * t) * ref_rms * 1.6
    f = min(n // 2, int(0.005 * sr))
    if f > 0:
        tone[:f] *= np.linspace(0, 1, f)
        tone[-f:] *= np.linspace(1, 0, f)
    y = x.copy()
    y[i0:i1] = tone
    return y


class MockPipeline:
    """stand-in for Kokoro: a buzzy tone per word at ~3.6 words/s with word timestamps (flow test only)"""

    class Tok:
        def __init__(self, text, a, b):
            self.text, self.start_ts, self.end_ts = text, a, b

    class Res:
        def __init__(self, audio, tokens):
            self.audio, self.tokens = audio, tokens

    def __call__(self, text, voice=None, speed=1.0):
        words = [w for w in text.replace("[", "").split() if w]
        per = 0.28 / speed
        toks, chunks, t = [], [], 0.0
        f0 = 140 + (hash(voice) % 120)
        for w in words:
            n = int(per * KSR)
            tt = np.arange(n) / KSR
            chunks.append(0.2 * np.sign(np.sin(2 * np.pi * f0 * tt)) * np.hanning(n))
            toks.append(self.Tok(w.strip(".,!?\"'()/").split("](")[0], t, t + per * 0.9))
            t += per
        yield self.Res(np.concatenate(chunks), toks)


def synth(pipe, text, voice, speed):
    audio, toks, off = [], [], 0.0
    for r in pipe(text, voice=voice, speed=speed):
        a = r.audio.detach().cpu().numpy() if hasattr(r.audio, "detach") else np.asarray(r.audio)
        for tk in (r.tokens or []):
            if tk.start_ts is not None and tk.end_ts is not None:
                toks.append(dict(text=tk.text, start=off + tk.start_ts, end=off + tk.end_ts))
        audio.append(a.astype(np.float64))
        off += len(a) / KSR
    return np.concatenate(audio) if audio else np.zeros(1), toks


def make_line(pipe, ln, tts=None):
    c = CAST[ln["who"]]
    cb = os.path.join(OUT, "chatterbox", f"{ln['id']}.wav")
    use_cb = ln["engine"] == "chatterbox" and tts is None and os.path.exists(cb)
    if use_cb:  # emotional take from chatterbox_lines.py (same voice, cloned from a Kokoro sample)
        import soundfile as sf
        x, sr = sf.read(cb, dtype="float64")
        x = resample_poly(x, KSR // 1000, sr // 1000) if sr != KSR else x
        toks = json.load(open(cb.replace(".wav", "_words.json")))["words"]
    else:
        x, toks = synth(pipe, tts or ln["tts"], c["voice"], ln["speed"] * SPEED)
    # trim Kokoro's leading/trailing silence (keep 40 ms), shift word times to match
    thr = 0.01 * np.max(np.abs(x))
    nz = np.flatnonzero(np.abs(x) > thr)
    a = max(0, nz[0] - int(0.04 * KSR)) if len(nz) else 0
    b = min(len(x), nz[-1] + int(0.06 * KSR)) if len(nz) else len(x)
    x = x[a:b]
    toks = [dict(t, start=max(0.0, t["start"] - a / KSR), end=max(0.0, t["end"] - a / KSR)) for t in toks]
    for word, secs in ln["pauses"].items():  # a deliberate silence right after `word`, later words shift with it
        k = next((i for i, t in enumerate(toks) if t["text"].lower().strip(".,!?") == word), None)
        if k is None:
            print(f"  WARNING {ln['id']}: pause word '{word}' not found")
            continue
        nxt = next((t["start"] for t in toks[k + 1:] if t["text"][:1].isalnum()), toks[k]["end"] + 0.1)
        cut = int(min(toks[k]["end"] + 0.12, (toks[k]["end"] + nxt) / 2 + 0.03) * KSR)
        f = int(0.01 * KSR)
        x = x.copy(); x[cut - f:cut] *= np.linspace(1, 0, f)
        x = np.concatenate([x[:cut], np.zeros(int(secs * KSR)), x[cut:]])
        toks = [dict(t, start=t["start"] + secs, end=t["end"] + secs) if i > k else t for i, t in enumerate(toks)]
    if ln.get("drag"):  # house rule: the repeated word's 2nd time is dragged. Stretch its vowel (pitch kept) to N s
        k, secs = ln["drag"]
        if k == "dup":  # the line is one word: say it, pause, then say the SAME take again, dragged (no joins to hear)
            gap = np.zeros(int(0.25 * KSR))
            w = toks[0]
            c0 = int(max(0.0, w["start"] - 0.02) * KSR)  # drop the breathy onset Whisper hears as "to"
            x = x[c0:]
            w = dict(w, start=w["start"] - c0 / KSR, end=w["end"] - c0 / KSR)
            x = np.concatenate([x, gap, x])
            off = (len(x) - (len(x) - len(gap)) // 2) / KSR
            toks = [w, dict(w, start=w["start"] + off, end=w["end"] + off)]
            k = 1
        t0 = toks[k]
        i0, i1 = int(t0["start"] * KSR), int(min(len(x) / KSR, t0["end"] + 0.05) * KSR)
        seg = x[i0:i1]
        fac = max(0.25, min(1.0, len(seg) / KSR / secs))
        parts, r = [], fac
        while r < 0.5:
            parts.append("atempo=0.5"); r /= 0.5
        parts.append(f"atempo={r:.4f}")
        y = ffmpeg_fx(seg, KSR, ",".join(parts))
        f = int(0.03 * KSR); y[-f:] *= np.linspace(1, 0, f)
        d = len(y) / KSR - len(seg) / KSR
        x = np.concatenate([x[:i0], y, x[i1:]])
        toks = [dict(t, end=t["end"] + d) if i == k else dict(t, start=t["start"] + d, end=t["end"] + d) if i > k else t
                for i, t in enumerate(toks)]
        toks[k]["text"] = "Nooo."
    if ln["bleep"]:
        hit = [t for t in toks if t["text"].lower().strip(".,!?") == ln["bleep"]]
        if hit:
            x = bleep(x, KSR, hit[0]["start"], hit[0]["end"], np.sqrt(np.mean(x ** 2)))
            hit[0]["text"] = "[bleep]"
        else:
            print(f"  WARNING {ln['id']}: word to bleep not found in timestamps, bleep it by hand")
    if ln.get("cut"):  # keep only the first part of a word, then nothing (a hard cut, the knock covers it)
        wd, frac = ln["cut"]
        hit = [i for i, t in enumerate(toks) if t["text"].lower().strip(".,!?") == wd]
        if hit:
            t0 = toks[hit[0]]
            at = t0["start"] + frac * (t0["end"] - t0["start"])
            n = int(at * KSR)
            f = int(0.004 * KSR)
            x = x[:n].copy(); x[-f:] *= np.linspace(1, 0.3, f)
            toks = toks[: hit[0] + 1]
            toks[-1] = dict(toks[-1], end=at)
        else:
            print(f"  WARNING {ln['id']}: cut word '{wd}' not found")
    extra = 0.0 if use_cb else ln["pitch"]  # the Kokoro pitch lift faked panic; Chatterbox has the real thing
    chain = ",".join(p for p in [pitch_chain(c["pitch"] + extra, KSR), FX[ln["fx"]]] if p)
    x = ffmpeg_fx(x, KSR, chain)
    from scipy.signal import butter, sosfiltfilt
    x = sosfiltfilt(butter(6, 10500, "lp", fs=KSR, output="sos"), x)  # no near-Nyquist fizz: it overshoots the true peak
    x48 = resample_poly(x, SR // 1000, KSR // 1000)
    x48 *= dbg(LEVEL[ln["level"]] - loudness(x48))
    return x48, toks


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


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="no Kokoro: beeps instead of voices (tests the flow)")
    ap.add_argument("--only", nargs="*", help="regenerate only these line ids (others are read back from out/lines)")
    ap.add_argument("--alts", action="store_true", help="also render the alternative takes to out/alts")
    ap.add_argument("--refs", action="store_true", help="only write the Kokoro voice samples Chatterbox clones")
    args = ap.parse_args()

    if args.mock:
        pipe = MockPipeline()
    else:
        from kokoro import KPipeline
        pipe = KPipeline(lang_code="b")  # British English

    for d in ("lines", "stems", "alts", "chatterbox"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    if args.refs:
        import soundfile as sf
        for who, txt in REFS.items():
            x, _ = synth(pipe, txt, CAST[who]["voice"], 1.0)
            sf.write(os.path.join(OUT, "chatterbox", f"ref_{who}.wav"), x / (np.max(np.abs(x)) + 1e-9) * 0.9, KSR)
            print(f"ref_{who}.wav {len(x) / KSR:.1f} s")
        return

    clips, words = {}, {}
    cache = os.path.join(OUT, "lines", "_words.json")
    old_words = json.load(open(cache)) if (args.only and os.path.exists(cache)) else {}
    for ln in L:
        path = os.path.join(OUT, "lines", f"{ln['id']}_{ln['who']}.wav")
        if args.only and ln["id"] not in args.only and os.path.exists(path):
            clips[ln["id"]] = read_wav(path)[0] if read_wav(path)[0].ndim == 1 else read_wav(path)[0].mean(0)
            words[ln["id"]] = old_words.get(ln["id"], [])
            continue
        print(f"{ln['id']} {ln['who']:8s} {ln['text']}")
        x, toks = make_line(pipe, ln)
        clips[ln["id"]], words[ln["id"]] = x, toks
        write_wav(path, x, bits=24)
        if args.alts:
            for k, alt in enumerate(ln["alts"]):
                y, _ = make_line(pipe, ln, tts=alt)
                write_wav(os.path.join(OUT, "alts", f"{ln['id']}_{chr(98 + k)}.wav"), y, bits=24)
    json.dump(words, open(cache, "w"), indent=1)

    # timeline
    t, prev_start, tl = 0.0, -1.0, []
    for ln in L:
        x = clips[ln["id"]]
        start = max(prev_start + 0.15, t + ln["gap"]) if tl else PRE
        # the line "ends" at its last spoken word: breath and effect tails overlap the next line (no dead air)
        spoken = [w for w in words[ln["id"]] if w["text"][:1].isalnum() or w["text"] == "[bleep]"]
        end = start + (min(len(x) / SR, spoken[-1]["end"] + 0.06) if spoken else len(x) / SR)
        tl.append(dict(id=ln["id"], who=ln["who"], scene=ln["scene"], start=round(start, 3), end=round(end, 3),
                       text=ln["text"], lips=ln["lips"], emotion=ln["emotion"]))
        prev_start, t = start, max(t, end)
    total = max(t, max(r["start"] for r in tl) + len(clips[L[-1]["id"]]) / SR) + END_HOLD
    N = ns(total)
    voice = np.zeros(N)
    stems = {w: np.zeros(N) for w in CAST}
    for ln, row in zip(L, tl):
        x = clips[ln["id"]]
        i = ns(row["start"])
        voice[i: i + len(x)] += x[: N - i]
        stems[ln["who"]][i: i + len(x)] += x[: N - i]
    write_wav(os.path.join(OUT, "voice_track.wav"), voice, bits=24)
    for w, s in stems.items():
        if np.any(s):
            write_wav(os.path.join(OUT, "stems", f"voice_{w}.wav"), s, bits=24)
            with open(os.path.join(OUT, "stems", f"voice_{w}_dialog.txt"), "w") as f:  # Rhubarb's optional dialog text
                f.write("\n".join(ln["text"].replace("f***ing ", "") for ln in L if ln["who"] == w))
    json.dump(tl, open(os.path.join(OUT, "timeline.json"), "w"), indent=1)
    allw = []
    for ln, row in zip(L, tl):
        for wd in words[ln["id"]]:
            allw.append(dict(line=ln["id"], who=ln["who"], word=wd["text"], start=round(row["start"] + wd["start"], 3),
                             end=round(row["start"] + wd["end"], 3)))
    json.dump(allw, open(os.path.join(OUT, "words.json"), "w"), indent=1)

    def ts(s):
        return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)) % 1000:03d}"

    with open(os.path.join(OUT, "captions.srt"), "w") as f:
        for k, row in enumerate(tl, 1):
            f.write(f"{k}\n{ts(row['start'])} --> {ts(row['end'])}\n{row['text']}\n\n")

    # music: segments looped/cropped between their anchors, stings one-shot, ducked under the voice
    starts = {r["id"]: r["start"] for r in tl}

    def at(a):
        lid, off = a
        if "@" in lid:
            lid, wd = lid.split("@")
            hit = [w for w in words[lid] if w["text"].lower().strip(".,!?") == wd]
            return starts[lid] + (hit[0]["start"] if hit else 0.0) + off
        return starts[lid] + off

    music = np.zeros((2, N))
    for name, a, b in MUSIC:
        p = os.path.join(OUT, f"{name}.wav") if os.path.exists(os.path.join(OUT, f"{name}.wav")) else os.path.join(P1, f"{name}.wav")
        x, _ = read_wav(p)
        x = x if x.ndim == 2 else np.stack([x, x])
        t0 = at(a)
        skip = ns(max(0.0, -t0))  # a sting that starts before 0 s: only its tail plays
        t0 = max(0.0, t0)
        if b is not None:
            need = ns(at(b) - t0)
            y = np.tile(x, int(np.ceil(need / x.shape[1])) + 1)[:, :need]
            f = min(ns(0.15), need // 2)
            g = ns(0.03) if name == "D_sofa" else f  # D_sofa stops dead: the tape-stop sting carries the slowdown
            y[:, :f] *= np.linspace(0, 1, f)[None, :]
            y[:, -g:] *= np.linspace(1, 0, g)[None, :]
        else:
            y = x[:, skip:]
        i = ns(t0)
        j = min(N, i + y.shape[1])
        music[:, i:j] += y[:, : j - i]
    # EQ space for the voice, then duck: -14 dB under speech, -8 dB in gaps, smooth
    music = np.stack([peq(music[c], 2200, -4.0, 0.7) for c in range(2)])
    env = np.abs(voice)
    win = ns(0.05)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    speech = (env > dbg(-45)).astype(float)
    att, rel = ns(0.06), ns(0.35)
    g = np.zeros(N)
    for i in range(1, N):  # one-pole attack/release on the "speech" gate
        c = 1 / att if speech[i] > g[i - 1] else 1 / rel
        g[i] = g[i - 1] + (speech[i] - g[i - 1]) * c
    duck_db = -8.0 + (-6.0) * g
    music *= dbg(duck_db)[None, :]
    mix = np.stack([voice, voice]) + music
    mix *= dbg(-14.0 - integrated(mix))
    mix = tp_limit(mix, -2.5)  # true peak stays under -1 dBTP after AAC (Jess's shout overshot by 1.3 dB at -1.5)
    write_wav(os.path.join(OUT, "music_ducked.wav"), music, bits=24)
    write_wav(os.path.join(OUT, "rough_mix.wav"), mix, bits=24)
    print(f"\nTotal {total:.1f} s | voice {integrated(np.stack([voice, voice])):.1f} LUFS | "
          f"music (ducked) {integrated(music):.1f} LUFS | mix {integrated(mix):.1f} LUFS")
    print("Wrote out/lines, out/stems, out/timeline.json, out/words.json, out/captions.srt, out/rough_mix.wav")


if __name__ == "__main__":
    main()
