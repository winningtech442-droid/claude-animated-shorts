"""part4_ui.py: the phone, watch and settings screens for "Cheers, Biscuit" Part 4, "Aeroplane Mode" (PIL). Same rules as
Parts 1-3: props only, a generic look (not Apple's or Google's exact UI), no logos, no real brand names. Phone screens are
1080x1920 portrait; the watch face is 900x1080; the LAST SEEN counter overlay is 1080x330 RGBA. Animated screens take
progress values in 0..1. UK wording on every screen: "Aeroplane Mode", "Control Centre"."""
import math
from PIL import Image, ImageDraw, ImageFilter
from pvui import rr, text, clamp, ease, INK, GREEN, RED, ORANGE
from biscuit_ui import _grad, CLOCK, W, H

WW, WH = 900, 1080          # watch face
GREY = (150, 154, 165)


def _status(d, plane=False, dark=True):
    c = (255, 255, 255) if dark else INK
    text(d, (72, 128), CLOCK, 40, c, True, "la")
    if plane:                                   # a little aeroplane glyph instead of the bars
        _plane_glyph(d, 830, 150, 30, c)
    else:
        for i in range(4):
            h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def _plane_glyph(d, cx, cy, s, c):
    """a simple aeroplane silhouette pointing up-right (generic, drawn here)"""
    a = math.radians(-45)
    def P(x, y):
        return (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    body = [P(-1.0, -0.12), P(0.85, -0.12), P(1.05, 0), P(0.85, 0.12), P(-1.0, 0.12)]
    wing = [P(0.15, 0), P(-0.25, -0.95), P(-0.05, -0.95), P(0.45, 0), P(-0.05, 0.95), P(-0.25, 0.95)]
    tail = [P(-0.8, 0), P(-1.05, -0.42), P(-0.92, -0.42), P(-0.62, 0), P(-0.92, 0.42), P(-1.05, 0.42)]
    for poly in (body, wing, tail):
        d.polygon(poly, fill=c)


def xmas_lock(plane=False, dim=0.0, who="jess"):
    """a lock screen with a Christmas wallpaper: Jess = red with snowflakes, You = deep green with fairy lights"""
    if who == "jess":
        im, d = _grad((120, 16, 28), (40, 8, 22))
    else:
        im, d = _grad((8, 50, 40), (6, 24, 30))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    import random
    r = random.Random(7 if who == "jess" else 9)
    for _ in range(70):
        x, y = r.uniform(0, W), r.uniform(560, H); s = r.uniform(4, 16)
        col = (255, 255, 255, int(r.uniform(70, 170))) if who == "jess" else \
              r.choice([(255, 210, 120), (255, 120, 90), (140, 220, 255), (255, 240, 200)]) + (int(r.uniform(120, 230)),)
        od.ellipse((x - s, y - s, x + s, y + s), fill=col)
    im = Image.alpha_composite(im.convert("RGBA"), ov.filter(ImageFilter.GaussianBlur(2))).convert("RGB"); d = ImageDraw.Draw(im)
    _status(d, plane)
    text(d, (540, 225), CLOCK, 190, (255, 255, 255), True, "ma"); text(d, (540, 415), "Saturday 5 December", 44, (240, 230, 230), False, "ma")
    # the little grab bar at the top right where Control Centre is pulled down from
    rr(d, (840, 40, 1000, 52), 6, fill=(255, 255, 255))
    if dim > 0:
        im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), clamp(dim))
    return im


