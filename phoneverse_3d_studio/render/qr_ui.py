"""qr_ui.py: phone screens and printed props for the Phoneverse standalone "The QR Parking Trap" (PIL).
Same rules as the series: generic look (no real OS, app, city, bank or brand UI), no logos. Every QR drawn here is a
random pattern with finder squares: it does not scan.

  scan(p)            the phone camera pointed at the sign: viewfinder, scan corners, a link chip slides up (p 0..1)
  paid(p, crack)     "Payment successful" with a green tick that draws in (p); crack 0..1 splits the screen
  plate(kind)        the pay-station sign: kind "real" (CITY PARKING · OFFICIAL) or "sticker" (the fake on top)
  ticket()           the orange parking-violation envelope under the wiper
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from pvui import rr, text, clamp, font, INK, ease

W, H = 1080, 1920
CLOCK = "19:08"
FAKE_LINK = "parkpay-zone4172.web/pay"
GREEN_OK = (40, 190, 100)


def qr(size, seed, fg=(15, 15, 20), bg=(255, 255, 255)):
    n = 25; m = size // (n + 4); im = Image.new("RGB", (m * (n + 4), m * (n + 4)), bg); d = ImageDraw.Draw(im)
    r = random.Random(seed)
    def cell(i, j): d.rectangle(((i + 2) * m, (j + 2) * m, (i + 3) * m - 1, (j + 3) * m - 1), fill=fg)
    finder = lambda i, j: (i < 8 and j < 8) or (i >= n - 8 and j < 8) or (i < 8 and j >= n - 8)
    for i in range(n):
        for j in range(n):
            if not finder(i, j) and r.random() < 0.48: cell(i, j)
    for (i0, j0) in ((0, 0), (n - 7, 0), (0, n - 7)):
        d.rectangle(((i0 + 2) * m, (j0 + 2) * m, (i0 + 9) * m - 1, (j0 + 9) * m - 1), fill=fg)
        d.rectangle(((i0 + 3) * m, (j0 + 3) * m, (i0 + 8) * m - 1, (j0 + 8) * m - 1), fill=bg)
        d.rectangle(((i0 + 4) * m, (j0 + 4) * m, (i0 + 7) * m - 1, (j0 + 7) * m - 1), fill=fg)
    return im.resize((size, size), Image.NEAREST)


def _status(d, c=(255, 255, 255)):
    text(d, (72, 128), CLOCK, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def plate(kind="real", w=600, h=860):
    """the printed sign on the pay station. The sticker is the same size, a slightly different blue, a different QR."""
    sticker = kind == "sticker"
    bg = (24, 74, 160) if not sticker else (30, 86, 178)
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    text(d, (w // 2, 70), "PAY BY PHONE" if not sticker else "PAY BY PHONE", 62, (255, 255, 255), True, "mm")
    text(d, (w // 2, 140), "ZONE 4172", 52, (255, 214, 60), True, "mm")
    q = qr(440, 7 if not sticker else 99); rr(d, (w // 2 - 238, 190, w // 2 + 238, 666), 24, fill=(255, 255, 255)); im.paste(q, (w // 2 - 220, 208))
    text(d, (w // 2, 720), "Scan to pay" if not sticker else "Scan to pay now", 46, (255, 255, 255), True, "mm")
    if not sticker:
        rr(d, (40, 770, w - 40, 830), 14, fill=(255, 255, 255)); text(d, (w // 2, 800), "CITY PARKING · OFFICIAL", 34, bg, True, "mm")
    else:
        text(d, (w // 2, 800), "Fast · Secure · No app needed", 32, (200, 220, 255), False, "mm")
        d.rectangle((0, 0, w - 1, h - 1), outline=(235, 240, 250), width=10)           # the sticker's white edge
    return im


def ticket(w=520, h=300):
    im = Image.new("RGB", (w, h), (245, 120, 20)); d = ImageDraw.Draw(im)
    text(d, (w // 2, 70), "PARKING", 74, (20, 20, 24), True, "mm"); text(d, (w // 2, 150), "VIOLATION", 74, (20, 20, 24), True, "mm")
    d.rectangle((30, 205, w - 30, 210), fill=(20, 20, 24)); text(d, (w // 2, 250), "NOTICE · PAY WITHIN 21 DAYS", 28, (20, 20, 24), True, "mm")
    return im


def scan(p=1.0):
    """camera viewfinder on the sign; p 0..1: the scan line sweeps, then the link chip slides up (p > 0.6)"""
    im = Image.new("RGB", (W, H), (20, 28, 40)); d = ImageDraw.Draw(im)
    sign = plate("sticker", 760, 1090).filter(ImageFilter.GaussianBlur(1.2)); im.paste(sign, (160, 330))
    vg = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vg); dv.rectangle((0, 0, W, H), fill=120); dv.rounded_rectangle((250, 560, 830, 1140), 40, fill=0)
    im.paste((0, 0, 0), (0, 0), vg.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in ((250, 560, 1, 1), (830, 560, -1, 1), (250, 1140, 1, -1), (830, 1140, -1, -1)):
        d.line([(x, y + sy * 110), (x, y), (x + sx * 110, y)], fill=(255, 214, 60), width=14, joint="curve")
    if p < 0.6:
        y = 560 + int(580 * ((p / 0.6 * 1.6) % 1.0)); d.rectangle((270, y - 3, 810, y + 3), fill=(255, 214, 60))
    _status(d); text(d, (W // 2, 300), "Point at a QR code", 44, (255, 255, 255), True, "mm")
    k = ease(clamp((p - 0.6) / 0.3))
    if k > 0:
        y0 = int(1500 + 160 * (1 - k)); rr(d, (110, y0, 970, y0 + 170), 50, fill=(250, 250, 252))
        d.ellipse((150, y0 + 45, 230, y0 + 125), fill=(24, 74, 160)); text(d, (190, y0 + 85), "↗", 44, (255, 255, 255), True, "mm")
        text(d, (260, y0 + 52), "Open link", 40, INK, True, "la"); text(d, (260, y0 + 104), FAKE_LINK, 36, (90, 90, 100), False, "la")
    d.ellipse((470, 1740, 610, 1880), outline=(255, 255, 255), width=10)
    return im


def paid(p=1.0, crack=0.0):
    """the payment page. p: 0 processing spinner -> 1 the tick fully drawn. crack: the screen splits (0..1)"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=(24, 74, 160)); _status(d); text(d, (72, 190), FAKE_LINK, 30, (200, 215, 245), False, "ls")
    cx, cy, R = W // 2, 700, 190
    if p < 0.35:
        a = p * 2000; d.arc((cx - R, cy - R, cx + R, cy + R), a, a + 250, fill=(24, 74, 160), width=26)
        text(d, (cx, 1050), "Processing…", 64, INK, True, "mm")
    else:
        k = ease(clamp((p - 0.35) / 0.4)); s = 0.7 + 0.3 * k
        d.ellipse((cx - R * s, cy - R * s, cx + R * s, cy + R * s), fill=GREEN_OK)
        pts = [(cx - 95, cy + 5), (cx - 25, cy + 75), (cx + 105, cy - 70)]
        u = ease(clamp((p - 0.5) / 0.4)); seg = u * 2
        if seg > 0:
            a_ = pts[1] if seg >= 1 else tuple(pts[0][i] + (pts[1][i] - pts[0][i]) * seg for i in range(2))
            d.line([pts[0], a_], fill=(255, 255, 255), width=40, joint="curve")
            if seg > 1:
                b_ = tuple(pts[1][i] + (pts[2][i] - pts[1][i]) * (seg - 1) for i in range(2)); d.line([pts[1], b_], fill=(255, 255, 255), width=40, joint="curve")
        text(d, (cx, 1010), "Payment", 84, INK, True, "mm"); text(d, (cx, 1110), "successful", 84, INK, True, "mm")
        rr(d, (130, 1230, 950, 1560), 36, fill=(255, 255, 255))
        for i, (a, b) in enumerate((("Amount", "$12.00"), ("Zone", "4172"), ("Time", "2 hours"))):
            text(d, (180, 1290 + i * 95), a, 46, (110, 110, 120), False, "la"); text(d, (900, 1290 + i * 95), b, 46, INK, True, "ra")
    if crack > 0:
        r = random.Random(3); o = (560, 820)
        for i in range(11):
            a = i / 11 * math.tau + r.uniform(-0.2, 0.2); L = 1500 * ease(crack) * r.uniform(0.5, 1.0); pts = [o]
            for s_ in range(1, 7):
                rr_ = L * s_ / 6; pts.append((o[0] + math.cos(a + r.uniform(-0.15, 0.15)) * rr_, o[1] + math.sin(a + r.uniform(-0.15, 0.15)) * rr_))
            d.line(pts, fill=(255, 255, 255), width=7); d.line([(x + 4, y + 4) for x, y in pts], fill=(40, 40, 50), width=3)
        for k_ in range(5):
            rr2 = (60 + 70 * k_) * ease(crack); d.ellipse((o[0] - rr2, o[1] - rr2, o[0] + rr2, o[1] + rr2), outline=(255, 255, 255), width=4)
        tint = Image.new("RGB", (W, H), (60, 0, 0)); im = Image.blend(im, tint, 0.25 * ease(crack))
    return im


