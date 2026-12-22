"""qr_ui2.py: the extra phone screens for the full "QR Parking Trap" (lines 7-25). Same rules as qr_ui.py: generic look,
no real OS, app, city, bank or brand UI, no logos; the QR patterns do not scan.

  home(p)          home screen; the parking app jiggles, "Delete app?" sheet, then gone (p 0..1)
  link_check(p)    the scan result: the link chip grows; the address is circled red, "not the city's" (p)
  closed(p)        the link chip swiped away, the camera back to "Point at a QR code" (p)
  city_app(p)      the city's own parking app: zone 4172, Pay $12 -> paid (p)
  calling(p)       a call screen: "Your bank", timer running (p)
  report(p)        a browser on reportfraud.ftc.gov with a plain form (generic, not the site's design) (p)
  share_mom(p)     a share sheet with "Mom" picked (p)
  xmas_cards(p)    the scammer's list, with a Christmas wishlist total (p)
  toll_text(p)     a text: "TOLL NOTICE: unpaid balance $4.15 ..." from an unknown number (the next episode's tease) (p)
"""
import math
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, INK, ease
from qr_ui import W, H, _status, FAKE_LINK, GREEN_OK, qr, plate, scan, stolen

RED = (215, 40, 50); BLUE = (24, 74, 160)


def _wall():
    im = Image.new("RGB", (W, H)); px = im.load()
    for y in range(0, H, 4):
        c = (int(40 + 60 * y / H), int(50 + 30 * y / H), int(110 + 50 * y / H))
        ImageDraw.Draw(im).rectangle((0, y, W, y + 3), fill=c)
    return im


ICONS = [((255, 170, 40), "✉"), ((60, 200, 110), "☎"), ((80, 140, 255), "◷"), ((240, 80, 90), "♫"),
         ((150, 90, 240), "✎"), ((30, 30, 36), "◉"), ((255, 210, 60), "★"), ((40, 180, 220), "☁"),
         (BLUE, "P"), ((250, 120, 60), "⌂"), ((90, 90, 100), "⚙"), ((230, 60, 140), "♥")]


