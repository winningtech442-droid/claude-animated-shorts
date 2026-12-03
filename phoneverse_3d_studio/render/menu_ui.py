"""menu_ui.py: the phone screens and overlays for the Phoneverse standalone "The Menu Trick" (PIL).
Same rules as the series: props only, a generic look (no real OS, app, bank or brand UI), no logos. Phone screens are
1080x1920 portrait. Labels and the time card are RGBA overlays. Animated screens take progress values in 0..1.

Screens
  lock(previews, n, code)    the lock screen of You's phone. previews=True shows the text's words; False shows only
                             "Messages · 1 notification". n = how many notices; code=True adds "Bank code: 4821".
  settings_iphone(step, p)   generic settings path: Notifications > Show Previews > When Unlocked (tapped on step 3)
  settings_android(step, p)  generic settings path: Lock screen > Sensitive content > Hide (toggle flips on step 2)
  dani_done(p)               Dani's lock screen after the change: "Messages · 2 notifications", nothing readable
  time_card(s, alpha)        "FRIDAY · 6:42 PM" title card
  label(s, alpha, colour)    one pop-up label (STEP 1: COVER IT ...)
"""
import math
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, font, INK, GREEN, RED, BLUE, YELLOW, ease

W, H = 1080, 1920
CLOCK = "18:42"                 # one clock on every screen in the episode (Friday night in the pub)
DAY = "Friday 4 December"   # 4 Dec 2026 is a Friday (the video posts Sat 5 Dec)
MUM_TEXT = "Sunday dinner at 2, love you x"
CODE_TEXT = "Bank code: 4821. Never share this code."


def _grad(c0, c1):
    im = Image.new("RGB", (W, H), c0); d = ImageDraw.Draw(im)
    for y in range(0, H, 4):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
    return im, d


def _status(d, dark=True):
    c = (255, 255, 255) if dark else INK
    text(d, (72, 128), CLOCK, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def _wrap(d, s, size, maxw, bold=False):
    f = font(size, bold); lines, cur = [], ""
    for w in s.split():
        t_ = (cur + " " + w).strip()
        if d.textlength(t_, font=f) <= maxw: cur = t_
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def _notice(d, y, title, body, glyph_col, pop=1.0, hl=0.0):
    """one notification card on the lock screen; returns the y below it"""
    lines = _wrap(d, body, 44, 760) if body else []
    h = 120 + 56 * len(lines)
    s = 0.85 + 0.15 * ease(pop); x0 = int(540 - 470 * s); x1 = int(540 + 470 * s)
    rr(d, (x0, y, x1, y + h), 46, fill=(245, 245, 250) if hl <= 0 else (255, 244, 200))
    if hl > 0: rr(d, (x0 - 8, y - 8, x1 + 8, y + h + 8), 52, outline=(255, 200, 0), width=int(8 * hl))
    rr(d, (x0 + 34, y + 30, x0 + 104, y + 100), 18, fill=glyph_col)
    d.ellipse((x0 + 50, y + 48, x0 + 88, y + 82), fill=(255, 255, 255))
    text(d, (x0 + 128, y + 34), title, 40, INK, True, "la"); text(d, (x1 - 40, y + 38), "now", 34, (120, 120, 130), False, "ra")
    for i, l in enumerate(lines): text(d, (x0 + 128, y + 92 + i * 56), l, 44, (40, 40, 50), False, "la")
    if not body: text(d, (x0 + 128, y + 80), "Notification", 40, (110, 110, 120), False, "la")
    return y + h + 24


def lock(previews=True, n=1, code=False, pop=1.0, hl_code=0.0):
    im, d = _grad((24, 30, 64), (120, 60, 110)); _status(d)
    text(d, (540, 225), CLOCK, 190, (255, 255, 255), True, "ma"); text(d, (540, 415), DAY, 44, (235, 230, 245), False, "ma")
    y = 560
    if n >= 1:
        y = _notice(d, y, "Messages · Mum" if previews else "Messages", MUM_TEXT if previews else "", GREEN, pop if n == 1 and not code else 1.0)
    if code:
        y = _notice(d, y, "Messages · BANK" if previews else "Messages", CODE_TEXT if previews else "", BLUE, pop, hl_code)
    rr(d, (390, 1840, 690, 1852), 6, fill=(255, 255, 255))
    return im


def _settings_head(d, title, back=None):
    _status(d, dark=False)
    if back: text(d, (60, 220), "‹ " + back, 44, BLUE, False, "la")
    text(d, (60, 300), title, 76, INK, True, "la")


def _row(d, y, label, value=None, chevron=True, hl=0.0, toggle=None, tick=False):
    if hl > 0: rr(d, (30, y - 10, W - 30, y + 120), 28, fill=(255, 240, 170))
    text(d, (80, y + 55), label, 48, INK, False, "lm")
    if value: text(d, (W - 130 if chevron else W - 80, y + 55), value, 44, (120, 120, 130), False, "rm")
    if chevron: text(d, (W - 70, y + 55), "›", 60, (170, 170, 180), False, "rm")
    if toggle is not None:
        on = toggle; rr(d, (W - 230, y + 15, W - 80, y + 95), 40, fill=GREEN if on > 0.5 else (205, 205, 212))
        cx = W - 190 + 70 * ease(clamp(on)); d.ellipse((cx - 34, y + 21, cx + 34, y + 89), fill=(255, 255, 255))
    if tick: text(d, (W - 80, y + 55), "✓", 60, BLUE, True, "rm")
    d.line([(80, y + 118), (W - 40, y + 118)], fill=(225, 225, 232), width=2)
    return y + 125


def _tap(d, xy, p):
    """a soft tap ring at xy (p 0..1)"""
    if p <= 0 or p >= 1: return
    r = 40 + 50 * p; a = int(150 * (1 - p)); d.ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), outline=(30, 120, 255), width=int(10 * (1 - p)) + 2)