if __name__ == "__main__":
    import os, sys
    od = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    scan(0.3).save(os.path.join(od, "q_scan0.png")); scan(1).save(os.path.join(od, "q_scan1.png")); paid(0.2).save(os.path.join(od, "q_paid0.png"))
    paid(1).save(os.path.join(od, "q_paid1.png")); paid(1, 1).save(os.path.join(od, "q_crack.png")); plate("real").save(os.path.join(od, "q_real.png"))
    plate("sticker").save(os.path.join(od, "q_sticker.png")); ticket().save(os.path.join(od, "q_ticket.png"))


def price_tag(s="$12", w=560, h=300):
    """a yellow swing tag, like a shop price tag (RGBA, the hole is see-through)"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, h // 2), (90, 0), (w, 0), (w, h), (90, h)], fill=(255, 205, 60, 255), outline=(30, 25, 20, 255))
    d.line([(0, h // 2), (90, 0), (w - 2, 0), (w - 2, h - 2), (90, h - 2), (0, h // 2)], fill=(30, 25, 20, 255), width=10)
    d.ellipse((50, h // 2 - 22, 94, h // 2 + 22), fill=(0, 0, 0, 0), outline=(30, 25, 20, 255), width=6)
    text(d, (w // 2 + 50, h // 2 + 8), s, 190, (30, 25, 20), True, "mm")
    return im


def stolen(p=1.0):
    """the scammer's phone: card details coming in, one per victim. p 0..1: the newest row slides in at the top."""
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); _status(d)
    text(d, (72, 300), "Cards received", 72, (255, 255, 255), True, "la"); text(d, (72, 390), "Zone 4172 · today", 42, (140, 145, 160), False, "la")
    rows = [("•••• 4821", "$12.00", "just now"), ("•••• 1180", "$12.00", "4 min"), ("•••• 6623", "$12.00", "11 min"), ("•••• 0397", "$12.00", "18 min"),
            ("•••• 7754", "$12.00", "26 min"), ("•••• 2209", "$12.00", "31 min")]
    k = ease(clamp(p / 0.5)); y0 = 500 - int(220 * (1 - k))
    for i, (c, a, when) in enumerate(rows):
        y = y0 + i * 220
        if i == 0 and k < 1: pass
        col = (36, 120, 70) if i == 0 else (34, 38, 48)
        rr(d, (60, y, 1020, y + 190), 34, fill=col)
        rr(d, (100, y + 45, 230, y + 145), 16, fill=(220, 220, 230)); d.rectangle((100, y + 70, 230, y + 88), fill=(60, 60, 70))
        text(d, (270, y + 60), c, 54, (255, 255, 255), True, "la"); text(d, (270, y + 125), when, 38, (190, 200, 210), False, "la")
        text(d, (980, y + 95), a, 58, (255, 255, 255), True, "rm")
    return im
