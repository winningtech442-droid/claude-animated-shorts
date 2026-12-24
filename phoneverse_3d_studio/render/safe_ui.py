"""safe_ui.py: phone, laptop and printed screens for Phoneverse EP4 "The Safe Account Call" (PIL, 1080x1920 unless noted).
Rules as qr_ui.py: generic look, no real OS, bank or brand UI, no logos, no real card digits; phone numbers use 555.

  incoming(p)        incoming call: "Your Bank · Fraud Team", a red "money at risk" strip (p: ring pulse)
  caller_id(p)       the same call, close: bank name + a green "verified"-looking badge (fake)
  hacker_alert(p)    the scammer's story on screen: "Login from unknown device" (p)
  safe_transfer(p)   bank app: transfer to "SAFE ACCOUNT", amount counts up, "Send" (p; p > 0.85 pressed)
  on_call(p)         call in progress with the timer, "Stay on the line" (p)
  gone(p)            "Transfer sent · can't be undone", balance runs down to $0.00 (p)
  hangup(p)          call screen; red button pressed; "Call ended" (p)
  dial_card(p)       keypad typing 1-800-555-0199 "from the back of your card", then "Calling..." (p)
  real_bank(p)       the real bank on the line: "Your account is safe" tick (p)
  calling_now(p)     "Calling your bank" for the already-sent case (p)
  report(p)          reportfraud.ftc.gov, plain form (p)
  mom_like(p)        Mom's phone: heart, Follow -> Following (p)
  giftcards(p)       next-episode tease: a text "Pay the fee with gift cards", card stack (p)
  call_ended()       the calm end screen for "You're not!"
  laptop(kind, p)    1280x800 scammer laptop: "safe" (incoming money), "spoof" (caller ID name typed), "log" (calls per day), "shop" (holiday fund)
  card_face(back)    700x441 card art: front (chip, DEBIT) or back (stripe, phone number)
  bank_sign()        the branch sign "COMMUNITY BANK"
"""
import math, random
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, INK, ease

W, H = 1080, 1920
CLOCK = "18:42"
RED = (215, 40, 50); BLUE = (24, 74, 160); GREEN = (40, 175, 95); NUM = "1-800-555-0199"; AMT = 8412.56


