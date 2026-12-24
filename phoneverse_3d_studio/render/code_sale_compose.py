"""code_sale_compose.py: Phoneverse EP3 "The Code Sale": frames from code_sale_scene.py -> 1080x1920 with centre captions
(1-2 words as spoken, key word yellow), label chips, an emoji pop, then the sound (Puck VO + synth SFX + the original pluck bed) and the encode.
Built on compose_qr4.py. ALWAYS run with --redo after any change (otherwise old composited frames are reused).
  python3 render/code_sale_compose.py --redo      (from phoneverse_3d_studio/)
"""
import os, re, json, glob, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-code-sale", "audio", "ep")
SRC = os.path.join(ROOT, "build", "code_sale"); DST = os.path.join(ROOT, "build", "code_sale_comp"); os.makedirs(DST, exist_ok=True)
OUT = os.path.join(ROOT, "..", "drafts", "phoneverse-code-sale", "code_sale_v1.mp4")
FPS = 24; W, H = 1080, 1920; T_END = json.load(open(os.path.join(EP, "meta.json")))["t_end"]; NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
S = {r["id"]: r["start"] for r in TL}; E = {r["id"]: r["end"] for r in TL}
def Wt(line, word, end=False, n=0):
    h = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?'") == word]
    return (h[n]["end"] if end else h[n]["start"]) if len(h) > n else (E[line] if end else S[line])
KEY = {"150", "couch", "real", "code", "send", "never", "key", "number", "scammer", "other", "accounts", "name", "stop", "buyer", "only",
       "ever", "ftc", "scam", "back", "reportfraudftcgov", "neighbors", "not", "mom", "please", "nobody", "safe"}
FILLER = {"a", "an", "the", "to", "and", "it", "has", "of", "in", "at", "is", "your", "you", "with", "for", "so", "but", "her", "their", "before", "over",
          "off", "same", "that", "this", "me", "my", "i", "on", "he", "she", "if", "any", "who", "says", "was", "can", "more", "his", "its"}
CONNECT = {"a", "an", "the", "to", "and", "of", "in", "at", "for", "with", "on", "your", "my", "her", "his", "their", "its", "but", "so", "if",
           "that", "who", "he", "she", "i", "any"}   # a chunk may not END on one of these
SUBS = [(["a", "hundred", "and", "fifty", "dollars"], "$150"), (["report", "fraud", "dot", "f", "t", "c", "dot", "gov"], "reportfraud.ftc.gov")]
def display(ws):
    out, i = [], 0
    bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
    while i < len(ws):
        if ws[i].get("display"):          # an expanded {display|spoken} token: show the display form once
            j = i
            while j + 1 < len(ws) and ws[j + 1].get("display") == ws[i]["display"] and ws[j + 1]["start"] >= ws[j]["end"] - 1e-3 and j - i < 10: j += 1
            out.append(dict(word=ws[i]["display"], start=ws[i]["start"], end=ws[j]["end"])); i = j + 1; continue
        for seq, rep in SUBS:
            if [bare(w) for w in ws[i:i + len(seq)]] == seq:
                tail = re.sub(r"^[^.,!?]*", "", ws[i + len(seq) - 1]["word"])
                out.append(dict(word=rep + tail, start=ws[i]["start"], end=ws[i + len(seq) - 1]["end"])); i += len(seq); break
        else: out.append(ws[i]); i += 1
    return out
