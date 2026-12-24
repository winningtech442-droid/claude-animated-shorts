"""toll_ui.py: phone screens for Phoneverse EP1 "The Toll Road Text" (PIL, 1080x1920). Generic look: no real OS, app,
state agency, bank or brand UI, no logos. Every link and phone number is fictional (555 numbers, a made-up ".web" address).

  sms(p, hl)        the toll text arriving; hl: "amount" ($12.51 ringed), "fee" ($50 + TODAY ringed), "tap" (finger on the link),
                    "stop" (big red X on the link), "fake" (link ringed: not your state's toll site), "junk" (report menu),
                    "fwd" (forward to 7726), "delete" (swiped, Delete)
  fake_site(p)      the scam page that looks like a toll site
  card_form(p)      card number typed in (p)          license_form(p)  driver's license number typed in (p)
  scam_got(p)       the scammer's phone: your card + license arrive
  scam_sent(p)      the scammer's phone: fake "toll agency" texts sent coast to coast
  real_toll(p)      the toll website you already know: balance $0.00, no unpaid tolls
  toll_call(p)      calling the number on your real toll account
  bank_call(p)      calling your bank: "block my card"
  dispute(p)        the bank app: the $12.51 charge, Dispute -> sent
  ic3_form(p)       a plain browser form on ic3.gov (generic, not the site's design)
  paid_fake(p)      "Payment successful $12.51" on the scam page (the neighbour)
  mom_like(p)       Mom's phone: heart, then Follow -> Following
  mom_paid(p)       Mom's old receipt: paid a toll in a state she has never been to
  package_text(p)   the next episode: "your package could not be delivered"
"""
import math
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, INK, ease

W, H = 1080, 1920
CLOCK = "8:14"
LINK = "tollservice-pay.web"
FROM = "+1 (219) 555-0147"
RED = (215, 40, 50); BLUE = (24, 74, 160); GREEN = (30, 150, 80); GREY = (110, 110, 120)
MSG = ["TOLL SERVICES: We noticed an", "outstanding toll amount of", "$12.51 on your record. Pay", "TODAY to avoid a $50.00 late", "fee: " + LINK]


