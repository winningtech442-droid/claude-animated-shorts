"""compose_tm.py: "The Ten Minutes" frames -> 1080x1920 with the overlays -> mp4 with the final mix.
  - captions: the series' one-line system (Inter Black 88 px, key word yellow, at 70% height)
  - the hook label THE NEXT 10 MINUTES on frame 1; STEP labels (red) for the trick; MINUTE 1 time card; fix labels (green);
    the follow pill after the twist; the share label at the end
  - slow motion through the grab: a vignette and a slight desaturation
  - phone inserts, full screen over the scene blurred: the found text and the fake sign-in; the sign-in PEELS off to show
    the Rider's grin; the browser steps (iCloud, Android); the two calls; the found text crossed out
  - the rewind: VHS lines and a jitter back to the pavement
No black at the end: the last shot cranes down to kerb level and loops into frame 1.
Times come from the same anchors as tm_scene.py and sfx_tm.py (the voice timeline + word times).
  .venv/bin/python render/compose_tm.py --frames 0 1600
  .venv/bin/python render/compose_tm.py --encode 0 1497 --name final/ten_minutes.mp4
"""
import argparse, json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import menu_ui as MU
import tm_ui as UI
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-ten-minutes", "audio", "out")
ap = argparse.ArgumentParser(); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--encode", nargs=2, type=int)
ap.add_argument("--src", default="build/tm"); ap.add_argument("--dst", default="build/tm_out"); ap.add_argument("--name", default=None)
ap.add_argument("--redo", action="store_true", help="overwrite frames already composed")
ap.add_argument("--list", nargs="*", type=int)
a = ap.parse_args()
FPS, W, H = 24, 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    import glob
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
KEY = {"L01": "minutes", "L02": "photos", "L03": "prize", "L04": "boots", "L05": "clever", "L06": "found", "L07": "found", "L08": "never",
       "L09": "sold", "L10": "joking", "L11": "follow", "L12": "running", "L13": "lost", "L14": "lost", "L15": "locked", "L16": "freeze",
       "L16b": "frozen", "L17": "him", "L17b": "opened", "L18": "report", "L19": "send"}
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
# ---- the same anchors as tm_scene.py
T_END = E["L19"] + 0.35
SLO0, SLO_T = 0.4, 1.4
T_REW = S["L12"] + 0.2
T_PEEL = (Wd("L08", "that") - 0.15, Wd("L08", "that") + 0.45)
T_INS_FOUND = (Wd("L07", "thank") - 0.1, T_PEEL[0])
T_INS_WEB = (Wd("L13", "phone") + 0.25, E["L14"] + 0.1)
T_INS_CALL = (Wd("L16", "call") - 0.05, E["L16"] + 0.05)
T_INS_X = (S["L17"] - 0.05, Wd("L17", "never") - 0.05)
RED_L, GREEN_L, DARK = (200, 30, 40), (20, 140, 70), (20, 20, 26)
LABELS = [(0.12, S["L02"] - 0.1, "THE NEXT 10 MINUTES", DARK),
          (S["L03"] - 0.1, S["L04"] - 0.1, "STEP 1: GRAB IT", RED_L),
          (S["L06"] + 0.6, S["L07"] - 0.1, "STEP 2: SAY IT'S FOUND", RED_L),
          (S["L09"] - 0.1, S["L10"] - 0.1, "STEP 3: OFF HER ACCOUNT", RED_L),
          (T_REW + 0.3, S["L13"] + 0.75, "MINUTE 1", "card"),
          (S["L13"] + 0.75, S["L16"] - 0.1, "1. LOST MODE", GREEN_L),
          (S["L16"] - 0.1, S["L17"] - 0.1, "2. BANK, THEN NETWORK", GREEN_L),
          (S["L17"] - 0.1, S["L18"] - 0.1, "3. NEVER REMOVE IT", GREEN_L),
          (S["L18"] - 0.1, S["L19"] - 0.1, "4. REPORT IT", GREEN_L),
          (S["L19"] - 0.05, T_END, "SEND THIS TO THEM", DARK)]
FOLLOW = (Wd("L11", "follow") - 0.1, E["L11"] + 0.15)


