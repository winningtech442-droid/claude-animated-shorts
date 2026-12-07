"""tm_ui.py: the phone, browser and laptop screens for the Phoneverse trust video "The Ten Minutes" (7 Dec) (PIL).
Same rules as the series: props only, a generic look (no real OS, app, bank or brand UI), no logos. Phone screens are
1080x1920 portrait; the laptop screen is 1600x1000. Animated screens take progress values in 0..1.
The fake link uses the reserved .example domain, so it can never point at a real scam site.

Screens
  lock(n)                  You's lock screen (the stolen phone), n notices
  found_text(p, cross)     Messages: the fake "Your iPhone has been found" text from a random number; cross = red X (0..1)
  fake_signin(fill, peel)  the fake sign-in page: account + password fill as fill goes 0..1; peel 0..1 peels it away
  lost_mode(p)             the stolen phone after Lost Mode: locked, her message and number, "Apple Pay suspended"
  find_web(step, p)        a browser at icloud.com/find. 1: typing the address; 2: Find Devices; 3: the device; 4: Lost Mode on
  find_hub(step, p)        a browser at android.com/find. 1: typing the address; 2: the device; 3: Mark as lost
  call(name, p)            the cafe phone calling "My bank" / "My network"
  laptop(mode, p)          the Rider's laptop: "send" (texting the fake found message), "remove" (Remove this device?),
                           "sold" (the listing: SOLD)
"""
import math
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, font, INK, GREEN, RED, BLUE, YELLOW, ease
import menu_ui as MU

W, H = 1080, 1920
CLOCK = "16:12"
DAY = "Monday 7 December"
FAKE_FROM = "+44 7700 900461"                       # Ofcom's drama range: never a real number
FAKE_LINK = "findmy-locate-device.example"         # reserved domain: can never be a real site
FOUND_TEXT = "Your iPhone has been found. View its location now: " + FAKE_LINK
YOU_NUMBER = "07700 900123"
MU.CLOCK = CLOCK; MU.DAY = DAY


def _status(d, dark=False): MU._status(d, dark)


