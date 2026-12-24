"""compose_package.py: Phoneverse EP2 "The Missed Package Text" (66.6 s; frames from package_scene.py). Built on compose_qr4.py.
540x960 Blender frames -> 1080x1920 with centre captions (1-2 words as spoken, blurred-to-sharp, key word yellow), label chips,
a light vignette, the facepalm emoji pop, then sound (Puck VO + synthesised SFX + the original pluck bed) and the encode.
  python3 render/compose_package.py --redo      (always --redo after any change: old composited frames are otherwise reused)
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-package", "audio", "fit")
SRC = os.path.join(ROOT, "build", "package"); DST = os.path.join(ROOT, "build", "package_comp"); os.makedirs(DST, exist_ok=True)
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
FPS = 24; W, H = 1080, 1920; T_END = round(TL[-1]["end"] + 0.3, 2); NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
S = {r["id"]: r["start"] for r in TL}; E = {r["id"]: r["end"] for r in TL}
def Wt(line, word, end=False, n=0):
    h = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?") == word]
    if len(h) <= n: raise KeyError((line, word))
    return h[n]["end"] if end else h[n]["start"]
KEY = {"stuck", "199", "link", "card", "fake", "scammer", "anymore", "night", "stop", "tracking", "scam", "store", "yourself", "7726", "delete", "bank", "tonight", "submit", "town", "neighbor", "didnt", "mom", "porch", "code"}
FILLER = {"a", "an", "the", "to", "and", "it", "has", "of", "in", "at", "is", "your", "you", "with", "for", "so", "but", "her", "their", "before", "over", "off", "same", "that", "this", "me", "my", "i", "he", "on", "was", "from", "if", "even", "or", "then", "who", "just"}
SUBS = [(["one", "ninety", "nine"], "$1.99"), (["seven", "seven", "two", "six"], "7726"), (["report", "fraud", "dot", "f", "t", "c", "dot", "gov"], "reportfraud.ftc.gov")]
def display(ws):
    out, i = [], 0
    bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
    while i < len(ws):
        for seq, rep in SUBS:
            if [bare(w) for w in ws[i:i + len(seq)]] == seq:
                tail = re.sub(r"^[^.,!?]*", "", ws[i + len(seq) - 1]["word"])
                out.append(dict(word=rep + tail, start=ws[i]["start"], end=ws[i + len(seq) - 1]["end"])); i += len(seq); break
        else: out.append(ws[i]); i += 1
    return out
T_FAKE = Wt("L04", "fake"); T_SEND = Wt("L04", "text") - 0.1; T_TOWN = Wt("L17", "all"); T_BOX = Wt("L21", "box")
RED_, GRN, INK_ = (205, 35, 45), (30, 150, 80), (30, 30, 36)
CHIPS = [
    (Wt("L01", "package"), S["L02"] - 0.1, "PACKAGE \u201cON HOLD\u201d", INK_),
    (Wt("L02", "looks"), S["L03"] - 0.1, "LOOKS OFFICIAL", INK_),
    (S["L03"], T_FAKE, "CARD + ADDRESS TYPED IN", RED_),
    (T_FAKE, T_SEND, "FAKE SITE", RED_),
    (T_SEND, S["L05"] - 0.1, "ONE SCAMMER, THOUSANDS OF TEXTS", RED_),
    (S["L05"], S["L06"] - 0.1, "YOUR CARD \u2192 THE SCAMMER", RED_),
    (Wt("L06", "all"), S["L07"] - 0.1, "ALL NIGHT", RED_),
    (Wt("L07", "stop"), S["L08"] - 0.1, "STOP", RED_),
    (S["L08"], Wt("L08", "unless"), "THE POSTAL SERVICE", INK_),
    (Wt("L08", "unless"), S["L09"] - 0.1, "ONLY IF YOU ASKED", GRN),
    (S["L09"], S["L10"] - 0.1, "REAL ONES: NO LINK", GRN),
    (Wt("L10", "scam"), S["L11"] - 0.1, "LINK = SCAM", RED_),
    (S["L11"], S["L12"] - 0.1, "CHECK THE STORE APP", GRN),
    (S["L12"], S["L13"] - 0.1, "TYPE THE SITE YOURSELF", GRN),
    (S["L13"], S["L14"] - 0.1, "FORWARD TO 7726, DELETE", GRN),
    (Wt("L14", "call"), S["L15"] - 0.1, "CALL YOUR BANK TONIGHT", GRN),
    (S["L15"], S["L16"] - 0.1, "EVEN WITHOUT SUBMIT", GRN),
    (S["L16"], S["L17"] - 0.1, "REPORT IT", GRN),
    (T_TOWN, S["L18"] - 0.1, "ALL OVER TOWN", RED_),
    (Wt("L18", "tapped"), S["L19"] - 0.1, "TAPPED IT", RED_),
    (S["L20"], Wt("L20", "tell"), "SEND TO MOM", INK_),
    (Wt("L20", "tell"), S["L21"] - 0.1, "MOM: LIKE + FOLLOW", GRN),
    (T_BOX, S["L22"] - 0.1, "ON MY PORCH ALL ALONG", INK_),
    (S["L22"], S["L23"] - 0.1, "NEXT: THE CODE SCAM", INK_),
    (S["L23"] + 0.2, T_END, "SAVE THIS", INK_)]
F_CHIP = ImageFont.truetype(BLACK, 52)
def chip(img, t):
    c = next((c for c in CHIPS if c[0] <= t < c[1]), None)
    if not c: return img
    k = min(1.0, (t - c[0]) / 0.18); s_ = 0.7 + 0.3 * k + 0.08 * math.sin(min(1.0, k) * math.pi)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    FC_ = F_CHIP if d.textlength(c[2], font=F_CHIP) < W - 160 else ImageFont.truetype(BLACK, int(52 * (W - 160) / d.textlength(c[2], font=F_CHIP)))
    tw = d.textlength(c[2], font=FC_); w_, h_ = tw + 70, 96
    pill = Image.new("RGBA", (int(w_), h_), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 28, fill=c[3] + (240,), outline=(255, 255, 255, 255), width=4)
    pd.text((w_ / 2, h_ / 2 + 2), c[2], font=FC_, fill=(255, 255, 255), anchor="mm")
    pill = pill.resize((max(1, int(w_ * s_)), max(1, int(h_ * s_))), Image.LANCZOS)
    lay.paste(pill, (int(W / 2 - pill.width / 2), int(470 - pill.height / 2)), pill)
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")

F_EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)   # colour emoji font only renders at 109
def emo_sprite(ch, px):
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((80, 80), ch, font=F_EMO, embedded_color=True, anchor="mm")
    return e.resize((px, px), Image.LANCZOS)
# emoji pops: (line, word after which it lands, emoji, hold seconds). L23 is "Gosh, I lost mine last year." (full video only)
EMOJI = [("L21", "porch", "\U0001F926", None)]
def emoji_pop(img, t):
    for line, word, ch, hold in EMOJI:
        t0 = Wt(line, word, True); hold = hold or (S["L22"] - 0.1 - t0)
        if not (t0 <= t < t0 + hold): continue
        k = min(1.0, (t - t0) / 0.2); sc = 0.4 + 0.6 * k + 0.25 * math.sin(k * math.pi)       # overshoot pop
        rot = 12 * math.sin((t - t0) * 9) * max(0.0, 1 - (t - t0) / 0.6)                        # a little shake, then still
        e = emo_sprite(ch, max(1, int(480 * sc))).rotate(rot, Image.BICUBIC, expand=True)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(e, (int(W / 2 - e.width / 2), int(H / 2 + 300 - e.height / 2)), e)
        img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    return img

def chunks():
    """1-2 words a chunk (3 only to avoid ending on a filler); a chunk never ends on a filler unless the line's punctuation ends it."""
    out = []
    bare = lambda w: re.sub(r"[^a-z0-9']", "", w["word"].lower()).strip("'")
    punct = lambda w: re.search(r"[.,!?]$", w["word"])
    L = lambda g: len(" ".join(w["word"] for w in g))
    for lid in [r["id"] for r in TL]:
        ws = display([w for w in WORDS if w["line"] == lid]); groups, i = [], 0
        while i < len(ws):
            g = [ws[i]]; i += 1
            if i < len(ws) and not punct(g[-1]) and L(g + [ws[i]]) <= 14: g.append(ws[i]); i += 1
            while i < len(ws) and bare(g[-1]) in FILLER and not punct(g[-1]) and len(g) < 4 and (L(g + [ws[i]]) <= 20 or "." in ws[i]["word"][:-1]): g.append(ws[i]); i += 1
            if i == len(ws) - 1 and bare(ws[i]) in FILLER and punct(ws[i]) and len(g) < 3: g.append(ws[i]); i += 1   # "delete it!" stays whole
            k = len(g)
            while k > 1 and bare(g[k - 1]) in FILLER and not punct(g[k - 1]): k -= 1
            if k < len(g) and bare(g[k - 1]) not in FILLER: i -= len(g) - k; g = g[:k]
            if groups and len(g) == 1 and bare(g[0]) in FILLER and not punct(g[0]) and False: pass
            groups.append(g)
        for g in groups:
            out.append(dict(words=[re.sub(r"[.,!?]+$", "", w["word"]) for w in g], times=[(w["start"], w["end"]) for w in g], t0=g[0]["start"], t1=g[-1]["end"] + 0.25))
    for c, nx in zip(out, out[1:]): c["t1"] = min(c["t1"], nx["t0"])
    return out
