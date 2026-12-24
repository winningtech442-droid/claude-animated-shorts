"""compose_toll.py: Phoneverse EP1 "The Toll Road Text" (64.9 s; frames from toll_scene.py). Built on compose_qr4.py.
540x960 Blender frames -> 1080x1920, centre captions (1-2 words as spoken, key word yellow), label chips in the top band,
the FBI complaints counter (L08), the facepalm emoji (L23), a light vignette; then Puck VO + synth SFX + the pluck bed, encode.
  python3 render/compose_toll.py --redo      (from phoneverse_3d_studio/, after render/toll_scene.py --frames 0 1600)
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-toll-text", "audio", "fit")
SRC = os.path.join(ROOT, "build", "toll"); DST = os.path.join(ROOT, "build", "toll_comp"); os.makedirs(DST, exist_ok=True)
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
FPS = 24; W, H = 1080, 1920; T_END = round(TL[-1]["end"] + 0.4, 2); NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
S = {r["id"]: r["start"] for r in TL}; E = {r["id"]: r["end"] for r in TL}
def Wt(line, word, end=False, n=0):
    h = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?") == word]
    if len(h) <= n: raise SystemExit(f"no {word!r} in {line}")
    return h[n]["end"] if end else h[n]["start"]
def B(line, word=None, d=0.1): return (Wt(line, word) if word else S[line]) - d      # the shot cuts in toll_scene.py
KEY = {"1251", "today", "50", "link", "card", "license", "scammer", "fbi", "2000", "coast", "stop", "fake", "know", "real", "0", "junk", "7726",
       "delete", "bank", "tonight", "dispute", "ic3gov", "never", "didnt", "mom", "package"}
FILLER = {"a", "an", "the", "to", "and", "of", "in", "at", "for", "with", "so", "but", "or", "on", "from", "as", "then", "any", "your", "my",
          "his", "their", "over"}     # articles, prepositions, conjunctions, possessives: a caption chunk never ends on one
SUBS = [(["twelve", "fifty", "one"], "$12.51"), (["fifty", "dollar"], "$50"), (["two", "thousand"], "2,000"), (["zero"], "$0"),
        (["seven", "seven", "two", "six"], "7726"), (["i", "c", "three", "dot", "gov"], "ic3.gov")]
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
RED_, GRN, INKC = (205, 35, 45), (30, 150, 80), (30, 30, 36)
CHIPS = [
    (0.25, B("L02"), "$12.51 UNPAID TOLL?", RED_),
    (S["L02"], B("L03"), "PAY TODAY OR +$50", RED_),
    (S["L03"], B("L04"), "LOOKS LIKE THE TOLL SITE", INKC),
    (S["L04"], B("L05"), "YOUR CARD NUMBER", RED_),
    (S["L05"], B("L06"), "+ YOUR DRIVER'S LICENSE", RED_),
    (S["L06"], B("L07"), "NOT THE TOLL COMPANY", RED_),
    (S["L07"], B("L08"), "CARD + LICENSE → SCAMMER", RED_),
    (S["L08"], B("L09"), "FBI IC3 · MARCH–APRIL 2024", INKC),
    (S["L09"], B("L10"), "FAKE TOLL AGENCIES · COAST TO COAST", RED_),
    (Wt("L10", "stop"), B("L11"), "STOP", RED_),
    (S["L11"], B("L12"), "NOT YOUR STATE'S SITE", RED_),
    (S["L12"], B("L13"), "THE SITE YOU ALREADY KNOW", GRN),
    (S["L13"], B("L14"), "NUMBER ON YOUR REAL ACCOUNT", GRN),
    (S["L14"], B("L15"), "LATE FEE: NEVER EXISTED", GRN),
    (S["L15"], B("L16"), "REPORT JUNK · FORWARD TO 7726", GRN),
    (S["L16"], B("L17"), "THEN DELETE IT", GRN),
    (S["L17"], B("L18"), "TYPED YOUR CARD? CALL YOUR BANK", GRN),
    (S["L18"], B("L19"), "DISPUTE THE CHARGE", GRN),
    (S["L19"], B("L20"), "REPORT IT: IC3.GOV", GRN),
    (S["L20"], B("L21"), "A ROAD HE NEVER DROVE", RED_),
    (S["L22"], Wt("L22", "tell"), "SEND TO MOM", INKC),
    (Wt("L22", "tell"), B("L23"), "MOM: LIKE + FOLLOW", GRN),
    (S["L23"], B("L24"), "A STATE SHE'S NEVER BEEN TO", RED_),
    (S["L24"], T_END, "NEXT: THE MISSED PACKAGE TEXT", INKC)]
F_CHIP = ImageFont.truetype(BLACK, 52)
def chip(img, t):
    c = next((c for c in CHIPS if c[0] <= t < c[1]), None)
    if not c: return img
    k = min(1.0, (t - c[0]) / 0.18); s_ = 0.7 + 0.3 * k + 0.08 * math.sin(min(1.0, k) * math.pi)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    FC_ = F_CHIP if d.textlength(c[2], font=F_CHIP) < W - 140 else ImageFont.truetype(BLACK, int(52 * (W - 140) / d.textlength(c[2], font=F_CHIP)))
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
EMOJI = [("L23", "to", "\U0001F926", None)]   # ends at the shot cut into L24
def emoji_pop(img, t):
    for line, word, ch, hold in EMOJI:
        t0 = Wt(line, word, True); t1 = B("L24")
        if not (t0 <= t < t1): continue
        k = min(1.0, (t - t0) / 0.2); sc = 0.4 + 0.6 * k + 0.25 * math.sin(k * math.pi)       # overshoot pop
        rot = 12 * math.sin((t - t0) * 9) * max(0.0, 1 - (t - t0) / 0.6)                        # a little shake, then still
        e = emo_sprite(ch, max(1, int(480 * sc))).rotate(rot, Image.BICUBIC, expand=True)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(e, (int(W / 2 - e.width / 2), int(H / 2 + 300 - e.height / 2)), e)
        img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    return img

def chunks():
    """1-2 words per chunk, as spoken; a chunk never ends on a filler word ("a", "to", "in") unless the line does"""
    out = []
    bare = lambda w: re.sub(r"[^a-z0-9']", "", w["word"].lower()).replace("'", "")
    punct = lambda w: re.search(r"[.,!?]$", w["word"])
    for lid in [r["id"] for r in TL]:
        ws = display([w for w in WORDS if w["line"] == lid]); groups, i = [], 0
        while i < len(ws):
            g = [ws[i]]; i += 1
            while bare(g[-1]) in FILLER and not punct(g[-1]) and i < len(ws): g.append(ws[i]); i += 1
            if (len(g) == 1 and i < len(ws) and not punct(g[-1]) and (bare(ws[i]) not in FILLER or punct(ws[i]))
                    and len(g[0]["word"]) + len(ws[i]["word"]) <= 14): g.append(ws[i]); i += 1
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

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def counter(img, t):        # L08: "The FBI got over 2,000 complaints": a counter and a growing stack of complaint sheets
    t0 = S["L08"] + 0.1; t1 = B("L09")
    if not (t0 <= t < t1): return img
    k = clamp((t - t0) / 0.25); n = int(2000 * clamp((t - t0 - 0.2) / (Wt("L08", "complaints") + 0.4 - t0 - 0.2)))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(235 * k)
    d.rounded_rectangle((150, 620, W - 150, 830), 34, fill=(20, 22, 30, a), outline=(255, 255, 255, a), width=4)
    d.text((W / 2, 668), "FBI COMPLAINTS", font=ImageFont.truetype(BLACK, 44), fill=(255, 214, 0, a), anchor="mm")
    d.text((W / 2, 765), f"{n:,}" + ("+" if n >= 2000 else ""), font=ImageFont.truetype(BLACK, 110), fill=(255, 255, 255, a), anchor="mm")
    for i in range(min(8, n // 250)):          # complaint sheets stacking up beside the number
        x = 205 + (i % 2) * 14; y = 790 - i * 18
        d.rectangle((x - 30, y - 38, x + 30, y + 38), fill=(250, 250, 252, a), outline=(60, 60, 70, a), width=2)
        for j in range(3): d.line((x - 20, y - 20 + j * 16, x + 20, y - 20 + j * 16), fill=(120, 120, 130, a), width=3)
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
def compose(f):
    t = f / FPS; src = os.path.join(SRC, f"{f:04d}.png")
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    img = vignette(img); img = chip(img, t); img = counter(img, t); img = caption(img, t); img = emoji_pop(img, t)
    img.save(os.path.join(DST, f"{f:04d}.png"))

MUSIC_DB = float(os.environ.get("MUSIC_DB", "-3"))
def sound():
    kit = os.path.join(ROOT, "build", "sfxkit"); mt = os.path.join(ROOT, "..", "drafts", "motion-test")
    py = os.path.join(ROOT, ".venv_kokoro", "bin", "python")
    if not os.path.exists(kit): subprocess.run([py, os.path.join(mt, "synth_sfx.py"), kit], check=True)
    subprocess.run([py, os.path.join(HERE, "music_bed.py"), kit, str(T_END + 1)], check=True)
    subprocess.run([py, os.path.join(HERE, "music_pluck.py"), os.path.join(kit, "Pluck Bed.wav"), str(T_END + 2)], check=True)   # original track, no licence needed
    cues = [{"type": "bed", "file": "Pluck Bed", "at": 0, "to": T_END, "db": MUSIC_DB, "fade_in": 0.05, "fade_out": 0.4},
            {"type": "bed", "file": "Street Bed", "at": 0, "to": T_END, "db": -24, "fade_in": 0.2, "fade_out": 0.4},
            {"at": 0.0, "file": "Whoosh 3", "db": -13, "align": "start"},                        # the car tearing under the gantry
            {"at": 0.35, "file": "Tick", "db": -15, "align": "peak", "pitch": 1.4},              # the text buzz
            {"at": 0.47, "file": "Tick", "db": -15, "align": "peak", "pitch": 1.4},
            {"at": Wt("L01", "twelve"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.1},
            {"at": Wt("L02", "fifty"), "file": "Soft Hit", "db": -12, "align": "peak"},          # +$50 late fee
            {"at": Wt("L03", "tap"), "file": "Tick", "db": -14, "align": "peak"},
            {"at": B("L06"), "file": "Whoosh 2", "db": -16, "align": "end", "pitch": 0.8},        # cut to the den
            {"at": Wt("L06", "scammer"), "file": "Soft Hit", "db": -11, "align": "peak"},
            {"at": S["L07"] + 0.4, "file": "Pop", "db": -15, "align": "peak", "pitch": 0.7},
            {"at": S["L08"] + 0.3, "file": "Riser", "db": -20, "align": "start"},                 # the counter running up
            {"at": Wt("L10", "stop"), "file": "Soft Hit", "db": -10, "align": "peak"},
            {"at": Wt("L10", "don't"), "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.6},
            {"at": E["L12"] - 0.3, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},
            {"at": S["L14"] + 0.2, "file": "Pop", "db": -14, "align": "peak", "pitch": 1.5},       # $0.00
            {"at": E["L15"] - 0.3, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.2},       # sent to 7726
            {"at": S["L16"] + 0.2, "file": "Whoosh 1", "db": -16, "align": "peak", "pitch": 1.3},  # swiped away
            {"at": E["L17"] - 0.4, "file": "Soft Hit", "db": -14, "align": "peak", "pitch": 1.4},  # card blocked
            {"at": E["L18"] - 0.4, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.2},
            {"at": Wt("L21", "didn't"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": Wt("L22", "like"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.5},
            {"at": Wt("L22", "follow"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.7},
            {"at": Wt("L23", "to", True), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.9},  # the facepalm
            {"at": B("L24"), "file": "Whoosh 3", "db": -15, "align": "end"}]
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(DST, "..", "toll_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "toll_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "toll_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(ROOT, "..", "drafts", "phoneverse-toll-text", "toll_text_v1.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