def _padlock(d, cx, cy, s, col, bg):
    """a drawn padlock (the fonts have no emoji): body + shackle, s = body width"""
    w, h = s, int(s * 0.8)
    d.arc((cx - w * 0.32, cy - h * 1.05, cx + w * 0.32, cy - h * 0.05), 180, 360, fill=col, width=max(3, int(s * 0.12)))
    d.line([(cx - w * 0.32 + s * 0.06, cy - h * 0.55), (cx - w * 0.32 + s * 0.06, cy - h * 0.1)], fill=col, width=max(3, int(s * 0.12)))
    d.line([(cx + w * 0.32 - s * 0.06, cy - h * 0.55), (cx + w * 0.32 - s * 0.06, cy - h * 0.1)], fill=col, width=max(3, int(s * 0.12)))
    rr(d, (cx - w // 2, cy - h // 4, cx + w // 2, cy + h * 3 // 4), max(4, s // 8), fill=col)
    d.ellipse((cx - s * 0.08, cy + h * 0.12, cx + s * 0.08, cy + h * 0.28), fill=bg)


def lock(n=1):
    im, d = MU._grad((24, 30, 64), (120, 60, 110)); _status(d, True)
    text(d, (540, 225), CLOCK, 190, (255, 255, 255), True, "ma"); text(d, (540, 415), DAY, 44, (235, 230, 245), False, "ma")
    y = 560
    rows = [("Messages · Mum", "Are you still coming for tea? x", GREEN), ("Bank", "You spent £4.20 at Corner Cafe", BLUE),
            ("Mail", "Your order has shipped", (230, 120, 40))]
    for i in range(min(n, 3)): y = MU._notice(d, y, *rows[i])
    rr(d, (390, 1840, 690, 1852), 6, fill=(255, 255, 255))
    return im


def found_text(p=1.0, cross=0.0):
    """Messages thread with the fake 'found' text (unknown number, link)"""
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); _status(d)
    d.rectangle((0, 190, W, 420), fill=(246, 246, 248))
    d.ellipse((470, 210, 610, 350), fill=(160, 165, 175)); text(d, (540, 280), "?", 80, (255, 255, 255), True, "mm")
    text(d, (540, 385), FAKE_FROM, 40, INK, True, "mm"); text(d, (60, 300), "‹", 90, BLUE, False, "lm")
    text(d, (540, 500), "Today 16:12", 34, (140, 140, 150), False, "mm")
    s = 0.9 + 0.1 * ease(clamp(p)); lines = MU._wrap(d, FOUND_TEXT, 50, 700)
    x0, y0 = 60, 560; h = 60 + 66 * len(lines)
    rr(d, (x0, y0, x0 + int(820 * s), y0 + h), 46, fill=(233, 233, 238))
    for i, l in enumerate(lines):
        col = BLUE if FAKE_LINK.split("-")[0] in l or ".example" in l else INK
        text(d, (x0 + 40, y0 + 30 + i * 66), l, 50, col, False, "la")
    if cross > 0:
        c = int(255 * clamp(cross)); w_ = int(40 * ease(clamp(cross)))
        d.line([(80, 520), (W - 80, y0 + h + 60)], fill=(228, 24, 36), width=max(2, w_)); d.line([(W - 80, 520), (80, y0 + h + 60)], fill=(228, 24, 36), width=max(2, w_))
        if cross > 0.6: text(d, (540, y0 + h + 160), "NOT APPLE. IT'S HIM.", 70, (228, 24, 36), True, "mm")
    rr(d, (40, 1760, W - 40, 1860), 50, outline=(210, 210, 216), width=4); text(d, (100, 1810), "Text Message", 42, (170, 170, 178), False, "lm")
    return im


def fake_signin(fill=0.0, peel=0.0):
    """a convincing-looking sign-in page (generic, no logo) whose fields fill as fill goes 0..1; peel curls it away"""
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (40, 200, W - 40, 290), 30, fill=(232, 232, 238)); _padlock(d, 100, 240, 30, (90, 90, 100), (232, 232, 238)); text(d, (130, 245), FAKE_LINK, 38, (90, 90, 100), False, "lm")
    d.ellipse((440, 420, 640, 620), fill=(40, 40, 48)); d.ellipse((490, 470, 590, 570), outline=(255, 255, 255), width=10)
    d.ellipse((525, 505, 555, 535), fill=(255, 255, 255))
    for a, b in (((540, 440), (540, 480)), ((540, 560), (540, 600)), ((460, 520), (500, 520)), ((580, 520), (620, 520))): d.line([a, b], fill=(255, 255, 255), width=10)
    text(d, (540, 700), "Your iPhone has been found", 56, INK, True, "mm")
    text(d, (540, 780), "Sign in to see where it is", 44, (110, 110, 120), False, "mm")
    acc = "you@email.example"; pw = "●" * 10
    a_ = acc[: int(len(acc) * clamp(fill / 0.5))]; b_ = pw[: int(len(pw) * clamp((fill - 0.5) / 0.4))]
    for i, (lab, val) in enumerate((("Account", a_), ("Password", b_))):
        y = 900 + i * 190; rr(d, (100, y, W - 100, y + 140), 28, fill=(255, 255, 255), outline=(200, 200, 210), width=4)
        text(d, (140, y + 40), lab, 34, (140, 140, 150), False, "lm"); text(d, (140, y + 95), val, 46, INK, False, "lm")
    hl = clamp((fill - 0.9) / 0.1); rr(d, (100, 1320, W - 100, 1450), 40, fill=(30, 120, 255) if hl < 1 else (20, 90, 210))
    text(d, (540, 1385), "Sign in", 52, (255, 255, 255), True, "mm")
    if peel > 0:   # the page curls up from the bottom-right corner and slides off, the Rider's grin is underneath (compose)
        k = ease(clamp(peel)); mask = Image.new("L", (W, H), 255); md = ImageDraw.Draw(mask)
        cx, cy = W - int(W * 1.6 * k), H - int(H * 1.2 * k)
        md.polygon([(W, H), (cx, H), (W, cy)], fill=0)
        im = im.convert("RGBA"); im.putalpha(mask)
    return im


def lost_mode(p=1.0):
    im, d = MU._grad((10, 10, 14), (30, 30, 40)); _status(d, True)
    _padlock(d, 540, 330, 130, (255, 255, 255), (14, 14, 18))
    text(d, (540, 520), "This iPhone has been lost", 60, (255, 255, 255), True, "mm")
    text(d, (540, 610), "Please call me.", 48, (220, 220, 230), False, "mm")
    rr(d, (200, 720, 880, 840), 60, fill=(40, 170, 80)); text(d, (540, 780), "Call " + YOU_NUMBER, 46, (255, 255, 255), True, "mm")
    a = ease(clamp(p)); rr(d, (120, 1000, 960, 1150), 36, fill=(60, 20, 24)); text(d, (540, 1075), "Apple Pay suspended", 50, (255, 120, 120), True, "mm")
    if a < 1: d.rectangle((0, 990, W, 1160), fill=(14, 14, 20))
    text(d, (540, 1700), "Locked with passcode", 38, (150, 150, 160), False, "mm")
    return im


