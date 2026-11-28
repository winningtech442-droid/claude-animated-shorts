"""compose_part3.py: Part 3 frames -> 1080x1920 with the episode's overlays -> mp4 with the final mix.
  - captions: the same one-line system as Parts 1-2: Inter Black 88 px, key word yellow, at 70% height
  - "PART 3" tag top-left for the first 2 s (same style as Part 2)
  - CODE READ OUT: six empty boxes in the top third; each digit pops in yellow as Jess reads it; all six flash red,
    then break apart into NO SERVICE (stays until her number comes back)
  - a sound-wave tunnel over the earpiece dive (hides the cut from her phone to his headset mic)
Times come from the same anchors as part3_scene.py and sfx_part3.py (the voice timeline + word times).
  .venv/bin/python render/compose_part3.py --frames 0 1800
  .venv/bin/python render/compose_part3.py --encode 0 1784 --name final/cheers_biscuit_part3.mp4
"""
import argparse, json, math, os, random, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-cheers-biscuit-part3", "audio", "out")
ap = argparse.ArgumentParser(); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--encode", nargs=2, type=int)
ap.add_argument("--src", default="build/p3"); ap.add_argument("--dst", default="build/p3_out"); ap.add_argument("--name", default=None)
ap.add_argument("--redo", action="store_true", help="overwrite frames already composed")
a = ap.parse_args()
FPS, W, H = 24, 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT = ImageFont.truetype(BLACK, 88); SMALL = ImageFont.truetype(BLACK, 52)
KEY = {"L01": "free", "L02": "favourites", "L03": "cyclists", "L04": "code", "L05": "eight", "L06": "code", "L07": "strangers",
       "L08": "two", "L09": "back", "L10": "minutes", "L11": "nine", "L12": "code", "L13": "is", "L14": "numbers", "L15": "jess",
       "L16": "up", "L17": "three", "L18": "upgrade", "L19": "service", "L20": "number", "L21": "him", "L22": "bank", "L23": "my",
       "L24": "text", "L25": "number", "L26": "bank", "L27": "service", "L28": "bank", "L29": "card", "L30": "really", "L31": "mind"}
TL = {r["id"]: r for r in json.load(open(os.path.join(EP, "timeline.json")))}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def Wd(line, word, nth=0):
    hits = [x for x in WORDS if x["line"] == line and x["word"].lower().strip(".,!?'\"…") == word]
    return hits[nth]["start"]
# the same anchors as part3_scene.py
T_CNT = S["L05"] - 0.3
DIGITS = [Wd("L05", "four"), Wd("L05", "eight"), Wd("L08", "two"), Wd("L11", "nine"), Wd("L17", "one"), Wd("L17", "three")]
CODE = "482913"
T_RED = Wd("L17", "three") + 0.3
T_CRUMBLE = E["L18"] + 0.95
T_BARS = E["L27"] + 0.25
DIVE = E["L13"] + 0.05; TUNNEL = (DIVE + 0.5, DIVE + 1.05)
T_END = E["L31"] + 0.7
TAG = (0.0, 2.0, "PART 3")


def chunks():
    out = []
    for lid, r in TL.items():
        disp = r["text"].replace('"', "").split()
        ws = [w for w in WORDS if w["line"] == lid and w["word"][:1].isalnum()]
        if not disp: continue
        if len(disp) != len(ws):
            t0, t1 = r["start"], r["end"]; ws = [dict(start=t0 + (t1 - t0) * i / len(disp), end=t0 + (t1 - t0) * (i + 1) / len(disp)) for i in range(len(disp))]
        n = len(disp); i = 0
        while i < n:
            grp = [disp[i]]; j = i + 1
            while j < n and len(grp) < 3 and len(" ".join(grp + [disp[j]])) <= 16 and not re.search(r"[.!?…]$", grp[-1]): grp.append(disp[j]); j += 1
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
        bare = re.sub(r"[^A-Za-z']", "", w).lower().replace("'", "")
        col = (255, 214, 0) if key and bare == key else (255, 255, 255)
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(w, font=f) + gap
    return img.convert("RGB")


def tag(img, t):
    if not (TAG[0] <= t < TAG[1]): return img
    k = min(1.0, (TAG[1] - t) / 0.2)
    img = img.convert("RGBA"); ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    w = d.textlength(TAG[2], font=SMALL); x, y = 60, int(H * 0.115)
    d.rounded_rectangle((x - 26, y - 20, x + w + 26, y + 74), 22, fill=(0, 0, 0, int(170 * k))); d.text((x, y), TAG[2], font=SMALL, fill=(255, 255, 255, int(255 * k)))
    return Image.alpha_composite(img, ov).convert("RGB")


BW, BH, BG = 120, 150, 14                 # one code box, and the gap between boxes
CARD_W, CARD_H = 6 * BW + 5 * BG + 60, BH + 110
CY = int(H * 0.215)
def lerp(a, b, u): return a + (b - a) * u
def ease(u): return u * u * (3 - 2 * u)


