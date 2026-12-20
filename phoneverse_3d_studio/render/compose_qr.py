"""compose_qr.py: the 15 s QR Parking test. 540x960 Blender frames -> 1080x1920 with the centre captions (1-2 words as
they are spoken, blurred-to-sharp entry, key word yellow), the "earlier that night" flashback grade, a light vignette,
then the sound (Puck VO + a synthesised SFX pass) and the encode.
  python3 render/compose_qr.py            (from phoneverse_3d_studio/, after render/qr_scene.py --frames 0 430)
"""
import os, re, json, glob, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, "..", "drafts", "phoneverse-qr-parking", "audio", "out")
SRC = os.path.join(ROOT, "build", "qr"); DST = os.path.join(ROOT, "build", "qr_comp"); os.makedirs(DST, exist_ok=True)
FPS = 24; W, H = 1080, 1920; T_END = 17.6; NF = int(round(T_END * FPS))
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
if not os.path.exists(BLACK):
    BLACK = next(iter(sorted(glob.glob("/usr/share/fonts/**/*Black*.otf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True))))
WORDS = json.load(open(os.path.join(EP, "words.json"))); TL = json.load(open(os.path.join(EP, "timeline.json")))
S = {r["id"]: r["start"] for r in TL}
def Wt(line, word, end=False):
    for x in WORDS:
        if x["line"] == line and x["word"].lower().strip(".,!?") == word: return x["end"] if end else x["start"]
KEY = {"qr", "successful", "ticket", "cent", "sticker", "real"}
FLASH = (S["L04"] - 0.1, Wt("L04", "slapped") - 0.1 - 0.75)       # the flashback shot (same cut times as qr_scene.py)

def chunks():
    out = []
    for lid in [r["id"] for r in TL]:
        ws = [w for w in WORDS if w["line"] == lid]; i = 0
        while i < len(ws):
            g = [ws[i]]; j = i + 1
            if not re.search(r"[.,!?]$", ws[i]["word"]) and j < len(ws) and len(ws[i]["word"] + ws[j]["word"]) <= 13: g.append(ws[j]); j += 1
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
        col = (255, 214, 0) if re.sub(r"[^a-z]", "", w.lower()) in KEY else (255, 255, 255)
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
    d.rounded_rectangle((60, 230, 60 + d.textlength("EARLIER THAT NIGHT", font=F_TAG) + 50, 310), 18, fill=(0, 0, 0))
    d.text((85, 270), "EARLIER THAT NIGHT", font=F_TAG, fill=(255, 255, 255), anchor="lm")
    return img

def compose(f):
    t = f / FPS; src = os.path.join(SRC, f"{f:04d}.png")
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    img = flashback(img, t); img = vignette(img); img = caption(img, t)
    img.save(os.path.join(DST, f"{f:04d}.png"))

def sound():
    kit = os.path.join(ROOT, "build", "sfxkit"); mt = os.path.join(ROOT, "..", "drafts", "motion-test")
    py = os.path.join(ROOT, ".venv_kokoro", "bin", "python")
    if not os.path.exists(kit): subprocess.run([py, os.path.join(mt, "synth_sfx.py"), kit], check=True)
    T_GRAB = Wt("L03", "anyway") + 0.2
    cues = [{"type": "bed", "file": "Air Bed", "at": 0, "to": T_END, "db": -34, "fade_in": 0.2, "fade_out": 0.6},
            {"at": 0.0, "file": "Whoosh 3", "db": -14, "align": "start"},                       # the car tearing past, the rush in
            {"at": Wt("L01", "code", True), "file": "Tick", "db": -16, "align": "peak"},       # the code is found
            {"at": Wt("L02", "successful"), "file": "Pop", "db": -15, "align": "peak", "pitch": 1.3},
            {"at": Wt("L02", "successful") + 0.12, "file": "Pop", "db": -17, "align": "peak", "pitch": 1.7},
            {"at": 6.45, "file": "Whoosh 1", "db": -20, "align": "end"},
            {"at": T_GRAB, "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.6},         # the ticket ripped off
            {"at": Wt("L03", "cent"), "file": "Soft Hit", "db": -12, "align": "peak"},          # the screen cracks
            {"at": Wt("L03", "cent"), "file": "Shutter", "db": -14, "align": "peak", "pitch": 0.5},
            {"at": FLASH[0], "file": "Whoosh 2", "db": -16, "align": "end", "pitch": 0.8},
            {"at": Wt("L04", "wasn't"), "file": "Soft Hit", "db": -14, "align": "peak", "pitch": 1.6},   # the sticker slapped on
            {"at": FLASH[1], "file": "Whoosh 1", "db": -20, "align": "end"},
            {"at": Wt("L04", "slapped"), "file": "Riser", "db": -24, "align": "end", "dur": 1.0},
            {"at": Wt("L04", "real"), "file": "Pop", "db": -15, "align": "peak", "pitch": 0.8}]       # the real code revealed
    cj = os.path.join(DST, "..", "qr_cues.json"); json.dump(cues, open(cj, "w"), indent=1); sfx = os.path.join(DST, "..", "qr_sfx.wav")
    subprocess.run([py, os.path.join(mt, "mix.py"), cj, sfx, "--lib", kit, "--len", str(T_END)], check=True)
    mixw = os.path.join(DST, "..", "qr_mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(EP, "vo.wav"), "-i", sfx, "-filter_complex",
                    f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,atrim=0:{T_END}[v];[v][1:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]",
                    "-map", "[o]", mixw], check=True)
    return mixw

if __name__ == "__main__":
    for f in range(NF):
        if os.path.exists(os.path.join(SRC, f"{f:04d}.png")) and ("--redo" in sys.argv or not os.path.exists(os.path.join(DST, f"{f:04d}.png"))): compose(f)
    if "--frames-only" in sys.argv: sys.exit()
    mixw = sound(); out = os.path.join(ROOT, "..", "drafts", "phoneverse-qr-parking", "qr_parking_15s_test.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "%04d.png"), "-i", mixw, "-frames:v", str(NF),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("->", os.path.abspath(out))