R_, G_, D_ = (205, 35, 45), (30, 150, 80), (30, 30, 36)
CHIPS = [
    (Wt("L01", "messages"), S["L02"] - 0.1, "GRAY COUCH · $150", D_),
    (S["L02"], S["L03"] - 0.1, "\u201cCHECKING YOU'RE REAL\u201d", D_),
    (Wt("L03", "code"), S["L04"] - 0.1, "A CODE TO YOUR PHONE", D_),
    (Wt("L04", "send"), S["L05"] - 0.1, "YOU SEND THE CODE", R_),
    (Wt("L05", "never"), S["L06"] - 0.1, "NO-SHOW", R_),
    (S["L06"], S["L07"] - 0.1, "NOT PROOF", R_),
    (Wt("L07", "key"), S["L08"] - 0.1, "THE KEY TO YOUR NUMBER", R_),
    (S["L08"], S["L09"] - 0.1, "A NUMBER TIED TO YOURS", R_),
    (S["L09"], S["L10"] - 0.1, "SCAMS SENT BEHIND YOU", R_),
    (Wt("L10", "open"), S["L11"] - 0.1, "ACCOUNTS IN YOUR NAME", R_),
    (Wt("L11", "stop"), S["L12"] - 0.1, "STOP", R_),
    (S["L12"], S["L13"] - 0.1, "REAL BUYERS: NO CODE", G_),
    (S["L13"], Wt("L13", "so"), "CODES ARE ONLY FOR YOU", G_),
    (Wt("L13", "so"), S["L14"] - 0.1, "DIDN'T ASK? DON'T SHARE", G_),
    (S["L14"], S["L15"] - 0.1, "FTC: A SCAM, EVERY TIME", G_),
    (S["L15"], S["L16"] - 0.1, "TAKE YOUR NUMBER BACK", G_),
    (S["L16"], S["L17"] - 0.1, "REPORT IT", G_),
    (S["L17"], S["L18"] - 0.1, "STILL SENDING CODES", R_),
    (S["L19"], Wt("L19", "tell"), "SEND TO MOM", D_),
    (Wt("L19", "tell"), S["L20"] - 0.1, "MOM: LIKE + FOLLOW", G_),
    (S["L20"], S["L21"] - 0.1, "MOM'S BREAD MAKER · $40", D_),
    (S["L21"], S["L22"] - 0.1, "READS CODES TO ANYONE", R_),
    (Wt("L22", "nobody"), S["L23"] - 0.1, "STILL UNSOLD", D_),
    (S["L23"], T_END, "NEXT: THE \u201cSAFE ACCOUNT\u201d CALL", D_)]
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
# emoji pops: (line, word after which it lands, emoji, hold seconds); each ends before the next shot
EMOJI = [("L22", "nobody", "\U0001F629", 0.9)]   # pops on "Nobody", gone by the cut to the tease (S L23 - 0.1)
def emoji_pop(img, t):
    for line, word, ch, hold in EMOJI:
        t0 = Wt(line, word); hold = min(hold, S["L23"] - 0.1 - t0)
        if t0 is None or not (t0 <= t < t0 + hold): continue
        k = min(1.0, (t - t0) / 0.2); sc = 0.4 + 0.6 * k + 0.25 * math.sin(k * math.pi)       # overshoot pop
        rot = 12 * math.sin((t - t0) * 9) * max(0.0, 1 - (t - t0) / 0.6)                        # a little shake, then still
        e = emo_sprite(ch, max(1, int(480 * sc))).rotate(rot, Image.BICUBIC, expand=True)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(e, (int(W / 2 - e.width / 2), int(H / 2 + 380 - e.height / 2)), e)   # clear of the centre caption even at overshoot
        img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    return img

