"""compose_safe.py: Phoneverse EP4 "The Safe Account Call" (frames from safe_scene.py). Built on compose_qr4.py:
540x960 Blender frames -> 1080x1920, centre captions (1-2 words as spoken, key word yellow, long words shrink), label chips
below the chip band rule (y=470 band, nothing else above y 600), one emoji pop, a light vignette; Puck VO + synth SFX + the
original pluck bed; loudnorm -14 LUFS. Always run with --redo after any change.
  python3 render/compose_safe.py --redo
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-safe-account", "audio", "fit")
SRC = os.path.join(ROOT, "build", "safe"); DST = os.path.join(ROOT, "build", "safe_comp"); os.makedirs(DST, exist_ok=True)
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
FPS = 24; W, H = 1080, 1920; T_END = round(TL[-1]["end"] + 0.45, 2); NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
S = {r["id"]: r["start"] for r in TL}; E = {r["id"]: r["end"] for r in TL}
def Wt(line, word, end=False, n=0):
    h = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?'") == word]
    if len(h) > n: return h[n]["end"] if end else h[n]["start"]
    print("WARN", line, word); return E[line] if end else S[line]
KEY = {"bank's", "danger", "caller", "id", "hacker", "safe", "account", "scammer", "faked", "reverse", "gone", "stop", "never", "only",
       "scammers", "hang", "up", "flip", "back", "truth", "already", "reportfraud.ftc.gov", "same", "neighbors", "not", "mom", "holiday", "piggy", "gift", "cards", "send"}
FILLER = {"a", "an", "the", "to", "and", "it", "has", "of", "in", "at", "is", "your", "you", "with", "for", "so", "but", "her", "their", "before", "over", "off", "same", "that", "this", "me", "my", "i", "on", "he", "they", "will", "when", "then", "are", "even", "every", "just", "do", "our", "his"}
SUBS = [(["report", "fraud", "dot", "f", "t", "c", "dot", "gov"], "reportfraud.ftc.gov")]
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
RD, GR, DK = (205, 35, 45), (30, 150, 80), (30, 30, 36)
CHIPS = [
    (Wt("L01", "fraud"), S["L02"] - 0.1, "INCOMING: \"YOUR BANK\"", DK),
    (S["L02"], S["L03"] - 0.1, "LOOKS REAL", DK),
    (S["L03"], Wt("L03", "inside"), "\"SUSPICIOUS LOGIN\"", RD),
    (Wt("L03", "inside"), S["L04"] - 0.1, "THE \"HACKER\"", RD),
    (Wt("L04", "safe"), S["L05"] - 0.1, "\"MOVE IT ALL. NOW.\"", RD),
    (S["L05"], S["L06"] - 0.1, "\"TELL NO ONE\"", RD),
    (Wt("L06", "scammer"), S["L07"] - 0.1, "SAFE ACCOUNT = SCAMMER'S", RD),
    (Wt("L07", "faked"), S["L08"] - 0.1, "CALLER ID CAN BE FAKED", RD),
    (S["L08"], S["L09"] - 0.1, "HARD TO REVERSE", RD),
    (Wt("L09", "gone"), S["L10"] - 0.1, "BALANCE: $0.00", RD),
    (Wt("L10", "stop"), S["L11"] - 0.1, "STOP", RD),
    (Wt("L11", "never"), S["L12"] - 0.1, "REAL BANKS NEVER ASK", GR),
    (S["L12"], S["L13"] - 0.1, "ONLY SCAMMERS", RD),
    (Wt("L13", "hang"), S["L14"] - 0.1, "HANG UP", GR),
    (S["L14"], S["L15"] - 0.1, "FLIP YOUR CARD", GR),
    (S["L15"], S["L16"] - 0.1, "CALL THE NUMBER ON THE BACK", GR),
    (S["L16"], S["L17"] - 0.1, "THE REAL BANK", GR),
    (S["L17"], S["L18"] - 0.1, "ALREADY SENT? CALL NOW", GR),
    (S["L18"], S["L19"] - 0.1, "REPORT IT", GR),
    (S["L19"], S["L20"] - 0.1, "SAME SCRIPT, EVERY DAY", RD),
    (S["L20"], S["L21"] - 0.1, "STILL PICKING UP", RD),
    (S["L22"], Wt("L22", "tell"), "DON'T SEND IT...", DK),
    (Wt("L22", "tell"), S["L23"] - 0.1, "MOM: LIKE + FOLLOW", GR),
    (S["L23"], S["L24"] - 0.1, "SCAMMER SHOPPING FUND", RD),
    (S["L25"], T_END, "NEXT: GIFT CARD SCAM", DK)]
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
EMOJI = [("L24", "bank", "\U0001F605", 1.0)]
def emoji_pop(img, t):
    for line, word, ch, hold in EMOJI:
        t0 = Wt(line, word, True); hold = min(hold, max(0.3, T_END - t0))
        if t0 is None or not (t0 <= t < t0 + hold): continue
        k = min(1.0, (t - t0) / 0.2); sc = 0.4 + 0.6 * k + 0.25 * math.sin(k * math.pi)
        rot = 12 * math.sin((t - t0) * 9) * max(0.0, 1 - (t - t0) / 0.6)
        e = emo_sprite(ch, max(1, int(420 * sc))).rotate(rot, Image.BICUBIC, expand=True)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(e, (int(W / 2 - e.width / 2), int(H / 2 + 360 - e.height / 2)), e)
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

LOW = [(17.55, 20.4), (47.48, 48.58)]   # laptop close-ups: the caption drops below the caller-ID fields
def caption(img, t):
    c = next((c for c in CH if c["t0"] - 0.02 <= t < c["t1"]), None)
    if not c: return img
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    vis = [w for w, (a, b) in zip(c["words"], c["times"]) if t >= a - 0.02]
    FC = F_CAP; full = sum(d.textlength(w, font=F_CAP) for w in c["words"]) + 30 * (len(c["words"]) - 1)
    if full > W - 90: FC = ImageFont.truetype(BLACK, int(128 * (W - 90) / full))      # long chunks (the web address) shrink to fit
    gap = 30; total = sum(d.textlength(w, font=FC) for w in vis) + gap * (len(vis) - 1); x = (W - total) / 2; y = int(H * 0.74) if any(a <= t < b for a, b in LOW) else H // 2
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
    subprocess.run([py, os.path.join(HERE, "music_pluck.py"), os.path.join(kit, "Pluck Bed.wav"), str(T_END + 2)], check=True)   # original track
    cues = [{"type": "bed", "file": "Pluck Bed", "at": 0, "to": T_END, "db": MUSIC_DB, "fade_in": 0.05, "fade_out": 0.4},
            {"type": "bed", "file": "Street Bed", "at": 0, "to": T_END, "db": -24, "fade_in": 0.2, "fade_out": 0.4},
            {"at": 0.0, "file": "Whoosh 3", "db": -13, "align": "start"},                       # the car tearing past, the rush in
            {"at": 0.15, "file": "Tick", "db": -15, "align": "peak", "pitch": 1.4}, {"at": 0.45, "file": "Tick", "db": -15, "align": "peak", "pitch": 1.4},
            {"at": 0.9, "file": "Tick", "db": -15, "align": "peak", "pitch": 1.4},              # the phone buzzing
            {"at": Wt("L01", "danger"), "file": "Soft Hit", "db": -12, "align": "peak"},
            {"at": Wt("L02", "name"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.2},   # the "Verified" badge
            {"at": Wt("L03", "inside") - 0.1, "file": "Whoosh 2", "db": -17, "align": "end"},
            {"at": Wt("L04", "fast"), "file": "Soft Hit", "db": -13, "align": "peak", "pitch": 1.2},
            {"at": Wt("L06", "scammer"), "file": "Soft Hit", "db": -11, "align": "peak"},
            {"at": Wt("L07", "faked"), "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.6},
            {"at": Wt("L09", "send"), "file": "Pop", "db": -12, "align": "peak", "pitch": 0.8},       # Send tapped
            {"at": Wt("L09", "gone"), "file": "Soft Hit", "db": -11, "align": "peak", "pitch": 0.8},
            {"at": Wt("L10", "stop"), "file": "Soft Hit", "db": -10, "align": "peak"},             # STOP
            {"at": S["L11"] - 0.1, "file": "Whoosh 1", "db": -19, "align": "end"},
            {"at": Wt("L13", "up"), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.7},         # hung up
            {"at": Wt("L14", "flip"), "file": "Whoosh 1", "db": -18, "align": "peak", "pitch": 1.6},  # the card flips
            {"at": Wt("L16", "truth"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.3},
            {"at": S["L19"] - 0.1, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L21", "not"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": Wt("L24", "piggy") + 0.4, "file": "Tick", "db": -12, "align": "peak", "pitch": 2.0},   # the coin drops in
            {"at": Wt("L24", "bank", True), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.9},
            {"at": S["L25"] - 0.1, "file": "Whoosh 3", "db": -15, "align": "end"}]
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(DST, "..", "safe_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "safe_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "safe_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,atrim=0:{T_END}[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(ROOT, "..", "drafts", "phoneverse-safe-account", "safe_account_v1.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