def chunks():
    out = []
    for lid, r in TL.items():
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
        lb = MU.time_card(s, al) if colour == "card" else MU.label(s, al, colour)
        sc = 1.0 + 0.15 * math.exp(-(t - t0) / 0.08)
        if lb.width * sc > W - 80: sc = (W - 80) / lb.width
        lb = lb.resize((int(lb.width * sc), int(lb.height * sc)), Image.BICUBIC)
        img = img.convert("RGBA"); img.alpha_composite(lb, (int((W - lb.width) / 2), int(H * 0.115))); img = img.convert("RGB")
    return img


def follow(img, t):
    if not (FOLLOW[0] <= t < FOLLOW[1]): return img
    u = (t - FOLLOW[0]) / (FOLLOW[1] - FOLLOW[0]); al = min(1.0, (t - FOLLOW[0]) / 0.12, (FOLLOW[1] - t) / 0.15)
    done = u > 0.55; tap = clamp((u - 0.45) / 0.1); k = 1 - 0.08 * math.sin(math.pi * tap)
    f = ImageFont.truetype(BLACK, 64); s = "Following" if done else "+ Follow"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    bw, bh = int(520 * k), int(140 * k); cx, cy = W // 2, int(H * 0.17)
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), 40, fill=((60, 60, 72) if done else (238, 29, 82)) + (int(240 * al),))
    d.text((cx, cy), s, font=f, fill=(255, 255, 255, int(255 * al)), anchor="mm")
    sub = ImageFont.truetype(BLACK, 40); d.text((cx, cy + bh // 2 + 46), "for the next trick", font=sub, fill=(255, 255, 255, int(255 * al)), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, int(200 * al)))
    if 0.25 < u < 0.75:
        r_ = 40; fx, fy = cx + 150, cy + 40 + int(90 * (1 - tap))
        d.ellipse((fx - r_, fy - r_, fx + r_, fy + r_), fill=(240, 200, 170, int(235 * al)), outline=(0, 0, 0, int(120 * al)), width=4)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def rewind_fx(img, t):
    sp = (T_REW - 0.05, T_REW + 0.45)
    if not (sp[0] <= t < sp[1]): return img
    k = min(1.0, (t - sp[0]) / 0.1, (sp[1] - t) / 0.1)
    out = ImageEnhance.Color(img).enhance(1 - 0.6 * k)
    px = out.copy(); d = ImageDraw.Draw(px)
    import random
    rnd = random.Random(int(t * 1000))
    for _ in range(6):
        y0 = rnd.randint(0, H - 60); hgt = rnd.randint(12, 60); dx = rnd.randint(-40, 40)
        band = out.crop((0, y0, W, y0 + hgt)); px.paste(band, (dx, y0))
    for y in range(0, H, 6): d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
    out = Image.blend(out, px, 0.75 * k)
    d = ImageDraw.Draw(out); y0 = int(H * 0.2)
    for x0 in (70, 160):
        d.polygon([(x0 + 90, y0), (x0 + 90, y0 + 110), (x0, y0 + 55)], fill=(255, 255, 255), outline=(0, 0, 0), width=5)
    return out


def slowmo(img, t):
    if not (SLO0 <= t < SLO_T + 0.1): return img
    k = min(1.0, (t - SLO0) / 0.12, (SLO_T + 0.1 - t) / 0.12) * 0.7
    out = ImageEnhance.Color(img).enhance(1 - 0.25 * k)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-260, 60, W + 260, H - 60), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(170))
    return Image.composite(out, Image.blend(out, Image.new("RGB", (W, H), (0, 0, 0)), 0.55 * k), vg)


def phone_insert_img(bg, scr, case, t, t0, t1, tilt=-4):
    bgb = bg.filter(ImageFilter.GaussianBlur(26)); bgb = Image.blend(bgb, Image.new("RGB", bgb.size, (0, 0, 0)), 0.35)
    z = 1.0 + 0.05 * ease(clamp((t - t0) / max(0.5, t1 - t0)))
    pw = int(700 * z); ph = int(pw * 1920 / 1080)
    phone = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0)); pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle((0, 0, pw + 60, ph + 60), 110, fill=case + (255,))
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 90, fill=255)
    phone.paste(scr.convert("RGB").resize((pw, ph), Image.BICUBIC).convert("RGBA"), (30, 30), m)
    phone = phone.rotate(tilt, expand=True, resample=Image.BICUBIC)
    out = bgb.convert("RGBA"); out.alpha_composite(phone, (int((W - phone.width) / 2), int((H - phone.height) / 2 - 40)))
    return out.convert("RGB")