CH = chunks()
F_CAP = ImageFont.truetype(BLACK, 128)

def caption(img, t):
    c = next((c for c in CH if c["t0"] - 0.02 <= t < c["t1"]), None)
    if not c: return img
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    vis = [w for w, (a, b) in zip(c["words"], c["times"]) if t >= a - 0.02]
    FC = F_CAP; full = sum(d.textlength(w, font=F_CAP) for w in c["words"]) + 30 * (len(c["words"]) - 1)
    if full > W - 90: FC = ImageFont.truetype(BLACK, int(128 * (W - 90) / full))      # long chunks (the web address) shrink to fit
    gap = 30; total = sum(d.textlength(w, font=FC) for w in vis) + gap * (len(vis) - 1); x = (W - total) / 2; y = H // 2
    for w, (a, b) in zip(c["words"], c["times"]):
        if t < a - 0.02: continue
        k = min(1.0, (t - a + 0.02) / 0.12)                               # 0.12 s from blurred to sharp, a small rise
        one = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(one)
        col = (255, 214, 0) if re.sub(r"[^a-z0-9]", "", w.lower()) in KEY else (255, 255, 255)
        od.text((x + 4, y + int(20 * (1 - k)) + 8), w, font=FC, fill=(0, 0, 0, 150), anchor="lm")
        od.text((x, y + int(20 * (1 - k))), w, font=FC, fill=col + (255,), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0, 255))
        if k < 1: one = one.filter(ImageFilter.GaussianBlur(8 * (1 - k)))
        layer = Image.alpha_composite(layer, one); x += d.textlength(w, font=FC) + gap
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")

