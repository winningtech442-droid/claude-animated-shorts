"""gift-cards_compose.py: Phoneverse EP5 "Pay with gift cards" (64.5 s; frames from gift-cards_scene.py). Adapted from compose_qr4.py.
540x960 Blender frames -> 1080x1920 with centre captions (1-2 words as spoken, key word yellow, display forms $500 / reportfraud.ftc.gov),
label chips (y=470, clear of the captions), emoji pops that end at their shot cut, a light vignette, then sound (Puck VO + synth SFX +
the original music_pluck bed + a quiet room bed) and the encode.
  python3 render/gift-cards_compose.py --redo        (from phoneverse_3d_studio/, after render/gift-cards_scene.py --frames 0 1560)
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EPD = os.path.join(ROOT, "..", "drafts", "phoneverse-gift-cards"); EP = os.path.join(EPD, "audio", "fit")
SRC = os.path.join(ROOT, "build", "gift-cards"); DST = os.path.join(ROOT, "build", "gift-cards_comp"); os.makedirs(DST, exist_ok=True)
FPS = 24; W, H = 1080, 1920; T_END = json.load(open(os.path.join(EP, "meta.json")))["T_END"]; NF = int(math.ceil(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
S = {r["id"]: r["start"] for r in TL}; E = {r["id"]: r["end"] for r in TL}
def Wt(line, word, end=False, n=0):
    hits = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?") == word]
    if len(hits) > n: return hits[n]["end"] if end else hits[n]["start"]
KEY = {"500", "hurry", "power", "hour", "numbers", "gone", "empty", "scammers", "grandson", "cloned", "voice", "hang", "store", "split",
       "slow", "scam", "company", "receipt", "money", "reportfraudftcgov", "gifts", "no", "mom", "follow", "nephew", "thank", "charity"}
FILLER = {"a", "an", "the", "to", "and", "it", "has", "of", "in", "at", "is", "your", "you", "with", "for", "so", "but", "her", "their", "before",
          "over", "off", "same", "that", "this", "me", "my", "i", "he", "him", "they", "on", "when", "if", "then", "be", "are", "about", "just", "go"}
SUBS = [(["five", "hundred", "dollars"], "$500"), (["gift", "cards"], "gift cards"), (["gift", "card"], "gift card"), (["power", "company"], "power company"), (["right", "away"], "right away"), (["report", "fraud", "dot", "f", "t", "c", "dot", "gov"], "reportfraud.ftc.gov")]
def display(ws):
    """spoken words -> caption tokens: merge spoken runs into what we show ("five hundred dollars" -> "$500")"""
    out, i = [], 0
    bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
    while i < len(ws):
        for seq, rep in SUBS:
            if [bare(w) for w in ws[i:i + len(seq)]] == seq:
                tail = re.sub(r"^[^.,!?]*", "", ws[i + len(seq) - 1]["word"])
                out.append(dict(word=rep + tail, start=ws[i]["start"], end=ws[i + len(seq) - 1]["end"])); i += len(seq); break
        else: out.append(ws[i]); i += 1
    return out
# shot cuts, same definitions as gift-cards_scene.py
T_SCAM = Wt("L13", "it's") - 0.1; T_LIKE = Wt("L19", "like") - 0.15; T_ASK = Wt("L15", "ask") - 0.1; T_STAY = Wt("L11", "stay") - 0.1
RED, GRN, DRK = (205, 35, 45), (30, 150, 80), (30, 30, 36)
CHIPS = [   # (t0, t1, text, colour)
    (Wt("L01", "five") + 0.1, S["L02"] - 0.1, "$500 IN GIFT CARDS", DRK),
    (S["L02"], Wt("L02", "lights"), "\"POWER COMPANY\"", RED),
    (Wt("L02", "lights"), S["L03"] - 0.1, "LIGHTS OFF IN 1 HOUR?!", RED),
    (Wt("L03", "read"), S["L04"] - 0.1, "CARD NUMBER + PIN", RED),
    (Wt("L04", "gone"), S["L05"] - 0.1, "$500 → $0", RED),
    (S["L05"], S["L06"] - 0.1, "CARDS: EMPTY", RED),
    (Wt("L06", "only"), S["L07"] - 0.1, "ONLY SCAMMERS ASK", RED),
    (S["L07"], S["L08"] - 0.1, "REAL ONES NEVER ASK", GRN),
    (Wt("L08", "emergency"), S["L09"] - 0.1, "\"EMERGENCY!\"", RED),
    (Wt("L09", "cloned"), S["L10"] - 0.1, "AI VOICE CLONE", RED),
    (S["L10"], S["L11"] - 0.1, "HANG UP · CALL BACK", GRN),
    (T_STAY, S["L12"] - 0.1, "STAYS ON THE LINE", RED),
    (Wt("L12", "split"), S["L13"] - 0.1, "SPLIT OVER 3 STORES", RED),
    (Wt("L13", "slow"), T_SCAM, "SLOW DOWN", GRN),
    (Wt("L14", "call"), S["L15"] - 0.1, "CALL THE CARD COMPANY", GRN),
    (S["L15"], S["L16"] - 0.1, "KEEP CARD + RECEIPT", GRN),
    (S["L16"], S["L17"] - 0.1, "REPORT IT", GRN),
    (Wt("L17", "gifts"), S["L18"] - 0.1, "GIFTS ONLY", GRN),
    (Wt("L18", "no"), S["L19"] - 0.1, "SAY NO", GRN),
    (S["L19"], T_LIKE, "SEND TO MOM", DRK, H // 2 + 240),   # QC pass 1: y=470 sat on her face
    (T_LIKE, S["L20"] - 0.1, "MOM: LIKE + FOLLOW", GRN),
    (Wt("L20", "nephew"), S["L21"] - 0.1, "MY NEPHEW LEO", DRK),
    (Wt("L21", "thank"), S["L22"] - 0.1, "THANK YOU: NEVER", RED),
    (S["L22"], T_END + 1, "NEXT: FAKE CHARITY TEXT", DRK)]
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
    cy = c[4] if len(c) > 4 else 470
    lay.paste(pill, (int(W / 2 - pill.width / 2), int(cy - pill.height / 2)), pill)
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")

F_EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)   # colour emoji font only renders at 109
def emo_sprite(ch, px):
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((80, 80), ch, font=F_EMO, embedded_color=True, anchor="mm")
    return e.resize((px, px), Image.LANCZOS)
# emoji pops: (time it lands, emoji, end = its shot cut)
EMOJI = [(Wt("L04", "gone"), "\U0001F631", S["L05"] - 0.1),          # $500 gone
         (Wt("L17", "gifts"), "\U0001F381", S["L18"] - 0.1),         # gifts. only gifts
         (Wt("L21", "forgot"), "\U0001F644", S["L22"] - 0.1)]           # the nephew never said thanks
def emoji_pop(img, t):
    for t0, ch, t1 in EMOJI:
        if t0 is None or not (t0 <= t < t1): continue
        k = min(1.0, (t - t0) / 0.2); sc = 0.4 + 0.6 * k + 0.25 * math.sin(k * math.pi)
        rot = 12 * math.sin((t - t0) * 9) * max(0.0, 1 - (t - t0) / 0.6)
        e = emo_sprite(ch, max(1, int(420 * sc))).rotate(rot, Image.BICUBIC, expand=True)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(e, (int(W / 2 - e.width / 2), int(H / 2 + 330 - e.height / 2)), e)
        img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    return img

END_FILLER = {"a", "an", "the", "to", "and", "of", "in", "at", "is", "your", "for", "so", "but", "her", "their", "over", "off", "on", "with", "my", "are", "be", "has"}
def chunks():
    """1-2 words per chunk as spoken; a chunk never ends on a filler (a 3rd word is taken only when that is the only way to avoid it)"""
    out = []
    bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
    punct = lambda w: re.search(r"[.,!?]$", w["word"])
    fill = lambda w: bare(w) in END_FILLER and not punct(w)
    for lid in [r["id"] for r in TL]:
        ws = display([w for w in WORDS if w["line"] == lid]); groups, i = [], 0
        while i < len(ws):
            g = [ws[i]]; i += 1
            while i < len(ws) and not punct(g[-1]) and len(g) < 3:
                if fill(g[-1]): g.append(ws[i]); i += 1; continue          # forced: never end on a filler
                if len(g) == 1 and not fill(ws[i]) and len(g[0]["word"] + ws[i]["word"]) <= 13: g.append(ws[i]); i += 1
                break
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
    # QC pass 1: soft dark halo behind the visible words, so captions separate from busy phone UI
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo); hx = x
    for w in vis:
        hd.text((hx, y), w, font=FC, fill=(0, 0, 0, 255), anchor="lm", stroke_width=34, stroke_fill=(0, 0, 0, 255)); hx += d.textlength(w, font=FC) + gap
    halo = halo.filter(ImageFilter.GaussianBlur(22)); halo.putalpha(halo.getchannel("A").point(lambda v: int(v * 0.5)))
    layer = Image.alpha_composite(layer, halo)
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
    if not os.path.exists(os.path.join(kit, "Pop.wav")): subprocess.run([py, os.path.join(mt, "synth_sfx.py"), kit], check=True)
    subprocess.run([py, os.path.join(HERE, "music_bed.py"), kit, str(T_END + 1)], check=True)
    subprocess.run([py, os.path.join(HERE, "music_pluck.py"), os.path.join(kit, "Pluck Bed.wav"), str(T_END + 2)], check=True)   # original, no licence needed
    cues = [{"type": "bed", "file": "Pluck Bed", "at": 0, "to": T_END, "db": MUSIC_DB, "fade_in": 0.05, "fade_out": 0.5},
            {"type": "bed", "file": "Street Bed", "at": 0, "to": T_END, "db": -27, "fade_in": 0.2, "fade_out": 0.5},
            {"at": 0.0, "file": "Whoosh 3", "db": -12, "align": "start"},                          # the spinner rack whips round
            {"at": Wt("L01", "five"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.1},   # the $500 tag
            {"at": Wt("L01", "hurry"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": S["L02"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L02", "lights"), "file": "Soft Hit", "db": -13, "align": "peak", "pitch": 0.7},
            {"at": Wt("L03", "scratch"), "file": "Shutter", "db": -15, "align": "peak", "pitch": 1.6},  # coin scratch
            {"at": Wt("L03", "scratch") + 0.25, "file": "Shutter", "db": -17, "align": "peak", "pitch": 1.8},
            {"at": Wt("L03", "read"), "file": "Tick", "db": -15, "align": "peak"},
            {"at": Wt("L04", "gone"), "file": "Soft Hit", "db": -10, "align": "peak"},               # gone
            {"at": Wt("L04", "gone") + 0.05, "file": "Pop", "db": -14, "align": "peak", "pitch": 0.9},  # emoji
            {"at": S["L05"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L06", "scammers"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": S["L08"] - 0.1, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L09", "cloned"), "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.6},
            {"at": Wt("L10", "hang"), "file": "Pop", "db": -14, "align": "peak", "pitch": 0.7},
            {"at": S["L11"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L12", "split"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.2},
            {"at": Wt("L13", "slow"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 0.8},
            {"at": T_SCAM + 0.1, "file": "Soft Hit", "db": -11, "align": "peak", "pitch": 1.3},       # the SCAM stamp
            {"at": Wt("L14", "call"), "file": "Pop", "db": -15, "align": "peak"},
            {"at": T_ASK, "file": "Shutter", "db": -13, "align": "peak"},                            # photo of card + receipt
            {"at": Wt("L16", "report"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},
            {"at": Wt("L17", "gifts") + 0.05, "file": "Pop", "db": -13, "align": "peak", "pitch": 1.2},  # the gift emoji
            {"at": Wt("L18", "no"), "file": "Soft Hit", "db": -11, "align": "peak"},
            {"at": S["L19"] - 0.1, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": S["L20"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L21", "forgot") + 0.05, "file": "Pop", "db": -13, "align": "peak", "pitch": 0.8},   # the eye-roll
            {"at": S["L22"] - 0.1, "file": "Whoosh 3", "db": -15, "align": "end"}]
    cues += [{"at": Wt("L07", "not", n=k), "file": "Tick", "db": -15, "align": "peak", "pitch": 0.9 + 0.15 * k} for k in range(3)]   # three crossed out
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(ROOT, "build", "gift-cards_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(ROOT, "build", "gift-cards_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(ROOT, "build", "gift-cards_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(EPD, "gift-cards_v1.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