def control_centre(p=1.0, plane=0.0, tap=0.0):
    """Jess's lock screen with Control Centre pulled down over it (p 0..1 = how far down). plane 0..1 = the Aeroplane Mode
    tile turning orange; tap = a ring where his thumb lands. Generic tiles, not any phone maker's layout."""
    base = xmas_lock(plane=plane >= 0.5, who="jess")
    k = ease(clamp(p))
    if k <= 0:
        return base
    blur = base.filter(ImageFilter.GaussianBlur(int(4 + 26 * k)))
    im = Image.blend(base, Image.blend(blur, Image.new("RGB", base.size, (14, 14, 20)), 0.35), k)
    panel = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(panel)
    off = int((1 - k) * -900)
    tiles = [("plane", (90, 260, 330, 500)), ("cell", (360, 260, 600, 500)), ("wifi", (90, 530, 330, 770)), ("bt", (360, 530, 600, 770)),
             ("music", (630, 260, 990, 770)), ("lock", (90, 800, 330, 1040)), ("mirror", (360, 800, 600, 1040)),
             ("bright", (630, 800, 800, 1260)), ("vol", (820, 800, 990, 1260)), ("torch", (90, 1290, 330, 1530)), ("timer", (360, 1290, 600, 1530))]
    for name, (x0, y0, x1, y1) in tiles:
        box = (x0, y0 + off, x1, y1 + off)
        on_col = ORANGE if name == "plane" else (40, 120, 255) if name in ("cell", "wifi", "bt") else (90, 92, 104)
        if name == "plane":
            c = tuple(int(a + (b - a) * clamp(plane)) for a, b in zip((90, 92, 104), ORANGE))
        elif name in ("cell", "wifi", "bt"):
            c = tuple(int(a + (b - a) * clamp(plane)) for a, b in zip(on_col, (90, 92, 104)))   # they switch off with it
        else:
            c = (90, 92, 104)
        rr(d, box, 60, fill=c + (235,))
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        if name == "plane":
            _plane_glyph(d, cx, cy, 70, (255, 255, 255))
        elif name == "cell":
            for i in range(4):
                h = 30 + i * 22; x = cx - 70 + i * 38; d.rectangle((x, cy + 50 - h, x + 24, cy + 50), fill=(255, 255, 255))
        elif name == "wifi":
            for i, rad in enumerate((90, 60, 30)):
                d.arc((cx - rad, cy - rad + 30, cx + rad, cy + rad + 30), 225, 315, fill=(255, 255, 255), width=14)
        elif name == "bt":
            w_ = (255, 255, 255); s_ = 60   # the Bluetooth rune, drawn as lines (the font has no glyph for it)
            d.line([(cx - s_ * 0.45, cy - s_ * 0.45), (cx + s_ * 0.45, cy + s_ * 0.45), (cx, cy + s_), (cx, cy - s_),
                    (cx + s_ * 0.45, cy - s_ * 0.45), (cx - s_ * 0.45, cy + s_ * 0.45)], fill=w_, width=12, joint="curve")
        elif name == "torch":
            rr(d, (cx - 25, cy - 60, cx + 25, cy + 60), 14, fill=(255, 255, 255))
        elif name == "music":
            text(d, (cx, cy - 40), "Not Playing", 44, (220, 220, 230), True, "mm")
    if tap > 0:
        x0, y0, x1, y1 = tiles[0][1]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + off; r_ = 80 + 90 * tap
        d.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), outline=(255, 255, 255, int(220 * (1 - tap))), width=14)
    im = Image.alpha_composite(im.convert("RGBA"), panel).convert("RGB")
    if plane >= 0.5:   # the banner every phone shows when the radios go off
        d2 = ImageDraw.Draw(im); rr(d2, (210, 1640, 870, 1760), 60, fill=(30, 30, 36))
        _plane_glyph(d2, 300, 1700, 26, ORANGE); text(d2, (590, 1700), "Aeroplane Mode on", 44, (255, 255, 255), True, "mm")
    return im


def you_lock(shake=0.0, swipes=0):
    """You's locked phone: a swipe down does nothing (Control Centre is off on the lock screen). shake 0..1 = the little
    'nope' wobble of the clock; swipes = how many tries (a faint arrow + lock pulse each time)"""
    im = xmas_lock(who="you")
    if shake <= 0:
        return im
    dx = int(math.sin(shake * math.pi * 6) * 26 * (1 - shake))
    sh = Image.new("RGB", im.size, (0, 0, 0)); sh.paste(im, (dx, 0)); im = sh
    d = ImageDraw.Draw(im)
    cx, cy = 540, 1000
    a = int(255 * (1 - shake))
    rr(d, (cx - 70, cy - 10, cx + 70, cy + 120), 22, fill=(255, 255, 255))
    d.arc((cx - 50, cy - 90, cx + 50, cy + 40), 180, 360, fill=(255, 255, 255), width=20)
    text(d, (540, cy + 220), "Locked", 52, (255, 255, 255), True, "mm")
    return im


def bag_glow():
    """You's phone face-up in his bag: the lock screen still lit (Find My is still sending)"""
    return xmas_lock(who="you")


# ------------------------------------------------------------------ You's watch: Find My with two dots
def _map(d, t):
    d.rectangle((0, 0, WW, WH), fill=(232, 226, 214))
    for i, (x0, y0, x1, y1, w_) in enumerate([(-50, 300, 950, 260, 60), (-50, 720, 950, 780, 70), (220, -50, 260, 1130, 56),
                                              (640, -50, 600, 1130, 64), (-50, 1000, 950, 940, 40)]):
        d.line((x0, y0, x1, y1), fill=(255, 255, 255), width=w_)
    d.rectangle((300, 380, 560, 660), fill=(196, 222, 182))          # the market square (green)
    text(d, (430, 520), "Market", 36, (90, 120, 80), True, "mm")
    rr(d, (690, 820, 860, 900), 20, fill=(70, 120, 220)); text(d, (775, 860), "BUS", 34, (255, 255, 255), True, "mm")