VIG = None
def vignette(img):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        VIG = np.clip(1.0 - 0.35 * np.clip(r - 0.55, 0, 1) ** 1.5, 0, 1)[..., None]
    return Image.fromarray((np.asarray(img).astype(np.float32) * VIG).astype(np.uint8))
def compose(f):
    t = f / FPS; src = os.path.join(SRC, f"{f:04d}.png")
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    img = vignette(img); img = chip(img, t); img = caption(img, t); img = emoji_pop(img, t)
    img.save(os.path.join(DST, f"{f:04d}.png"))

MUSIC_DB = float(os.environ.get("MUSIC_DB", "-3"))
def sound():
    kit = os.path.join(ROOT, "build", "sfxkit"); mt = os.path.join(ROOT, "..", "drafts", "motion-test")
    py = os.path.join(ROOT, ".venv_kokoro", "bin", "python")
    if not os.path.exists(kit): subprocess.run([py, os.path.join(mt, "synth_sfx.py"), kit], check=True)
    subprocess.run([py, os.path.join(HERE, "music_bed.py"), kit, str(T_END + 1)], check=True)
    subprocess.run([py, os.path.join(HERE, "music_pluck.py"), os.path.join(kit, "Pluck Bed.wav"), str(T_END + 2)], check=True)   # original track, no licence needed
    cues = [{"type": "bed", "file": "Pluck Bed", "at": 0, "to": T_END, "db": MUSIC_DB, "fade_in": 0.05, "fade_out": 0.4},
            {"type": "bed", "file": "Street Bed", "at": 0, "to": T_END, "db": -26, "fade_in": 0.2, "fade_out": 0.4},
            {"at": 0.0, "file": "Whoosh 3", "db": -12, "align": "start"},                      # the van tears past, the rush in
            {"at": Wt("L01", "says") - 0.2, "file": "Tick", "db": -15, "align": "peak", "pitch": 1.4},   # the text arrives
            {"at": Wt("L01", "one"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.1},     # the $1.99 tag
            {"at": Wt("L02", "tap"), "file": "Tick", "db": -14, "align": "peak", "pitch": 1.6},    # the tap
            {"at": Wt("L02", "looks"), "file": "Pop", "db": -16, "align": "peak", "pitch": 1.3},
            {"at": T_FAKE, "file": "Soft Hit", "db": -11, "align": "peak"},                      # the screen cracks
            {"at": T_FAKE, "file": "Shutter", "db": -13, "align": "peak", "pitch": 0.5},
            {"at": T_SEND, "file": "Whoosh 2", "db": -17, "align": "end", "pitch": 0.8},
            {"at": S["L05"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L05", "anymore"), "file": "Soft Hit", "db": -14, "align": "peak", "pitch": 0.8},
            {"at": S["L06"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L07", "stop"), "file": "Soft Hit", "db": -11, "align": "peak"},             # STOP
            {"at": S["L08"] - 0.1, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L09", "link"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},    # NO LINK
            {"at": Wt("L10", "scam"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.1},  # SCAM stamp
            {"at": Wt("L13", "delete"), "file": "Whoosh 1", "db": -16, "align": "peak", "pitch": 1.3},
            {"at": T_TOWN - 0.05, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L18", "tapped"), "file": "Tick", "db": -13, "align": "peak", "pitch": 1.5},
            {"at": Wt("L19", "didnt") if False else S["L19"] + 0.3, "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": Wt("L21", "porch", True), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.9},  # the facepalm pop
            {"at": S["L23"] - 0.1, "file": "Whoosh 3", "db": -15, "align": "end"}]
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(DST, "..", "package_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "package_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "package_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-2.0:LRA=11,aresample=48000[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(ROOT, "..", "drafts", "phoneverse-package", "package_v1.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