BCASE = (22, 22, 26)
def step_of(t, marks):
    """marks [(t, value), ...] -> (value, progress 0..1 to the next mark)"""
    i = max(k for k in range(len(marks)) if marks[k][0] <= t) if t >= marks[0][0] else 0
    t1 = marks[i + 1][0] if i + 1 < len(marks) else marks[i][0] + 0.8
    return marks[i][1], clamp((t - marks[i][0]) / max(0.2, t1 - marks[i][0]))
def found_screen(t):
    v, p = step_of(t, [(T_INS_FOUND[0], "text"), (Wd("L07", "god") + 0.1, "sign"), (T_PEEL[0], "end")])
    return UI.found_text(1.0) if v == "text" else UI.fake_signin(min(1.0, p * 1.05))
def web_screen(t):
    w13 = lambda x: Wd("L13", x); w14 = lambda x, n=0: Wd("L14", x, n)
    marks = [(T_INS_WEB[0], ("w", 1, False)), (w13("eye-cloud"), ("w", 1, True)), (w13("find") + 0.3, ("w", 2, True)), (w13("lost") - 0.15, ("w", 3, True)),
             (w13("no") - 0.1, ("w", 4, True)), (w14("android", 1) - 0.1, ("h", 1, True)), (w14("then") - 0.1, ("h", 2, True)), (w14("lost") + 0.1, ("h", 3, True))]
    (kind, step, live), p = step_of(t, marks)
    if not live: p = 0.0
    return UI.find_web(step, p) if kind == "w" else UI.find_hub(step, p)
def call_screen(t):
    if t < Wd("L16", "then") - 0.05: return UI.call("My bank", clamp((t - T_INS_CALL[0]) / 1.5), "Freeze my cards, please")
    return UI.call("My network", clamp((t - Wd("L16", "then")) / 1.2), "Block my SIM, please")


def inserts(img, t):
    if T_PEEL[0] <= t < T_PEEL[1]:          # the fake page peels away from the bottom-right corner: his grin underneath
        u = ease(clamp((t - T_PEEL[0]) / (T_PEEL[1] - T_PEEL[0])))
        cover = phone_insert_img(img, UI.fake_signin(1.0), BCASE, t, *T_INS_FOUND)
        mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
        ex, ey = W - int(W * 2.2 * u), H - int(H * 1.6 * u)
        md.polygon([(W, H), (ex, H), (W, ey)], fill=255)
        out = Image.composite(img, cover, mask); d = ImageDraw.Draw(out)
        if 0 < u < 1: d.line([(ex, H), (W, ey)], fill=(255, 255, 255), width=10)
        return out
    for sp, fn in ((T_INS_FOUND, found_screen), (T_INS_WEB, web_screen), (T_INS_CALL, call_screen), (T_INS_X, None)):
        if sp[0] <= t < sp[1]: break
    else: return img
    t0, t1 = sp
    if fn is None: scr = UI.found_text(1.0, cross=clamp((t - Wd("L17", "him") + 0.1) / 0.3))
    else: scr = fn(t)
    out = phone_insert_img(img, scr, BCASE, t, t0, t1)
    a_ = min(1.0, (t - t0) / 0.08, (t1 - t) / 0.08) if sp != T_INS_FOUND else min(1.0, (t - t0) / 0.08)
    return Image.blend(img, out, a_) if a_ < 1 else out


def compose(img, t, f):
    img = slowmo(img, t); img = rewind_fx(img, t); img = inserts(img, t)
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
    f0, f1 = a.encode; os.makedirs("final", exist_ok=True); out = a.name or "final/ten_minutes.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(f0), "-i", os.path.join(a.dst, "%04d.png"),
                    "-ss", f"{f0 / FPS:.3f}", "-t", f"{(f1 - f0) / FPS:.3f}", "-i", os.path.join(EP, "final_mix.wav"),
                    "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("->", out)