def settings_iphone(step=1, p=1.0):
    """generic iPhone-style path. step 1: Settings list (Notifications glows); 2: Notifications (Show Previews glows);
    3: Show Previews options, 'When Unlocked' ticked as p passes 0.5"""
    im = Image.new("RGB", (W, H), (242, 242, 247)); d = ImageDraw.Draw(im)
    if step == 1:
        _settings_head(d, "Settings"); y = 440
        for lb in ("Wi-Fi", "Bluetooth", "Notifications", "Sounds", "Focus", "Screen Time"):
            y = _row(d, y, lb, hl=1.0 if lb == "Notifications" else 0.0)
        _tap(d, (540, 440 + 2 * 125 + 55), clamp((p - 0.6) / 0.4))
    elif step == 2:
        _settings_head(d, "Notifications", "Settings"); y = 440
        y = _row(d, y, "Show Previews", "Always", hl=1.0); y = _row(d, y, "Screen Sharing", "Off"); y = _row(d, y, "Siri Suggestions")
        _tap(d, (540, 440 + 55), clamp((p - 0.6) / 0.4))
    else:
        _settings_head(d, "Show Previews", "Notifications"); y = 440; done = p > 0.5
        y = _row(d, y, "Always", chevron=False, tick=not done)
        y = _row(d, y, "When Unlocked", chevron=False, tick=done, hl=1.0 if done else 0.4)
        y = _row(d, y, "Never", chevron=False)
        _tap(d, (540, 440 + 125 + 55), clamp((p - 0.35) / 0.35))
    return im


def settings_android(step=1, p=1.0):
    """generic Android-style path. step 1: Lock screen settings (Privacy row glows); 2: 'Show sensitive content' toggle
    flips OFF as p passes 0.5 ('hide sensitive content')"""
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im)
    if step == 1:
        _settings_head(d, "Lock screen", "Notifications"); y = 440
        for lb in ("Notifications on lock screen", "Privacy", "Double-tap to wake"):
            y = _row(d, y, lb, None, hl=1.0 if lb == "Privacy" else 0.0)
        _tap(d, (540, 440 + 125 + 55), clamp((p - 0.6) / 0.4))
    else:
        _settings_head(d, "Privacy", "Lock screen"); y = 440; k = 1.0 - ease(clamp((p - 0.4) / 0.25))
        y = _row(d, y, "Show sensitive content", chevron=False, toggle=k, hl=1.0)
        text(d, (80, y + 20), "Off: hides what your messages say", 38, (110, 110, 120), False, "la")
        text(d, (80, y + 70), "until the phone is unlocked", 38, (110, 110, 120), False, "la")
        _tap(d, (W - 155, 440 + 55), clamp((p - 0.3) / 0.35))
    return im


