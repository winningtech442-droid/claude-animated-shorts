"""compose_part5.py: Part 5 frames -> 1080x1920 with the episode's overlays -> mp4 with the final mix.
  - captions: the same one-line system as Parts 1-4: Inter Black 88 px, key word yellow, at 70% height
  - "PART 5" tag top-left for the first 2 s (same style as Parts 2-4)
  - £ ASKED counter in the top third from frame 1 (£0): ticks up on each text (£85, £340, £1,250 in red), greys out and is
    struck through on CANCELLED
  - the phone inserts, full screen over the scene blurred: the burner being typed on (gloved thumb), each text arriving on
    Mum's phone, the bank app's SEND bar filling under her thumb then frozen at 99%, the video call, CANCELLED, forwarding
    to 7726
  - the dive: Mum's "Mumsie" bubble fills the frame and zooms in; the den fades up out of it
  - one label: "Only Jess calls her: Mumsie ♥" on L03
  - the hard cut: black after "Nooo"
Times come from the same anchors as part5_scene.py and sfx_part5.py (the voice timeline + word times).
  .venv/bin/python render/compose_part5.py --frames 0 1600
  .venv/bin/python render/compose_part5.py --encode 0 1556 --name final/cheers_biscuit_part5.mp4
"""
import argparse, json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import part5_ui as UI
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-hi-mum-part5", "audio", "out")
ap = argparse.ArgumentParser(); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--encode", nargs=2, type=int)
ap.add_argument("--src", default="build/p5"); ap.add_argument("--dst", default="build/p5_out"); ap.add_argument("--name", default=None)
ap.add_argument("--redo", action="store_true", help="overwrite frames already composed")
ap.add_argument("--list", nargs="*", type=int)
a = ap.parse_args()
FPS, W, H = 24, 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    import glob
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
SMALL = ImageFont.truetype(BLACK, 52)
KEY = {"L01": "new", "L02": "again", "L03": "mumsie", "L04": "know", "L05": "told", "L06": "thing", "L07": "today",
       "L08": "nicked", "L09": "new", "L10": "is", "L11": "send", "L12": "bisc", "L13": "up", "L14": "urgent", "L15": "voice",
       "L16": "7726", "L17": "anything", "L18": "", "L19": "ago", "L20": "jessica", "L21": "word", "L22": "biscuit", "L23": "nooo",
       "L23b": "nooo"}