def chunks():
    out = []
    for lid in [r["id"] for r in TL]:
        ws = display([w for w in WORDS if w["line"] == lid])
        bare = lambda w: re.sub(r"[^a-z0-9]", "", w["word"].lower())
        punct = lambda w: re.search(r"[.,!?]$", w["word"])
        L = lambda g: len(" ".join(w["word"] for w in g))
        filler = lambda w: bare(w) in CONNECT and not punct(w)
        groups, i = [], 0
        while i < len(ws):          # 1-2 words; 3 only when 2 would end on a filler ("to your phone"); never ends on a filler mid-line
            g = [ws[i]]; i += 1
            while i < len(ws) and not punct(g[-1]):
                nxt = g + [ws[i]]
                if len(g) < 2 and (L(nxt) <= 16 or filler(g[-1])): g = nxt; i += 1; continue
                if len(g) == 2 and filler(g[-1]) and L(nxt) <= 20: g = nxt; i += 1; continue
                break
            while len(g) > 1 and filler(g[-1]) and i < len(ws): g.pop(); i -= 1
            if len(g) == 2 and i < len(ws) and (i == len(ws) - 1 or punct(ws[i])) and not punct(g[-1]) and not filler(g[0]):
                g.pop(); i -= 1      # never strand the last word of a phrase alone ("don't share | it.") -> "don't | share it."
            groups.append(g)
        k = 0
        while k < len(groups) - 1:  # a chunk still ending on a filler (e.g. a lone "It") takes the next chunk's first word
            g = groups[k]
            if filler(g[-1]):
                g.append(groups[k + 1].pop(0))
                if not groups[k + 1]: groups.pop(k + 1)
                continue
            k += 1
        for k in range(len(groups) - 1, 0, -1):   # a stranded tiny word ("it", "me") rejoins the chunk before it: "and report it"
            g, pv = groups[k], groups[k - 1]
            if len(g) == 1 and len(bare(g[0])) <= 3 and len(pv) <= 2 and not punct(pv[-1]): pv.append(groups.pop(k)[0])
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
    t = f / FPS; img = Image.open(os.path.join(SRC, f"{f:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    img = vignette(img); img = chip(img, t); img = caption(img, t); img = emoji_pop(img, t)
    img.save(os.path.join(DST, f"{f:04d}.png"))

MUSIC_DB = float(os.environ.get("MUSIC_DB", "-3"))
def sound():
    kit = os.path.join(ROOT, "build", "sfxkit"); mt = os.path.join(ROOT, "..", "drafts", "motion-test")
    py = os.path.join(ROOT, ".venv_kokoro", "bin", "python")
    if not os.path.exists(kit): subprocess.run([py, os.path.join(mt, "synth_sfx.py"), kit], check=True)
    subprocess.run([py, os.path.join(HERE, "music_pluck.py"), os.path.join(kit, "Pluck Bed.wav"), str(T_END + 2)], check=True)   # original track
    cues = [{"type": "bed", "file": "Pluck Bed", "at": 0, "to": T_END, "db": MUSIC_DB, "fade_in": 0.05, "fade_out": 0.4},
            {"at": 0.0, "file": "Whoosh 3", "db": -13, "align": "start"},                      # the sale sign swings through
            {"at": Wt("L01", "messages"), "file": "Pop", "db": -14, "align": "peak", "pitch": 1.2},
            {"at": Wt("L01", "messages") + 0.25, "file": "Pop", "db": -16, "align": "peak", "pitch": 1.4},
            {"at": Wt("L03", "code"), "file": "Tick", "db": -14, "align": "peak", "pitch": 1.2},  # the code text lands
            {"at": Wt("L04", "send"), "file": "Whoosh 1", "db": -15, "align": "peak", "pitch": 1.3},  # sent
            {"at": Wt("L05", "never"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 0.8},
            {"at": Wt("L07", "key"), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.7},    # the key locks in
            {"at": Wt("L07", "key") + 0.1, "file": "Shutter", "db": -15, "align": "peak", "pitch": 0.6},
            {"at": S["L09"] - 0.1, "file": "Whoosh 2", "db": -18, "align": "end"},
            {"at": Wt("L10", "open"), "file": "Soft Hit", "db": -13, "align": "peak", "pitch": 1.1},
            {"at": Wt("L11", "stop"), "file": "Soft Hit", "db": -11, "align": "peak"},          # STOP
            {"at": Wt("L12", "buy"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},  # the cash handed over
            {"at": Wt("L13", "ever"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": E["L15"] - 0.3, "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},    # number is yours again
            {"at": Wt("L18", "not"), "file": "Soft Hit", "db": -12, "align": "peak", "pitch": 1.2},
            {"at": Wt("L19", "like"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.4},
            {"at": Wt("L22", "it", True), "file": "Pop", "db": -13, "align": "peak", "pitch": 0.9},
            {"at": S["L23"] - 0.1, "file": "Whoosh 3", "db": -15, "align": "end"}]
    cues += [{"at": c[0], "file": "Tick", "db": -22, "align": "peak", "pitch": 1.2} for c in CHIPS]
    cj = os.path.join(DST, "..", "code_sale_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "code_sale_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "code_sale_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo_full.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{T_END},asplit[v][vk];[1:a]apad,atrim=0:{T_END}[s];[s][vk]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bed];"
                    f"[v][bed]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{T_END}[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(NF / FPS), "-movflags", "+faststart", OUT], check=True)
    print("->", os.path.abspath(OUT))
