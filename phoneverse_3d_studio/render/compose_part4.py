"""compose_part4.py: Part 4 frames -> 1080x1920 with the episode's overlays -> mp4 with the final mix.
  - captions: the same one-line system as Parts 1-3: Inter Black 88 px, key word yellow, at 70% height
  - "PART 4" tag top-left for the first 2 s (same style as Parts 2-3)
  - LAST SEEN: two rows in the top third from the moment he taps Aeroplane Mode: JESS (grey, minutes since), YOU (green,
    pulsing LIVE, then LIVE · STOPPED); hidden under the settings inserts, frozen on the payoff
  - the fix: full-screen settings inserts (Face ID & Passcode > Control Centre OFF; Theft protection > Offline Device
    Lock ON), each switch flips on its word
  - the dive: the watch's Find My map fills the frame and zooms into the green dot (hides the cut to the den)
  - the hard cut: black from the first knock to the end
Times come from the same anchors as part4_scene.py and sfx_part4.py (the voice timeline + word times).
  .venv/bin/python render/compose_part4.py --frames 0 1800
  .venv/bin/python render/compose_part4.py --encode 0 1700 --name final/cheers_biscuit_part4.mp4
"""
import argparse, json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import part4_ui as UI
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-cheers-biscuit-part4", "audio", "out")
ap = argparse.ArgumentParser(); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--encode", nargs=2, type=int)
ap.add_argument("--src", default="build/p4"); ap.add_argument("--dst", default="build/p4_out"); ap.add_argument("--name", default=None)
ap.add_argument("--redo", action="store_true", help="overwrite frames already composed")
ap.add_argument("--list", nargs="*", type=int)
a = ap.parse_args()
FPS, W, H = 24, 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    import glob
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
FONT = ImageFont.truetype(BLACK, 88); SMALL = ImageFont.truetype(BLACK, 52)
KEY = {"L01": "your", "L02": "both", "L03": "counter", "L04": "christmas", "L05": "phones", "L06": "voyage", "L07": "yours",
       "L08": "there", "L09": "grey", "L10": "bus", "L11": "mode", "L12": "needed", "L13": "my", "L14": "yours", "L15": "off",
       "L16": "off", "L17": "lock", "L18": "now", "L19": "stopped", "L20": "go", "L21": "for", "L22": "is", "L23": "findable",
       "L24": "me", "L25": "live", "L26": "wine", "L27": "bisc"}
