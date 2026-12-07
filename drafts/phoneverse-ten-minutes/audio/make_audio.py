# Voices + rough mix for the Phoneverse trust video "The Ten Minutes" (7 Dec). Same engine as The Menu Trick.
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
    "RIDER": dict(voice="bm_daniel", pitch=-0.5),  # not bm_lewis: that voiced the 6 Dec Texter
}

# ------------------------------------------------------------------ level presets (target loudness per line, LUFS)
LEVEL = {"normal": -16.0, "shout": -14.5, "aside": -18.5, "distant": -18.0, "phone": -16.0}

# ------------------------------------------------------------------ effect presets (ffmpeg filter chains)
FX = {
    None: "",
    "shout": "highpass=f=110,acompressor=threshold=0.08:ratio=5:attack=1:release=90:makeup=2,alimiter=limit=0.7:attack=1:release=40:level=false",
    "close": "highpass=f=70,lowpass=f=7000,acompressor=threshold=0.1:ratio=3:attack=10:release=150:makeup=1.5",
    "helmet": "highpass=f=160,lowpass=f=5200,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=1.5",
}

L = []


def line(id_, who, scene, text, tts, speed=1.0, pitch=0.0, level="normal", fx=None, gap=0.12, lips="ON", emotion="",
         bleep=None, alts=(), engine="kokoro", pauses=None, cut=None, drag=None):
    L.append(dict(id=id_, who=who, scene=scene, text=text, tts=tts, speed=speed, pitch=pitch, level=level, fx=fx,
                  gap=gap, lips=lips, emotion=emotion, bleep=bleep, alts=list(alts), engine=engine, pauses=pauses or {}, cut=cut, drag=drag))


P1 = os.path.join(HERE, "..", "..", "phoneverse-found-text", "audio", "out")
PRE = 0.1  # v8: the bike is already tearing through frame 1

VO = dict(lips="OFF")

# "The Ten Minutes" (Mon 7 Dec). Script: Claude Doc 2a793234-c076-4c97-84d3-7f28b4a2740e. Scenes: street, cafe, bedsit.
# Beat 1: v8 cold open: the bike snatch
line("L01", "YOU", "street", "Your phone's gone. The next ten minutes decide what else goes.",
     "your phone's gone. the next ten minutes decide what else [goes](+2).", speed=1.0, gap=0.0,
     pauses={"gone": 0.14}, emotion="voice-over: the e-bike rips the phone from her hand, whip-pan after it", **VO)
line("L02", "YOU", "street", "My bank. My email. My photos.", "my bank. my email. my [photos](+2).", speed=1.05, gap=0.12,
     pauses={"bank": 0.08, "email": 0.08}, emotion="voice-over: her lock screen lights up in his glove", **VO)
# Beat 2: the thief's side
line("L03", "RIDER", "street", "The phone's nothing. What's on it is the prize.",
     "the phone's nothing. what's [on](+2) it is the prize.", speed=1.0, gap=0.12, fx="helmet",
     emotion="riding, smug, weaving between buses. STEP 1: GRAB IT")
line("L04", "YOU", "street", "Oi! Oi! I'm not running in these boots.", "oi! oi! ...I'm not running in these [boots](+2).",
     speed=1.05, gap=0.14, pauses={"oi": 0.1}, emotion="chases three steps, stops, hands on knees", engine="chatterbox")
# Beat 3: re-hook at ~10 s
line("L05", "YOU", "bedsit", "But that's not the clever bit.", "but that's not the [clever](+2) bit.", gap=0.12,
     emotion="voice-over: snap zoom on the Rider's laptop, typing the fake 'found' text", **VO)
line("L06", "RIDER", "bedsit", "She wants it back. So I'll tell her I found it.",
     "she wants it back. so I'll tell her I [found](+2) it.", speed=1.0, gap=0.12, pauses={"back": 0.1},
     emotion="hits send, grinning. STEP 2: SAY IT'S FOUND")
# Beat 4: she falls for it
line("L07", "YOU", "cafe", "It's been found! Oh, thank god.", "it's been found! oh, thank [god](+2).", speed=1.05, gap=0.2,
     pauses={"found": 0.12}, emotion="cafe counter, the barista's borrowed phone, typing her password", engine="chatterbox")
# Beat 5: the twist (music cuts out)
line("L08", "YOU", "cafe", "Apple never texts you to say your phone's been found. That page wanted my password.",
     "apple never texts you to say your phone's been found. that page wanted my [password](+2).", speed=1.0, gap=0.2,
     pauses={"found": 0.18}, emotion="voice-over: the fake page peels away, the Rider's grin behind it", **VO)
line("L09", "RIDER", "bedsit", "Off her account. Lock's gone. Sold.", "off her account. lock's gone. [sold](+2).",
     speed=0.95, gap=0.14, pauses={"account": 0.12, "gone": 0.12}, emotion="taps Remove; padlock springs open; SOLD tag. STEP 3")