def _browser(d, url, typed=1.0):
    rr(d, (30, 190, W - 30, 290), 40, fill=(238, 238, 244)); s = url[: max(0, int(round(len(url) * clamp(typed))))]
    text(d, (80, 240), s + ("|" if typed < 1 else ""), 48, INK, False, "lm")


def find_web(step=1, p=1.0):
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); _status(d)
    if step == 1:
        _browser(d, "icloud.com/find", p); text(d, (540, 900), "Find Devices", 70, (200, 200, 210), True, "mm")
    elif step == 2:
        _browser(d, "icloud.com/find"); text(d, (540, 600), "Find Devices", 80, INK, True, "mm")
        text(d, (540, 690), "No verification code needed", 42, GREEN, True, "mm")
        rr(d, (160, 1000, 920, 1140), 60, fill=(30, 120, 255)); text(d, (540, 1070), "Find Devices", 52, (255, 255, 255), True, "mm")
        MU._tap(d, (540, 1070), clamp((p - 0.4) / 0.5))
    elif step == 3:
        _browser(d, "icloud.com/find"); d.rectangle((0, 300, W, 1100), fill=(214, 226, 214))
        for i in range(9): d.line([(0, 330 + i * 90), (W, 300 + i * 100)], fill=(240, 240, 240), width=14)
        d.ellipse((500, 640, 580, 720), fill=(30, 120, 255), outline=(255, 255, 255), width=8)
        rr(d, (40, 1140, W - 40, 1400), 40, fill=(246, 246, 250)); text(d, (100, 1210), "Your iPhone", 54, INK, True, "lm")
        text(d, (100, 1290), "Last seen 2 min ago", 40, (120, 120, 130), False, "lm")
        rr(d, (100, 1460, 980, 1590), 50, fill=(255, 240, 170)); text(d, (540, 1525), "Mark As Lost", 52, INK, True, "mm")
        MU._tap(d, (540, 1525), clamp((p - 0.5) / 0.45))
    else:
        _browser(d, "icloud.com/find"); text(d, (540, 480), "Lost Mode", 80, INK, True, "mm")
        y = 640
        y = MU._row(d, y, "Lock with passcode", chevron=False, tick=True); y = MU._row(d, y, "Apple Pay suspended", chevron=False, tick=True)
        y = MU._row(d, y, "Show message: Please call me", chevron=False, tick=True)
        on = ease(clamp(p / 0.6)); rr(d, (100, 1300, 980, 1440), 60, fill=(40, 170, 80) if on > 0.5 else (30, 120, 255))
        text(d, (540, 1370), "Activated ✓" if on > 0.5 else "Activate", 54, (255, 255, 255), True, "mm")
        MU._tap(d, (540, 1370), clamp(p / 0.5))
    return im


def find_hub(step=1, p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d)
    if step == 1:
        _browser(d, "android.com/find", p); text(d, (540, 900), "Find Hub", 70, (200, 200, 210), True, "mm")
    elif step == 2:
        _browser(d, "android.com/find"); d.rectangle((0, 300, W, 1100), fill=(220, 228, 236))
        d.ellipse((500, 640, 580, 720), fill=(40, 170, 80), outline=(255, 255, 255), width=8)
        rr(d, (40, 1140, W - 40, 1380), 40, fill=(255, 255, 255)); text(d, (100, 1210), "Your phone", 54, INK, True, "lm")
        for i, lb in enumerate(("Play sound", "Mark as lost", "Factory reset")):
            rr(d, (60 + i * 330, 1430, 360 + i * 330, 1560), 40, fill=(255, 240, 170) if i == 1 else (236, 236, 242))
            text(d, (210 + i * 330, 1495), lb, 36, INK, True, "mm")
        MU._tap(d, (540, 1495), clamp((p - 0.5) / 0.45))
    else:
        _browser(d, "android.com/find"); text(d, (540, 520), "Mark as lost", 80, INK, True, "mm")
        text(d, (540, 620), "Locks your phone with your PIN", 42, (110, 110, 120), False, "mm")
        on = ease(clamp(p / 0.6)); rr(d, (100, 1300, 980, 1440), 60, fill=(40, 170, 80) if on > 0.5 else (30, 120, 255))
        text(d, (540, 1370), "Marked as lost ✓" if on > 0.5 else "Mark as lost", 54, (255, 255, 255), True, "mm")
        MU._tap(d, (540, 1370), clamp(p / 0.5))
    return im


