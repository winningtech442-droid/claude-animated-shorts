"""compose_menu.py: "The Menu Trick" frames -> 1080x1920 with the overlays -> mp4 with the final mix.
  - captions: the series' one-line system: Inter Black 88 px, key word yellow, at 70% height
  - the time card "FRIDAY · 6:42 PM" on the set-up
  - the red lock-on ring round the phone in the thief's view (the phone's screen position comes from the render's
    sidecar json, build/mt/NNNN.json)
  - STEP labels (red) for the trick, fix labels (green), the follow pill (mid-video ask), the share label at the end
  - the rewind: VHS lines, a jitter and a ◀◀ in the corner on "Rewind" and again into fix 1
  - slow motion: a soft vignette and a slight desaturation
  - the phone inserts, full screen over the scene blurred: his lock screen with the bank code; the settings paths
No black at the end: the last frame tilts down to the table and loops into frame 1.
Times come from the same anchors as menu_scene.py and sfx_menu.py (the voice timeline + word times).
  .venv/bin/python render/compose_menu.py --frames 0 1600
  .venv/bin/python render/compose_menu.py --encode 0 1558 --name final/menu_trick.mp4
"""
import argparse, json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import menu_ui as UI
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-menu-trick", "audio", "out")
ap = argparse.ArgumentParser(); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--encode", nargs=2, type=int)
ap.add_argument("--src", default="build/mt"); ap.add_argument("--dst", default="build/mt_out"); ap.add_argument("--name", default=None)
ap.add_argument("--redo", action="store_true", help="overwrite frames already composed")
ap.add_argument("--list", nargs="*", type=int)
a = ap.parse_args()
FPS, W, H = 24, 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    import glob
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
KEY = {"L01": "lift", "L02": "phone", "L03": "gone", "L04": "rewind", "L05": "dinner", "L06": "round", "L07": "easy", "L08": "hamper",
       "L09": "clever", "L10": "christmas", "L11": "mate", "L12": "under", "L13": "phone", "L14": "here", "L15": "voicemail",
       "L16": "hell", "L17": "follow", "L18": "stop", "L19": "zipped", "L20": "you", "L21": "aww", "L22": "grassing", "L23": "bank",
       "L24": "unlocked", "L25": "sorted", "L26": "nooo", "L27": "table"}