def home(p=1.0):
    im = _wall(); d = ImageDraw.Draw(im); _status(d)
    gone = p > 0.8; jig = math.sin(p * 60) * 6 if 0.15 < p < 0.8 else 0
    for i, (c, g) in enumerate(ICONS):
        if i == 8 and gone: continue
        x = 100 + (i % 4) * 235; y = 330 + (i // 4) * 300; a = jig if 0.15 < p < 0.8 else 0
        box = (x, y, x + 170, y + 170)
        ic = Image.new("RGBA", (170, 170), (0, 0, 0, 0)); di = ImageDraw.Draw(ic); rr(di, (0, 0, 169, 169), 42, fill=c + (255,))
        text(di, (85, 88), g, 96, (255, 255, 255), True, "mm"); ic = ic.rotate(a * (1 if i % 2 else -1), Image.BICUBIC)
        im.paste(ic, (x, y), ic); d = ImageDraw.Draw(im)
        text(d, (x + 85, y + 205), "Parking" if i == 8 else "", 34, (255, 255, 255), False, "mm")
        if 0.15 < p < 0.8: d.ellipse((x - 18, y - 18, x + 38, y + 38), fill=(200, 200, 205)); text(d, (x + 10, y + 9), "–", 46, INK, True, "mm")
    if 0.35 < p < 0.8:
        k = ease(clamp((p - 0.35) / 0.12)); y0 = int(H - 620 * k)
        rr(d, (60, y0, W - 60, y0 + 560), 50, fill=(248, 248, 250)); text(d, (W // 2, y0 + 110), "Delete “Parking”?", 58, INK, True, "mm")
        text(d, (W // 2, y0 + 190), "Its data will be deleted too.", 40, (110, 110, 120), False, "mm")
        hot = p > 0.6; rr(d, (120, y0 + 270, W - 120, y0 + 380), 30, fill=RED if hot else (250, 225, 228)); text(d, (W // 2, y0 + 325), "Delete", 50, (255, 255, 255) if hot else RED, True, "mm")
        text(d, (W // 2, y0 + 460), "Cancel", 46, BLUE, True, "mm")
    return im


def link_check(p=1.0):
    im = scan(0.59); d = ImageDraw.Draw(im); k = ease(clamp(p / 0.4))
    y0 = 1500 - int(260 * k); rr(d, (80, y0 - 20, 1000, y0 + 230), 56, fill=(250, 250, 252))
    d.ellipse((120, y0 + 40, 220, y0 + 140), fill=BLUE); text(d, (170, y0 + 90), "↗", 52, (255, 255, 255), True, "mm")
    text(d, (250, y0 + 50), "Open link", 46, INK, True, "la"); text(d, (250, y0 + 120), FAKE_LINK, 42, INK, True, "la")
    c = ease(clamp((p - 0.45) / 0.3))
    if c > 0:
        d.rounded_rectangle((235, y0 + 95, 235 + int(740 * c), y0 + 170), 30, outline=RED, width=10)
    if p > 0.75:
        rr(d, (250, y0 - 150, 830, y0 - 50), 40, fill=RED); text(d, (540, y0 - 100), "Not the city's site", 48, (255, 255, 255), True, "mm")
    return im


def closed(p=1.0):
    im = scan(0.3); d = ImageDraw.Draw(im); k = ease(clamp(p / 0.5))
    if k < 1:
        x = int(-1100 * k); rr(d, (80 + x, 1240, 1000 + x, 1490), 56, fill=(250, 250, 252)); text(d, (250 + x, 1290), "Open link", 46, INK, True, "la")
        text(d, (250 + x, 1360), FAKE_LINK, 42, INK, True, "la")
    if p > 0.55:
        rr(d, (330, 1300, 750, 1400), 50, fill=(30, 30, 36)); text(d, (540, 1350), "Closed  ✕", 48, (255, 255, 255), True, "mm")
    return im


def city_app(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 330), fill=(20, 110, 70)); _status(d)
    text(d, (72, 250), "City Parking", 70, (255, 255, 255), True, "la"); text(d, (W - 72, 250), "OFFICIAL APP", 30, (200, 240, 215), True, "ra")
    rr(d, (60, 400, W - 60, 760), 40, fill=(255, 255, 255))
    text(d, (110, 450), "Zone", 42, (110, 110, 120), False, "la"); text(d, (110, 520), "4172", 110, INK, True, "la")
    text(d, (W - 110, 450), "Time", 42, (110, 110, 120), False, "ra"); text(d, (W - 110, 540), "2 hrs", 80, INK, True, "ra")
    text(d, (110, 680), "Matches the number on the meter", 36, (20, 110, 70), True, "la")
    paid_ = p > 0.55; k = ease(clamp((p - 0.55) / 0.25))
    if not paid_:
        press = 0.96 if 0.4 < p < 0.55 else 1.0; cx, cy, w2, h2 = W // 2, 1000, int(420 * press), int(80 * press)
        rr(d, (cx - w2, cy - h2, cx + w2, cy + h2), 60, fill=(20, 110, 70)); text(d, (cx, cy), "Pay $12.00", 64, (255, 255, 255), True, "mm")
    else:
        R = int(150 * (0.7 + 0.3 * k)); cx, cy = W // 2, 1050; d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GREEN_OK)
        d.line([(cx - 70, cy + 5), (cx - 20, cy + 55), (cx + 80, cy - 55)], fill=(255, 255, 255), width=34, joint="curve")
        text(d, (cx, 1290), "Paid to the city", 72, INK, True, "mm"); text(d, (cx, 1380), "Session ends 21:08", 44, (110, 110, 120), False, "mm")
    return im


def calling(p=1.0):
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d)
    d.ellipse((W // 2 - 140, 420, W // 2 + 140, 700), fill=(60, 110, 200)); text(d, (W // 2, 560), "$", 150, (255, 255, 255), True, "mm")
    text(d, (W // 2, 820), "Your bank", 84, (255, 255, 255), True, "mm")
    s = int(p * 14); text(d, (W // 2, 920), "Calling…" if p < 0.25 else f"00:{s:02d}", 50, (170, 175, 190), False, "mm")
    if p > 0.3: rr(d, (140, 1050, W - 140, 1180), 40, fill=(40, 46, 60)); text(d, (W // 2, 1115), "“I paid a fake parking QR”", 42, (230, 230, 240), True, "mm")
    for i, g in enumerate(("mute", "keys", "spkr")):
        x = 250 + i * 290; d.ellipse((x - 80, 1330, x + 80, 1490), fill=(70, 70, 80)); text(d, (x, 1410), g, 32, (230, 230, 240), True, "mm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")
    return im


def report(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d, INK)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "reportfraud.ftc.gov", 50, INK, True, "mm")
    text(d, (80, 400), "Report fraud", 80, INK, True, "la")
    rows = [("What happened?", "Fake QR sticker on a parking meter"), ("How did you pay?", "Card · $12.00"), ("Where?", "Zone 4172")]
    for i, (q, a) in enumerate(rows):
        y = 560 + i * 280; k = ease(clamp((p - i * 0.22) / 0.25))
        text(d, (80, y), q, 44, (90, 90, 100), True, "la"); rr(d, (80, y + 65, W - 80, y + 185), 24, outline=(200, 200, 210), width=4, fill=(255, 255, 255))
        s = a[: int(len(a) * k)]; text(d, (115, y + 125), s, 44, INK, False, "lm")
    hot = p > 0.85; rr(d, (80, 1460, W - 80, 1590), 40, fill=(30, 90, 200) if hot else (120, 150, 210)); text(d, (W // 2, 1525), "Submit", 56, (255, 255, 255), True, "mm")
    return im


def share_mom(p=1.0):
    im = Image.new("RGB", (W, H), (30, 30, 36)); d = ImageDraw.Draw(im); _status(d)
    k = ease(clamp(p / 0.3)); y0 = int(H - 1150 * k)
    rr(d, (0, y0, W, H + 60), 60, fill=(248, 248, 250)); text(d, (W // 2, y0 + 90), "Share to", 52, INK, True, "mm")
    people = [("Mom", (240, 120, 150)), ("Dad", (90, 150, 240)), ("Sis", (250, 180, 60)), ("Work", (120, 120, 130))]
    for i, (n, c) in enumerate(people):
        x = 160 + i * 253; y = y0 + 300; sel = i == 0 and p > 0.5
        if sel: d.ellipse((x - 112, y - 112, x + 112, y + 112), outline=(30, 90, 200), width=12)
        d.ellipse((x - 95, y - 95, x + 95, y + 95), fill=c); text(d, (x, y + 4), n[0], 90, (255, 255, 255), True, "mm")
        text(d, (x, y + 150), n, 42, INK, True, "mm")
    if p > 0.6: rr(d, (100, y0 + 560, W - 100, y0 + 690), 60, fill=(30, 90, 200)); text(d, (W // 2, y0 + 625), "Send to Mom", 52, (255, 255, 255), True, "mm")
    return im


def xmas_cards(p=1.0):
    im = stolen(1.0); d = ImageDraw.Draw(im); k = ease(clamp(p / 0.4))
    y0 = int(H - 470 * k); rr(d, (40, y0, W - 40, y0 + 420), 44, fill=(170, 25, 35))
    text(d, (W // 2, y0 + 80), "Christmas party fund", 54, (255, 255, 255), True, "mm")
    tot = int(72 + 60 * ease(clamp((p - 0.3) / 0.6))) * 12
    text(d, (W // 2, y0 + 210), f"${tot:,}.00", 120, (255, 230, 120), True, "mm"); text(d, (W // 2, y0 + 330), "and counting", 40, (255, 210, 210), False, "mm")
    return im


def toll_text(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    d.rectangle((0, 190, W, 360), fill=(236, 237, 242)); d.ellipse((W // 2 - 50, 210, W // 2 + 50, 310), fill=(160, 160, 170))
    text(d, (W // 2, 340), "+1 (219) 555-0147", 36, INK, True, "mm")
    k = ease(clamp(p / 0.35)); y = 470 + int(60 * (1 - k))
    if k > 0:
        msg = ["TOLL NOTICE: You have an", "unpaid toll balance of $4.15.", "Pay today to avoid a $50", "late fee: tollpay-notice.web"]
        rr(d, (60, y, 900, y + 330), 44, fill=(229, 229, 234))
        for i, s in enumerate(msg): text(d, (100, y + 50 + i * 68), s, 44, INK, i == 0, "la")
    if p > 0.55:
        c = ease(clamp((p - 0.55) / 0.25)); d.rounded_rectangle((84, y + 244, 84 + int(640 * c), y + 318), 24, outline=RED, width=8)
    if p > 0.8: rr(d, (300, 950, 780, 1050), 46, fill=(30, 30, 36)); text(d, (540, 1000), "NEXT EPISODE", 46, (255, 214, 60), True, "mm")
    return im


def mom_like(p=1.0):
    """Mom's phone: the video playing, a big heart tapped, then Follow -> Following (p)"""
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); text(d, (W // 2, 840), "▶", 220, (235, 235, 245), True, "mm")
    text(d, (W // 2, 1340), "Phoneverse · QR parking", 44, (235, 235, 245), True, "mm")
    lk = ease(clamp((p - 0.15) / 0.2)); x, y = W - 150, 1000
    c = (240, 50, 80) if lk > 0.5 else (235, 235, 245); r = int(70 + 40 * math.sin(math.pi * lk))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 6), "♥", int(r * 1.4), c, True, "mm")
    if 0.3 < lk < 1 or (p > 0.15 and p < 0.5):
        g = int(260 * ease(clamp((p - 0.15) / 0.25))); text(d, (W // 2, 760), "♥", 60 + g, (240, 50, 80), True, "mm") if p < 0.45 else None
    fo = p > 0.6; rr(d, (150, 1520, W - 150, 1680), 60, fill=(60, 60, 70) if fo else (240, 50, 80))
    text(d, (W // 2, 1600), "Following ✓" if fo else "Follow", 64, (255, 255, 255), True, "mm")
    return im


def bank_drain(p=1.0):
    """the bank app after paying the fake toll link: the balance runs down to $0.00 (p)"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    text(d, (80, 260), "Checking", 56, (90, 90, 100), True, "la")
    bal = 2847.32 * (1 - ease(clamp((p - 0.1) / 0.7))); col = RED if bal < 500 else INK
    text(d, (80, 400), f"${bal:,.2f}", 140, col, True, "la")
    rows = [("tollpay-notice.web", 4.15), ("TRANSFER", 950.0), ("TRANSFER", 950.0), ("TRANSFER", 943.17)]
    for i, (n, a) in enumerate(rows):
        k = clamp((p - 0.1 - i * 0.17) / 0.12)
        if k <= 0: continue
        y = 640 + i * 180; rr(d, (60, y, W - 60, y + 150), 30, fill=(255, 255, 255))
        text(d, (100, y + 75), n, 46, INK, True, "lm"); text(d, (W - 100, y + 75), f"-${a:,.2f}", 50, RED, True, "rm")
    if p > 0.85: rr(d, (100, 1460, W - 100, 1600), 50, fill=RED); text(d, (W // 2, 1530), "Account empty", 60, (255, 255, 255), True, "mm")
    return im


if __name__ == "__main__":
    import sys, os
    od = sys.argv[1]; fs = [home(0.05), home(0.5), home(0.7), home(0.95), link_check(1), closed(1), city_app(0.2), city_app(1), calling(0.7), report(1), share_mom(1), xmas_cards(1), toll_text(1), mom_like(0.3), mom_like(1), bank_drain(0.5), bank_drain(1)]
    sheet = Image.new("RGB", (len(fs) * 216, 384))
    for i, f in enumerate(fs): sheet.paste(f.resize((216, 384)), (i * 216, 0))
    sheet.save(os.path.join(od, "ui2_sheet.jpg"))
