# Voices + rough mix for Phoneverse "Cheers, Biscuit" Part 5, "Hi Mum, new number". Same engine as Parts 1-4.
#
# What it does
#   1. Generates every line with Kokoro (British voices), one WAV per line, with per-line speed, pitch and effects.
#   2. Lays all lines on one timeline (gaps sized for the text pings, the dive and the call; no dead space).
#   3. Writes per-character stems for lip sync, timeline.json, words.json, captions.srt.
#   4. Builds rough_mix.wav: voices + the scene music beds, ducked so the music never fights the voice.
#
# Run (studio venvs):
#   ../../phoneverse-found-text/audio/music_garage.py and music_part5.py   (music beds, once)
#   .venv_kokoro: python make_audio.py --refs        (Kokoro voice samples Chatterbox clones)
#   .venv_cb:     python chatterbox_lines.py && python drag_lines.py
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
SPEED = 1.06  # global pace multiplier on top of each line's own speed

# ------------------------------------------------------------------ cast: Kokoro voice + default pitch (semitones)
CAST = {
    "YOU": dict(voice="bf_emma", pitch=0.0),
    "JESS": dict(voice="bf_isabella", pitch=0.5),
    "MUM": dict(voice="bf_alice", pitch=-1.0),
    "HOODED": dict(voice="bm_fable", pitch=-3.0),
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
    # chatterbox_lines.py or drag_lines.py (out/chatterbox/<id>.wav). gap: seconds of air before the line (room for
    # the text pings, the dive, the call), negative = talk over the previous line.
    L.append(dict(id=id_, who=who, scene=scene, text=text, tts=tts, speed=speed, pitch=pitch, level=level, fx=fx,
                  gap=gap, lips=lips, emotion=emotion, bleep=bleep, alts=list(alts), engine=engine, pauses=pauses or {}, cut=cut, drag=drag))


P1 = os.path.join(HERE, "..", "..", "phoneverse-found-text", "audio", "out")
PRE = 0.25  # the gloved thumbs are already moving on frame 1

HOOD = dict(level="aside", fx="close", lips="OFF")

# Beat 1: cold open. Biscuit reads his text aloud in a put-on, sickly-sweet "daughter" voice (+5 on his -3 = +2)
line("L01", "HOODED", "den", "Hi Mumsie! I lost my phone AGAIN 🙄 this is my new number...",
     "hi mumsie! I lost my phone again... this is my [new](+2) number...", speed=0.98, pitch=5.0, gap=0.0,
     pauses={"again": 0.15}, emotion="put-on daughter voice, smug underneath, typing on the burner: the hook", **HOOD)
# Beat 2: the kitchen (ping 1 before L02, ping 2 before L04)
line("L02", "MUM", "kitchen", "Lost her phone again. Course she has.", "lost her phone [again](+2). course she has.",
     speed=1.0, gap=1.2, emotion="fond eye-roll, mince pies out of the oven")
line("L03", "MUM", "kitchen", "Mumsie?..", "mumsie?", speed=0.9, gap=0.35,
     emotion="puzzled squint melting into a soft smile")
line("L04", "MUM", "kitchen", "Eighty-five quid. Fine. I know how phones work.",
     "eighty-five quid. fine. I [know](+2) how phones work.", speed=1.02, gap=1.3,
     emotion="proud, opening the bank app (after ping 2)")
# Beat 3: the text knows (ping 3)
line("L05", "MUM", "kitchen", "The market! She told me about the market.", "the market! she [told](+2) me about the market.",
     speed=1.04, gap=1.4, emotion="worried, hand on her chest")
line("L06", "HOODED", "den", "It's all in her messages. Every little thing.",
     "it's all in her messages. every little [thing](+2).", speed=0.92, gap=0.25,
     emotion="smug voice-over, scrolling Jess's synced chats on the old iPad", **HOOD)
# Beat 4: the push (ping 4)
line("L07", "MUM", "kitchen", "One thousand two hundred and fifty... today?",
     "one thousand two hundred and fifty... [today](+2)?", speed=0.95, gap=1.4,
     emotion="gulping; the thumb keeps holding", engine="chatterbox")
line("L08", "MUM", "kitchen", "Can't ring her old number. That got nicked.",
     "can't ring her old number. that got [nicked](+2).", speed=1.02, gap=0.3,
     emotion="reasoning it out, convincing herself")
line("L09", "MUM", "kitchen", "\"Don't ring.\" Why can't I ring the new one?",
     "don't ring... why can't I ring the [new](+2) one?", speed=0.95, gap=0.35, pauses={"ring": 0.3},
     emotion="thumb slows, squinting (music drops out on 'new')")
# Beat 5: Oi, camera
line("L10", "MUM", "kitchen", "Right. Oi, camera. Who is this?", "right. oi, camera! who [is](+2) this?", speed=0.95, gap=0.5,
     pauses={"right": 0.15}, emotion="an order down the lens over her glasses: the first time Mum says it")
line("L11", "HOODED", "den", "Come on, Mumsie. Press send.", "come on, mumsie. press [send](+2).", speed=0.92, gap=1.4,
     emotion="leaning into the burner (after the 1.2 s dive)", **HOOD)
line("L12", "HOODED", "den", "Cheers, Bisc–", "cheers, [biscuit](+2).", speed=0.95, gap=0.35, cut=("biscuit", 0.42),
     emotion="his own ankle tag beeps over the cut", **HOOD)
# Beat 6: the check (video call ring, decline, ping before L14)
line("L13", "MUM", "kitchen", "No. If it's Jess, she'll pick up.", "no. if it's jess, she'll pick [up](+2).", speed=0.95,
     gap=0.8, pauses={"no": 0.2}, emotion="bar frozen at 99%; thumb lifts, taps video call")
line("L14", "MUM", "kitchen", "Camera's broken. Phone's lost. Money's urgent.",
     "camera's broken. phone's lost. money's [urgent](+2).", speed=0.92, gap=2.6,
     pauses={"broken": 0.2, "lost": 0.2}, emotion="counting red flags on her fingers, deadlier each time")
# Beat 7: the fix
line("L15", "MUM", "kitchen", "New number wants money? Call it. Hear their voice.",
     "new number wants money? call it. hear their [voice](+2).", speed=0.98, gap=1.0,
     emotion="straight down the lens, teacher mode (after CANCELLED)")
line("L16", "MUM", "kitchen", "Then forward the text to seven-seven-two-six.",
     "then forward the text to seven, seven, two, [six](+2).", speed=1.02, gap=0.25, lips="OFF",
     emotion="over the forward-to-7726 insert")
# Beat 8: too late
line("L17", "JESS", "kitchen", "MUM! Don't pay anything!", "Mum! Don't pay anything!", level="shout", fx="shout", gap=0.6,
     emotion="back door bursts open, presents everywhere, full shriek", engine="chatterbox")
line("L18", "YOU", "kitchen", "It's not Jess, it's–", "it's not jess, it's", speed=1.15, gap=0.05,
     emotion="breathless; flinches as the kettle clicks off")
line("L19", "MUM", "kitchen", "Sorted it. Ages ago.", "sorted it. ages [ago](+2).", gap=0.45,
     emotion="biting a mince pie, smug", engine="chatterbox")
line("L20", "MUM", "kitchen", "Code word, Jessica.", "code word, [jessica](+2).", speed=0.85, gap=0.4,
     emotion="eyes narrowing, deadly calm")
line("L21", "JESS", "kitchen", "...We've got a code word?", "we've got a code word?", gap=0.6,
     emotion="tiny voice, frozen mid-step", engine="chatterbox")
line("L22", "JESS", "kitchen", "Ooh! Can it be Biscuit?", "ooh! can it be [biscuit](+2)?", speed=1.1, pitch=1.0, gap=0.3,
     emotion="brightening instantly")
# Mum and You together: "No." short, then "Nooo" dragged (house rule). Two takes laid 0.15 s apart
line("L23", "MUM", "kitchen", "No. Nooo.", "no.", speed=0.9, gap=0.3, drag=("dup", 0.95),
     emotion="in unison with You, flat then dragged. Hard cut")  # Chatterbox's Mum clone mangled the drag: Kokoro
line("L23b", "YOU", "kitchen", "No. Nooo.", "no. no.", gap=-5.0, emotion="in unison with Mum", engine="chatterbox")
END_HOLD = 0.35  # then black

# Kokoro samples Chatterbox clones (same texts as Part 1 for You and Jess, so the cloned voices match the series)
REFS = {
    "YOU": "right, so listen. I was walking down the high street the other day, minding my own business, and honestly, "
           "you will not believe what happened next. it was mad. proper mad.",
    "JESS": "oh my days, are you serious? no way! that is the best thing I have heard all week. tell me everything, "
            "right now, I mean it!",
    "MUM": "well, I popped down to the shops this morning for a few bits, and you will never guess who I bumped into. "
           "honestly, I nearly dropped my mince pies. lovely to see her though, she looked well.",
}

# music: (file, start (line, offset s), end (line, offset s) or None for a one-shot sting)
MUSIC = [
    ("A_hook", ("L01", -0.25), ("L02", -0.4)),           # muffled beat under the burner
    ("E_market", ("L02", -0.4), ("L09@new", 0.0)),      # festive, cosy kitchen; drops out on "the NEW one"
    ("F_cheeky", ("L10", 0.4), ("L14", -0.3)),           # the dive, the den, the check
    ("sting_biscuit", ("L11", -0.5), None),             # dark low note: the den
    ("C_journey", ("L15", -0.4), ("L23b", 0.9)),         # the fix, the burst-in; stops dead on the cut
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
            toks[-1] = dict(toks[-1], text="Bisc–", end=at)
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
                f.write("\n".join(ln["text"].replace("f***", "") for ln in L if ln["who"] == w))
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