TL = {r["id"]: r for r in json.load(open(os.path.join(EP, "timeline.json")))}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def Wd(line, word, nth=0, end=False):
    hits = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?'\"…–") == word]
    if not hits: return E[line] if end else S[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
def lerp(a, b, u): return a + (b - a) * u
def ease(u): return u * u * (3 - 2 * u)
def clamp(u): return max(0.0, min(1.0, u))
# ---- the same anchors as part5_scene.py
T_BLACK = max(E["L23"], E["L23b"]) + 0.05
T_P1 = S["L02"] - 1.05; T_P2 = S["L04"] - 1.15; T_P3 = S["L05"] - 1.25; T_P4 = S["L07"] - 1.25
INS1 = (T_P1, S["L02"] - 0.15); INS2 = (T_P2, S["L04"] - 0.1); INS3 = (T_P3, S["L05"] - 0.1); INS4 = (T_P4, S["L08"] - 0.1)
T_BANK = S["L07"] - 0.15
DIVE = E["L10"] + 0.1; T_DEN = S["L11"] - 0.45; ZOOM = (DIVE + 0.1, T_DEN)
T_BACK = S["L13"] - 0.45; FROZEN = (T_BACK, S["L13"] + 0.7)
T_CALL = E["L13"] + 0.1; CALL = (T_CALL, T_CALL + 1.05); DECL = (CALL[1], CALL[1] + 0.65)
INS5 = (DECL[1], S["L14"] - 0.05); CANCEL = (E["L14"] + 0.05, S["L15"] - 0.05); FWD = (S["L16"] - 0.15, S["L17"] - 0.65)
COLD = (-1, 2.0)
TAG = (0.0, 2.0, "PART 5")
LABEL = (Wd("L03", "mumsie", end=True) - 0.1, min(Wd("L03", "mumsie", end=True) + 1.6, T_P2 - 0.02), "Only Jess calls her: Mumsie " + UI.HEART)


def chunks():
    out = []
    for lid, r in TL.items():
        disp = r["text"].replace('"', "").replace("\U0001F644", "").split()
        ws = [w for w in WORDS if w["line"] == lid and (w["word"][:1].isalnum())]
        if not disp: continue
        if len(disp) != len(ws):
            t0, t1 = r["start"], r["end"]; ws = [dict(start=t0 + (t1 - t0) * i / len(disp), end=t0 + (t1 - t0) * (i + 1) / len(disp)) for i in range(len(disp))]
        n = len(disp); i = 0
        while i < n:
            grp = [disp[i]]; j = i + 1
            while j < n and len(grp) < 3 and len(" ".join(grp + [disp[j]])) <= 16 and not re.search(r"[.!?…,]$", grp[-1]): grp.append(disp[j]); j += 1
            out.append(dict(line=lid, words=grp, times=[(ws[k]["start"], ws[k]["end"]) for k in range(i, j)], t0=ws[i]["start"], t1=ws[j - 1]["end"] + 0.18))
            i = j
    out = [c for c in out if c["line"] != "L23b"]          # Mum and You say the same words: one caption
    out.sort(key=lambda c: c["t0"])
    for c, nx in zip(out, out[1:]): c["t1"] = min(c["t1"], nx["t0"])
    return out
CH = chunks()


def caption(img, t):
    c = next((c for c in CH if c["t0"] - 0.03 <= t < c["t1"]), None)
    if not c or t >= T_BLACK: return img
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
        col = (255, 214, 0) if key and (bare == key or (key == "bisc" and bare.startswith("bisc")) or (key == "7726" and "7726" in bare)) else (255, 255, 255)
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(w, font=f) + gap
    return img.convert("RGB")


def tag(img, t):
    if not (TAG[0] <= t < TAG[1]): return img
    k = min(1.0, (TAG[1] - t) / 0.2)
    img = img.convert("RGBA"); ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    w = d.textlength(TAG[2], font=SMALL); x, y = 60, int(H * 0.115)
    d.rounded_rectangle((x - 26, y - 20, x + w + 26, y + 74), 22, fill=(0, 0, 0, int(170 * k))); d.text((x, y), TAG[2], font=SMALL, fill=(255, 255, 255, int(255 * k)))
    return Image.alpha_composite(img, ov).convert("RGB")


AMTS = [(-1, "£0", "white"), (T_P2 + 0.3, "£85", "white"), (T_P3 + 0.3, "£340", "white"), (T_P4 + 0.3, "£1,250", "red"),
        (CANCEL[0] + 0.05, "£1,250", "grey")]
def counter(img, t):
    if t >= T_BLACK: return img
    i = max(k for k, s in enumerate(AMTS) if s[0] <= t); amt, st = AMTS[i][1], AMTS[i][2]
    pop = math.exp(-(t - AMTS[i][0]) / 0.1) if i else 0.0
    ov = UI.counter(amt, st, 1.0, pop)
    img = img.convert("RGBA"); img.alpha_composite(ov, (int((W - ov.width) / 2), int(H * 0.085) - (60 if TAG[0] <= t < TAG[1] else 0) * 0))
    return img.convert("RGB")


def label(img, t):
    if not (LABEL[0] <= t < LABEL[1]): return img
    al = min(1.0, (t - LABEL[0]) / 0.12, (LABEL[1] - t) / 0.15); lb = UI.label(LABEL[2], al)
    sc = 1.0 + 0.15 * math.exp(-(t - LABEL[0]) / 0.08); lb = lb.resize((int(lb.width * sc), int(lb.height * sc)), Image.BICUBIC)
    img = img.convert("RGBA"); img.alpha_composite(lb, (int((W - lb.width) / 2), int(H * 0.255))); return img.convert("RGB")


def glove(d, tip, skin=False):
    """a finger reaching in from the top right (black glove, or Mum's thumb from the bottom right), its tip at `tip`"""
    if skin:
        dx, dy = 0.42, 0.9; R_ = 62; col = (232, 182, 150); col2 = (215, 160, 128)
    else:
        dx, dy = 0.5, -0.866; R_ = 58; col = (16, 16, 19); col2 = (13, 13, 16)
    for s in range(0, 560, 5):
        x, y = tip[0] + dx * s, tip[1] + dy * s; r = R_ + 0.05 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    kx, ky = tip[0] + dx * 640, tip[1] + dy * 640
    d.ellipse((kx - 260, ky - 200, kx + 260, ky + 200), fill=col2)
    if skin: d.ellipse((tip[0] - 40, tip[1] - 46, tip[0] + 36, tip[1] + 20), fill=(240, 205, 190))     # the thumbnail


def phone_insert_img(bg, scr, case, t, t0, t1, tip=None, skin=False, tilt=-5):
    bgb = bg.filter(ImageFilter.GaussianBlur(26)); bgb = Image.blend(bgb, Image.new("RGB", bgb.size, (0, 0, 0)), 0.35)
    z = 1.0 + 0.05 * ease(clamp((t - max(t0, 0)) / max(0.5, t1 - max(t0, 0))))
    pw = int(760 * z); ph = int(pw * 1920 / 1080)
    phone = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0)); pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle((0, 0, pw + 60, ph + 60), 110, fill=case + (255,))
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 90, fill=255)
    s_img = scr.resize((pw, ph), Image.BICUBIC).convert("RGBA")
    phone.paste(s_img, (30, 30), m)
    if tip is not None:
        gl = Image.new("RGBA", phone.size, (0, 0, 0, 0)); glove(ImageDraw.Draw(gl), (30 + tip[0] * pw / 1080, 30 + tip[1] * ph / 1920), skin)
        phone.alpha_composite(gl)
    phone = phone.rotate(tilt, expand=True, resample=Image.BICUBIC)
    out = bgb.convert("RGBA"); out.alpha_composite(phone, (int((W - phone.width) / 2), int((H - phone.height) / 2 + 60)))
    return out.convert("RGB")


