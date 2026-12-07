"""parcel_ui.py: the phone and laptop screens for the Phoneverse standalone "Never a Parcel" (8 Dec) (PIL).
Same rules as the series: props only, a generic look (no real OS, courier, bank or brand UI), no logos. Phone screens are
1080x1920 portrait; the laptop screen is 1600x1000. Animated screens take progress values in 0..1.
The courier is made up, the sender is in Ofcom's drama range and every link uses the reserved .example domain.
No emoji: the fonts have none (they render as boxes), so ticks and icons are drawn.

Screens
  lock_missed()                  her lock screen with the "we missed you" notice (frame 1's flying phone)
  missed_text(mode, p)           Messages: the fake courier text. modes: "grey" (link off, Reply Y line), "typing" (p types Y),
                                 "sent" (her Y bubble), "shield" (p 0..1: a glass shield over the link cracks and falls, the
                                 link turns live), "hover" (p: her thumb over Send, then backing off), "cross" (red X)
  fee_page(fill)                 the fake redelivery fee page: card number, expiry, CVV fill as fill goes 0..1
  tracking(p)                    the courier's own app: she types her tracking number; "Delivered on Friday"
  forward_ios(step, p)           1: press and hold the text, the menu, Forward; 2: To: 7726, send
  forward_android(step, p)       1: press and hold, Forward; 2: To: 7726, send
  call_bank(p)                   calling the number on the back of her card
  laptop(mode, p)                the Texter's laptop: "blast" (10,000 numbers sending), "thread" (her thread, link greyed,
                                 waiting; p>0.5 her Y arrives), "card" (her details landing as she types), "gift" (buying
                                 gift cards), "dead" (numbers blocked by the network)
  tray_phone(state)              the small phones on his desk: "on" (sending) / "dead" (no service)
"""
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, font, INK, GREEN, BLUE, ease
import menu_ui as MU

W, H = 1080, 1920
CLOCK = "9:14"
DAY = "Sunday 6 December"
FAKE_FROM = "+44 7700 900318"                       # Ofcom's drama range: never a real number
FAKE_LINK = "parcel-redelivery.example"            # reserved domain: can never be a real site
FEE = "£1.45"
BODY = f"PARCEL NOTICE: Sorry we missed you today. Your parcel is held at our local depot. Pay {FEE} to rebook delivery: {FAKE_LINK}"
REPLY = "Reply Y to activate your link."
CARD = ("1234 5678 9012 3456", "12 / 29", "321")     # obviously fake
MU.CLOCK = CLOCK; MU.DAY = DAY
RED = (228, 24, 36)


def _status(d, dark=False): MU._status(d, dark)