line("L10", "YOU", "cafe", "You are joking.", "you are [joking](+2).", gap=0.16, emotion="flat, the barista wincing",
     engine="chatterbox")
# Beat 6: follow ask (after the twist, before the fix)
line("L11", "YOU", "cafe", "Follow, so you know the next trick before they try it on you.",
     "follow, so you know the next trick before they try it on [you](+2).", speed=1.05, gap=0.2,
     emotion="turns to camera; the follow button pops and taps itself")
line("L12", "YOU", "cafe", "Here's your ten minutes. Clock's running.", "here's your ten minutes. clock's [running](+2).", gap=0.12, pauses={"minutes": 0.1},
     emotion="leans in; rewind to the pavement, MINUTE 1")
# Beat 7: fix 1, Lost Mode
line("L13", "YOU", "street", "Minute one: borrow a phone. iCloud dot com slash find. Lost Mode. No code needed.",
     "minute one. borrow a phone. eye-cloud dot com, slash find. lost mode. no code [needed](+2).", speed=1.08, gap=0.3,
     pauses={"one": 0.1, "phone": 0.1, "find": 0.1, "mode": 0.08}, emotion="over the browser inserts, tap by tap", **VO)
line("L14", "YOU", "street", "Android: android dot com slash find, then Mark as lost.",
     "android. android dot com, slash find. then mark as [lost](+2).", speed=1.08, gap=0.14,
     pauses={"android": 0.08, "find": 0.08}, emotion="over the Find Hub inserts", **VO)
line("L15", "RIDER", "bedsit", "Locked? And her Apple Pay's off?", "locked? and her apple pay's [off](+2)?", speed=1.0,
     gap=0.2, pauses={"locked": 0.12}, emotion="the stolen phone goes to the Lost Mode screen; his face drops")
# Beat 8: fix 2, bank then network
line("L16", "YOU", "cafe", "Minute two: call your bank to freeze your cards. Then your network, to block the SIM.",
     "minute two. call your bank to freeze your cards. then your network, to block the [sim](+2).", speed=1.06, gap=0.24,
     pauses={"two": 0.1, "cards": 0.14}, emotion="on the cafe phone, two quick calls")
line("L16b", "RIDER", "bedsit", "Cards frozen. SIM's dead. Brilliant.", "cards frozen. sim's dead. [brilliant](+2).", speed=0.95,
     gap=0.16, pauses={"frozen": 0.12, "dead": 0.14}, emotion="intel: thief POV beats outperform fix lists; his tapping gets nothing")
# Beat 9: the found-text rule + report
line("L17", "YOU", "cafe", "If a text says it's been found, that's him. Never take it off Find My.",
     "if a text says it's been found, that's [him](+2). never take it off find my.", speed=1.03, gap=0.2,
     pauses={"him": 0.16}, emotion="to camera, teacher mode; the fake text gets a red cross")
line("L17b", "RIDER", "bedsit", "She never even opened it.", "she never even [opened](+2) it.", speed=0.95, gap=0.16,
     emotion="the found text he sent sits unread; he tosses her phone into the tray with the others")
line("L18", "YOU", "street", "Then report it. Nine nine nine if he's still in sight, one oh one if not. And get a crime reference number.",
     "then report it. nine nine nine if he's still in sight, one oh one if not. and get a crime reference [number](+2).", speed=1.06, gap=0.2,
     pauses={"it": 0.1, "not": 0.12}, emotion="walking out of the cafe; the crime number is what the insurer asks for")
# Beat 10: share ask + loop
line("L19", "YOU", "street", "Send this to whoever walks down the road on their phone.",
     "send this to whoever walks down the road on their [phone](+2).", gap=0.24,
     emotion="on the pavement, a bike passes behind; phone into an inside pocket; tilt down to the kerb (= frame 1)")
END_HOLD = 0.35  # short: the last frame loops back to frame 1

# Kokoro samples Chatterbox clones (same text as Part 1 for You, so the cloned voice matches the series)
REFS = {
    "YOU": "right, so listen. I was walking down the high street the other day, minding my own business, and honestly, "
           "you will not believe what happened next. it was mad. proper mad.",
}

# music: (file, start (line, offset s), end (line, offset s) or None for a one-shot sting)
MUSIC = [
    ("B_snatch", ("L01", -0.1), ("L05", -0.2)),          # the snatch and the chase
    ("A_hook", ("L05", -0.2), ("L08", -0.15)),           # the Rider's den, the fake text; drops out for the twist
    ("sting_tapestop", ("L08", -0.35), None),            # the fake page peels away
    ("sting_biscuit", ("L09", -0.4), None),              # dark low note: SOLD
    ("F_cheeky", ("L11", -0.3), ("L15", -0.3)),          # follow ask and fix 1
    ("C_journey", ("L15", -0.3), ("L19@phone", 0.7)),    # fixes 2 and 3 to the end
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