TLR = json.load(open(os.path.join(EP, "timeline.json"))); TL = {r["id"]: r for r in TLR}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def Wd(line, word, nth=0, end=False):
    hits = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?'\"…–:") == word]
    if not hits: return E[line] if end else S[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
def lerp(a, b, u): return a + (b - a) * u
def ease(u): return u * u * (3 - 2 * u)
def clamp(u): return max(0.0, min(1.0, u))
# ---- the same anchors as menu_scene.py
T_END = E["L27"] + 0.35
T_SET = S["L05"] - 0.3; T_REW = Wd("L04", "rewind"); T_REW2 = S["L19"] - 0.35
T_SLOW = (S["L12"] - 0.1, E["L12"] + 0.15)
T_INS_CODE = (Wd("L23", "bank") - 0.25, E["L23"] + 0.05); T_INS_SET = (S["L24"] - 0.05, E["L24"] + 0.1)
THIEF = (S["L07"] - 0.1, S["L08"] - 0.1)
RED_L, GREEN_L, DARK = (200, 30, 40), (20, 140, 70), (20, 20, 26)
LABELS = [(T_SET - 0.15, S["L07"] - 0.15, "FRIDAY · 6:42 PM", "card"),
          (S["L08"] - 0.05, S["L09"] - 0.05, "STEP 1: COVER IT", RED_L),
          (S["L10"] - 0.05, S["L11"] - 0.05, "STEP 2: MAKE YOU LOOK UP", RED_L),
          (E["L11"] - 0.1, E["L12"] - 0.2, "STEP 3: YOU SAID NO", RED_L),
          (S["L19"] - 0.05, E["L20"], "1. OFF THE TABLE", GREEN_L),
          (S["L22"] - 0.05, E["L23"] + 0.05, "2. HIDE LOCK SCREEN PREVIEWS", GREEN_L),
          (S["L27"] - 0.05, T_END, "SEND THIS TO THAT MATE", DARK)]
FOLLOW = (Wd("L17", "follow") - 0.1, E["L17"] + 0.15)
SN_END, T_FRZ = 2.0, 1.85                                  # cold open: the fake-out snatch freezes, a red X is stamped, smash cut to the pub


def chunks():
    out = []
    for lid, r in TL.items():
        if lid == "L26b": continue                           # You and Dani say the same words: one caption
        disp = r["text"].replace('"', "").split()
        ws = [w for w in WORDS if w["line"] == lid and (w["word"][:1].isalnum() or w["word"] == "[bleep]")]
        if not disp: continue
        if len(disp) != len(ws):
            t0, t1 = r["start"], r["end"]; ws = [dict(start=t0 + (t1 - t0) * i / len(disp), end=t0 + (t1 - t0) * (i + 1) / len(disp)) for i in range(len(disp))]
        n = len(disp); i = 0
        while i < n:
            grp = [disp[i]]; j = i + 1
            while j < n and len(grp) < 3 and len(" ".join(grp + [disp[j]])) <= 16 and not re.search(r"[.!?…,:]$", grp[-1]): grp.append(disp[j]); j += 1
            out.append(dict(line=lid, words=grp, times=[(ws[k]["start"], ws[k]["end"]) for k in range(i, j)], t0=ws[i]["start"], t1=ws[j - 1]["end"] + 0.18))
            i = j
    out.sort(key=lambda c: c["t0"])
    for c, nx in zip(out, out[1:]): c["t1"] = min(c["t1"], nx["t0"])
    return out
CH = chunks()


def caption(img, t):
    c = next((c for c in CH if c["t0"] - 0.03 <= t < c["t1"]), None)
    if not c: return img
    key = KEY.get(c["line"], "")
    d = ImageDraw.Draw(img); sizes = []
    for k, w in enumerate(c["words"]):
        speaking = c["times"][k][0] <= t < c["times"][k][1] + 0.05
        sizes.append((w, ImageFont.truetype(BLACK, 96 if speaking else 88)))
    gap = 22; total = sum(d.textlength(w, font=f) for w, f in sizes) + gap * (len(sizes) - 1)
    x = (W - total) / 2; y = int(H * 0.70)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(shadow)
    for w, f in sizes:
        sd.text((x + 5, y + 7), w, font=f, fill=(0, 0, 0, 170), anchor="lm"); x += d.textlength(w, font=f) + gap
    img = Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(img)
    x = (W - total) / 2
    for w, f in sizes:
        bare = re.sub(r"[^A-Za-z0-9']", "", w).lower().replace("'", "")
        col = (255, 214, 0) if key and bare == key else (255, 255, 255)
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(w, font=f) + gap
    return img.convert("RGB")


def labels(img, t):
    for t0, t1, s, colour in LABELS:
        if not (t0 <= t < t1): continue
        al = min(1.0, (t - t0) / 0.12, (t1 - t) / 0.15)
        lb = UI.time_card(s, al) if colour == "card" else UI.label(s, al, colour)
        sc = 1.0 + 0.15 * math.exp(-(t - t0) / 0.08)
        if lb.width * sc > W - 80: sc = (W - 80) / lb.width
        lb = lb.resize((int(lb.width * sc), int(lb.height * sc)), Image.BICUBIC)
        img = img.convert("RGBA"); img.alpha_composite(lb, (int((W - lb.width) / 2), int(H * 0.115))); img = img.convert("RGB")
    return img


def follow(img, t):
    """the mid-video ask: a Follow pill pops in, a finger taps it, it turns into Following ✓"""
    if not (FOLLOW[0] <= t < FOLLOW[1]): return img
    u = (t - FOLLOW[0]) / (FOLLOW[1] - FOLLOW[0]); al = min(1.0, (t - FOLLOW[0]) / 0.12, (FOLLOW[1] - t) / 0.15)
    done = u > 0.55; tap = clamp((u - 0.45) / 0.1); k = 1 - 0.08 * math.sin(math.pi * tap)
    f = ImageFont.truetype(BLACK, 64); s = "Following" if done else "+ Follow"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    bw, bh = int(520 * k), int(140 * k); cx, cy = W // 2, int(H * 0.17)
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), 40, fill=((60, 60, 72) if done else (238, 29, 82)) + (int(240 * al),))
    d.text((cx, cy), s, font=f, fill=(255, 255, 255, int(255 * al)), anchor="mm")
    sub = ImageFont.truetype(BLACK, 40); d.text((cx, cy + bh // 2 + 46), "for the next trick", font=sub, fill=(255, 255, 255, int(255 * al)), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, int(200 * al)))
    if 0.25 < u < 0.75:   # the fingertip
        r_ = 40; fx, fy = cx + 150, cy + 40 + int(90 * (1 - tap))
        d.ellipse((fx - r_, fy - r_, fx + r_, fy + r_), fill=(240, 200, 170, int(235 * al)), outline=(0, 0, 0, int(120 * al)), width=4)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def lock_ring(img, t, f):
    """the thief's view: a red ring locks onto the phone (two quick rings, then it holds and pulses)"""
    if not (THIEF[0] + 0.05 <= t < THIEF[1]): return img
    side = os.path.join(a.src, f"{f:04d}.json")
    if not os.path.exists(side): return img
    pj = json.load(open(side)).get("phone")
    if not pj: return img
    x, y = pj[0] * W, (1 - pj[1]) * H
    u = clamp((t - THIEF[0] - 0.05) / 0.25); r_ = lerp(260, 95, ease(u)) + 6 * math.sin(t * 12) * (u >= 1)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse((x - r_, y - r_, x + r_, y + r_), outline=(235, 30, 40, 235), width=12)
    for k in range(4):
        ang = k * math.pi / 2; d.line([(x + math.cos(ang) * (r_ + 10), y + math.sin(ang) * (r_ + 10)), (x + math.cos(ang) * (r_ + 50), y + math.sin(ang) * (r_ + 50))], fill=(235, 30, 40, 235), width=10)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def rewind_fx(img, t):
    spans = [(T_REW - 0.05, T_SET - 0.1), (T_REW2 - 0.05, T_REW2 + 0.45)]
    sp = next((s for s in spans if s[0] <= t < s[1]), None)
    if not sp: return img
    k = min(1.0, (t - sp[0]) / 0.1, (sp[1] - t) / 0.1)
    out = ImageEnhance.Color(img).enhance(1 - 0.6 * k)
    px = out.copy(); d = ImageDraw.Draw(px)
    import random
    rnd = random.Random(int(t * 1000))
    for _ in range(6):                     # tearing bands shifted sideways
        y0 = rnd.randint(0, H - 60); hgt = rnd.randint(12, 60); dx = rnd.randint(-40, 40)
        band = out.crop((0, y0, W, y0 + hgt)); px.paste(band, (dx, y0))
    for y in range(0, H, 6): d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
    out = Image.blend(out, px, 0.75 * k)
    d = ImageDraw.Draw(out); y0 = int(H * 0.2)
    for x0 in (70, 160):   # the rewind symbol: two left-pointing triangles
        d.polygon([(x0 + 90, y0), (x0 + 90, y0 + 110), (x0, y0 + 55)], fill=(255, 255, 255), outline=(0, 0, 0), width=5)
    return out


def slowmo(img, t):
    if not (T_SLOW[0] <= t < T_SLOW[1]): return img
    k = min(1.0, (t - T_SLOW[0]) / 0.2, (T_SLOW[1] - t) / 0.2)
    out = ImageEnhance.Color(img).enhance(1 - 0.35 * k)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-200, 0, W + 200, H), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(out, Image.blend(out, dark, 0.65 * k), vg)


def fake_out(img, t):
    """the belief, crossed out: slow-motion grade through the grab, then on the freeze a red X is slammed over it; a white flash on the cut"""
    if 0.5 <= t < T_FRZ:
        k = min(1.0, (t - 0.5) / 0.12) * 0.7
        out = ImageEnhance.Color(img).enhance(1 - 0.25 * k)
        vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-260, 60, W + 260, H - 60), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(170))
        return Image.composite(out, Image.blend(out, Image.new("RGB", (W, H), (0, 0, 0)), 0.55 * k), vg)
    if T_FRZ <= t < SN_END:
        u = clamp((t - T_FRZ) / 0.07); sc = lerp(2.4, 1.0, ease(u)); al = clamp((t - T_FRZ) / 0.03)
        out = ImageEnhance.Color(img).enhance(0.55); out = ImageEnhance.Brightness(out).enhance(0.8)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); cx, cy = W // 2 + int(10 * math.sin(t * 140) * (1 - u)), int(H * 0.40); r_ = int(330 * sc)
        for col, wd in (((0, 0, 0, int(255 * al)), 170 * sc), ((228, 24, 36, int(255 * al)), 120 * sc)):
            for sgn in (1, -1):
                d.line([(cx - r_, cy - sgn * r_), (cx + r_, cy + sgn * r_)], fill=col, width=int(wd))
        return Image.alpha_composite(out.convert("RGBA"), ov).convert("RGB")
    if SN_END <= t < SN_END + 0.07:
        return Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.55 * (1 - (t - SN_END) / 0.07))
    return img