TL = {r["id"]: r for r in json.load(open(os.path.join(EP, "timeline.json")))}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def Wd(line, word, nth=0, end=False):
    hits = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?'\"…–") == word]
    if not hits: return E[line] if end else S[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
# the same anchors as part4_scene.py
T_PLANE = S["L06"] - 0.4
T_STOPDOT = S["L19"] - 0.35
DIVE = E["L22"] + 0.05; T_DEN = S["L23"] - 0.2; ZOOM = (DIVE + 0.1, T_DEN)
WATCH_INS = (S["L08"] - 0.15, S["L09"] - 0.05)
T_BACK = S["L25"] - 0.35; T_PAY = E["L26"] + 0.1
T_KNOCK = E["L27"]; T_BLACK = T_KNOCK + 0.06
T_END = E["L27"] + 0.45
INS1 = (S["L16"] - 0.1, S["L17"] - 0.1); INS2 = (S["L17"] - 0.1, S["L18"] - 0.05)
T_OFF = Wd("L16", "off", end=True) - 0.1; T_ON = Wd("L17", "lock", end=True) - 0.1
TAG = (0.0, 2.0, "PART 4")
def lerp(a, b, u): return a + (b - a) * u
def ease(u): return u * u * (3 - 2 * u)
def clamp(u): return max(0.0, min(1.0, u))
def jess_min(t): return 0 if t < T_PLANE + 5 else int((t - T_PLANE) / 6)
def you_route(t): return clamp((t - T_PLANE) / (T_STOPDOT - T_PLANE))


def chunks():
    out = []
    for lid, r in TL.items():
        disp = r["text"].replace('"', "").split()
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
        bare = re.sub(r"[^A-Za-z']", "", w).lower().replace("'", "")
        col = (255, 214, 0) if key and (bare == key or (key == "bisc" and bare.startswith("bisc"))) else (255, 255, 255)
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(w, font=f) + gap
    return img.convert("RGB")


def tag(img, t):
    if not (TAG[0] <= t < TAG[1]): return img
    k = min(1.0, (TAG[1] - t) / 0.2)
    img = img.convert("RGBA"); ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    w = d.textlength(TAG[2], font=SMALL); x, y = 60, int(H * 0.115)
    d.rounded_rectangle((x - 26, y - 20, x + w + 26, y + 74), 22, fill=(0, 0, 0, int(170 * k))); d.text((x, y), TAG[2], font=SMALL, fill=(255, 255, 255, int(255 * k)))
    return Image.alpha_composite(img, ov).convert("RGB")


def last_seen(img, t):
    """the LAST SEEN counter: from the Aeroplane Mode tap to the end; hidden under the inserts; frozen on the payoff"""
    if t < T_PLANE + 0.1 or INS1[0] <= t < INS2[1] or ZOOM[0] <= t < ZOOM[1] or WATCH_INS[0] <= t < WATCH_INS[1]: return img
    tt_ = min(t, T_PAY + 0.3)
    jm = jess_min(tt_); js = "now" if jm <= 0 else f"{jm} min ago"
    pulse = 0.5 + 0.5 * math.sin(tt_ * 6) if t < T_PAY else 0.0
    alpha = min(1.0, (t - T_PLANE - 0.1) / 0.15)
    pop = 1.0 + 0.1 * math.exp(-(t - T_PLANE - 0.1) / 0.08)
    ov = UI.counter(js, True, tt_ >= T_STOPDOT, pulse, alpha)
    if abs(pop - 1) > 0.01: ov = ov.resize((int(ov.width * pop), int(ov.height * pop)), Image.BICUBIC)
    img = img.convert("RGBA"); img.alpha_composite(ov, (int((W - ov.width) / 2), int(H * 0.085)))
    return img.convert("RGB")


def inserts(img, t):
    """the fix: the settings screens fill the frame; each switch flips on its word (a quick push-in on each)"""
    if INS1[0] <= t < INS1[1]:
        k = ease(clamp((t - T_OFF) / 0.2)); im = UI.settings_insert(k, 1.0 if t >= T_OFF - 0.6 else 0.0); t0 = INS1[0]
    elif INS2[0] <= t < INS2[1]:
        k = ease(clamp((t - T_ON) / 0.2)); im = UI.android_insert(k, 1.0 if t >= T_ON - 0.6 else 0.0); t0 = INS2[0]
    else:
        return img
    z = 1.0 + 0.06 * ease(clamp((t - t0) / 2.5)); w2, h2 = W / z, H / z
    im = im.crop((int((W - w2) / 2), int((H - h2) * 0.35), int((W + w2) / 2), int((H - h2) * 0.35 + h2))).resize((W, H), Image.BICUBIC)
    a_ = min(1.0, (t - t0) / 0.08)
    return Image.blend(img, im, a_) if a_ < 1 else im


def zoom(img, t):
    """the dive: You's watch map fills the frame, then zooms into her green dot; the den fades up out of it"""
    if not (ZOOM[0] - 0.12 <= t < ZOOM[1] + 0.2): return img
    u = clamp((t - ZOOM[0]) / (ZOOM[1] - ZOOM[0]))
    m = UI.watch_map(jess_min(t), you_route(t), t >= T_STOPDOT, 0.5 + 0.5 * math.sin(t * 6), zoom=u)
    m = m.resize((W, int(W * m.height / m.width)), Image.BICUBIC)
    full = Image.new("RGB", (W, H), (232, 226, 214)); full.paste(m, (0, int((H - m.height) / 2)))
    if u >= 0.75:   # the last stretch is all green dot: wash to green-white, then the den
        g = (u - 0.75) / 0.25; full = Image.blend(full, Image.new("RGB", (W, H), (40, 190, 100)), g * 0.9)
    if t < ZOOM[0]: return Image.blend(img, full, clamp((t - (ZOOM[0] - 0.12)) / 0.12))
    if t >= ZOOM[1]: return Image.blend(full, img, clamp((t - ZOOM[1]) / 0.2))
    return full


def watch_frame(face, bg):
    """the watch face, big, in a dark bezel with a strap, over the scene blurred and darkened"""
    base = bg.filter(ImageFilter.GaussianBlur(22)); base = Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), 0.45)
    d = ImageDraw.Draw(base); fw = 820; fh = int(fw * face.height / face.width); x0, y0 = (W - fw) // 2, int(H * 0.36 - fh / 2)
    d.rounded_rectangle((x0 - 150, y0 - 520, x0 + fw + 150, y0 + fh + 520), 120, fill=(28, 28, 32))          # strap
    d.rounded_rectangle((x0 - 60, y0 - 60, x0 + fw + 60, y0 + fh + 60), 150, fill=(12, 12, 14), outline=(70, 70, 78), width=10)
    m = Image.new("L", (fw, fh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw, fh), 110, fill=255)
    base.paste(face.resize((fw, fh), Image.BICUBIC), (x0, y0), m)
    return base


def watch_insert(img, t):
    """You checks Find My on her watch: both dots, full screen"""
    if not (WATCH_INS[0] <= t < WATCH_INS[1]): return img
    face = UI.watch_map(jess_min(t), you_route(t), t >= T_STOPDOT, 0.5 + 0.5 * math.sin(t * 6))
    out = watch_frame(face, img); a_ = min(1.0, (t - WATCH_INS[0]) / 0.1)
    return Image.blend(img, out, a_) if a_ < 1 else out


def black(img, t):
    return Image.new("RGB", (W, H), (0, 0, 0)) if t >= T_BLACK else img


def compose(img, t):
    img = inserts(img, t); img = watch_insert(img, t); img = zoom(img, t); img = last_seen(img, t); img = tag(img, t); img = caption(img, t)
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
    f0, f1 = a.encode; os.makedirs("final", exist_ok=True); out = a.name or "final/cheers_biscuit_part4.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(f0), "-i", os.path.join(a.dst, "%04d.png"),
                    "-ss", f"{f0 / FPS:.3f}", "-t", f"{(f1 - f0) / FPS:.3f}", "-i", os.path.join(EP, "final_mix.wav"),
                    "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-af", "volume=-0.6dB",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("->", out)
