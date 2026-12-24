"""package_ui.py: phone screens for Phoneverse EP2 "The Missed Package Text" (PIL, 1080x1920).
Same rules as qr_ui.py: generic look (no real OS, app, carrier, store, bank or brand UI), no logos. The scam link is a made-up
domain that does not resolve. "usps.com" appears only as text typed by You (the official site the USPIS page sends people to).

  lock_notice(p)        lock screen, the package text slides in as a notification, then opens (p)
  sms_scam(p, tap, hl)  the scam text; tap 0..1 a tap ripple on the link; hl 0..1 link circled red + SCAM stamp
  fake_site(p)          the look-alike "Postal Redelivery" page, $1.99 fee (p: button pressed at the end)
  card_form(p, crack)   card number, address, everything typed in (p); crack splits the screen
  bulk_send(p)          the scammer's phone: the same text going out to thousands of numbers (p)
  scam_charges(p)       the scammer's phone: your card arrives, $1.99 struck out, bigger charges (p)
  night_alerts(p)       your lock screen through the night, bank charge alerts stacking up, clock running (p)
  asked_tracking(p)     "Did you ask for tracking?" -> No -> not them (p)
  real_tracking(p)      a tracking text you asked for: plain words, no link; NO LINK badge (p)
  store_app(p)          a generic store app, your order, the package's tracking (p)
  browser_type(p)       typing usps.com yourself, a plain "Track a package" page (p)
  forward_delete(p)     forward to 7726 -> sent -> delete (p)
  calling(p)            calling "Your bank" (p)
  never_submit(p)       the form filled, Submit never pressed; still call (p)
  report(p)             a plain report form at reportfraud.ftc.gov (generic, not the site's design) (p)
  share_mom(p), mom_like(p)   as QR Parking, with this episode's title
  market_tease(p)       next episode: a marketplace buyer asking for your verification code (p)
  saved(p)              the loop: this video, Save tapped (p)
"""
import math, random
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, INK, ease

W, H = 1080, 1920
RED = (215, 40, 50); BLUE = (24, 74, 160); GREEN = (40, 170, 95); GREY = (110, 110, 120)
SCAM_NUM = "+1 (659) 555-0182"
SCAM_LINK = "postal-redeliver.top/pay"
SCAM_MSG = ["Postal Notice: Your package", "is on hold. We missed you.", "Pay a $1.99 redelivery fee", "within 12 hours:", SCAM_LINK]
CARD = "4417 2380 5591 3392"