def watch_map(jess_min=0, you_p=0.0, stopped=False, pulse=0.0, zoom=0.0):
    """Find My on You's watch: Jess's phone = a grey dot frozen where he switched it to Aeroplane Mode ('Last seen N min
    ago'); You's phone = a green, pulsing, moving dot ('Live'). you_p 0..1 along his route from the market to the den."""
    im = Image.new("RGB", (WW, WH)); d = ImageDraw.Draw(im); _map(d, 0)
    route = [(430, 520), (620, 600), (640, 760), (740, 800), (790, 880)]
    def along(p):
        p = clamp(p) * (len(route) - 1); i = min(int(p), len(route) - 2); f = p - i
        return tuple(route[i][j] + (route[i + 1][j] - route[i][j]) * f for j in range(2))
    jx, jy = along(0.22)
    yx, yy = along(you_p)
    d.line([route[0]] + [along(q / 20 * you_p) for q in range(1, 21)], fill=(40, 190, 100), width=10)
    # Jess: grey, frozen
    d.ellipse((jx - 34, jy - 34, jx + 34, jy + 34), fill=GREY, outline=(255, 255, 255), width=8)
    rr(d, (jx - 250, jy - 160, jx + 190, jy - 56), 26, fill=(255, 255, 255))
    text(d, (jx - 30, jy - 130), "Jess's phone", 34, INK, True, "mm")
    text(d, (jx - 30, jy - 86), "now" if jess_min <= 0 else f"Last seen {jess_min} min ago", 30, (120, 120, 130), False, "mm")
    # You: green, live
    r_ = 34 + 22 * pulse
    d.ellipse((yx - r_ - 18, yy - r_ - 18, yx + r_ + 18, yy + r_ + 18), outline=(40, 190, 100), width=6)
    d.ellipse((yx - 34, yy - 34, yx + 34, yy + 34), fill=GREEN, outline=(255, 255, 255), width=8)
    lab = "Live · stopped" if stopped else "Live"
    ly = yy + 56 if yy < 760 else yy - 190     # the label flips above the dot near the bottom edge
    lx = min(max(yx, 180), WW - 180)
    rr(d, (lx - 170, ly, lx + 170, ly + 94), 26, fill=(255, 255, 255))
    text(d, (lx, ly + 26), "My phone", 34, INK, True, "mm"); text(d, (lx, ly + 68), lab, 30, GREEN, True, "mm")
    rr(d, (0, 0, WW, 130), 0, fill=(20, 20, 26)); text(d, (WW / 2, 70), "Find My", 52, (255, 255, 255), True, "mm")
    if zoom > 0:   # the camera dives into the green dot: the map scales up around it
        z = 1 + 9 * ease(clamp(zoom)); w2, h2 = WW / z, WH / z
        box = (yx - w2 / 2, yy - h2 / 2, yx + w2 / 2, yy + h2 / 2)
        im = im.crop(tuple(int(v) for v in box)).resize((WW, WH), Image.BICUBIC)
    return im


def watch_call(secs=0):
    """You rings the police from her watch (the screen shows 999: the theft is happening now)"""
    im = Image.new("RGB", (WW, WH), (10, 10, 12)); d = ImageDraw.Draw(im)
    text(d, (WW / 2, 300), "999", 170, (255, 255, 255), True, "mm")
    text(d, (WW / 2, 440), "Emergency call", 48, (200, 200, 210), False, "mm")
    text(d, (WW / 2, 530), f"{int(secs) // 60:02d}:{int(secs) % 60:02d}", 52, (40, 190, 100), True, "mm")
    d.ellipse((WW / 2 - 110, 760, WW / 2 + 110, 980), fill=RED); text(d, (WW / 2, 870), "✆", 100, (255, 255, 255), True, "mm")
    return im


# ------------------------------------------------------------------ the fix: settings inserts (generic look)
def _settings_page(title, back):
    im = Image.new("RGB", (W, H), (242, 242, 247)); d = ImageDraw.Draw(im); _status(d, dark=False)
    text(d, (70, 250), "‹ " + back, 44, (30, 120, 255), False, "lm")
    text(d, (70, 360), title, 76, INK, True, "lm")
    return im, d


def _toggle(d, x, y, on):
    k = clamp(on)
    col = tuple(int(a + (b - a) * k) for a, b in zip((200, 200, 206), (52, 199, 89)))
    rr(d, (x, y - 46, x + 160, y + 46), 46, fill=col)
    cx = x + 46 + 68 * ease(k); d.ellipse((cx - 40, y - 40, cx + 40, y + 40), fill=(255, 255, 255))