MUMCASE, BURNCASE = (215, 115, 140), (24, 24, 28)
def n_msgs(t):
    return 1 if t < T_P2 + 0.25 else 2 if t < T_P3 + 0.25 else 3 if t < T_P4 + 0.25 else 4 if t < INS5[0] + 0.2 else 5
def inserts(img, t):
    span = None
    for sp in (COLD, INS1, INS2, INS3, INS4, FROZEN, CALL, INS5, CANCEL, FWD):
        if sp[0] <= t < sp[1]: span = sp; break
    if not span: return img
    t0, t1 = span; tip = None; skin = False; case = MUMCASE
    if span == COLD:
        ty = clamp(t / 1.85); scr = UI.chat(0 if ty < 1 else 1, who="burner", typing=ty, pop=clamp((t - 1.85) / 0.12)); case = BURNCASE
        tip = (300 + 480 * ((t * 9) % 1), 1350 + 120 * ((t * 7) % 2 > 1))
        if t < 0.15: tip = (lerp(1200, 300, ease(t / 0.15)), 1350)
    elif span == INS4 and t >= T_BANK:
        p = min(0.95, 0.99 * ease(clamp((t - T_BANK) / (ZOOM[0] - T_BANK)))); scr = UI.bank_send(p, False)
        tip = (900, 1260); skin = True
    elif span == FROZEN:
        scr = UI.bank_send(0.99, True); skin = True; lift = clamp((t - (Wd("L13", "no", end=True) + 0.1)) / 0.3); tip = (900, 1260 + 500 * ease(lift))
    elif span == CALL:
        scr = UI.video_call("calling", int((t - t0) * 4))
    elif span == INS5:
        scr = UI.chat(5, pop=clamp((t - t0) / 0.12))
    elif span == CANCEL:
        scr = UI.bank_send(0.99, True, clamp((t - t0) / 0.15))
    elif span == FWD:
        p = clamp((t - t0) / (t1 - t0 - 0.5)); sent = t > t1 - 0.4; scr = UI.forward_7726(p, sent)
        tip = (840, 1235 + (12 if abs(t - (t1 - 0.45)) < 0.06 else 0) + 500 * (1 - ease(clamp((t - (t1 - 0.9)) / 0.3)))); skin = True
    else:
        n = n_msgs(t); pop = clamp((t - (t0 + 0.05)) / 0.12); scr = UI.chat(n, pop=pop)
    out = phone_insert_img(img, scr, case, t, t0, t1, tip, skin)
    a_ = min(1.0, (t - t0) / 0.08) if t0 > 0 else 1.0
    return Image.blend(img, out, a_) if a_ < 1 else out


def zoom(img, t):
    """the dive: Mum's thread fills the frame, then zooms into the 'Mumsie' in the first bubble; the den fades up out of it"""
    if not (ZOOM[0] - 0.12 <= t < ZOOM[1] + 0.2): return img
    u = clamp((t - ZOOM[0]) / (ZOOM[1] - ZOOM[0]))
    scr = UI.chat(4)
    z = 1.0 + 9.0 * ease(u) ** 1.6; cx, cy = 300, 470            # around "Mumsie" in the first bubble
    w2, h2 = W / z, H / z; x0 = clamp((cx - w2 * 0.5) / (W - w2 + 1e-6)) * (W - w2) if z > 1 else 0; y0 = min(max(0, cy - h2 * 0.5), H - h2)
    full = scr.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.BICUBIC)
    if u >= 0.75: full = Image.blend(full, Image.new("RGB", (W, H), (230, 232, 240)), (u - 0.75) / 0.25 * 0.9)
    if t < ZOOM[0]: return Image.blend(img, full, clamp((t - (ZOOM[0] - 0.12)) / 0.12))
    if t >= ZOOM[1]: return Image.blend(full, img, clamp((t - ZOOM[1]) / 0.2))
    return full


def black(img, t):
    return Image.new("RGB", (W, H), (0, 0, 0)) if t >= T_BLACK else img


def compose(img, t):
    img = inserts(img, t); img = zoom(img, t); img = counter(img, t); img = label(img, t); img = tag(img, t); img = caption(img, t)
    return black(img, t)


if a.frames or a.list:
    os.makedirs(a.dst, exist_ok=True)
    frames = a.list if a.list else range(*a.frames)
    for f in frames:
        src = os.path.join(a.src, f"{f:04d}.png"); dst = os.path.join(a.dst, f"{f:04d}.png")
        if not os.path.exists(src) or (os.path.exists(dst) and not a.redo): continue
        img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
        compose(img, f / FPS).save(dst)
if a.encode:
    f0, f1 = a.encode; os.makedirs("final", exist_ok=True); out = a.name or "final/cheers_biscuit_part5.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(f0), "-i", os.path.join(a.dst, "%04d.png"),
                    "-ss", f"{f0 / FPS:.3f}", "-t", f"{(f1 - f0) / FPS:.3f}", "-i", os.path.join(EP, "final_mix.wav"),
                    "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("->", out)