def _status(d, c=(255, 255, 255), clock="18:42"):
    text(d, (72, 128), clock, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def _msg_head(d, who, sub=None, dark=False):
    bg = (28, 28, 32) if dark else (236, 237, 242); fg = (240, 240, 245) if dark else INK
    d.rectangle((0, 190, W, 380), fill=bg); d.ellipse((W // 2 - 55, 205, W // 2 + 55, 315), fill=(160, 160, 170))
    text(d, (W // 2, 262), "?", 64, (255, 255, 255), True, "mm"); text(d, (W // 2, 350), who, 38, fg, True, "mm")


def _bubble(d, lines, y, fill=(229, 229, 234), fg=INK, link_idx=None, x0=60, x1=930, size=46):
    hgt = 60 + len(lines) * 70; rr(d, (x0, y, x1, y + hgt), 44, fill=fill)
    for i, s in enumerate(lines):
        col = (30, 100, 230) if i == link_idx else fg
        text(d, (x0 + 40, y + 40 + i * 70), s, size, col, i == link_idx or i == 0, "la")
        if i == link_idx: d.line((x0 + 40, y + 98 + i * 70, x0 + 40 + 22 * len(s), y + 98 + i * 70), fill=col, width=4)
    return hgt


def _ripple(d, cx, cy, k):
    if k <= 0 or k >= 1: return
    r = 30 + 120 * k; a = int(200 * (1 - k))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(30, 100, 230), width=max(2, int(14 * (1 - k))))
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(30, 100, 230))


def lock_notice(p=1.0):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6): d.rectangle((0, y, W, y + 5), fill=(int(30 + 50 * y / H), int(40 + 40 * y / H), int(90 + 60 * y / H)))
    _status(d); text(d, (W // 2, 420), "18:42", 230, (255, 255, 255), True, "mm"); text(d, (W // 2, 560), "Thursday, December 24", 46, (225, 230, 245), False, "mm")
    k = ease(clamp(p / 0.35)); y = int(640 + 120 * (1 - k))
    if k > 0:
        rr(d, (50, y, W - 50, y + 330), 46, fill=(245, 245, 248)); d.ellipse((90, y + 40, 170, y + 120), fill=GREEN)
        text(d, (130, y + 82), "✉", 46, (255, 255, 255), True, "mm"); text(d, (195, y + 60), "Messages · now", 36, GREY, True, "la")
        for i, s in enumerate(SCAM_MSG[:4]): text(d, (90, y + 150 + i * 44), s, 38, INK, i == 0, "la")
    return im


def sms_scam(p=1.0, tap=0.0, hl=0.0, clock="18:42"):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK, clock); _msg_head(d, SCAM_NUM)
    k = ease(clamp(p / 0.3)); y = 480 + int(50 * (1 - k))
    text(d, (W // 2, 440), "Today 18:42", 32, GREY, False, "mm")
    if k > 0:
        _bubble(d, SCAM_MSG, y, link_idx=4)
        lx, ly = 100 + 22 * len(SCAM_LINK) // 2, y + 40 + 4 * 70 + 30
        _ripple(d, lx, ly, tap)
        if hl > 0:
            c = ease(clamp(hl / 0.4)); d.rounded_rectangle((80, ly - 46, 80 + int(620 * c), ly + 46), 26, outline=RED, width=10)
            if hl > 0.45:
                s = ease(clamp((hl - 0.45) / 0.2)); st = Image.new("RGBA", (620, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
                sd.rounded_rectangle((10, 10, 610, 230), 30, outline=RED + (255,), width=18); text(sd, (310, 125), "SCAM", 150, RED, True, "mm")
                st = st.rotate(-12, Image.BICUBIC, expand=True); st = st.resize((max(1, int(st.width * (1.6 - 0.6 * s))), max(1, int(st.height * (1.6 - 0.6 * s)))))
                im.paste(st, (W // 2 - st.width // 2, 1180 - st.height // 2), st); d = ImageDraw.Draw(im)
    rr(d, (40, 1760, W - 40, 1860), 50, fill=(255, 255, 255), outline=(210, 210, 216), width=3); text(d, (100, 1810), "Text message", 38, (170, 170, 178), False, "lm")
    return im


def _site_head(d, sub="Package Redelivery"):
    d.rectangle((0, 0, W, 330), fill=(250, 250, 252)); _status(d, INK)
    rr(d, (40, 190, W - 40, 290), 40, fill=(232, 233, 238)); text(d, (W // 2, 240), SCAM_LINK, 44, INK, True, "mm")
    d.rectangle((0, 330, W, 520), fill=(28, 52, 120)); d.rectangle((0, 505, W, 520), fill=(200, 30, 40))
    text(d, (70, 395), "POSTAL", 64, (255, 255, 255), True, "lm"); text(d, (70, 465), sub, 40, (200, 210, 240), False, "lm")


def fake_site(p=1.0):
    im = Image.new("RGB", (W, H), (244, 245, 248)); d = ImageDraw.Draw(im); _site_head(d)
    k = ease(clamp(p / 0.3))
    if k < 1:
        a = p * 3000; d.arc((W // 2 - 90, 900, W // 2 + 90, 1080), a, a + 250, fill=BLUE, width=20)
        return im
    rr(d, (60, 590, W - 60, 1000), 36, fill=(255, 255, 255))
    text(d, (110, 650), "Your package is on hold", 54, INK, True, "la")
    d.rectangle((110, 760, 330, 920), fill=(196, 150, 95)); d.rectangle((110, 820, 330, 840), fill=(160, 115, 65)); d.rectangle((210, 760, 230, 920), fill=(160, 115, 65))
    text(d, (370, 780), "Delivery attempt failed", 40, RED, True, "la"); text(d, (370, 850), "Incomplete address", 38, GREY, False, "la")
    rr(d, (60, 1050, W - 60, 1250), 36, fill=(255, 255, 255)); text(d, (110, 1150), "Redelivery fee", 46, GREY, False, "lm"); text(d, (W - 110, 1150), "$1.99", 90, INK, True, "rm")
    press = p > 0.85; cx = W // 2
    rr(d, (90, 1330, W - 90, 1470), 60, fill=(160, 25, 35) if press else (200, 30, 40)); text(d, (cx, 1400), "Schedule redelivery", 54, (255, 255, 255), True, "mm")
    text(d, (cx, 1560), "Looks official. It isn't.", 36, (244, 245, 248), False, "mm")
    return im


FORM = [("Card number", CARD), ("Name", "Pat Rivera"), ("Address", "41 Maple Lane"), ("Expiry · CVV", "08/29 · 731"), ("Phone", "(555) 010-4471")]


def card_form(p=1.0, crack=0.0, submit_hot=None):
    im = Image.new("RGB", (W, H), (244, 245, 248)); d = ImageDraw.Draw(im); _site_head(d, "Pay $1.99 redelivery fee")
    for i, (q, a) in enumerate(FORM):
        y = 570 + i * 210; k = clamp((p - i * 0.17) / 0.17)
        text(d, (80, y), q, 40, GREY, True, "la"); rr(d, (70, y + 55, W - 70, y + 165), 24, outline=(30, 100, 230) if 0 < k < 1 else (200, 200, 210), width=5, fill=(255, 255, 255))
        text(d, (105, y + 110), a[: int(len(a) * k)], 50, INK, True, "lm")
    hot = (p > 0.95) if submit_hot is None else submit_hot
    rr(d, (70, 1650, W - 70, 1790), 60, fill=(200, 30, 40) if hot else (225, 140, 145)); text(d, (W // 2, 1720), "Submit · $1.99", 56, (255, 255, 255), True, "mm")
    if crack > 0:
        r = random.Random(5); o = (520, 900)
        for i in range(12):
            a = i / 12 * math.tau + r.uniform(-0.2, 0.2); L = 1600 * ease(crack) * r.uniform(0.5, 1.0); pts = [o]
            for s_ in range(1, 7):
                rr_ = L * s_ / 6; pts.append((o[0] + math.cos(a + r.uniform(-0.15, 0.15)) * rr_, o[1] + math.sin(a + r.uniform(-0.15, 0.15)) * rr_))
            d.line(pts, fill=(255, 255, 255), width=8); d.line([(x + 4, y + 4) for x, y in pts], fill=(40, 40, 50), width=3)
        im = Image.blend(im, Image.new("RGB", (W, H), (70, 0, 0)), 0.3 * ease(crack)); d = ImageDraw.Draw(im)
        if crack > 0.5: rr(d, (190, 1100, 890, 1240), 50, fill=RED); text(d, (540, 1170), "FAKE SITE", 74, (255, 255, 255), True, "mm")
    return im


def bulk_send(p=1.0):
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); _status(d)
    text(d, (72, 300), "Bulk sender", 72, (255, 255, 255), True, "la"); text(d, (72, 385), "Campaign: \"package on hold\"", 40, (140, 145, 160), False, "la")
    rr(d, (60, 470, W - 60, 900), 34, fill=(34, 38, 48))
    for i, s in enumerate(SCAM_MSG): text(d, (100, 520 + i * 70), s, 42, (220, 225, 235) if i < 4 else (110, 160, 255), i == 0, "la")
    n = int(5000 * ease(clamp(p / 0.85))); text(d, (W // 2, 1100), f"{n:,}", 200, (255, 214, 60), True, "mm"); text(d, (W // 2, 1250), "texts sent", 56, (200, 205, 215), True, "mm")
    rr(d, (90, 1380, W - 90, 1440), 30, fill=(50, 55, 68)); rr(d, (90, 1380, 90 + int((W - 180) * clamp(p / 0.85)), 1440), 30, fill=(205, 35, 45))
    return im


def scam_charges(p=1.0):
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); _status(d)
    text(d, (72, 300), "New card", 72, (255, 255, 255), True, "la")
    k = ease(clamp(p / 0.3)); y0 = 420 - int(200 * (1 - k))
    rr(d, (60, y0, W - 60, y0 + 330), 36, fill=(24, 74, 160))
    text(d, (110, y0 + 80), "•••• •••• •••• 3392", 64, (255, 255, 255), True, "la"); text(d, (110, y0 + 190), "PAT RIVERA · 41 MAPLE LN", 40, (200, 215, 245), True, "la")
    text(d, (110, y0 + 260), "CVV ✓  EXP ✓", 38, (120, 230, 160), True, "la")
    rows = [("Fee", 1.99), ("Electronics", 742.50), ("Gift cards", 500.00), ("Electronics", 389.00)]
    for i, (n_, a) in enumerate(rows):
        kk = clamp((p - 0.3 - i * 0.15) / 0.12)
        if kk <= 0: continue
        y = 850 + i * 200; rr(d, (60, y, W - 60, y + 170), 30, fill=(34, 38, 48))
        text(d, (100, y + 85), n_, 50, (230, 230, 240), True, "lm"); text(d, (W - 100, y + 85), f"${a:,.2f}", 60, (255, 214, 60) if i else (150, 150, 160), True, "rm")
        if i == 0 and p > 0.5: d.line((W - 330, y + 88, W - 95, y + 82), fill=RED, width=10)
    return im


def night_alerts(p=1.0):
    clocks = ["23:58", "00:41", "01:57", "03:12", "04:40"]; i_ = min(4, int(p * 5))
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6): d.rectangle((0, y, W, y + 5), fill=(int(8 + 22 * y / H), int(10 + 18 * y / H), int(30 + 40 * y / H)))
    _status(d, clock=clocks[i_]); text(d, (W // 2, 380), clocks[i_], 220, (255, 255, 255), True, "mm"); text(d, (W // 2, 510), "Friday, December 25", 44, (200, 205, 225), False, "mm")
    alerts = [("$389.00", "00:41"), ("$500.00", "01:57"), ("$742.50", "03:12"), ("$1,206.00", "04:40"), ("$215.00", "23:58")]
    n = min(5, 1 + int(p * 5))
    for j in range(n):
        a, t_ = alerts[(n - 1 - j) % 5] if False else alerts[j]
        y = 600 + (n - 1 - j) * 215
        rr(d, (50, y, W - 50, y + 190), 40, fill=(245, 245, 248)); d.ellipse((85, y + 40, 165, y + 120), fill=(24, 74, 160)); text(d, (125, y + 82), "$", 50, (255, 255, 255), True, "mm")
        text(d, (190, y + 60), f"Your bank · {t_}", 34, GREY, True, "la"); text(d, (190, y + 120), f"Card •3392 charged {a}", 44, RED, True, "la")
    return im


def asked_tracking(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    text(d, (W // 2, 330), "Did YOU ask for", 70, INK, True, "mm"); text(d, (W // 2, 420), "text tracking?", 70, INK, True, "mm")
    rr(d, (80, 540, W - 80, 900), 40, fill=(255, 255, 255))
    text(d, (130, 620), "You sent the Postal Service", 42, GREY, False, "la"); text(d, (130, 690), "a tracking number?", 42, GREY, False, "la")
    k = ease(clamp((p - 0.25) / 0.25))
    if k > 0:
        r = int(70 * k); d.ellipse((W - 230 - r, 720 - r, W - 230 + r, 720 + r), fill=RED); text(d, (W - 230, 724), "✕", int(80 * k) + 1, (255, 255, 255), True, "mm")
        text(d, (130, 820), "No", 54, RED, True, "la")
    if p > 0.6: rr(d, (80, 1000, W - 80, 1180), 40, fill=INK); text(d, (W // 2, 1090), "Then that text isn't them", 52, (255, 255, 255), True, "mm")
    return im


def real_tracking(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK); _msg_head(d, "5-digit short code")
    text(d, (W // 2, 440), "You texted a tracking number", 32, GREY, False, "mm")
    rr(d, (150, 490, 1020, 610), 44, fill=(30, 110, 230)); text(d, (190, 550), "9400 1000 0000 0000 0000", 42, (255, 255, 255), True, "lm")
    k = ease(clamp((p - 0.1) / 0.25)); y = 680 + int(40 * (1 - k))
    if k > 0: _bubble(d, ["Your package is out", "for delivery today.", "Reply STOP to end."], y)
    if p > 0.55:
        s = ease(clamp((p - 0.55) / 0.2)); rr(d, (W // 2 - int(300 * s), 1150, W // 2 + int(300 * s), 1300), 60, fill=GREEN)
        if s > 0.6: text(d, (W // 2, 1225), "NO LINK", 90, (255, 255, 255), True, "mm")
    return im


def store_app(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 360), fill=(240, 130, 30)); _status(d); text(d, (72, 320), "My Orders", 76, (255, 255, 255), True, "ls")
    text(d, (W - 72, 312), "the store you bought from", 30, (255, 235, 210), True, "rs")
    rr(d, (60, 400, W - 60, 1000), 40, fill=(255, 255, 255))
    d.rectangle((110, 460, 380, 700), fill=(196, 150, 95)); d.rectangle((110, 545, 380, 570), fill=(160, 115, 65)); d.rectangle((232, 460, 258, 700), fill=(160, 115, 65))
    text(d, (420, 480), "Wool sweater", 52, INK, True, "la"); text(d, (420, 560), "Order #58213", 38, GREY, False, "la")
    stages = ["Ordered", "Shipped", "Out for delivery", "Delivered"]; k = 1 + int(2 * ease(clamp(p / 0.6)))
    for i, s in enumerate(stages):
        x = 140 + i * 265; c = GREEN if i <= k else (210, 210, 216)
        d.ellipse((x - 26, 790 - 26, x + 26, 790 + 26), fill=c)
        if i: d.rectangle((x - 265 + 26, 784, x - 26, 796), fill=c if i <= k else (210, 210, 216))
        text(d, (x, 860), s.split()[0] if i != 2 else "Out for", 30, INK if i <= k else GREY, True, "mm")
        if i == 2: text(d, (x, 900), "delivery", 30, INK if i <= k else GREY, True, "mm")
    text(d, (110, 960), "No fee. No link to tap.", 36, GREEN, True, "la")
    if p > 0.7: rr(d, (60, 1080, W - 60, 1220), 40, fill=GREEN); text(d, (W // 2, 1150), "Arriving today", 60, (255, 255, 255), True, "mm")
    return im


def browser_type(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d, INK)
    url = "usps.com"; n = int(len(url) * ease(clamp(p / 0.5)))
    rr(d, (40, 190, W - 40, 300), 40, fill=(232, 233, 238), outline=(30, 100, 230), width=5 if p < 0.55 else 0)
    text(d, (90, 245), url[:n] + ("|" if p < 0.55 and int(p * 20) % 2 == 0 else ""), 56, INK, True, "lm")
    text(d, (W - 90, 245), "typed by you", 30, GREY, True, "rm")
    if p > 0.55:
        k = ease(clamp((p - 0.55) / 0.25))
        text(d, (80, 420), "Track a package", 76, INK, True, "la")
        rr(d, (80, 560, W - 80, 690), 30, fill=(255, 255, 255), outline=(200, 200, 210), width=4); text(d, (115, 625), "9400 1000 0000 ..."[: int(18 * k)], 50, INK, True, "lm")
        rr(d, (80, 750, W - 80, 880), 50, fill=BLUE); text(d, (W // 2, 815), "Track", 56, (255, 255, 255), True, "mm")
        if p > 0.85: text(d, (80, 980), "Out for delivery · front door", 46, GREEN, True, "la")
    kb_y = 1250
    d.rectangle((0, kb_y, W, H), fill=(208, 211, 218))
    for r_, row in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm")):
        off = 40 + r_ * 50
        for i, ch in enumerate(row):
            x = off + i * 100; y = kb_y + 40 + r_ * 150; rr(d, (x, y, x + 88, y + 120), 14, fill=(255, 255, 255)); text(d, (x + 44, y + 62), ch, 46, INK, False, "mm")
    return im


def forward_delete(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    if p < 0.55:
        _msg_head(d, "Forward to"); rr(d, (60, 420, W - 60, 540), 30, fill=(255, 255, 255), outline=(30, 100, 230), width=5)
        n = "7726"[: int(4 * ease(clamp(p / 0.25)))]; text(d, (100, 480), "To:  " + n, 60, INK, True, "lm")
        _bubble(d, SCAM_MSG, 620, link_idx=4, fill=(220, 225, 235))
        if p > 0.35: rr(d, (W - 330, 1180, W - 60, 1300), 60, fill=GREEN); text(d, (W - 195, 1240), "Send ↑", 50, (255, 255, 255), True, "mm")
    else:
        _msg_head(d, SCAM_NUM); _bubble(d, SCAM_MSG, 470, link_idx=4)
        rr(d, (300, 920, 1020, 1030), 44, fill=GREEN); text(d, (660, 975), "Forwarded to 7726 ✓", 44, (255, 255, 255), True, "mm")
        if p > 0.7:
            k = ease(clamp((p - 0.7) / 0.15)); y0 = int(H - 560 * k)
            rr(d, (40, y0, W - 40, y0 + 520), 50, fill=(255, 255, 255)); text(d, (W // 2, y0 + 100), "Delete conversation?", 54, INK, True, "mm")
            hot = p > 0.88; rr(d, (100, y0 + 200, W - 100, y0 + 330), 50, fill=RED if hot else (250, 225, 228)); text(d, (W // 2, y0 + 265), "🗑  Delete" if False else "Delete", 56, (255, 255, 255) if hot else RED, True, "mm")
    return im


def calling(p=1.0):
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d, clock="21:05")
    d.ellipse((W // 2 - 140, 420, W // 2 + 140, 700), fill=(60, 110, 200)); text(d, (W // 2, 560), "$", 150, (255, 255, 255), True, "mm")
    text(d, (W // 2, 820), "Your bank", 84, (255, 255, 255), True, "mm"); text(d, (W // 2, 900), "number on the back of your card", 34, (150, 155, 170), False, "mm")
    s = int(p * 14); text(d, (W // 2, 990), "Calling…" if p < 0.25 else f"00:{s:02d}", 50, (170, 175, 190), False, "mm")
    if p > 0.3: rr(d, (100, 1080, W - 100, 1210), 40, fill=(40, 46, 60)); text(d, (W // 2, 1145), "“I typed my card into a fake site”", 40, (230, 230, 240), True, "mm")
    for i, g in enumerate(("mute", "keys", "spkr")):
        x = 250 + i * 290; d.ellipse((x - 80, 1330, x + 80, 1490), fill=(70, 70, 80)); text(d, (x, 1410), g, 32, (230, 230, 240), True, "mm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")
    return im


def never_submit(p=1.0):
    im = card_form(1.0, submit_hot=False); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 1640, W - 60, 1800), 64, outline=RED, width=10)
    if p > 0.3:
        rr(d, (110, 1430, W - 110, 1580), 50, fill=INK); text(d, (W // 2, 1505), "Never pressed? Still call.", 50, (255, 255, 255), True, "mm")
    return im


def report(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d, INK)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "reportfraud.ftc.gov", 50, INK, True, "mm")
    text(d, (80, 400), "Report fraud", 80, INK, True, "la")
    rows = [("What happened?", "Fake package text, $1.99 fee"), ("What did you share?", "Card number, address"), ("The link", SCAM_LINK)]
    for i, (q, a) in enumerate(rows):
        y = 560 + i * 280; k = ease(clamp((p - i * 0.22) / 0.25))
        text(d, (80, y), q, 44, (90, 90, 100), True, "la"); rr(d, (80, y + 65, W - 80, y + 185), 24, outline=(200, 200, 210), width=4, fill=(255, 255, 255))
        text(d, (115, y + 125), a[: int(len(a) * k)], 44, INK, False, "lm")
    hot = p > 0.85; rr(d, (80, 1460, W - 80, 1590), 40, fill=(30, 90, 200) if hot else (120, 150, 210)); text(d, (W // 2, 1525), "Submit", 56, (255, 255, 255), True, "mm")
    return im


def share_mom(p=1.0):
    im = Image.new("RGB", (W, H), (30, 30, 36)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (90, 260, W - 90, 900), 40, fill=(70, 80, 100)); text(d, (W // 2, 560), "▶", 200, (235, 235, 245), True, "mm"); text(d, (W // 2, 840), "Phoneverse · the package text", 40, (235, 235, 245), True, "mm")
    k = ease(clamp(p / 0.3)); y0 = int(H - 950 * k)
    rr(d, (0, y0, W, H + 60), 60, fill=(248, 248, 250)); text(d, (W // 2, y0 + 90), "Share to", 52, INK, True, "mm")
    people = [("Mom", (240, 120, 150)), ("Dad", (90, 150, 240)), ("Sis", (250, 180, 60)), ("Work", (120, 120, 130))]
    for i, (n, c) in enumerate(people):
        x = 160 + i * 253; y = y0 + 300; sel = i == 0 and p > 0.5
        if sel: d.ellipse((x - 112, y - 112, x + 112, y + 112), outline=(30, 90, 200), width=12)
        d.ellipse((x - 95, y - 95, x + 95, y + 95), fill=c); text(d, (x, y + 4), n[0], 90, (255, 255, 255), True, "mm"); text(d, (x, y + 150), n, 42, INK, True, "mm")
    if p > 0.6: rr(d, (100, y0 + 560, W - 100, y0 + 690), 60, fill=(30, 90, 200)); text(d, (W // 2, y0 + 625), "Send to Mom", 52, (255, 255, 255), True, "mm")
    return im


def mom_like(p=1.0):
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); text(d, (W // 2, 840), "▶", 220, (235, 235, 245), True, "mm")
    text(d, (W // 2, 1340), "Phoneverse · the package text", 44, (235, 235, 245), True, "mm")
    lk = ease(clamp((p - 0.15) / 0.2)); x, y = W - 150, 1000
    c = (240, 50, 80) if lk > 0.5 else (235, 235, 245); r = int(70 + 40 * math.sin(math.pi * lk))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 6), "♥", int(r * 1.4), c, True, "mm")
    if 0.15 < p < 0.45: g = int(260 * ease(clamp((p - 0.15) / 0.25))); text(d, (W // 2, 760), "♥", 60 + g, (240, 50, 80), True, "mm")
    fo = p > 0.6; rr(d, (150, 1520, W - 150, 1680), 60, fill=(60, 60, 70) if fo else (240, 50, 80))
    text(d, (W // 2, 1600), "Following ✓" if fo else "Follow", 64, (255, 255, 255), True, "mm")
    return im


def market_tease(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    d.rectangle((0, 190, W, 380), fill=(236, 237, 242)); d.ellipse((90, 225, 210, 345), fill=(110, 170, 120)); text(d, (150, 287), "B", 64, (255, 255, 255), True, "mm")
    text(d, (240, 260), "Buyer · Marketplace", 46, INK, True, "la"); text(d, (240, 320), "about: Kids' bike · $40", 36, GREY, False, "la")
    k1 = ease(clamp(p / 0.25)); k2 = ease(clamp((p - 0.3) / 0.25)); k3 = ease(clamp((p - 0.55) / 0.25))
    if k1 > 0: _bubble(d, ["Hi! Is the bike still", "for sale?"], 450)
    if k2 > 0: _bubble(d, ["I just need to verify you.", "Send me the code I texted"], 700)
    if k3 > 0:
        rr(d, (300, 1000, 1020, 1200), 44, fill=(30, 110, 230)); text(d, (340, 1050), "Your verification code:", 38, (225, 235, 255), True, "la")
        text(d, (340, 1135), "482 913", 76, (255, 255, 255), True, "lm")
    if p > 0.8: rr(d, (300, 1350, 780, 1450), 46, fill=(30, 30, 36)); text(d, (540, 1400), "NEXT EPISODE", 46, (255, 214, 60), True, "mm")
    return im


def saved(p=1.0):
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); text(d, (W // 2, 840), "▶", 220, (235, 235, 245), True, "mm")
    text(d, (W // 2, 1340), "Phoneverse · the package text", 44, (235, 235, 245), True, "mm")
    k = ease(clamp((p - 0.2) / 0.25)); x, y = W - 150, 1150; r = int(70 + 30 * math.sin(math.pi * k))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 4), "★", int(r * 1.3), (255, 214, 60) if k > 0.5 else (235, 235, 245), True, "mm")
    if p > 0.45: rr(d, (250, 1520, W - 250, 1660), 60, fill=(255, 214, 60)); text(d, (W // 2, 1590), "Saved ✓", 64, INK, True, "mm")
    return im


def price_tag(s="$1.99", w=620, h=300):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, h // 2), (90, 0), (w, 0), (w, h), (90, h)], fill=(255, 205, 60, 255))
    d.line([(0, h // 2), (90, 0), (w - 2, 0), (w - 2, h - 2), (90, h - 2), (0, h // 2)], fill=(30, 25, 20, 255), width=10)
    d.ellipse((50, h // 2 - 22, 94, h // 2 + 22), fill=(0, 0, 0, 0), outline=(30, 25, 20, 255), width=6)
    text(d, (w // 2 + 45, h // 2 + 8), s, 170, (30, 25, 20), True, "mm")
    return im


def box_label(w=600, h=400):
    im = Image.new("RGB", (w, h), (250, 250, 245)); d = ImageDraw.Draw(im)
    text(d, (30, 30), "TO: PAT RIVERA", 50, INK, True, "la"); text(d, (30, 100), "41 MAPLE LANE", 50, INK, True, "la")
    for i in range(40): d.rectangle((30 + i * 13, 220, 30 + i * 13 + (4 if i % 3 else 8), 360), fill=INK)
    return im


if __name__ == "__main__":
    import os, sys
    od = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    fs = [lock_notice(1), sms_scam(1, 0.4), fake_site(1), card_form(0.6), card_form(1, 1), bulk_send(0.7), scam_charges(1), night_alerts(1), asked_tracking(1),
          real_tracking(1), sms_scam(1, 0, 1), store_app(1), browser_type(0.3), browser_type(1), forward_delete(0.4), forward_delete(1), calling(0.7), never_submit(1),
          report(1), share_mom(1), mom_like(1), market_tease(1), saved(1)]
    cols = 8; sheet = Image.new("RGB", (cols * 216, ((len(fs) + cols - 1) // cols) * 384))
    for i, f in enumerate(fs): sheet.paste(f.resize((216, 384)), ((i % cols) * 216, (i // cols) * 384))
    sheet.save(os.path.join(od, "package_ui_sheet.jpg"))