def dani_done(p=1.0):
    im, d = _grad((18, 60, 70), (40, 150, 140)); _status(d)
    text(d, (540, 225), CLOCK, 190, (255, 255, 255), True, "ma"); text(d, (540, 415), DAY, 44, (225, 240, 240), False, "ma")
    y = _notice(d, 560, "Messages", "", GREEN, p); _notice(d, y, "Messages", "", GREEN, p)
    return im


def time_card(s="FRIDAY · 6:42 PM", alpha=1.0):
    f = font(64, True); tmp = ImageDraw.Draw(Image.new("RGB", (10, 10))); w_ = int(tmp.textlength(s, font=f))
    im = Image.new("RGBA", (w_ + 120, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w_ + 120, 140), 30, fill=(255, 255, 255, int(235 * alpha)))
    d.text((60, 70), s, font=f, fill=(20, 20, 28, int(255 * alpha)), anchor="lm")
    return im


def label(s, alpha=1.0, colour=(20, 20, 26)):
    """one pop-up label, white on a dark pill (the STEP labels use red, the fixes green)"""
    f = font(60, True); tmp = ImageDraw.Draw(Image.new("RGB", (10, 10))); w_ = int(tmp.textlength(s, font=f))
    im = Image.new("RGBA", (w_ + 100, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w_ + 100, 130), 60, fill=colour + (int(225 * alpha),))
    d.text((50, 65), s, font=f, fill=(255, 255, 255, int(255 * alpha)), anchor="lm")
    return im


def leaflet(w=600, h=850):
    """the raffle leaflet (A5, festive, generic): used as the texture on the 3D leaflet"""
    im = Image.new("RGB", (w, h), (196, 28, 40)); d = ImageDraw.Draw(im)
    rr(d, (24, 24, w - 24, h - 24), 26, outline=(255, 215, 90), width=10)
    text(d, (w // 2, 120), "CHRISTMAS", 76, (255, 255, 255), True, "mm"); text(d, (w // 2, 210), "RAFFLE", 96, (255, 215, 90), True, "mm")
    rr(d, (90, 300, w - 90, 560), 30, fill=(255, 245, 225))
    text(d, (w // 2, 380), "WIN A", 56, (196, 28, 40), True, "mm"); text(d, (w // 2, 470), "HAMPER!", 80, (196, 28, 40), True, "mm")
    text(d, (w // 2, 660), "£2 a ticket", 60, (255, 255, 255), True, "mm"); text(d, (w // 2, 750), "for the kids' ward", 40, (255, 230, 230), False, "mm")
    for i in range(7):
        x = 60 + i * 80; d.polygon([(x, h - 40), (x + 20, h - 80), (x + 40, h - 40)], fill=(40, 140, 70))
    return im


if __name__ == "__main__":   # preview sheet
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "menu_ui_preview.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shots = [lock(True, 1), lock(False, 1), lock(True, 1, code=True, hl_code=1.0), settings_iphone(1, 0.8), settings_iphone(2, 0.8),
             settings_iphone(3, 0.7), settings_android(1, 0.8), settings_android(2, 0.8), dani_done()]
    sheet = Image.new("RGB", (270 * 5, 480 * 2 + 400), (30, 30, 30))
    for i, s in enumerate(shots): sheet.paste(s.resize((270, 480)), ((i % 5) * 270, (i // 5) * 480))
    sheet.paste(leaflet().resize((210, 298)), (270 * 4 + 30, 480 + 20))
    y = 980
    for s, c in (("STEP 1: COVER IT", (200, 30, 40)), ("2. HIDE LOCK SCREEN PREVIEWS", (20, 140, 70))):
        lb = label(s, 1.0, c); sheet.paste(lb.resize((lb.width // 2, lb.height // 2)), (20, y), lb.resize((lb.width // 2, lb.height // 2))); y += 80
    tc = time_card(); sheet.paste(tc.resize((tc.width // 2, tc.height // 2)), (20, y), tc.resize((tc.width // 2, tc.height // 2)))
    sheet.save(out); print(out)