def call(name="My bank", p=1.0, sub="Freeze my cards, please"):
    im, d = MU._grad((40, 44, 52), (16, 18, 22)); _status(d, True)
    d.ellipse((440, 380, 640, 580), fill=(90, 95, 110)); text(d, (540, 480), name[3:4].upper(), 90, (255, 255, 255), True, "mm")
    text(d, (540, 680), name, 70, (255, 255, 255), True, "mm")
    secs = int(3 + 9 * clamp(p)); text(d, (540, 770), f"00:{secs:02d}", 44, (200, 200, 210), False, "mm")
    text(d, (540, 900), sub, 44, (255, 230, 120), True, "mm")
    d.ellipse((470, 1560, 610, 1700), fill=(228, 40, 50)); text(d, (540, 1630), "✕", 60, (255, 255, 255), True, "mm")
    return im


LW, LH = 1600, 1000
def laptop(mode="send", p=1.0):
    im = Image.new("RGB", (LW, LH), (24, 26, 32)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, LW, 60), fill=(44, 46, 54)); [d.ellipse((24 + i * 40, 18, 48 + i * 40, 42), fill=c) for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63)))]
    if mode == "send":
        rr(d, (80, 120, LW - 80, 210), 26, fill=(40, 42, 50)); text(d, (120, 165), "To: " + YOU_NUMBER, 46, (220, 220, 230), False, "lm")
        lines = MU._wrap(d, FOUND_TEXT, 54, 1200); typed = int(len(FOUND_TEXT) * clamp(p / 0.85)); shown, n = [], 0
        for l in lines:
            k = max(0, min(len(l), typed - n)); shown.append(l[:k]); n += len(l) + 1
        rr(d, (80, 260, LW - 80, 300 + 76 * len(lines)), 30, fill=(46, 48, 58))
        for i, l in enumerate(shown): text(d, (120, 280 + i * 76), l, 54, (255, 255, 255), False, "la")
        sent = p > 0.9; rr(d, (LW - 420, LH - 190, LW - 80, LH - 80), 50, fill=(40, 170, 80) if sent else (30, 120, 255))
        text(d, (LW - 250, LH - 135), "Sent ✓" if sent else "Send", 56, (255, 255, 255), True, "mm")
    elif mode == "remove":
        text(d, (LW // 2, 220), "Devices", 70, (235, 235, 240), True, "mm")
        rr(d, (300, 330, LW - 300, 760), 40, fill=(250, 250, 252)); text(d, (LW // 2, 420), "Remove this device?", 64, INK, True, "mm")
        text(d, (LW // 2, 510), "It can then be set up by someone else.", 40, (110, 110, 120), False, "mm")
        hl = clamp((p - 0.4) / 0.2); rr(d, (LW // 2 - 220, 600, LW // 2 + 220, 710), 50, fill=(228, 40, 50) if hl < 1 else (170, 20, 30))
        text(d, (LW // 2, 655), "Remove", 52, (255, 255, 255), True, "mm")
    else:  # sold
        rr(d, (200, 140, LW - 200, LH - 120), 40, fill=(250, 250, 252)); rr(d, (260, 200, 760, 800), 30, fill=(30, 32, 40))
        rr(d, (330, 240, 690, 760), 40, fill=(70, 70, 90)); text(d, (1120, 290), "iPhone, like new", 60, INK, True, "mm")
        text(d, (1120, 390), "Unlocked · Fast sale", 42, (110, 110, 120), False, "mm")
        if p > 0.3:
            k = ease(clamp((p - 0.3) / 0.2)); rr(d, (880, 520, 1360, 680), 30, fill=(228, 24, 36)); text(d, (1120, 600), "SOLD", int(60 + 40 * k), (255, 255, 255), True, "mm")
    return im


if __name__ == "__main__":   # preview sheet
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "tm_ui_preview.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shots = [lock(3), found_text(1.0), found_text(1.0, 1.0), fake_signin(0.95), fake_signin(1.0, 0.5), lost_mode(), find_web(1, 0.6),
             find_web(2, 0.7), find_web(3, 0.8), find_web(4, 0.9), find_hub(1, 0.5), find_hub(2, 0.8), find_hub(3, 0.9), call()]
    sheet = Image.new("RGB", (270 * 7, 480 * 2 + 340), (30, 30, 30))
    for i, s in enumerate(shots): sheet.paste(s.convert("RGB").resize((270, 480)), ((i % 7) * 270, (i // 7) * 480))
    for i, m in enumerate(("send", "remove", "sold")): sheet.paste(laptop(m, 0.95).resize((480, 300)), (20 + i * 500, 990))
    sheet.save(out); print(out)