def phone_insert_img(bg, scr, case, t, t0, t1, tilt=-4):
    bgb = bg.filter(ImageFilter.GaussianBlur(26)); bgb = Image.blend(bgb, Image.new("RGB", bgb.size, (0, 0, 0)), 0.35)
    z = 1.0 + 0.05 * ease(clamp((t - t0) / max(0.5, t1 - t0)))
    pw = int(700 * z); ph = int(pw * 1920 / 1080)
    phone = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0)); pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle((0, 0, pw + 60, ph + 60), 110, fill=case + (255,))
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 90, fill=255)
    phone.paste(scr.resize((pw, ph), Image.BICUBIC).convert("RGBA"), (30, 30), m)
    phone = phone.rotate(tilt, expand=True, resample=Image.BICUBIC)
    out = bgb.convert("RGBA"); out.alpha_composite(phone, (int((W - phone.width) / 2), int((H - phone.height) / 2 - 40)))
    return out.convert("RGB")


YCASE = (38, 140, 152)
def settings_screen(t):
    w = lambda x: Wd("L24", x)
    marks = [S["L24"] - 0.05, w("show"), w("when"), w("android") - 0.1, w("hide"), E["L24"] + 0.1]
    i = max(k for k in range(5) if marks[k] <= t) if t >= marks[0] else 0
    p = clamp((t - marks[i]) / max(0.2, marks[i + 1] - marks[i]))
    return [UI.settings_iphone(1, p), UI.settings_iphone(2, p), UI.settings_iphone(3, p), UI.settings_android(1, p), UI.settings_android(2, p)][i]
