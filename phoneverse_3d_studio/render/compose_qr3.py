"""compose_qr3.py: the v3 QR Parking test (the user's 20 Dec script edit; the user's music track). Adds: caption display text ($12), label chips, music + street beds.
From v1: 540x960 Blender frames -> 1080x1920 with the centre captions (1-2 words as
they are spoken, blurred-to-sharp entry, key word yellow), the "earlier that night" flashback grade, a light vignette,
then the sound (Puck VO + a synthesised SFX pass) and the encode.
  python3 render/compose_qr.py            (from phoneverse_3d_studio/, after render/qr_scene.py --frames 0 430)
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-qr-parking", "audio", "v3")
SRC = os.path.join(ROOT, "build", "qr3"); DST = os.path.join(ROOT, "build", "qr3_comp"); os.makedirs(DST, exist_ok=True)
FPS = 24; W, H = 1080, 1920; T_END = 13.9; NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
S = {r["id"]: r["start"] for r in TL}
def Wt(line, word, end=False):
    for x in WORDS:
        if x["line"] == line and x["word"].lower().strip(".,!?") == word: return x["end"] if end else x["start"]
KEY = {"12", "successful", "fake", "sticker", "real", "ticket", "thief", "card"}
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
    (Wt("L06", "thief"), T_END + 1, "YOUR CARD → THE THIEF", (205, 35, 45))]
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
        ws = display([w for w in WORDS if w["line"] == lid]); i = 0
        while i < len(ws):
            g = [ws[i]]; j = i + 1
            if not ws[i]["word"].startswith("$") and not re.search(r"[.,!?]$", ws[i]["word"]) and j < len(ws) and len(ws[i]["word"] + ws[j]["word"]) <= 13 and len(ws[i]["word"]) > 1 or (j < len(ws) and ws[i]["word"].lower() in ("a", "the")): g.append(ws[j]); j += 1
            out.append(dict(words=[re.sub(r"[.,!?]+$", "", w["word"]) for w in g], times=[(w["start"], w["end"]) for w in g], t0=g[0]["start"], t1=g[-1]["end"] + 0.25))
            i = j
    for c, nx in zip(out, out[1:]): c["t1"] = min(c["t1"], nx["t0"])
    return out
CH = chunks()
F_CAP = ImageFont.truetype(BLACK, 128)

def caption(img, t):
    c = next((c for c in CH if c["t0"] - 0.02 <= t < c["t1"]), None)
    if not c: return img
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    vis = [w for w, (a, b) in zip(c["words"], c["times"]) if t >= a - 0.02]
    gap = 30; total = sum(d.textlength(w, font=F_CAP) for w in vis) + gap * (len(vis) - 1); x = (W - total) / 2; y = H // 2
    for w, (a, b) in zip(c["words"], c["times"]):
        if t < a - 0.02: continue
        k = min(1.0, (t - a + 0.02) / 0.12)                               # 0.12 s from blurred to sharp, a small rise
        one = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(one)
        col = (255, 214, 0) if re.sub(r"[^a-z0-9]", "", w.lower()) in KEY else (255, 255, 255)
        od.text((x + 4, y + int(20 * (1 - k)) + 8), w, font=F_CAP, fill=(0, 0, 0, 150), anchor="lm")
        od.text((x, y + int(20 * (1 - k))), w, font=F_CAP, fill=col + (255,), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0, 255))
        if k < 1: one = one.filter(ImageFilter.GaussianBlur(8 * (1 - k)))
        layer = Image.alpha_composite(layer, one); x += d.textlength(w, font=F_CAP) + gap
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

def compose(f):
    t = f / FPS; src = os.path.join(SRC, f"{f:04d}.png")
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    img = flashback(img, t); img = vignette(img); img = chip(img, t); img = caption(img, t); img = emoji_pop(img, t)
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
            {"at": Wt("L06", "card"), "file": "Pop", "db": -15, "align": "peak", "pitch": 0.7}]
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(DST, "..", "qr3_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "qr3_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "qr3_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(ROOT, "..", "drafts", "phoneverse-qr-parking", "qr_parking_v3_test.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