def _status(d, c=INK):
    text(d, (72, 128), CLOCK, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def _finger(im, x, y, press=0.0):
    """a fingertip pointer (seen from the front): a skin ellipse with a nail"""
    d = ImageDraw.Draw(im); s = 1 - 0.08 * press
    d.ellipse((x - 70 * s, y - 40, x + 70 * s, y + 230), fill=(226, 172, 140)); d.ellipse((x - 42 * s, y - 20, x + 42 * s, y + 70), fill=(240, 205, 190))
    if press > 0.5: d.ellipse((x - 90, y - 60, x + 90, y + 60), outline=(255, 255, 255), width=8)


def sms(p=1.0, hl=None):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d)
    d.rectangle((0, 190, W, 380), fill=(236, 237, 242)); d.ellipse((W // 2 - 55, 205, W // 2 + 55, 315), fill=(160, 160, 170))
    text(d, (W // 2, 262), "?", 70, (255, 255, 255), True, "mm"); text(d, (W // 2, 352), FROM, 38, INK, True, "mm")
    text(d, (W // 2, 450), "Text Message · Today 8:14 PM", 32, GREY, False, "mm")
    k = ease(clamp(p / 0.3)); y = 520 + int(80 * (1 - k))
    if hl == "delete":
        x0 = -int(380 * ease(clamp(p / 0.5)))
        rr(d, (W - 400, y, W - 40, y + 440), 40, fill=RED); text(d, (W - 220, y + 220), "Delete", 60, (255, 255, 255), True, "mm")
        if p > 0.75:
            im2 = Image.new("RGB", (W, H), (246, 247, 250)); d2 = ImageDraw.Draw(im2); _status(d2)
            text(d2, (W // 2, 760), "Deleted ✓", 96, GREEN, True, "mm"); text(d2, (W // 2, 880), "No messages from " + FROM, 38, GREY, False, "mm")
            return im2
    else:
        x0 = 0
    if k > 0:
        rr(d, (60 + x0, y, 1000 + x0, y + 440), 44, fill=(229, 229, 234))
        for i, s in enumerate(MSG):
            text(d, (100 + x0, y + 50 + i * 76), s, 48, BLUE if i == 4 and s.startswith("fee") else INK, i == 0, "la")
    ring = lambda box, c=RED: d.rounded_rectangle(box, 26, outline=c, width=10)
    if hl == "amount" and p > 0.35:
        c = ease(clamp((p - 0.35) / 0.25)); ring((86, y + 190, 86 + int(250 * c), y + 270))
    if hl == "fee" and p > 0.3:
        c = ease(clamp((p - 0.3) / 0.25)); ring((86, y + 266, 86 + int(220 * c), y + 346)); ring((560, y + 266, 560 + int(300 * c), y + 346))
        if p > 0.6: rr(d, (250, 1150, 830, 1280), 50, fill=RED); text(d, (540, 1215), "+$50 LATE FEE", 60, (255, 255, 255), True, "mm")
    if hl in ("tap", "stop", "fake"):
        ring((180, y + 342, 640, y + 422), BLUE if hl == "tap" else RED)
    if hl == "tap":
        _finger(im, 420, y + 380 + int(220 * (1 - ease(clamp(p / 0.6)))), clamp((p - 0.6) / 0.2))
    if hl == "stop":
        _finger(im, 420, y + 640 - int(120 * ease(clamp(p / 0.4))), 0)
        if p > 0.35:
            c = ease(clamp((p - 0.35) / 0.2)); cx, cy, r = 540, 1300, int(230 * c)
            d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=RED, width=60); d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=RED, width=60)
            if p > 0.6: rr(d, (270, 1580, 810, 1700), 50, fill=RED); text(d, (540, 1640), "DON'T TAP", 64, (255, 255, 255), True, "mm")
    if hl == "fake" and p > 0.3:
        rr(d, (90, 1050, 990, 1330), 44, fill=(255, 255, 255), outline=RED, width=8)
        text(d, (540, 1120), LINK, 54, RED, True, "mm"); text(d, (540, 1200), "is NOT your state's", 50, INK, True, "mm"); text(d, (540, 1270), "toll website", 50, INK, True, "mm")
    if hl in ("junk", "fwd"):
        k2 = ease(clamp(p / 0.3)); y2 = int(1050 + 120 * (1 - k2))
        rr(d, (140, y2, 940, y2 + 520), 40, fill=(255, 255, 255), outline=(210, 210, 218), width=4)
        items = ["Copy", "Report junk", "Forward", "Delete"]; hot = 1 if hl == "junk" else 2
        for i, s in enumerate(items):
            yy = y2 + 20 + i * 125
            if i == hot and p > 0.45: rr(d, (160, yy, 920, yy + 110), 26, fill=(255, 225, 228) if hl == "junk" else (220, 232, 255))
            text(d, (210, yy + 55), s, 52, RED if s in ("Report junk", "Delete") else INK, i == hot, "lm")
        if hl == "fwd" and p > 0.55:
            rr(d, (60, 1620, W - 60, 1780), 40, fill=(30, 30, 36)); text(d, (110, 1700), "To:", 50, GREY, True, "lm")
            text(d, (220, 1700), "7726"[: max(1, int(4 * clamp((p - 0.55) / 0.3)))], 70, (255, 255, 255), True, "lm")
            if p > 0.88: text(d, (W - 110, 1700), "SENT ✓", 48, (120, 230, 150), True, "rm")
        if hl == "junk" and p > 0.7: rr(d, (240, 1640, 840, 1760), 50, fill=(30, 30, 36)); text(d, (540, 1700), "Reported as junk ✓", 46, (255, 255, 255), True, "mm")
    return im


def _browser(d, url, red=False):
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), ("⚠ " if red else "🔒 ") + url if False else url, 46, RED if red else INK, True, "mm")


def fake_site(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d); _browser(d, LINK)
    d.rectangle((0, 330, W, 560), fill=(20, 110, 70)); text(d, (80, 410), "TOLL SERVICES", 74, (255, 255, 255), True, "la")
    text(d, (80, 495), "Pay your toll online", 40, (200, 240, 215), False, "la")
    k = ease(clamp(p / 0.4))
    rr(d, (60, 620, W - 60, 1060), 40, fill=(255, 255, 255))
    text(d, (110, 680), "Outstanding balance", 44, GREY, False, "la"); text(d, (110, 760), "$12.51", 150, INK, True, "la")
    text(d, (110, 960), "Late fee after today: $50.00", 40, RED, True, "la")
    press = 0.96 if p > 0.7 else 1.0; cx, cy, w2, h2 = W // 2, 1250, int(400 * press), int(90 * press)
    rr(d, (cx - w2, cy - h2, cx + w2, cy + h2), 60, fill=(20, 110, 70)); text(d, (cx, cy), "Pay now", 70, (255, 255, 255), True, "mm")
    text(d, (W // 2, 1450), "Looks official. It isn't.", 44, GREY if k < 1 else GREY, False, "mm") if p > 0.85 else None
    return im


def _field(d, y, label, value, shown, active):
    text(d, (80, y), label, 44, GREY, True, "la")
    rr(d, (80, y + 65, W - 80, y + 195), 26, fill=(255, 255, 255), outline=BLUE if active else (200, 200, 210), width=6 if active else 4)
    text(d, (120, y + 130), value[: shown], 62, INK, True, "lm")


def card_form(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d); _browser(d, LINK)
    text(d, (80, 380), "Pay $12.51", 80, INK, True, "la")
    num = "4821 0937 5512 7740"; n = int(len(num) * clamp(p / 0.75))
    _field(d, 540, "Card number", num, n, True); _field(d, 820, "Expiry", "09/29", 5 if p > 0.8 else 0, False); _field(d, 1100, "CVV", "•••", 3 if p > 0.9 else 0, False)
    rr(d, (80, 1460, W - 80, 1600), 50, fill=(20, 110, 70)); text(d, (W // 2, 1530), "Next", 60, (255, 255, 255), True, "mm")
    return im


def license_form(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d); _browser(d, LINK)
    text(d, (80, 380), "Verify your identity", 66, INK, True, "la")
    num = "D400-1234-5678"; n = int(len(num) * clamp((p - 0.15) / 0.7))
    _field(d, 540, "Driver's license number", num, n, True); _field(d, 820, "Date of birth", "04/12/1990", 10 if p > 0.9 else 0, False)
    rr(d, (80, 1180, W - 80, 1460), 30, fill=(255, 245, 225))
    rr(d, (120, 1220, 400, 1420), 18, fill=(200, 220, 240)); d.ellipse((170, 1250, 270, 1350), fill=(150, 160, 175)); text(d, (440, 1270), "DRIVER LICENSE", 44, INK, True, "la")
    text(d, (440, 1340), "D400-1234-5678", 40, GREY, True, "la")
    return im


def scam_got(p=1.0):
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); _status(d, (255, 255, 255))
    text(d, (72, 300), "New payment", 76, (255, 255, 255), True, "la"); text(d, (72, 390), "from: toll text #2417", 42, (140, 145, 160), False, "la")
    k = ease(clamp(p / 0.35)); y = 500 - int(200 * (1 - k))
    rr(d, (60, y, 1020, y + 420), 40, fill=(36, 120, 70))
    rr(d, (100, y + 50, 400, y + 230), 20, fill=(40, 70, 170)); rr(d, (130, y + 100, 180, y + 140), 6, fill=(220, 180, 70))
    text(d, (440, y + 90), "CARD", 44, (200, 240, 210), True, "la"); text(d, (440, y + 160), "4821 0937 5512 7740", 46, (255, 255, 255), True, "la")
    text(d, (100, y + 300), "Exp 09/29   CVV 314", 48, (255, 255, 255), True, "la")
    k2 = ease(clamp((p - 0.4) / 0.3))
    if k2 > 0:
        y2 = 1000 + int(150 * (1 - k2)); rr(d, (60, y2, 1020, y2 + 360), 40, fill=(150, 30, 40))
        rr(d, (100, y2 + 50, 330, y2 + 250), 18, fill=(200, 220, 240)); d.ellipse((150, y2 + 80, 250, y2 + 180), fill=(150, 160, 175))
        text(d, (370, y2 + 90), "DRIVER'S LICENSE", 42, (255, 210, 210), True, "la"); text(d, (370, y2 + 170), "D400-1234-5678", 52, (255, 255, 255), True, "la")
        text(d, (370, y2 + 250), "DOB 04/12/1990", 42, (255, 255, 255), True, "la")
    if p > 0.8: rr(d, (220, 1480, 860, 1600), 50, fill=(255, 214, 60)); text(d, (540, 1540), "SAVED ✓", 60, INK, True, "mm")
    return im


def scam_sent(p=1.0):
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); _status(d, (255, 255, 255))
    text(d, (72, 300), "Texts sent", 76, (255, 255, 255), True, "la")
    n = int(2000 + 48000 * ease(clamp(p))); text(d, (72, 400), f"{n:,} today", 50, (255, 214, 60), True, "la")
    rows = [("Atlantic Toll Notice", "East coast"), ("Turnpike Pay Center", "Midwest"), ("Gulf Toll Services", "South"), ("Pacific Toll Services", "West coast")]
    for i, (a, b) in enumerate(rows):
        k = ease(clamp((p - i * 0.18) / 0.2))
        if k <= 0: continue
        y = 540 + i * 270 + int(60 * (1 - k)); rr(d, (60, y, 1020, y + 230), 34, fill=(34, 38, 48))
        text(d, (110, y + 75), a, 52, (255, 255, 255), True, "la"); text(d, (110, y + 150), "fake toll agency · " + b, 40, (190, 200, 210), False, "la")
        text(d, (980, y + 115), "SENT ✓", 44, (120, 230, 150), True, "rm")
    return im


def real_toll(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "Bookmarks › My toll account", 42, INK, True, "mm")
    d.rectangle((0, 330, W, 540), fill=BLUE); text(d, (80, 410), "My Toll Account", 72, (255, 255, 255), True, "la")
    text(d, (80, 490), "The site you already use", 38, (200, 215, 245), False, "la")
    if p < 0.35:
        a = p * 2400; d.arc((W // 2 - 120, 780, W // 2 + 120, 1020), a, a + 250, fill=BLUE, width=24); text(d, (W // 2, 1110), "Signing in…", 56, INK, True, "mm")
        return im
    k = ease(clamp((p - 0.35) / 0.3)); s = 0.8 + 0.2 * k
    rr(d, (60, 620, W - 60, 1100), 40, fill=(255, 255, 255))
    text(d, (110, 680), "Balance owed", 46, GREY, False, "la"); text(d, (110, 780), "$0.00", int(170 * s), GREEN, True, "la")
    text(d, (110, 1010), "No unpaid tolls · No late fees", 44, GREEN, True, "la")
    if p > 0.7:
        R = 90; cx, cy = W - 190, 830; d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GREEN)
        d.line([(cx - 45, cy + 3), (cx - 12, cy + 38), (cx + 50, cy - 35)], fill=(255, 255, 255), width=24, joint="curve")
    return im


def _call(name, sub, p, bubble, glyph, col):
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d, (255, 255, 255))
    d.ellipse((W // 2 - 140, 420, W // 2 + 140, 700), fill=col); text(d, (W // 2, 560), glyph, 150, (255, 255, 255), True, "mm")
    text(d, (W // 2, 820), name, 76, (255, 255, 255), True, "mm"); text(d, (W // 2, 900), sub, 38, (170, 175, 190), False, "mm")
    s = int(p * 14); text(d, (W // 2, 990), "Calling…" if p < 0.25 else f"00:{s:02d}", 50, (170, 175, 190), False, "mm")
    if p > 0.3 and bubble: rr(d, (110, 1080, W - 110, 1210), 40, fill=(40, 46, 60)); text(d, (W // 2, 1145), bubble, 44, (230, 230, 240), True, "mm")
    for i, g in enumerate(("mute", "keys", "spkr")):
        x = 250 + i * 290; d.ellipse((x - 80, 1330, x + 80, 1490), fill=(70, 70, 80)); text(d, (x, 1410), g, 32, (230, 230, 240), True, "mm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")
    return im


def toll_call(p=1.0): return _call("Toll customer service", "number from your real account", p, "“Do I owe anything?”", "☎", BLUE)
def bank_call(p=1.0):
    im = _call("Your bank", "number on the back of your card", p, "“Block my card, please!”", "$", (60, 110, 200))
    if p > 0.7: d = ImageDraw.Draw(im); rr(d, (260, 1220, 820, 1300), 40, fill=RED); text(d, (540, 1260), "CARD BLOCKED", 46, (255, 255, 255), True, "mm")
    return im


def dispute(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d)
    text(d, (80, 260), "Recent activity", 64, INK, True, "la")
    rows = [("TOLLSERVICE-PAY", "-$12.51", True), ("Grocery store", "-$46.20", False), ("Coffee", "-$4.75", False), ("Paycheck", "+$1,240.00", False)]
    for i, (n, a, bad) in enumerate(rows):
        y = 380 + i * 190; rr(d, (60, y, W - 60, y + 160), 30, fill=(255, 235, 235) if bad else (255, 255, 255), outline=RED if bad else None, width=6 if bad else 1)
        text(d, (100, y + 80), n, 48, INK, True, "lm"); text(d, (W - 100, y + 80), a, 50, RED if a.startswith("-") and bad else INK, True, "rm")
    if p > 0.25:
        k = ease(clamp((p - 0.25) / 0.25)); y0 = int(H - 820 * k)
        rr(d, (0, y0, W, H + 60), 60, fill=(255, 255, 255)); text(d, (W // 2, y0 + 100), "TOLLSERVICE-PAY · $12.51", 50, INK, True, "mm")
        text(d, (W // 2, y0 + 180), "Don't recognize this charge?", 42, GREY, False, "mm")
        sent = p > 0.7; rr(d, (120, y0 + 280, W - 120, y0 + 420), 60, fill=GREEN if sent else RED)
        text(d, (W // 2, y0 + 350), "Dispute sent ✓" if sent else "Dispute charge", 58, (255, 255, 255), True, "mm")
    return im


def ic3_form(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "ic3.gov", 54, INK, True, "mm")
    text(d, (80, 400), "File a complaint", 76, INK, True, "la")
    rows = [("Number that texted you", FROM), ("Website in the text", LINK), ("What happened?", "Fake unpaid toll text")]
    for i, (q, a) in enumerate(rows):
        y = 560 + i * 280; k = clamp((p - i * 0.22) / 0.25)
        text(d, (80, y), q, 44, (90, 90, 100), True, "la"); rr(d, (80, y + 65, W - 80, y + 185), 24, outline=(200, 200, 210), width=4, fill=(255, 255, 255))
        text(d, (115, y + 125), a[: int(len(a) * k)], 46, INK, True, "lm")
    hot = p > 0.85; rr(d, (80, 1460, W - 80, 1590), 40, fill=(30, 90, 200) if hot else (120, 150, 210)); text(d, (W // 2, 1525), "Submit", 56, (255, 255, 255), True, "mm")
    return im


def paid_fake(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d); _browser(d, LINK)
    d.rectangle((0, 330, W, 470), fill=(20, 110, 70)); text(d, (80, 400), "TOLL SERVICES", 64, (255, 255, 255), True, "lm")
    cx, cy, R = W // 2, 760, 170; k = ease(clamp(p / 0.4)); s = 0.7 + 0.3 * k
    d.ellipse((cx - R * s, cy - R * s, cx + R * s, cy + R * s), fill=GREEN)
    if k > 0.5: d.line([(cx - 85, cy + 5), (cx - 22, cy + 68), (cx + 95, cy - 62)], fill=(255, 255, 255), width=38, joint="curve")
    text(d, (cx, 1040), "Payment successful", 72, INK, True, "mm"); text(d, (cx, 1150), "$12.51", 110, INK, True, "mm")
    text(d, (cx, 1270), "Road: I-0 Express (never driven)", 40, RED, True, "mm") if p > 0.6 else None
    return im


def mom_like(p=1.0):
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); _status(d, (255, 255, 255))
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); text(d, (W // 2, 840), "▶", 220, (235, 235, 245), True, "mm")
    text(d, (W // 2, 1340), "Phoneverse · toll text", 44, (235, 235, 245), True, "mm")
    lk = ease(clamp((p - 0.15) / 0.2)); x, y = W - 150, 1000
    c = (240, 50, 80) if lk > 0.5 else (235, 235, 245); r = int(70 + 40 * math.sin(math.pi * lk))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 6), "♥", int(r * 1.4), c, True, "mm")
    if 0.15 < p < 0.45: g = int(260 * ease(clamp((p - 0.15) / 0.25))); text(d, (W // 2, 760), "♥", 60 + g, (240, 50, 80), True, "mm")
    fo = p > 0.6; rr(d, (150, 1520, W - 150, 1680), 60, fill=(60, 60, 70) if fo else (240, 50, 80))
    text(d, (W // 2, 1600), "Following ✓" if fo else "Follow", 64, (255, 255, 255), True, "mm")
    return im


def mom_paid(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d)
    text(d, (80, 260), "Receipt · last spring", 56, GREY, True, "la")
    rr(d, (60, 360, W - 60, 1120), 40, fill=(255, 255, 255))
    text(d, (110, 430), "Toll paid", 50, GREY, False, "la"); text(d, (110, 520), "$12.51", 140, INK, True, "la")
    text(d, (110, 720), "Road: Sunshine Bay Turnpike", 46, INK, True, "la"); text(d, (110, 800), "1,900 miles from home", 46, RED, True, "la")
    text(d, (110, 900), "Times Mom drove there: 0", 46, RED, True, "la")
    if p > 0.5:
        c = ease(clamp((p - 0.5) / 0.25)); rr(d, (200, 1240, 880, 1380), 50, fill=RED)
        text(d, (540, 1310), "NEVER BEEN THERE", int(56 * (0.8 + 0.2 * c)), (255, 255, 255), True, "mm")
    return im


def package_text(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d)
    d.rectangle((0, 190, W, 380), fill=(236, 237, 242)); d.ellipse((W // 2 - 55, 205, W // 2 + 55, 315), fill=(160, 160, 170))
    text(d, (W // 2, 262), "?", 70, (255, 255, 255), True, "mm"); text(d, (W // 2, 352), "+1 (305) 555-0199", 38, INK, True, "mm")
    k = ease(clamp(p / 0.35)); y = 520 + int(60 * (1 - k))
    if k > 0:
        msg = ["DELIVERY: Your package could", "not be delivered. Confirm your", "address: parcel-redeliver.web"]
        rr(d, (60, y, 960, y + 290), 44, fill=(229, 229, 234))
        for i, s in enumerate(msg): text(d, (100, y + 50 + i * 76), s, 48, INK, i == 0, "la")
    rr(d, (360, 1000, 720, 1300), 20, fill=(190, 140, 80)); d.rectangle((520, 1000, 560, 1300), fill=(230, 200, 140)); text(d, (540, 1380), "📦" if False else "", 40)
    if p > 0.6: rr(d, (280, 1480, 800, 1590), 50, fill=(30, 30, 36)); text(d, (540, 1535), "NEXT EPISODE", 52, (255, 214, 60), True, "mm")
    return im


def license_card(w=856, h=540):
    """the printed license prop she holds (fictional design)"""
    im = Image.new("RGB", (w, h), (225, 235, 245)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 110), fill=(40, 80, 150)); text(d, (30, 55), "DRIVER LICENSE", 62, (255, 255, 255), True, "lm")
    rr(d, (40, 150, 290, 470), 16, fill=(170, 180, 195)); d.ellipse((95, 190, 235, 330), fill=(120, 130, 145)); d.ellipse((70, 330, 260, 520), fill=(120, 130, 145))
    text(d, (330, 170), "D400-1234-5678", 50, INK, True, "la"); text(d, (330, 260), "YOU", 60, INK, True, "la"); text(d, (330, 350), "DOB 04/12/1990", 40, INK, False, "la")
    return im


def gantry_sign(w=1400, h=400):
    im = Image.new("RGB", (w, h), (20, 90, 55)); d = ImageDraw.Draw(im)
    text(d, (w // 2, 140), "TOLL ROAD", 180, (255, 255, 255), True, "mm"); text(d, (w // 2, 310), "PAY BY PLATE · NO CASH", 80, (255, 220, 90), True, "mm")
    return im


if __name__ == "__main__":
    import sys, os
    od = sys.argv[1]
    fs = [sms(1), sms(1, "amount"), sms(1, "fee"), sms(0.8, "tap"), fake_site(1), card_form(0.6), license_form(1), scam_got(1), scam_sent(1),
          sms(1, "stop"), sms(1, "fake"), real_toll(1), toll_call(0.7), sms(0.8, "junk"), sms(0.95, "fwd"), sms(0.5, "delete"), bank_call(1), dispute(1),
          ic3_form(1), paid_fake(1), mom_like(1), mom_paid(1), package_text(1)]
    cols = 8; rows = (len(fs) + cols - 1) // cols; sheet = Image.new("RGB", (cols * 270, rows * 480), (60, 60, 60))
    for i, f in enumerate(fs): sheet.paste(f.resize((270, 480)), ((i % cols) * 270, (i // cols) * 480))
    sheet.save(os.path.join(od, "toll_ui_sheet.jpg"), quality=85)