def inserts(img, t):
    for sp in (T_INS_CODE, T_INS_SET):
        if sp[0] <= t < sp[1]: break
    else: return img
    t0, t1 = sp
    if sp == T_INS_CODE:
        scr = UI.lock(True, 1, code=True, pop=clamp((t - t0 - 0.15) / 0.12), hl_code=clamp((t - Wd("L23", "codes")) / 0.2))
    else:
        scr = settings_screen(t)
    out = phone_insert_img(img, scr, YCASE, t, t0, t1)
    a_ = min(1.0, (t - t0) / 0.08, (t1 - t) / 0.08)
    return Image.blend(img, out, a_) if a_ < 1 else out


def compose(img, t, f):
    img = fake_out(img, t); img = lock_ring(img, t, f); img = slowmo(img, t); img = rewind_fx(img, t); img = inserts(img, t)
    img = labels(img, t); img = follow(img, t); img = caption(img, t)
    return img


if a.frames or a.list:
    os.makedirs(a.dst, exist_ok=True)
    frames = a.list if a.list else range(*a.frames)
    for f in frames:
        src = os.path.join(a.src, f"{f:04d}.png"); dst = os.path.join(a.dst, f"{f:04d}.png")
        if not os.path.exists(src) or (os.path.exists(dst) and not a.redo): continue
        img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
        compose(img, f / FPS, f).save(dst)
if a.encode:
    f0, f1 = a.encode; os.makedirs("final", exist_ok=True); out = a.name or "final/menu_trick.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(f0), "-i", os.path.join(a.dst, "%04d.png"),
                    "-ss", f"{f0 / FPS:.3f}", "-t", f"{(f1 - f0) / FPS:.3f}", "-i", os.path.join(EP, "final_mix.wav"),
                    "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("->", out)
