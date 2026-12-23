"""compose_qr4.py: the FULL QR Parking video (61 s; frames from qr_scene4.py). Built on compose_qr3.py, the v3 test (the user's 20 Dec script edit; the user's music track). Adds: caption display text ($12), label chips, music + street beds.
From v1: 540x960 Blender frames -> 1080x1920 with the centre captions (1-2 words as
they are spoken, blurred-to-sharp entry, key word yellow), the "earlier that night" flashback grade, a light vignette,
then the sound (Puck VO + a synthesised SFX pass) and the encode.
  python3 render/compose_qr.py            (from phoneverse_3d_studio/, after render/qr_scene.py --frames 0 430)
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-qr-parking", "audio", "v4", "fit")   # v4: the emotional Chatterbox take, fitted to the v3 slots
SRC = os.path.join(ROOT, "build", "qr4"); DST = os.path.join(ROOT, "build", "qr4_comp"); os.makedirs(DST, exist_ok=True)
FPS = 24; W, H = 1080, 1920; T_END = 60.95; NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
S = {r["id"]: r["start"] for r in TL}; E = {r["id"]: r["end"] for r in TL}
def Wt(line, word, end=False):
    for x in WORDS:
        if x["line"] == line and x["word"].lower().strip(".,!?") == word: return x["end"] if end else x["start"]
KEY = {"12", "successful", "fake", "sticker", "real", "ticket", "thief", "card", "stop", "edge", "link", "close", "bank", "tonight", "neighbors", "not", "mom", "christmas", "toll", "10"}
FILLER = {"a", "an", "the", "to", "and", "it", "has", "of", "in", "at", "is", "your", "you", "with", "for", "so", "but", "her", "their", "before", "over", "off", "same", "that", "this", "me", "my", "i"}
T_SLAP = Wt("L04", "placed"); FLASH = (Wt("L03", "sticker") - 0.05, T_SLAP + 0.4)        # the flashback shot (same cut times as qr_scene3.py)
SUBS = [(["twelve", "dollars"], "$12"), (["ten"], "10"), (["report", "fraud", "dot", "f", "t", "c", "dot", "gov"], "reportfraud.ftc.gov")]
def display(ws):
    """spoken words -> caption tokens: merge spoken runs into what we show ("twelve dollars" -> "$12")"""
    out, i = [], 0
    bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
    while i < len(ws):
        for seq, rep in SUBS:
            if [bare(w) for w in ws[i:i + len(seq)]] == seq:
                tail = re.sub(r"^[^.,!?]*", "", ws[i + len(seq) - 1]["word"])
                out.append(dict(word=rep + tail, start=ws[i]["start"], end=ws[i + len(seq) - 1]["end"])); i += len(seq); break
        else: out.append(ws[i]); i += 1
    return out
T_GRAB = Wt("L05", "anyways") + 0.05
CHIPS = [   # (t0, t1, text, colour) : the second line of information, top third, like the references
    (Wt("L01", "twelve") + 0.1, Wt("L02", "successful") + 0.15, "ZONE 4172 · 2 HRS", (30, 30, 36)),
    (Wt("L02", "successful") + 0.15, Wt("L03", "fake"), "CITY GOT: $0", (205, 35, 45)),
    (Wt("L03", "fake"), FLASH[0], "NOT THE CITY'S", (205, 35, 45)),
    (T_SLAP, FLASH[1], "STUCK ON TOP", (205, 35, 45)),
    (Wt("L04", "real"), S["L05"] - 0.1, "CITY'S REAL CODE", (30, 150, 80)),
    (T_GRAB, S["L06"] - 0.1, "STILL UNPAID", (205, 35, 45)),
    (Wt("L06", "thief"), S["L07"] - 0.1, "YOUR CARD → THE THIEF", (205, 35, 45)),
    (S["L07"], S["L08"] - 0.1, "APP DELETED", (30, 30, 36)),
    (Wt("L08", "stop"), S["L09"] - 0.1, "STOP", (205, 35, 45)),
    (S["L09"], S["L10"] - 0.1, "STICKER STILL THERE", (205, 35, 45)),
    (S["L10"], Wt("L12", "edge"), "THE 10-SECOND CHECK", (30, 150, 80)),
    (Wt("L12", "edge"), S["L13"] - 0.1, "FEEL FOR AN EDGE", (30, 150, 80)),
    (S["L13"], Wt("L14", "close"), "READ THE LINK", (30, 150, 80)),
    (Wt("L14", "close"), S["L15"] - 0.1, "NOT THE CITY'S → CLOSE", (205, 35, 45)),
    (S["L15"], S["L16"] - 0.1, "CITY'S OWN APP", (30, 150, 80)),
    (S["L16"], S["L17"] - 0.1, "ALREADY PAID? CALL YOUR BANK", (30, 150, 80)),
    (S["L17"], S["L18"] - 0.1, "REPORT IT", (30, 150, 80)),
    (S["L19"], S["L20"] - 0.1, "STILL SCANNING", (205, 35, 45)),
    (S["L21"], Wt("L21", "tell"), "SEND TO MOM", (30, 30, 36)),
    (Wt("L21", "tell"), S["L22"] - 0.1, "MOM: LIKE + FOLLOW", (30, 150, 80)),
    (Wt("L22", "scammers"), Wt("L22", "christmas"), "THE SCAMMERS' PARTY", (205, 35, 45)),
    (Wt("L22", "christmas"), S["L23"] - 0.1, "SCAMMER XMAS FUND", (205, 35, 45)),
    (Wt("L23", "lost"), S["L24"] - 0.1, "LAST YEAR", (30, 30, 36)),
    (S["L24"], Wt("L24", "empties"), "NEXT: THE TOLL TEXT SCAM", (30, 30, 36)),
    (Wt("L24", "empties"), S["L25"] - 0.1, "ACCOUNT EMPTIED", (205, 35, 45))]
F_CHIP = ImageFont.truetype(BLACK, 52)
def chip(img, t):
    c = next((c for c in CHIPS if c[0] <= t < c[1]), None)
    if not c: return img
    k = min(1.0, (t - c[0]) / 0.18); s_ = 0.7 + 0.3 * k + 0.08 * math.sin(min(1.0, k) * math.pi)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tw = d.textlength(c[2], font=F_CHIP); w_, h_ = tw + 70, 96
    pill = Image.new("RGBA", (int(w_), h_), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 28, fill=c[3] + (240,), outline=(255, 255, 255, 255), width=4)
    pd.text((w_ / 2, h_ / 2 + 2), c[2], font=F_CHIP, fill=(255, 255, 255), anchor="mm")
    pill = pill.resize((max(1, int(w_ * s_)), max(1, int(h_ * s_))), Image.LANCZOS)
    lay.paste(pill, (int(W / 2 - pill.width / 2), int(470 - pill.height / 2)), pill)
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")

F_EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)   # colour emoji font only renders at 109
def emo_sprite(ch, px):
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((80, 80), ch, font=F_EMO, embedded_color=True, anchor="mm")
    return e.resize((px, px), Image.LANCZOS)
# emoji pops: (line, word after which it lands, emoji, hold seconds). L23 is "Gosh, I lost mine last year." (full video only)
EMOJI = [("L23", "year", "\U0001F926", 1.1)]
def emoji_pop(img, t):
    for line, word, ch, hold in EMOJI:
        t0 = Wt(line, word, True)
        if t0 is None or not (t0 <= t < t0 + hold): continue
        k = min(1.0, (t - t0) / 0.2); sc = 0.4 + 0.6 * k + 0.25 * math.sin(k * math.pi)       # overshoot pop
        rot = 12 * math.sin((t - t0) * 9) * max(0.0, 1 - (t - t0) / 0.6)                        # a little shake, then still
        e = emo_sprite(ch, max(1, int(480 * sc))).rotate(rot, Image.BICUBIC, expand=True)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(e, (int(W / 2 - e.width / 2), int(H / 2 + 300 - e.height / 2)), e)
        img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    return img

def chunks():
    out = []
    for lid in [r["id"] for r in TL]:
        ws = display([w for w in WORDS if w["line"] == lid])
        bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
        punct = lambda w: re.search(r"[.,!?]$", w["word"])
        L = lambda g: len(" ".join(w["word"] for w in g))
        groups, i = [], 0
        while i < len(ws):          # greedy, 1-3 words; a chunk never ends on a filler ("to", "the", "has") unless the line does
            g = [ws[i]]; i += 1
            while i < len(ws) and not punct(g[-1]) and not g[-1]["word"].startswith("$") and not ws[i]["word"].startswith("$"):
                nxt = g + [ws[i]]
                if len(g) >= 3: break
                if (bare(g[-1]) in FILLER and L(nxt) <= 17) or (len(g) < 2 and L(nxt) <= 13) or (bare(ws[i]) in FILLER and punct(ws[i]) and L(nxt) <= 16):
                    g = nxt; i += 1
                else: break
            while len(g) > 1 and bare(g[-1]) in FILLER and not punct(g[-1]) and i < len(ws): g.pop(); i -= 1   # hand a trailing filler to the next chunk
            if groups and len(g) == 1 and bare(g[0]) in FILLER and not punct(groups[-1][-1]) and L(groups[-1] + g) <= 14 and len(groups[-1]) < 3:
                groups[-1] = groups[-1] + g      # a lone "it" / "this" / "for" joins the chunk before it
            else: groups.append(g)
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
F_TAG = ImageFont.truetype(BLACK, 46)
def flashback(img, t):
    if not FLASH[0] <= t < FLASH[1]: return img
    a = np.asarray(img).astype(np.float32); g = a.mean(2, keepdims=True); a = g + (a - g) * 0.35; a = a * np.array([0.85, 0.95, 1.12])
    k = max(0.0, 1 - (t - FLASH[0]) / 0.15); a = a + (255 - a) * k * 0.8                    # a white flash on the cut back in time
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    tw = d.textlength("EARLIER THAT NIGHT", font=F_TAG); d.rounded_rectangle((W / 2 - tw / 2 - 25, 300, W / 2 + tw / 2 + 25, 370), 18, fill=(0, 0, 0))
    d.text((W / 2, 335), "EARLIER THAT NIGHT", font=F_TAG, fill=(255, 255, 255), anchor="mm")
    return img

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def stopwatch(img, t):       # line 10, "takes ten seconds": a stopwatch counts 10 -> 0 over the check
    t0 = Wt("L10", "ten") - 0.2; t1 = S["L12"] + 0.5
    if not (t0 <= t < t1): return img
    k = clamp((t - t0) / 0.25); out = 1 - clamp((t - t1 + 0.25) / 0.25); left = 10 - 10 * clamp((t - t0 - 0.3) / (t1 - t0 - 0.6))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = int(120 * (0.6 + 0.4 * k)); cx, cy = W - 170, 730
    a = int(255 * out)
    d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(20, 20, 26, a)); d.rectangle((cx - 18, cy - r - 46, cx + 18, cy - r - 12), fill=(20, 20, 26, a))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * left / 10, fill=(30, 150, 80, a)); d.ellipse((cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26), fill=(255, 255, 255, a))
    d.text((cx, cy), f"{math.ceil(left - 1e-6)}s", font=ImageFont.truetype(BLACK, int(r * 0.75)), fill=(20, 20, 26, a), anchor="mm")
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
def compose(f):
    t = f / FPS; src = os.path.join(SRC, f"{f:04d}.png")
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    img = flashback(img, t); img = vignette(img); img = chip(img, t); img = stopwatch(img, t); img = caption(img, t); img = emoji_pop(img, t)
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
            {"at": 0.0, "file": "Whoosh 3", "db": -13, "align": "start"},                       # the car tearing past, the rush in
            {"at": Wt("L01", "twelve"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.1},   # the $12 tag
            {"at": Wt("L01", "code", True) - 0.6, "file": "Tick", "db": -16, "align": "peak"},  # the code is found
            {"at": Wt("L02", "successful"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},
            {"at": Wt("L02", "successful") + 0.12, "file": "Pop", "db": -17, "align": "peak", "pitch": 1.7},
            {"at": Wt("L03", "fake"), "file": "Soft Hit", "db": -11, "align": "peak"},          # the paid screen cracks
            {"at": Wt("L03", "fake"), "file": "Shutter", "db": -13, "align": "peak", "pitch": 0.5},
            {"at": FLASH[0], "file": "Whoosh 2", "db": -16, "align": "end", "pitch": 0.8},
            {"at": T_SLAP, "file": "Soft Hit", "db": -13, "align": "peak", "pitch": 1.6},        # the sticker slapped on
            {"at": FLASH[1], "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L04", "real"), "file": "Pop", "db": -14, "align": "peak", "pitch": 0.8},  # the real code revealed
            {"at": S["L05"] - 0.1 + 0.0, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": T_GRAB, "file": "Shutter", "db": -13, "align": "peak", "pitch": 0.6},         # the ticket ripped off
            {"at": T_GRAB + 0.55, "file": "Soft Hit", "db": -15, "align": "peak", "pitch": 0.8},
            {"at": Wt("L06", "thief") - 0.15, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L06", "card"), "file": "Pop", "db": -15, "align": "peak", "pitch": 0.7},
            {"at": S["L07"] + 1.1, "file": "Pop", "db": -15, "align": "peak", "pitch": 0.6},           # the app deleted
            {"at": Wt("L08", "stop"), "file": "Soft Hit", "db": -11, "align": "peak"},             # STOP
            {"at": S["L09"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L12", "edge"), "file": "Tick", "db": -14, "align": "peak", "pitch": 0.8},   # the edge lifts
            {"at": Wt("L14", "close"), "file": "Whoosh 1", "db": -16, "align": "peak", "pitch": 1.3},
            {"at": E["L15"] - 0.4, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},       # paid to the city
            {"at": S["L18"] - 0.1, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L20", "not"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},  # You're not.
            {"at": Wt("L23", "year", True), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.9},  # the facepalm pop
            {"at": S["L25"] - 0.1, "file": "Whoosh 3", "db": -15, "align": "end"}]
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(DST, "..", "qr4_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "qr4_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "qr4_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(ROOT, "..", "drafts", "phoneverse-qr-parking", "qr_parking_full_v2.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