def _status(d, c=(255, 255, 255)):
    text(d, (72, 128), CLOCK, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def _call_base(name="Your Bank", sub="Fraud Team", bg=(22, 26, 34), av=(60, 110, 200)):
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); _status(d)
    d.ellipse((W // 2 - 150, 380, W // 2 + 150, 680), fill=av); text(d, (W // 2, 530), "$", 170, (255, 255, 255), True, "mm")
    text(d, (W // 2, 810), name, 96, (255, 255, 255), True, "mm"); text(d, (W // 2, 910), sub, 56, (180, 185, 200), False, "mm")
    return im, d


def incoming(p=1.0):
    im, d = _call_base(); k = 0.5 + 0.5 * math.sin(p * 40)
    for r in (190, 240):
        a = int(40 + 80 * k); d.ellipse((W // 2 - r, 530 - r, W // 2 + r, 530 + r), outline=(80 + a, 130 + a // 2, 230), width=6)
    rr(d, (90, 1020, W - 90, 1170), 40, fill=RED); text(d, (W // 2, 1095), "⚠ Your money is at risk", 54, (255, 255, 255), True, "mm")
    d.ellipse((150, 1560, 330, 1740), fill=RED); text(d, (240, 1650), "✕", 80, (255, 255, 255), True, "mm")
    d.ellipse((750, 1560, 930, 1740), fill=GREEN); text(d, (840, 1650), "✆", 90, (255, 255, 255), True, "mm")
    return im


def caller_id(p=1.0):
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d)
    text(d, (W // 2, 330), "Incoming call", 48, (170, 175, 190), False, "mm")
    rr(d, (70, 430, W - 70, 1150), 60, fill=(32, 38, 52))
    d.ellipse((W // 2 - 120, 500, W // 2 + 120, 740), fill=(60, 110, 200)); text(d, (W // 2, 620), "$", 140, (255, 255, 255), True, "mm")
    k = ease(clamp(p / 0.4)); s = int(108 + 14 * math.sin(math.pi * k))
    text(d, (W // 2, 850), "YOUR BANK", s, (255, 255, 255), True, "mm")
    rr(d, (300, 950, 780, 1060), 50, fill=GREEN); text(d, (W // 2, 1005), "✓ Verified", 54, (255, 255, 255), True, "mm")
    text(d, (W // 2, 1250), NUM, 58, (200, 205, 220), True, "mm")
    return im


def hacker_alert(p=1.0):
    im = Image.new("RGB", (W, H), (40, 10, 14)); d = ImageDraw.Draw(im); _status(d)
    k = ease(clamp(p / 0.3)); y0 = 380 + int(80 * (1 - k))
    rr(d, (70, y0, W - 70, y0 + 760), 50, fill=(250, 245, 245))
    text(d, (W // 2, y0 + 130), "⚠", 160, RED, True, "mm"); text(d, (W // 2, y0 + 300), "Login from", 70, INK, True, "mm")
    text(d, (W // 2, y0 + 390), "unknown device", 70, INK, True, "mm")
    for i, (a, b) in enumerate((("Where", "Overseas"), ("When", "Right now"))):
        text(d, (140, y0 + 520 + i * 90), a, 46, (110, 110, 120), False, "la"); text(d, (W - 140, y0 + 520 + i * 90), b, 46, RED, True, "ra")
    return im


def safe_transfer(p=1.0, warn=False):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 240), fill=BLUE); _status(d); text(d, (72, 215), "Transfer money", 50, (255, 255, 255), True, "ls")
    text(d, (80, 330), "To", 46, (110, 110, 120), False, "la")
    rr(d, (70, 390, W - 70, 560), 36, fill=(255, 236, 200), outline=(230, 150, 30), width=6)
    text(d, (120, 475), "SAFE ACCOUNT", 70, INK, True, "lm"); d.rounded_rectangle((W - 190, 455, W - 130, 515), 8, fill=INK); d.arc((W - 182, 415, W - 138, 470), 180, 360, fill=INK, width=9)
    text(d, (80, 640), "Amount: everything", 46, (110, 110, 120), False, "la")
    a = AMT * ease(clamp(p / 0.6)); text(d, (W // 2, 820), f"${a:,.2f}", 150, INK, True, "mm")
    rr(d, (90, 1000, W - 90, 1120), 30, fill=(255, 225, 225)); text(d, (W // 2, 1060), "Do it NOW, before the hacker!", 44, RED, True, "mm")
    hot = p > 0.85; rr(d, (90, 1300, W - 90, 1460), 60, fill=(15, 50, 120) if hot else BLUE); text(d, (W // 2, 1380), "Send", 70, (255, 255, 255), True, "mm")
    if hot:
        for r in (110, 170): d.ellipse((W // 2 - r, 1380 - r, W // 2 + r, 1380 + r), outline=(255, 255, 255), width=8)
    if warn: rr(d, (90, 1530, W - 90, 1650), 30, fill=(40, 40, 48)); text(d, (W // 2, 1590), "Transfers are hard to reverse", 46, (255, 214, 60), True, "mm")
    return im


def on_call(p=1.0):
    im, d = _call_base(); s = 120 + int(p * 40)
    text(d, (W // 2, 1000), f"{s // 60:02d}:{s % 60:02d}", 60, (170, 175, 190), False, "mm")
    rr(d, (110, 1110, W - 110, 1250), 40, fill=(200, 40, 50)); text(d, (W // 2, 1180), "Stay on the line. Tell no one.", 46, (255, 255, 255), True, "mm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")
    return im


def gone(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    text(d, (80, 260), "Checking", 56, (90, 90, 100), True, "la")
    bal = AMT * (1 - ease(clamp((p - 0.15) / 0.55))); col = RED if bal < 1000 else INK
    text(d, (80, 400), f"${bal:,.2f}", 140, col, True, "la")
    k = ease(clamp(p / 0.2))
    if k > 0:
        y = 640; rr(d, (60, y, W - 60, y + 170), 30, fill=(255, 255, 255))
        text(d, (100, y + 60), "To SAFE ACCOUNT", 46, INK, True, "lm"); text(d, (100, y + 120), "Sent", 38, (110, 110, 120), False, "lm")
        text(d, (W - 100, y + 85), f"-${AMT:,.2f}", 52, RED, True, "rm")
    rr(d, (90, 900, W - 90, 1030), 30, fill=(235, 235, 240)); text(d, (W // 2, 965), "Cancel transfer", 50, (175, 175, 185), True, "mm")
    text(d, (W // 2, 1090), "This transfer can't be undone", 40, (130, 130, 140), False, "mm")
    if p > 0.75: rr(d, (100, 1300, W - 100, 1440), 50, fill=RED); text(d, (W // 2, 1370), "Money gone", 64, (255, 255, 255), True, "mm")
    return im


def hangup(p=1.0):
    if p < 0.55:
        im = on_call(0.5); d = ImageDraw.Draw(im); k = ease(clamp((p - 0.25) / 0.3))
        r = int(95 + 30 * k); d.ellipse((W // 2 - r, 1705 - r, W // 2 + r, 1705 + r), outline=(255, 255, 255), width=int(4 + 8 * k))
        return im
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d)
    text(d, (W // 2, 760), "Call ended", 110, (255, 255, 255), True, "mm"); text(d, (W // 2, 880), "Your Bank? · Fraud Team?", 50, (150, 155, 170), False, "mm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=(90, 30, 35)); text(d, (W // 2, 1705), "end", 40, (200, 200, 205), True, "mm")
    return im


def dial_card(p=1.0):
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); _status(d)
    n = int(len(NUM) * ease(clamp(p / 0.7))); text(d, (W // 2, 420), NUM[:n] or " ", 88, (255, 255, 255), True, "mm")
    text(d, (W // 2, 530), "from the back of your card", 42, (120, 220, 150), True, "mm")
    keys = "123456789*0#"
    for i, kk in enumerate(keys):
        x = 270 + (i % 3) * 270; y = 760 + (i // 3) * 210; hit = n < len(NUM) and n > 0 and NUM[n - 1] == kk
        d.ellipse((x - 85, y - 85, x + 85, y + 85), fill=(110, 110, 125) if hit else (50, 52, 62)); text(d, (x, y), kk, 72, (255, 255, 255), True, "mm")
    d.ellipse((W // 2 - 95, 1640, W // 2 + 95, 1830), fill=GREEN); text(d, (W // 2, 1735), "✆", 80, (255, 255, 255), True, "mm")
    return im


def real_bank(p=1.0):
    im, d = _call_base("Your Bank", NUM, av=(40, 150, 90))
    s = 5 + int(p * 30); text(d, (W // 2, 1000), f"00:{s:02d}", 56, (170, 175, 190), False, "mm")
    k = ease(clamp((p - 0.25) / 0.35))
    if k > 0:
        rr(d, (90, 1110, W - 90, 1330), 50, fill=(235, 250, 240)); d.ellipse((140, 1150, 280, 1290), fill=GREEN)
        text(d, (210, 1222), "✓", 90, (255, 255, 255), True, "mm"); text(d, (320, 1180), "Your account", 54, INK, True, "la"); text(d, (320, 1250), "is safe.", 54, INK, True, "la")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")
    return im


def calling_now(p=1.0):
    im, d = _call_base("Your Bank", NUM, av=(40, 150, 90))
    text(d, (W // 2, 1000), "Calling…" if p < 0.4 else "00:0" + str(int(p * 9)), 56, (170, 175, 190), False, "mm")
    rr(d, (110, 1110, W - 110, 1250), 40, fill=(40, 46, 60)); text(d, (W // 2, 1180), "“I sent money to a scammer”", 44, (230, 230, 240), True, "mm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")
    return im


def report(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d, INK)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "reportfraud.ftc.gov", 50, INK, True, "mm")
    text(d, (80, 400), "Report fraud", 80, INK, True, "la")
    rows = [("What happened?", "Fake bank fraud call"), ("What did they ask?", "Move money to a “safe account”"), ("Number shown", NUM)]
    for i, (q, a) in enumerate(rows):
        y = 560 + i * 280; k = ease(clamp((p - i * 0.22) / 0.25))
        text(d, (80, y), q, 44, (90, 90, 100), True, "la"); rr(d, (80, y + 65, W - 80, y + 185), 24, outline=(200, 200, 210), width=4, fill=(255, 255, 255))
        text(d, (115, y + 125), a[: int(len(a) * k)], 42, INK, False, "lm")
    hot = p > 0.85; rr(d, (80, 1460, W - 80, 1590), 40, fill=(30, 90, 200) if hot else (120, 150, 210)); text(d, (W // 2, 1525), "Submit", 56, (255, 255, 255), True, "mm")
    return im


def mom_like(p=1.0):
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); text(d, (W // 2, 840), "▶", 220, (235, 235, 245), True, "mm")
    text(d, (W // 2, 1340), "Phoneverse · safe account", 44, (235, 235, 245), True, "mm")
    lk = ease(clamp((p - 0.15) / 0.2)); x, y = W - 150, 1000
    c = (240, 50, 80) if lk > 0.5 else (235, 235, 245); r = int(70 + 40 * math.sin(math.pi * lk))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 6), "♥", int(r * 1.4), c, True, "mm")
    if 0.15 < p < 0.45: g = int(260 * ease(clamp((p - 0.15) / 0.25))); text(d, (W // 2, 760), "♥", 60 + g, (240, 50, 80), True, "mm")
    fo = p > 0.6; rr(d, (150, 1520, W - 150, 1680), 60, fill=(60, 60, 70) if fo else (240, 50, 80))
    text(d, (W // 2, 1600), "Following ✓" if fo else "Follow", 64, (255, 255, 255), True, "mm")
    return im


def giftcards(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    d.rectangle((0, 190, W, 360), fill=(236, 237, 242)); d.ellipse((W // 2 - 50, 210, W // 2 + 50, 310), fill=(160, 160, 170))
    text(d, (W // 2, 340), "+1 (302) 555-0164", 36, INK, True, "mm")
    k = ease(clamp(p / 0.3)); y = 450 + int(60 * (1 - k))
    if k > 0:
        rr(d, (60, y, 940, y + 260), 44, fill=(229, 229, 234))
        for i, s in enumerate(["Your holiday order is on hold.", "Pay the fee with GIFT CARDS", "and send us the codes."]): text(d, (100, y + 50 + i * 66), s, 44, INK, i == 1, "la")
    cols = [(220, 50, 60), (40, 150, 90), (240, 180, 40), (60, 110, 200)]
    for i, c in enumerate(cols):
        kk = ease(clamp((p - 0.3 - i * 0.1) / 0.2))
        if kk <= 0: continue
        card = Image.new("RGBA", (520, 330), (0, 0, 0, 0)); cd = ImageDraw.Draw(card); rr(cd, (0, 0, 519, 329), 34, fill=c + (255,))
        text(cd, (40, 50), "GIFT CARD", 54, (255, 255, 255), True, "la"); text(cd, (40, 250), "$100", 70, (255, 255, 255), True, "la")
        card = card.rotate(-18 + i * 12, Image.BICUBIC, expand=True); im.paste(card, (130 + i * 60, 820 + int(40 * (1 - kk)) - i * 20), card)
    d = ImageDraw.Draw(im)
    if p > 0.8: rr(d, (300, 1560, 780, 1660), 46, fill=(30, 30, 36)); text(d, (540, 1610), "NEXT EPISODE", 46, (255, 214, 60), True, "mm")
    return im


def call_ended():
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d)
    text(d, (W // 2, 700), "Call ended", 110, (255, 255, 255), True, "mm")
    rr(d, (150, 900, W - 150, 1060), 60, fill=GREEN); text(d, (W // 2, 980), "Money still yours ✓", 56, (255, 255, 255), True, "mm")
    return im


LW, LH = 1280, 800
def laptop(kind="safe", p=1.0):
    im = Image.new("RGB", (LW, LH), (14, 18, 26)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, LW, 70), fill=(30, 34, 44)); text(d, (30, 35), "panel.local", 34, (150, 160, 180), True, "lm")
    if kind == "safe":
        text(d, (60, 130), "MY “SAFE ACCOUNT”", 70, (255, 214, 60), True, "la")
        a = AMT * ease(clamp(p / 0.7)); text(d, (60, 260), f"+${a:,.2f}", 150, (90, 230, 130), True, "la")
        text(d, (60, 450), "Incoming transfer · just now", 44, (170, 180, 200), False, "la")
        rr(d, (60, 540, 760, 640), 24, fill=(36, 120, 70)); text(d, (410, 590), "RECEIVED ✓", 50, (255, 255, 255), True, "mm")
    elif kind == "spoof":
        text(d, (60, 130), "Caller ID settings", 64, (255, 255, 255), True, "la")
        text(d, (60, 260), "Show name as:", 46, (170, 180, 200), False, "la")
        s = "YOUR BANK"; n = int(len(s) * ease(clamp(p / 0.6))); rr(d, (60, 320, 1100, 450), 24, fill=(255, 255, 255))
        text(d, (100, 385), s[:n] + ("|" if int(p * 12) % 2 == 0 else ""), 80, INK, True, "lm")
        text(d, (60, 520), "Show number as:", 46, (170, 180, 200), False, "la"); rr(d, (60, 580, 1100, 700), 24, fill=(255, 255, 255))
        text(d, (100, 640), NUM if p > 0.6 else "", 64, INK, True, "lm")
    elif kind == "log":
        text(d, (60, 110), "Calls this week", 60, (255, 255, 255), True, "la")
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, dd in enumerate(days):
            h = int((260 + 60 * math.sin(i * 1.7)) * ease(clamp((p - i * 0.08) / 0.3)))
            x = 80 + i * 165; d.rectangle((x, 700 - h, x + 110, 700), fill=(220, 60, 70)); text(d, (x + 55, 740), dd, 38, (200, 205, 220), True, "mm")
        text(d, (LW - 60, 130), "Script: “safe account”", 40, (255, 214, 60), True, "ra")
    elif kind == "shop":
        text(d, (60, 120), "HOLIDAY SHOPPING FUND", 64, (255, 214, 60), True, "la")
        tot = int(18000 + 40000 * ease(clamp(p / 0.8))); text(d, (60, 260), f"${tot:,}", 170, (90, 230, 130), True, "la")
        text(d, (60, 480), "from: “safe accounts”", 46, (170, 180, 200), False, "la")
    return im


def card_face(back=False, w=700, h=441):
    im = Image.new("RGB", (w, h), (20, 70, 170) if not back else (230, 232, 238)); d = ImageDraw.Draw(im)
    if not back:
        text(d, (40, 40), "COMMUNITY BANK", 44, (255, 255, 255), True, "la")
        rr(d, (60, 150, 170, 230), 14, fill=(225, 185, 90)); text(d, (40, 300), "••••  ••••  ••••  4821", 50, (230, 235, 250), True, "la")
        text(d, (w - 40, 150), "DEBIT", 46, (255, 255, 255), True, "ra")
    else:
        d.rectangle((0, 40, w, 130), fill=(20, 20, 24))
        rr(d, (40, 170, 460, 230), 8, fill=(255, 255, 255)); text(d, (60, 200), "sign here", 30, (150, 150, 160), False, "lm")
        text(d, (40, 285), "Questions? Call us:", 36, (60, 60, 70), True, "la")
        rr(d, (30, 335, w - 30, 415), 18, fill=(255, 230, 90)); text(d, (w // 2, 375), NUM, 58, INK, True, "mm")
    return im


def bank_sign(w=1400, h=300):
    im = Image.new("RGB", (w, h), (235, 232, 222)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=(30, 60, 130), width=14)
    text(d, (w // 2, h // 2 - 25), "COMMUNITY BANK", 118, (30, 60, 130), True, "mm"); text(d, (w // 2, h - 50), "BRANCH · OPEN 9-5", 44, (90, 90, 100), True, "mm")
    return im


if __name__ == "__main__":
    import sys, os
    od = sys.argv[1]
    fs = [incoming(0.3), caller_id(1), hacker_alert(1), safe_transfer(0.5), safe_transfer(1), on_call(0.5), gone(1), hangup(0.4), hangup(1), dial_card(0.5),
          real_bank(1), calling_now(0.6), report(1), mom_like(1), giftcards(1), call_ended()]
    sheet = Image.new("RGB", (8 * 216, 2 * 384))
    for i, f in enumerate(fs): sheet.paste(f.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
    sheet.save(os.path.join(od, "safe_ui_sheet.jpg"))
    lp = Image.new("RGB", (4 * 640, 400 + 221 * 2 // 2 * 0 + 221))
    for i, k in enumerate(("safe", "spoof", "log", "shop")): lp.paste(laptop(k, 1).resize((640, 400)), (i * 640, 0))
    lp.paste(card_face(False).resize((350, 221)), (0, 400)); lp.paste(card_face(True).resize((350, 221)), (360, 400)); lp.paste(bank_sign().resize((700, 150)), (720, 400))
    lp.save(os.path.join(od, "safe_ui_sheet2.jpg"))