def settings_insert(off=0.0, glow=0.0):
    """Settings › Face ID & Passcode › Allow Access When Locked: Control Centre switches OFF (off 0..1)"""
    im, d = _settings_page("Face ID & Passcode", "Settings")
    text(d, (70, 520), "ALLOW ACCESS WHEN LOCKED:", 36, (110, 110, 118), False, "lm")
    rows = [("Today View and Search", 1.0), ("Notification Centre", 1.0), ("Control Centre", 1.0 - off), ("Lock Screen Widgets", 1.0),
            ("Siri", 1.0), ("Reply with Message", 1.0), ("Wallet", 1.0)]
    rr(d, (40, 570, 1040, 570 + 140 * len(rows)), 36, fill=(255, 255, 255))
    for i, (lab, on) in enumerate(rows):
        y = 640 + i * 140
        if lab == "Control Centre" and glow > 0:
            rr(d, (52, y - 62, 1028, y + 62), 28, fill=(255, 236, 200))
        text(d, (90, y), lab, 46, INK, lab == "Control Centre", "lm"); _toggle(d, 830, y, on)
        if i < len(rows) - 1:
            d.line((90, y + 70, 1040, y + 70), fill=(225, 225, 230), width=3)
    return im


def android_insert(on=0.0, glow=0.0):
    """Settings › Google › Theft protection: Offline Device Lock switches ON (on 0..1)"""
    im = Image.new("RGB", (W, H), (248, 250, 252)); d = ImageDraw.Draw(im); _status(d, dark=False)
    text(d, (70, 250), "←", 60, INK, True, "lm"); text(d, (70, 380), "Theft protection", 76, INK, True, "lm")
    rows = [("Theft Detection Lock", "Locks your screen if it senses a snatch", 1.0),
            ("Offline Device Lock", "Locks your screen if it goes offline", on),
            ("Remote Lock", "Lock your screen with just your number", 1.0)]
    for i, (lab, sub, v) in enumerate(rows):
        y = 620 + i * 230
        if lab.startswith("Offline") and glow > 0:
            rr(d, (40, y - 90, 1040, y + 100), 36, fill=(220, 236, 255))
        text(d, (80, y - 26), lab, 50, INK, True, "lm"); text(d, (80, y + 44), sub, 36, (100, 100, 110), False, "lm")
        _toggle(d, 850, y, v)
    return im


# ------------------------------------------------------------------ the LAST SEEN counter (compose overlay)
def counter(jess="now", you_live=True, stopped=False, pulse=0.0, alpha=1.0):
    """top-third overlay: two rows. JESS'S PHONE: last seen <jess> (grey); YOUR PHONE: ● LIVE (green, pulsing)"""
    CW, CH = 1080, 330
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (60, 20, 1020, 310), 46, fill=(12, 12, 18, int(200 * alpha)))
    text(d, (110, 92), "LAST SEEN", 40, (255, 255, 255, int(255 * alpha)), True, "lm")
    gc = GREY + (int(255 * alpha),)
    d.ellipse((110, 148, 154, 192), fill=gc)
    text(d, (180, 170), "JESS", 50, gc, True, "lm")
    text(d, (980, 170), jess, 50, gc, True, "rm")
    gr = GREEN + (int(255 * alpha),)
    r_ = 22 + 10 * pulse
    d.ellipse((132 - r_, 250 - r_, 132 + r_, 250 + r_), outline=gr, width=4); d.ellipse((110, 228, 154, 272), fill=gr)
    text(d, (180, 250), "YOU", 50, gr, True, "lm")
    text(d, (980, 250), "LIVE · STOPPED" if stopped else "● LIVE", 50, gr, True, "rm")
    return im


if __name__ == "__main__":   # preview sheet
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "p4_ui_preview.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shots = [xmas_lock(), control_centre(0.6), control_centre(1.0, 0.0, 0.3), control_centre(1.0, 1.0), you_lock(0.3, 1),
             settings_insert(1.0, 1.0), android_insert(1.0, 1.0)]
    sheet = Image.new("RGB", (270 * len(shots), 480 + 20 + 324 + 20 + 110), (30, 30, 30))
    for i, s in enumerate(shots):
        sheet.paste(s.resize((270, 480)), (i * 270, 0))
    for i, s in enumerate((watch_map(0, 0.2), watch_map(2, 0.6, pulse=0.5), watch_map(4, 1.0, True), watch_map(4, 1.0, True, zoom=0.6), watch_call(7))):
        sheet.paste(s.resize((270, 324)), (i * 280, 500))
    c = counter("2 min ago", pulse=0.6)
    sheet.paste(c.resize((360, 110)), (1420, 844), c.resize((360, 110)))
    sheet.save(out); print(out)