def _box_img(ch, red, pop, alpha):
    """one code box as a small RGBA tile (drawn once per state)"""
    im = Image.new("RGBA", (BW + 20, BH + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = (150, 15, 25, int(235 * alpha)) if red else (40, 40, 52, int(235 * alpha))
    d.rounded_rectangle((10, 10, 10 + BW, 10 + BH), 22, fill=fill, outline=(255, 255, 255, int(110 * alpha)), width=4)
    if ch:
        f = ImageFont.truetype(BLACK, int(104 * pop))
        d.text((10 + BW / 2, 10 + BH / 2 + 4), ch, font=f, fill=(255, 255, 255, int(255 * alpha)) if red else (255, 214, 0, int(255 * alpha)),
               anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, int(255 * alpha)))
    return im


def counter(img, t):
    """CODE READ OUT: six boxes fill as she reads; flash red on the sixth; break apart into NO SERVICE"""
    if not (T_CNT <= t < T_BARS + 0.25): return img
    fade = min(1.0, (t - T_CNT) / 0.12, (T_BARS + 0.25 - t) / 0.25)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    cx = W / 2
    if t < T_CRUMBLE:
        pop_card = 1.0 + 0.12 * math.exp(-(t - T_CNT) / 0.08)
        d.rounded_rectangle((cx - CARD_W / 2, CY - CARD_H / 2, cx + CARD_W / 2, CY + CARD_H / 2), 40, fill=(10, 10, 16, int(200 * fade)),
                            outline=(255, 255, 255, int(80 * fade)), width=4)
        lab = ImageFont.truetype(BLACK, 34); d.text((cx, CY - CARD_H / 2 + 40), "CODE READ OUT", font=lab, fill=(255, 255, 255, int(230 * fade)), anchor="mm")
    red = t >= T_RED and (t >= T_RED + 0.5 or int((t - T_RED) / 0.09) % 2 == 0)
    x0 = cx - (6 * BW + 5 * BG) / 2; y0 = CY - CARD_H / 2 + 75
    for i in range(6):
        on = t >= DIGITS[i]
        pop = 1.0 + 0.22 * math.exp(-(t - DIGITS[i]) / 0.07) if on else 1.0
        tile = _box_img(CODE[i] if on else "", red, pop, fade)
        bx, by = x0 + i * (BW + BG) - 10, y0 - 10
        if t >= T_CRUMBLE:   # the boxes break apart and fall away
            r = random.Random(30 + i); tf = t - T_CRUMBLE
            if tf > 0.6: continue
            bx += r.uniform(-260, 260) * tf + r.uniform(-15, 15); by += 900 * tf * tf + r.uniform(-120, -40) * tf
            tile = tile.rotate(r.uniform(-260, 260) * tf, expand=True, resample=Image.BICUBIC)
            k = max(0.0, 1 - tf / 0.6); tile.putalpha(tile.getchannel("A").point(lambda v: int(v * k)))
        ov.alpha_composite(tile, (int(bx), int(by)))
    if t >= T_CRUMBLE:       # NO SERVICE takes the boxes' place, then shrinks to a pill at the top edge, clear of faces
        k = min(1.0, (t - T_CRUMBLE) / 0.15) * fade; pop = 1.0 + 0.15 * math.exp(-(t - T_CRUMBLE) / 0.08)
        g = ease(min(1.0, max(0.0, (t - T_CRUMBLE - 1.6) / 0.35))); sc_ = lerp(1.0, 0.62, g); cy = lerp(CY, H * 0.118, g)
        f = ImageFont.truetype(BLACK, int(96 * pop * sc_)); tw = d.textlength("NO SERVICE", font=f)
        d.rounded_rectangle((cx - tw / 2 - 40 * sc_, cy - 80 * sc_, cx + tw / 2 + 40 * sc_, cy + 80 * sc_), 40 * sc_, fill=(150, 15, 25, int(225 * k)),
                            outline=(255, 255, 255, int(110 * k)), width=4)
        d.text((cx, cy + 4 * sc_), "NO SERVICE", font=f, fill=(255, 255, 255, int(255 * k)), anchor="mm", stroke_width=max(3, int(5 * sc_)), stroke_fill=(0, 0, 0, int(255 * k)))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def tunnel(img, t):
    """the inside of the phone line: dark, rings of sound rushing past, a waveform through the middle"""
    if not (TUNNEL[0] <= t < TUNNEL[1]): return img
    u = (t - TUNNEL[0]) / (TUNNEL[1] - TUNNEL[0]); alpha = min(1.0, math.sin(math.pi * u) * 1.6)
    ov = Image.new("RGB", img.size, (4, 8, 18)); d = ImageDraw.Draw(ov)
    cx, cy = W / 2, H * 0.45
    for k in range(14):
        ph = (k / 14 + u * 2.2) % 1.0; rad = 30 + (ph ** 2.2) * 1500
        col = (int(60 + 140 * ph), int(170 + 70 * ph), 255)
        d.ellipse((cx - rad, cy - rad * 1.15, cx + rad, cy + rad * 1.15), outline=col, width=max(2, int(3 + 16 * ph)))
    pts = [(x, cy + 120 * math.sin(x / 55.0 + u * 40) * math.sin(x / 300.0 + 1) * (0.4 + 0.6 * math.sin(math.pi * u))) for x in range(0, W + 1, 8)]
    d.line(pts, fill=(255, 255, 255), width=8)
    ov = ov.filter(ImageFilter.GaussianBlur(2))
    return Image.blend(img, ov, alpha)


def compose(img, t):
    img = tunnel(img, t); img = counter(img, t); img = tag(img, t); return caption(img, t)


if a.frames:
    os.makedirs(a.dst, exist_ok=True)
    for f in range(*a.frames):
        src = os.path.join(a.src, f"{f:04d}.png"); dst = os.path.join(a.dst, f"{f:04d}.png")
        if not os.path.exists(src) or (os.path.exists(dst) and not a.redo): continue
        img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
        compose(img, f / FPS).save(dst)
if a.encode:
    f0, f1 = a.encode; os.makedirs("final", exist_ok=True); out = a.name or "final/cheers_biscuit_part3.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(f0), "-i", os.path.join(a.dst, "%04d.png"),
                    "-ss", f"{f0 / FPS:.3f}", "-t", f"{(f1 - f0) / FPS:.3f}", "-i", os.path.join(EP, "final_mix.wav"),
                    "-frames:v", str(f1 - f0), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-af", "volume=-0.6dB",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("->", out)