def tick(d, cx, cy, s, col, width=None):
    w_ = width or max(4, s // 6)
    d.line([(cx - s * 0.45, cy), (cx - s * 0.12, cy + s * 0.32), (cx + s * 0.5, cy - s * 0.38)], fill=col, width=w_, joint="curve")


def cross(d, cx, cy, s, col, width=None):
    w_ = width or max(4, s // 6)
    d.line([(cx - s / 2, cy - s / 2), (cx + s / 2, cy + s / 2)], fill=col, width=w_); d.line([(cx + s / 2, cy - s / 2), (cx - s / 2, cy + s / 2)], fill=col, width=w_)


def box_icon(d, cx, cy, s, col):
    """a drawn parcel: box + tape"""
    rr(d, (cx - s // 2, cy - s * 0.4, cx + s // 2, cy + s * 0.4), max(3, s // 10), fill=col)
    d.rectangle((cx - s * 0.07, cy - s * 0.4, cx + s * 0.07, cy + s * 0.4), fill=(255, 235, 180))


def lock_missed():
    im, d = MU._grad((24, 30, 64), (120, 60, 110)); _status(d, True)
    text(d, (540, 225), CLOCK, 190, (255, 255, 255), True, "ma"); text(d, (540, 415), DAY, 44, (235, 230, 245), False, "ma")
    y = 600
    rr(d, (40, y, W - 40, y + 300), 46, fill=(250, 250, 252))
    box_icon(d, 120, y + 80, 64, (200, 140, 60)); text(d, (180, y + 80), "Messages", 38, (90, 90, 100), True, "lm")
    text(d, (W - 80, y + 80), "now", 34, (140, 140, 150), False, "rm")
    text(d, (80, y + 160), "Sorry we missed you", 56, INK, True, "lm")
    text(d, (80, y + 235), "Your parcel is held at our depot...", 42, (90, 90, 100), False, "lm")
    rr(d, (390, 1840, 690, 1852), 6, fill=(255, 255, 255))
    return im


def _thread_head(d):
    d.rectangle((0, 190, W, 420), fill=(246, 246, 248))
    d.ellipse((470, 210, 610, 350), fill=(160, 165, 175)); text(d, (540, 280), "?", 80, (255, 255, 255), True, "mm")
    text(d, (540, 385), FAKE_FROM, 40, INK, True, "mm"); text(d, (60, 300), "<", 70, BLUE, False, "lm")
    text(d, (540, 500), "Today 9:14", 34, (140, 140, 150), False, "mm")


def missed_text(mode="grey", p=1.0):
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); _status(d); _thread_head(d)
    lines = MU._wrap(d, BODY, 50, 760) + [""] + MU._wrap(d, REPLY, 50, 760)
    x0, y0 = 60, 560; h = 60 + 66 * len(lines)
    rr(d, (x0, y0, x0 + 860, y0 + h), 46, fill=(233, 233, 238))
    live = mode in ("sent",) or (mode == "shield" and p > 0.55)
    link_box = None
    for i, l in enumerate(lines):
        y = y0 + 30 + i * 66
        if ".example" in l:
            col = BLUE if live else (165, 165, 172)
            text(d, (x0 + 40, y), l, 50, col, False, "la")
            w_ = d.textlength(l, font=font(50, False))
            if live: d.line([(x0 + 40, y + 60), (x0 + 40 + w_, y + 60)], fill=BLUE, width=4)
            link_box = (x0 + 20, y - 14, x0 + 60 + int(w_), y + 74)
        elif "Reply Y" in l:
            hl = mode in ("grey", "typing", "hover")
            if hl: rr(d, (x0 + 26, y - 10, x0 + 40 + int(d.textlength(l, font=font(50, True))) + 14, y + 70), 16, fill=(255, 236, 150))
            text(d, (x0 + 40, y), l, 50, INK, True, "la")
        else:
            text(d, (x0 + 40, y), l, 50, INK, False, "la")
    if not live and mode != "cross":
        text(d, (540, y0 + h + 50), "Link turned off by your phone", 34, (150, 150, 160), False, "mm")
    # the shield: a pane of glass over the link that cracks and drops away
    if link_box and mode in ("grey", "typing", "hover", "shield"):
        k = clamp(p) if mode == "shield" else 0.0
        if k < 0.85:
            x0_, y0_, x1_, y1_ = link_box; drop = int(900 * ease(clamp((k - 0.55) / 0.3)))
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            rr(od, (x0_, y0_ + drop, x1_, y1_ + drop), 18, fill=(120, 190, 255, 70), outline=(70, 150, 255, 220), width=6)
            sx, sy = x1_ - 60, (y0_ + y1_) // 2 + drop
            if k > 0.1:   # the crack spreads from the right
                for j, (dx, dy) in enumerate(((-260, -40), (-180, 50), (-420, 10), (-90, -45), (-330, 44), (-520, -20))):
                    if k > 0.1 + 0.07 * j: od.line([(sx, sy), (sx + dx, sy + dy)], fill=(255, 255, 255, 235), width=5)
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(im)
            if k < 0.1:
                cx = x1_ - 60; cy = (y0_ + y1_) // 2   # a drawn shield badge
                d.polygon([(cx, cy - 34), (cx + 28, cy - 22), (cx + 24, cy + 14), (cx, cy + 34), (cx - 24, cy + 14), (cx - 28, cy - 22)], fill=(70, 150, 255))
    y_bub = y0 + h + 120
    if mode in ("sent", "shield") or (mode == "typing" and p >= 0.95):
        rr(d, (W - 220, y_bub, W - 60, y_bub + 110), 46, fill=(30, 120, 255)); text(d, (W - 140, y_bub + 55), "Y", 56, (255, 255, 255), True, "mm")
        text(d, (W - 80, y_bub + 150), "Delivered", 30, (140, 140, 150), False, "rm")
    if mode == "cross":
        k = ease(clamp(p)); wdt = max(2, int(40 * k))
        d.line([(80, 520), (W - 80, y0 + h + 40)], fill=RED, width=wdt); d.line([(W - 80, 520), (80, y0 + h + 40)], fill=RED, width=wdt)
    # the reply box: "Y" typed, the send button; on "hover" the thumb backs off
    rr(d, (40, 1760, W - 170, 1860), 50, outline=(210, 210, 216), width=4)
    typed = mode == "typing" and p > 0.3 or mode == "hover"
    text(d, (100, 1810), "Y" if typed and not (mode == "typing" and p >= 0.95) else "Text Message", 46 if typed else 42, INK if typed else (170, 170, 178), not not typed, "lm")
    d.ellipse((W - 150, 1765, W - 50, 1865), fill=(30, 120, 255) if typed else (200, 200, 206))
    d.polygon([(W - 100, 1785), (W - 72, 1820), (W - 128, 1820)], fill=(255, 255, 255)); d.rectangle((W - 106, 1818, W - 94, 1845), fill=(255, 255, 255))
    if mode == "typing" and 0.6 < p < 0.95: MU._tap(d, (W - 100, 1815), clamp((p - 0.6) / 0.3))
    if mode == "hover":   # a thumb shadow over Send that backs off
        k = ease(clamp(p)); cy = int(1815 + 420 * k)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse((W - 230, cy - 120, W + 20, cy + 300), fill=(225, 175, 140, 230)); im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(im)
        if k > 0.7: cross(d, W - 100, 1815, 70, RED, 12)
    return im


def fee_page(fill=0.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (40, 200, W - 40, 290), 30, fill=(232, 232, 238)); text(d, (90, 245), FAKE_LINK, 38, (90, 90, 100), False, "lm")
    box_icon(d, 540, 470, 150, (200, 140, 60))
    text(d, (540, 640), "Redelivery fee", 62, INK, True, "mm"); text(d, (540, 730), FEE, 96, INK, True, "mm")
    labels = (("Card number", CARD[0]), ("Expiry", CARD[1]), ("Security code (3 on the back)", CARD[2]))
    for i, (lab, val) in enumerate(labels):
        f0, f1 = i / 3.0, (i + 1) / 3.0; k = clamp((fill - f0) / (f1 - f0)); v = val[: int(round(len(val) * k))]
        y = 860 + i * 190; rr(d, (100, y, W - 100, y + 150), 28, fill=(255, 255, 255), outline=(30, 120, 255) if 0 < k < 1 else (200, 200, 210), width=4)
        text(d, (140, y + 42), lab, 34, (140, 140, 150), False, "lm"); text(d, (140, y + 102), v + ("|" if 0 < k < 1 else ""), 50, INK, False, "lm")
    rr(d, (100, 1480, W - 100, 1610), 40, fill=(30, 120, 255)); text(d, (540, 1545), f"Pay {FEE}", 54, (255, 255, 255), True, "mm")
    return im


def tracking(p=1.0):
    """the courier's own app, opened by her: her tracking number typed in, then the real status"""
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); _status(d)
    d.rectangle((0, 160, W, 330), fill=(40, 52, 70)); box_icon(d, 120, 245, 70, (240, 170, 70)); text(d, (190, 245), "Track a parcel", 56, (255, 255, 255), True, "lm")
    num = "TRK 0429 7781 55"; k = clamp(p / 0.5); v = num[: int(round(len(num) * k))]
    rr(d, (60, 400, W - 60, 540), 30, outline=(30, 120, 255) if k < 1 else (200, 200, 210), width=4)
    text(d, (100, 470), v + ("|" if k < 1 else ""), 52, INK, False, "lm")
    if p > 0.55:
        a = ease(clamp((p - 0.55) / 0.25))
        rr(d, (60, 620, W - 60, 1000), 40, fill=(232, 246, 236)); d.ellipse((110, 690, 230, 810), fill=(40, 170, 80)); tick(d, 170, 752, 60, (255, 255, 255), 12)
        text(d, (270, 720), "Delivered", 64, INK, True, "lm"); text(d, (270, 800), "Friday 4 December, 2:31 pm", 42, (80, 90, 90), False, "lm")
        text(d, (100, 920), "Left with you. Nothing to pay.", 44, (40, 120, 60), True, "lm")
        if a < 1: d.rectangle((60, 620 + int(380 * a), W - 60, 1000), fill=(255, 255, 255))
    return im


def _menu(d, items, hi, y0=980, x0=300):
    rr(d, (x0, y0, x0 + 520, y0 + 110 * len(items) + 20), 36, fill=(248, 248, 250), outline=(220, 220, 226), width=3)
    for i, it in enumerate(items):
        y = y0 + 10 + i * 110
        if i == hi: rr(d, (x0 + 10, y, x0 + 510, y + 100), 26, fill=(220, 232, 255))
        text(d, (x0 + 50, y + 50), it, 48, INK, i == hi, "lm")


def _to_7726(d, p, dark=False):
    rr(d, (40, 200, W - 40, 320), 30, fill=(240, 240, 244)); text(d, (90, 260), "To:", 48, (120, 120, 130), False, "lm")
    k = clamp(p / 0.6); num = "7726"[: int(round(4 * k))]
    text(d, (190, 260), num + ("|" if k < 1 else ""), 56, INK, True, "lm")
    rr(d, (60, 420, 920, 760), 46, fill=(30, 120, 255)); text(d, (100, 470), "Fwd: PARCEL NOTICE: Sorry we", 44, (255, 255, 255), False, "la")
    text(d, (100, 540), "missed you today. Your parcel is", 44, (255, 255, 255), False, "la"); text(d, (100, 610), "held at our local depot...", 44, (255, 255, 255), False, "la")
    sent = p > 0.85; d.ellipse((W - 150, 1765, W - 50, 1865), fill=(40, 170, 80) if sent else (30, 120, 255))
    if sent: tick(d, W - 100, 1815, 50, (255, 255, 255), 10)
    else:
        d.polygon([(W - 100, 1785), (W - 72, 1820), (W - 128, 1820)], fill=(255, 255, 255)); d.rectangle((W - 106, 1818, W - 94, 1845), fill=(255, 255, 255))
        MU._tap(d, (W - 100, 1815), clamp((p - 0.6) / 0.25))
    if sent: text(d, (540, 900), "Sent free to 7726", 54, GREEN, True, "mm")


def forward_ios(step=1, p=1.0):
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); _status(d)
    text(d, (540, 140), "iPhone", 36, (150, 150, 160), True, "mm")
    if step == 1:
        _thread_head(d); rr(d, (60, 560, 920, 900), 46, fill=(222, 222, 230) if p > 0.15 else (233, 233, 238))
        text(d, (100, 610), "PARCEL NOTICE: Sorry we missed", 48, INK, False, "la"); text(d, (100, 680), "you today. Your parcel is held...", 48, INK, False, "la")
        if p < 0.25: MU._tap(d, (480, 730), clamp(p / 0.25))
        else:
            hi = 2 if p > 0.6 else -1
            _menu(d, ("Copy", "More...", "Forward"), hi, 980, 300)
            if p > 0.6: MU._tap(d, (560, 1240), clamp((p - 0.6) / 0.3))
            text(d, (540, 1450), "Press and hold the text", 42, (120, 120, 130), True, "mm")
    else: _to_7726(d, p)
    return im


def forward_android(step=1, p=1.0):
    im = Image.new("RGB", (W, H), (248, 249, 252)); d = ImageDraw.Draw(im); _status(d)
    text(d, (540, 140), "Android", 36, (150, 150, 160), True, "mm")
    if step == 1:
        d.rectangle((0, 190, W, 330), fill=(232, 238, 250)); text(d, (80, 260), FAKE_FROM, 46, INK, True, "lm")
        rr(d, (60, 420, 920, 760), 46, fill=(214, 226, 250) if p > 0.15 else (230, 236, 248))
        text(d, (100, 470), "PARCEL NOTICE: Sorry we missed", 48, INK, False, "la"); text(d, (100, 540), "you today. Your parcel is held...", 48, INK, False, "la")
        if p < 0.25: MU._tap(d, (480, 600), clamp(p / 0.25))
        else:
            d.rectangle((0, 190, W, 330), fill=(214, 226, 250)); text(d, (80, 260), "1 selected", 46, INK, True, "lm")
            for i in range(3): d.ellipse((W - 90, 230 + i * 26, W - 76, 244 + i * 26), fill=INK)
            _menu(d, ("Copy text", "Forward", "Delete"), 1 if p > 0.6 else -1, 360, 500)
            if p > 0.6: MU._tap(d, (760, 535), clamp((p - 0.6) / 0.3))
            text(d, (540, 1000), "Press and hold, then Forward", 42, (120, 120, 130), True, "mm")
    else: _to_7726(d, p)
    return im


def call_bank(p=1.0):
    im, d = MU._grad((40, 44, 52), (16, 18, 22)); _status(d, True)
    d.ellipse((440, 380, 640, 580), fill=(90, 95, 110)); text(d, (540, 480), "B", 90, (255, 255, 255), True, "mm")
    text(d, (540, 680), "Number on my card", 64, (255, 255, 255), True, "mm")
    secs = int(2 + 9 * clamp(p)); text(d, (540, 770), f"00:{secs:02d}", 44, (200, 200, 210), False, "mm")
    text(d, (540, 900), "I typed my card into a scam page", 42, (255, 230, 120), True, "mm")
    d.ellipse((470, 1560, 610, 1700), fill=(228, 40, 50)); cross(d, 540, 1630, 50, (255, 255, 255), 10)
    return im


LW, LH = 1600, 1000


def laptop(mode="blast", p=1.0):
    im = Image.new("RGB", (LW, LH), (24, 26, 32)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, LW, 60), fill=(44, 46, 54))
    for i, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))): d.ellipse((24 + i * 40, 18, 48 + i * 40, 42), fill=c)
    if mode == "blast":
        text(d, (100, 150), "Campaign: missed delivery", 60, (235, 235, 240), True, "lm")
        rr(d, (100, 230, LW - 100, 470), 30, fill=(40, 42, 50))
        for i, l in enumerate(MU._wrap(d, BODY, 40, 1300)[:3]): text(d, (140, 260 + i * 60), l, 40, (210, 210, 220), False, "la")
        n = int(10000 * ease(clamp(p))); rr(d, (100, 560, LW - 100, 640), 40, fill=(40, 42, 50))
        rr(d, (100, 560, 100 + int((LW - 200) * clamp(p)), 640), 40, fill=(40, 170, 80))
        text(d, (LW // 2, 740), f"Sent {n:,} / 10,000", 80, (255, 255, 255), True, "mm")
    elif mode == "thread":
        text(d, (100, 150), "Replies", 60, (235, 235, 240), True, "lm")
        rr(d, (100, 230, LW - 100, 420), 30, fill=(40, 42, 50)); text(d, (140, 280), "07700 900123", 46, (255, 255, 255), True, "la")
        text(d, (140, 350), FAKE_LINK + "   LINK BLOCKED", 40, (150, 150, 160), False, "la")
        if p > 0.5:
            rr(d, (100, 470, LW - 100, 700), 30, fill=(30, 90, 50)); text(d, (140, 520), "Reply: Y", 64, (255, 255, 255), True, "la")
            text(d, (140, 610), "Link unblocked", 48, (150, 255, 170), True, "la")
        else: text(d, (LW // 2, 600), "Waiting for reply...", 56, (150, 150, 160), False, "mm")
    elif mode == "card":
        text(d, (100, 150), "New details", 60, (235, 235, 240), True, "lm")
        for i, (lab, val) in enumerate(zip(("Card number", "Expiry", "CVV"), CARD)):
            f0, f1 = i / 3.0, (i + 1) / 3.0; k = clamp((p - f0) / (f1 - f0)); v = val[: int(round(len(val) * k))]
            y = 260 + i * 200; rr(d, (100, y, LW - 100, y + 160), 30, fill=(40, 42, 50))
            text(d, (140, y + 45), lab, 40, (150, 150, 160), False, "lm"); text(d, (140, y + 110), v, 64, (255, 255, 255), True, "lm")
            if k >= 1: d.ellipse((LW - 200, y + 50, LW - 140, y + 110), fill=(40, 170, 80)); tick(d, LW - 170, y + 80, 34, (255, 255, 255), 7)
    elif mode == "gift":
        text(d, (100, 150), "Gift cards", 60, (235, 235, 240), True, "lm")
        for i in range(3):
            x = 120 + i * 470; rr(d, (x, 250, x + 420, 520), 30, fill=[(200, 60, 80), (60, 120, 220), (230, 160, 40)][i])
            text(d, (x + 210, 385), "GIFT CARD", 48, (255, 255, 255), True, "mm")
        done = p > 0.5; rr(d, (LW // 2 - 300, 640, LW // 2 + 300, 780), 60, fill=(40, 170, 80) if done else (30, 120, 255))
        text(d, (LW // 2, 710), "Paid with her card" if done else "Buy all", 56, (255, 255, 255), True, "mm")
    else:  # dead
        text(d, (100, 150), "Sender numbers", 60, (235, 235, 240), True, "lm")
        for i in range(6):
            y = 250 + i * 110; on = i >= int(6 * clamp(p) + 0.001)
            rr(d, (100, y, LW - 100, y + 90), 24, fill=(40, 42, 50)); text(d, (140, y + 45), f"07700 900{400 + i * 7:03d}", 44, (220, 220, 230), False, "lm")
            text(d, (LW - 140, y + 45), "SENDING" if on else "BLOCKED BY NETWORK", 40, (150, 255, 170) if on else (255, 110, 110), True, "rm")
    return im


def tray_phone(state="on"):
    if state == "dead": return Image.new("RGB", (54, 96), (4, 4, 6))
    im = Image.new("RGB", (W, H), (245, 245, 248)); d = ImageDraw.Draw(im)
    for i in range(7):
        y = 200 + i * 230; rr(d, (60, y, W - 60, y + 190), 40, fill=(30, 120, 255) if i % 2 else (225, 225, 232))
    text(d, (540, 1800), "Sending...", 90, INK, True, "mm")
    return im


if __name__ == "__main__":   # preview sheet
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "parcel_ui_preview.png")
    shots = [lock_missed(), missed_text("grey"), missed_text("typing", 0.7), missed_text("shield", 0.3), missed_text("shield", 0.8),
             missed_text("hover", 0.8), missed_text("cross", 1.0), fee_page(0.75), tracking(0.9), forward_ios(1, 0.8), forward_ios(2, 0.95),
             forward_android(1, 0.8), forward_android(2, 0.5), call_bank()]
    sheet = Image.new("RGB", (270 * 7, 480 * 2 + 340), (30, 30, 30))
    for i, s in enumerate(shots): sheet.paste(s.convert("RGB").resize((270, 480)), ((i % 7) * 270, (i // 7) * 480))
    for i, m in enumerate(("blast", "thread", "card", "gift", "dead")): sheet.paste(laptop(m, 0.7).resize((360, 225)), (10 + i * 375, 990))
    sheet.save(out); print(out)
