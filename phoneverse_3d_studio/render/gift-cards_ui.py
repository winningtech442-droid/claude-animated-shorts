"""gift-cards_ui.py: phone screens and printed props for Phoneverse EP5 "Pay with gift cards" (PIL, 1080x1920 screens).
Generic look: no real OS, store, bank, card brand or agency UI, no logos. Every card number shown is fake.

Each function takes p in 0..1 (its own animation progress) and returns an RGB image.
"""
import math
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, INK, ease
from qr_ui import W, H, _status, GREEN_OK, price_tag

RED = (215, 40, 50); BLUE = (24, 74, 160); DARK = (22, 26, 34); GREY = (110, 110, 120); GOLD = (255, 214, 60)
CARD_COLS = [((200, 30, 60), (255, 120, 80)), ((30, 110, 200), (90, 200, 255)), ((40, 150, 90), (160, 230, 120)), ((120, 50, 190), (230, 120, 255))]


def _grad(w, h, c0, c1):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / max(1, h - 1); d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))
    return im


# ------------------------------------------------------------------ printed props (textures)
def card_front(i=0, amount="$100", w=860, h=540):
    c0, c1 = CARD_COLS[i % 4]; im = _grad(w, h, c0, c1); d = ImageDraw.Draw(im)
    d.ellipse((w - 330, -120, w + 120, 330), fill=tuple(min(255, c + 40) for c in c1))
    text(d, (60, 70), "GIFT CARD", 84, (255, 255, 255), True, "la"); text(d, (60, h - 150), amount, 150, (255, 255, 255), True, "la")
    rr(d, (w - 250, h - 170, w - 60, h - 60), 20, fill=(255, 255, 255)); text(d, (w - 155, h - 115), "GIFT", 46, c0, True, "mm")
    return im


def card_back(scratch=1.0, w=860, h=540):
    im = Image.new("RGB", (w, h), (245, 245, 248)); d = ImageDraw.Draw(im)
    d.rectangle((0, 40, w, 120), fill=(30, 30, 36))
    text(d, (60, 170), "CARD NO.", 34, GREY, True, "la"); text(d, (60, 210), "6043 1187 2290 5512", 56, INK, True, "la")
    text(d, (60, 320), "PIN", 34, GREY, True, "la"); text(d, (60, 360), "4821 7730", 70, INK, True, "la")
    k = clamp(scratch); x0 = 50 + int(600 * k)                                     # the silver strip, scratched off left to right
    if k < 1:
        rr(d, (x0, 340, 650, 450), 14, fill=(185, 188, 196))
        for i in range(0, 600, 18): d.line([(x0 + i, 345), (x0 + i + 12, 445)], fill=(205, 208, 215), width=4) if x0 + i < 640 else None
    text(d, (60, 480), "Not for payments. Gifts only.", 30, GREY, False, "la")
    return im


def receipt(w=420, h=760):
    im = Image.new("RGB", (w, h), (250, 249, 244)); d = ImageDraw.Draw(im)
    text(d, (w // 2, 60), "CORNER STORE", 40, INK, True, "mm"); text(d, (w // 2, 110), "24 Dec  19:40", 28, GREY, False, "mm")
    for i in range(5):
        y = 190 + i * 70; text(d, (40, y), "GIFT CARD", 30, INK, False, "la"); text(d, (w - 40, y), "$100.00", 30, INK, False, "ra")
    d.line([(40, 560), (w - 40, 560)], fill=INK, width=3); text(d, (40, 600), "TOTAL", 40, INK, True, "la"); text(d, (w - 40, 600), "$500.00", 40, INK, True, "ra")
    for i in range(30): d.rectangle((60 + i * 10, 680, 64 + i * 10 + (i % 3) * 2, 730), fill=INK)
    return im


def tag500(): return price_tag("$500")


def gift_tag(w=520, h=300):
    im = Image.new("RGB", (w, h), (250, 245, 230)); d = ImageDraw.Draw(im)
    rr(d, (10, 10, w - 10, h - 10), 30, outline=(170, 25, 35), width=10)
    text(d, (w // 2, 110), "To: Leo", 70, (170, 25, 35), True, "mm"); text(d, (w // 2, 210), "Merry Christmas!", 46, INK, True, "mm")
    return im


def rack_sign(w=1200, h=300):
    im = Image.new("RGB", (w, h), (170, 25, 35)); d = ImageDraw.Draw(im)
    text(d, (w // 2, h // 2), "GIFT CARDS", 170, (255, 240, 200), True, "mm"); return im


def store_sign(w=1400, h=300):
    im = Image.new("RGB", (w, h), (20, 70, 50)); d = ImageDraw.Draw(im)
    text(d, (w // 2, h // 2), "CORNER STORE", 170, (255, 230, 140), True, "mm"); return im


# ------------------------------------------------------------------ phone screens
def _call_base(name, sub, ring=(60, 110, 200), glyph="!"):
    im = Image.new("RGB", (W, H), DARK); d = ImageDraw.Draw(im); _status(d)
    d.ellipse((W // 2 - 150, 380, W // 2 + 150, 680), fill=ring); text(d, (W // 2, 530), glyph, 160, (255, 255, 255), True, "mm")
    text(d, (W // 2, 800), name, 84, (255, 255, 255), True, "mm"); text(d, (W // 2, 900), sub, 50, (170, 175, 190), False, "mm")
    return im, d


def _end_btn(d, hot=False):
    for i, g in enumerate(("mute", "keys", "spkr")):
        x = 250 + i * 290; d.ellipse((x - 80, 1330, x + 80, 1490), fill=(70, 70, 80)); text(d, (x, 1410), g, 32, (230, 230, 240), True, "mm")
    r = 110 if hot else 95; d.ellipse((W // 2 - r, 1705 - r, W // 2 + r, 1705 + r), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm")


def power(p=1.0):
    """L02: 'Power Company' on the line, a red countdown: lights off in 59:xx"""
    im, d = _call_base("Power Company", f"00:{int(8 + p * 6):02d}", (230, 160, 30), "⚡")
    k = ease(clamp(p / 0.3)); y = 1060 + int(80 * (1 - k))
    if k > 0:
        rr(d, (90, y, W - 90, y + 200), 40, fill=RED); text(d, (W // 2, y + 60), "LIGHTS OFF IN", 50, (255, 255, 255), True, "mm")
        s = 59 - int(p * 9); text(d, (W // 2, y + 140), f"59:{s:02d}", 80, (255, 255, 255), True, "mm")
    _end_btn(d); return im


def caller_says(p=1.0, lines=("Buy $500 in gift cards.", "Scratch the back.", "Read me the numbers!")):
    """the caller's orders as message bubbles over the call (L01, L03)"""
    im, d = _call_base("Power Company", "on the line", (230, 160, 30), "⚡")
    for i, s in enumerate(lines):
        k = ease(clamp((p - i * 0.28) / 0.2))
        if k <= 0: continue
        y = 960 + i * 115 + int(40 * (1 - k)); rr(d, (110, y, 970, y + 100), 40, fill=(52, 58, 72)); text(d, (150, y + 50), s, 46, (240, 240, 248), True, "lm")
    d.ellipse((W // 2 - 95, 1610, W // 2 + 95, 1800), fill=RED); text(d, (W // 2, 1705), "end", 40, (255, 255, 255), True, "mm"); return im


def balance(p=1.0):
    """L04: checking the card balance: $500.00 drains to $0.00, 'REDEEMED'"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    text(d, (80, 260), "Gift card balance", 56, GREY, True, "la")
    b = 500 * (1 - ease(clamp((p - 0.15) / 0.55))); text(d, (80, 400), f"${b:,.2f}", 160, RED if b < 100 else INK, True, "la")
    for i in range(5):
        k = clamp((p - 0.15 - i * 0.1) / 0.1)
        if k <= 0: continue
        y = 640 + i * 150; rr(d, (60, y, W - 60, y + 125), 30, fill=(255, 255, 255))
        text(d, (100, y + 62), f"Card {i + 1}  ·  redeemed", 44, INK, True, "lm"); text(d, (W - 100, y + 62), "-$100.00", 48, RED, True, "rm")
    if p > 0.8: rr(d, (120, 1460, W - 120, 1600), 50, fill=RED); text(d, (W // 2, 1530), "ALL GONE", 64, (255, 255, 255), True, "mm")
    return im


def call_ended(p=1.0):
    """L05: call ended; she calls back: 'No answer' x3"""
    im = Image.new("RGB", (W, H), DARK); d = ImageDraw.Draw(im); _status(d)
    text(d, (W // 2, 360), "Recents", 70, (255, 255, 255), True, "mm")
    for i in range(4):
        k = clamp((p - i * 0.2) / 0.15)
        if k <= 0: continue
        y = 500 + i * 190; rr(d, (60, y, W - 60, y + 160), 36, fill=(40, 46, 60))
        text(d, (110, y + 55), "Power Company", 50, (255, 255, 255) if i == 0 else RED, True, "lm")
        text(d, (110, y + 115), "Call ended · 14:02" if i == 0 else "No answer", 38, (170, 175, 190), False, "lm")
    return im


def only_scammers(p=1.0):
    """L06: 'Pay with gift cards' -> stamped SCAM"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    rr(d, (80, 420, W - 80, 820), 50, fill=(229, 229, 234)); text(d, (W // 2, 540), "“Pay with", 80, INK, True, "mm"); text(d, (W // 2, 680), "gift cards.”", 90, INK, True, "mm")
    k = ease(clamp((p - 0.3) / 0.15))
    if k > 0:
        s = Image.new("RGBA", (760, 300), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
        sd.rounded_rectangle((10, 10, 750, 290), 40, outline=RED + (255,), width=22); text(sd, (380, 150), "SCAM", 190, RED, True, "mm")
        sz = 1.6 - 0.6 * k; s = s.resize((int(760 * sz), int(300 * sz))).rotate(-12, expand=True)
        im.paste(s, (W // 2 - s.width // 2, 1100 - s.height // 2), s)
    return im


def real_orgs(p=1.0):
    """L07: no real company or government office asks for gift cards"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    text(d, (W // 2, 330), "Who asks for gift cards?", 62, INK, True, "mm")
    rows = [("🏢", "Real companies"), ("🏛", "Government offices")]
    for i, (g, n) in enumerate(rows):
        k = ease(clamp((p - i * 0.3) / 0.2))
        if k <= 0: continue
        y = 520 + i * 360; rr(d, (80, y, W - 80, y + 290), 50, fill=(255, 255, 255))
        d.rectangle((150, y + 90, 290, y + 240), fill=(120, 130, 150)); d.polygon([(130, y + 95), (220, y + 40), (310, y + 95)], fill=(90, 100, 120))
        text(d, (350, y + 110), n, 56, INK, True, "la"); text(d, (350, y + 190), "NEVER", 64, RED, True, "la")
    return im


def three_callers(p=1.0):
    """L08: Power company / Tax office / Tech support, each crossed out in turn"""
    im = Image.new("RGB", (W, H), DARK); d = ImageDraw.Draw(im); _status(d)
    rows = [("Power Company", (230, 160, 30)), ("Tax Office", (60, 110, 200)), ("Tech Support", (120, 120, 140))]
    for i, (n, c) in enumerate(rows):
        y = 360 + i * 400; rr(d, (70, y, W - 70, y + 330), 50, fill=(40, 46, 60)); d.ellipse((120, y + 85, 280, y + 245), fill=c)
        text(d, (320, y + 120), n, 62, (255, 255, 255), True, "la"); text(d, (320, y + 210), "“pay in gift cards”", 44, (170, 175, 190), False, "la")
        k = ease(clamp((p - i * 0.3) / 0.12))
        if k > 0:
            d.line([(110, y + 300), (110 + int((W - 290) * k), y + 30)], fill=RED, width=26)
            if k > 0.9: rr(d, (W - 330, y + 230, W - 100, y + 320), 30, fill=RED); text(d, (W - 215, y + 275), "SCAM", 52, (255, 255, 255), True, "mm")
    return im


def grandson(p=1.0):
    """L09: incoming call 'Grandson', a crying voice: 'it's an emergency!'"""
    im, d = _call_base("Grandson", "incoming call…", (240, 120, 150), "G")
    for i in range(3):
        r = 170 + int((p * 3 + i / 3) % 1 * 140); d.ellipse((W // 2 - r, 530 - r, W // 2 + r, 530 + r), outline=(240, 120, 150), width=6)
    if p > 0.35:
        rr(d, (110, 1010, 970, 1220), 50, fill=(52, 58, 72)); text(d, (W // 2, 1070), "(crying)", 44, (190, 195, 210), False, "mm")
        text(d, (W // 2, 1150), "“It's an emergency!”", 56, (255, 255, 255), True, "mm")
    d.ellipse((240 - 95, 1610, 240 + 95, 1800), fill=RED); d.ellipse((W - 240 - 95, 1610, W - 240 + 95, 1800), fill=GREEN_OK)
    return im


def wave(p=1.0, label="AI VOICE CLONE", bg=(14, 16, 24)):
    """L10: a cloned-voice waveform: 'sounds just like him'"""
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); _status(d)
    rr(d, (140, 300, W - 140, 420), 50, fill=RED); text(d, (W // 2, 360), label, 58, (255, 255, 255), True, "mm")
    for i in range(46):
        x = 80 + i * 20; a = 40 + 260 * abs(math.sin(i * 0.7 + p * 9)) * abs(math.sin(i * 0.23 + 1)) * min(1, p * 3)
        d.rectangle((x, 900 - a, x + 12, 900 + a), fill=(90, 200, 255))
    text(d, (W // 2, 1380), "“Sounds just like him!”", 58, (255, 255, 255), True, "mm")
    return im


def callback(p=1.0):
    """L11: hang up, then call the saved number: 'Grandson · saved' -> 'I'm fine, Grandma!'"""
    if p < 0.25:
        im, d = _call_base("Grandson", "“It's an emergency!”", (240, 120, 150), "G"); _end_btn(d, True)
        rr(d, (300, 1080, 780, 1180), 50, fill=RED); text(d, (540, 1130), "Hang up", 54, (255, 255, 255), True, "mm"); return im
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    text(d, (80, 300), "Contacts", 70, INK, True, "la")
    for i, (n, s) in enumerate((("Grandson", "saved number"), ("Mom", ""), ("Work", ""))):
        y = 440 + i * 170; sel = i == 0; rr(d, (60, y, W - 60, y + 140), 30, fill=(225, 238, 255) if sel else (255, 255, 255))
        text(d, (110, y + 52), n, 52, INK, True, "lm"); text(d, (110, y + 108), s, 36, BLUE, True, "lm")
    if p > 0.5:
        rr(d, (80, 1020, W - 80, 1300), 50, fill=GREEN_OK); text(d, (W // 2, 1110), "Calling Grandson…" if p < 0.75 else "“I'm fine! Who called?”", 52, (255, 255, 255), True, "mm")
        text(d, (W // 2, 1210), "the number you already have", 40, (230, 255, 235), False, "mm")
    return im


def stay_on(p=1.0):
    """L12: the caller stays on the line all the way to the store"""
    im, d = _call_base("Power Company", f"{12 + int(p * 3):02d}:{int(p * 59) % 60:02d}", (230, 160, 30), "⚡")
    k = ease(clamp(p / 0.25))
    if k > 0: rr(d, (110, 1020, 970, 1240), 50, fill=(52, 58, 72)); text(d, (W // 2, 1085), "“Stay on the line.", 52, (255, 255, 255), True, "mm"); text(d, (W // 2, 1170), "Don't hang up!”", 52, (255, 255, 255), True, "mm")
    _end_btn(d); return im


def stores_map(p=1.0):
    """L13: a map with three stores, the route hopping between them"""
    im = Image.new("RGB", (W, H), (232, 236, 228)); d = ImageDraw.Draw(im); _status(d, INK)
    for x in range(0, W, 180): d.line([(x, 200), (x + 120, H)], fill=(250, 250, 250), width=26)
    for y in range(300, H, 260): d.line([(0, y), (W, y - 90)], fill=(250, 250, 250), width=30)
    pts = [(260, 520), (780, 860), (330, 1280)]
    for i in range(3):
        k = clamp((p - i * 0.25) / 0.2)
        if i > 0 and k > 0:
            a, b = pts[i - 1], pts[i]; d.line([a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)], fill=BLUE, width=16)
        if k > 0:
            x, y = pts[i]; d.ellipse((x - 60, y - 140, x + 60, y - 20), fill=RED); d.polygon([(x - 45, y - 60), (x + 45, y - 60), (x, y)], fill=RED)
            text(d, (x, y - 82), str(i + 1), 60, (255, 255, 255), True, "mm"); rr(d, (x + 70, y - 120, x + 330, y - 40), 24, fill=(255, 255, 255)); text(d, (x + 200, y - 80), f"Store {i + 1}", 42, INK, True, "mm")
    if p > 0.8: rr(d, (100, 1560, W - 100, 1700), 50, fill=INK); text(d, (W // 2, 1630), "$500 split: 3 stores", 54, GOLD, True, "mm")
    return im


def slow_down(p=1.0):
    """L14: the call ended by You: 'Slow down. It's a scam.'"""
    im = Image.new("RGB", (W, H), RED); d = ImageDraw.Draw(im); _status(d)
    k = ease(clamp(p / 0.3)); s = int(120 + 30 * (1 - k))
    text(d, (W // 2, 700), "SLOW", s, (255, 255, 255), True, "mm"); text(d, (W // 2, 880), "DOWN.", s, (255, 255, 255), True, "mm")
    if p > 0.45: rr(d, (140, 1080, W - 140, 1240), 60, fill=(255, 255, 255)); text(d, (W // 2, 1160), "IT'S A SCAM", 76, RED, True, "mm")
    if p > 0.6: text(d, (W // 2, 1420), "Call ended", 56, (255, 220, 220), True, "mm")
    return im


def gc_company(p=1.0):
    """L15: calling the gift card company (number from the card)"""
    im, d = _call_base("Gift Card Company", "number on the card", GREEN_OK, "☎")
    if p > 0.3: rr(d, (110, 1020, 970, 1240), 50, fill=(40, 70, 55)); text(d, (W // 2, 1085), "“I gave a scammer", 50, (255, 255, 255), True, "mm"); text(d, (W // 2, 1170), "my card numbers.”", 50, (255, 255, 255), True, "mm")
    _end_btn(d); return im


def photo(p=1.0):
    """L16: a photo of the card and the receipt; 'Ask for a refund'"""
    im = Image.new("RGB", (W, H), (20, 20, 24)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (60, 260, W - 60, 1260), 30, fill=(80, 70, 60))
    cb = card_back(1.0).resize((560, 352)).rotate(8, expand=True, fillcolor=(80, 70, 60)); im.paste(cb, (90, 420))
    rc = receipt().resize((300, 543)).rotate(-6, expand=True, fillcolor=(80, 70, 60)); im.paste(rc, (640, 520))
    d = ImageDraw.Draw(im); text(d, (W // 2, 1330), "Saved: card + receipt", 48, (255, 255, 255), True, "mm")
    if p > 0.5: rr(d, (120, 1460, W - 120, 1610), 60, fill=GREEN_OK); text(d, (W // 2, 1535), "Ask for money back", 58, (255, 255, 255), True, "mm")
    return im


def report(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); _status(d, INK)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "reportfraud.ftc.gov", 50, INK, True, "mm")
    text(d, (80, 400), "Report fraud", 80, INK, True, "la")
    rows = [("What happened?", "Caller said pay in gift cards"), ("How did you pay?", "Gift cards · $500.00"), ("Who?", "“Power Company”")]
    for i, (q, a) in enumerate(rows):
        y = 560 + i * 280; k = ease(clamp((p - i * 0.22) / 0.25))
        text(d, (80, y), q, 44, (90, 90, 100), True, "la"); rr(d, (80, y + 65, W - 80, y + 185), 24, outline=(200, 200, 210), width=4, fill=(255, 255, 255))
        text(d, (115, y + 125), a[: int(len(a) * k)], 44, INK, False, "lm")
    rr(d, (80, 1460, W - 80, 1590), 40, fill=(30, 90, 200) if p > 0.85 else (120, 150, 210)); text(d, (W // 2, 1525), "Submit", 56, (255, 255, 255), True, "mm")
    return im


def say_no(p=1.0):
    """L19: 'Pay in gift cards' from a caller; You types NO and hangs up"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    d.rectangle((0, 190, W, 360), fill=(236, 237, 242)); text(d, (W // 2, 300), "Unknown caller", 44, INK, True, "mm")
    rr(d, (60, 450, 900, 620), 44, fill=(229, 229, 234)); text(d, (100, 535), "Pay in gift cards, now!", 50, INK, True, "lm")
    k = ease(clamp((p - 0.35) / 0.2))
    if k > 0:
        y = 700 + int(50 * (1 - k)); rr(d, (W - 480, y, W - 60, y + 200), 50, fill=BLUE); text(d, (W - 270, y + 100), "NO.", 110, (255, 255, 255), True, "mm")
    if p > 0.7: rr(d, (220, 1100, W - 220, 1220), 50, fill=RED); text(d, (W // 2, 1160), "Blocked", 60, (255, 255, 255), True, "mm")
    return im


def mom_like(p=1.0):
    """L20: Mom's phone: the video, a heart on 'like', Follow -> Following on 'follow'"""
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); _status(d)
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); text(d, (W // 2, 840), "▶", 220, (235, 235, 245), True, "mm")
    text(d, (W // 2, 1340), "Phoneverse · Gift cards", 44, (235, 235, 245), True, "mm")
    lk = ease(clamp((p - 0.15) / 0.2)); x, y = W - 150, 1000
    c = (240, 50, 80) if lk > 0.5 else (235, 235, 245); r = int(70 + 40 * math.sin(math.pi * lk))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 6), "♥", int(r * 1.4), c, True, "mm")
    if 0.15 < p < 0.45: g = int(260 * ease(clamp((p - 0.15) / 0.25))); text(d, (W // 2, 760), "♥", 60 + g, (240, 50, 80), True, "mm")
    fo = p > 0.6; rr(d, (150, 1520, W - 150, 1680), 60, fill=(60, 60, 70) if fo else (240, 50, 80))
    text(d, (W // 2, 1600), "Following ✓" if fo else "Follow", 64, (255, 255, 255), True, "mm")
    return im


def nephew_chat(p=1.0):
    """L21-22: You -> Leo: 'Merry Christmas! $50 gift card' ... 'Seen' and no thank-you"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    d.rectangle((0, 190, W, 360), fill=(236, 237, 242)); d.ellipse((W // 2 - 50, 205, W // 2 + 50, 305), fill=(90, 150, 240)); text(d, (W // 2, 255), "L", 56, (255, 255, 255), True, "mm")
    text(d, (W // 2, 335), "Leo (nephew)", 36, INK, True, "mm")
    rr(d, (W - 760, 450, W - 60, 760), 44, fill=BLUE); text(d, (W - 720, 530), "Merry Christmas, Leo!", 48, (255, 255, 255), True, "lm")
    gc = card_front(0, "$50").resize((430, 270)); im.paste(gc, (W - 720, 580 - 10)); d = ImageDraw.Draw(im)
    if p > 0.3: text(d, (W - 70, 800), "Seen", 40, GREY, True, "ra")
    if p > 0.55: text(d, (W - 70, 860), "3 days ago", 36, GREY, False, "ra")
    if p > 0.7: rr(d, (60, 960, 620, 1080), 44, fill=(229, 229, 234)); text(d, (100, 1020), "…", 70, GREY, True, "lm")
    if p > 0.85: rr(d, (200, 1250, W - 200, 1380), 50, fill=INK); text(d, (W // 2, 1315), "No thank you. Ever.", 52, GOLD, True, "mm")
    return im


def charity(p=1.0):
    """L23: the next episode's tease: a 'charity' text with a link"""
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); _status(d, INK)
    d.rectangle((0, 190, W, 360), fill=(236, 237, 242)); d.ellipse((W // 2 - 50, 210, W // 2 + 50, 310), fill=(160, 160, 170))
    text(d, (W // 2, 340), "+1 (302) 555-0189", 36, INK, True, "mm")
    k = ease(clamp(p / 0.35)); y = 470 + int(60 * (1 - k))
    if k > 0:
        msg = ["Help a child this Christmas!", "Every $25 feeds a family.", "Donate now:", "kids-xmas-fund.web"]
        rr(d, (60, y, 900, y + 330), 44, fill=(229, 229, 234))
        for i, s in enumerate(msg): text(d, (100, y + 50 + i * 68), s, 44, INK, i == 0, "la")
    if p > 0.55: c = ease(clamp((p - 0.55) / 0.25)); d.rounded_rectangle((84, y + 244, 84 + int(480 * c), y + 318), 24, outline=RED, width=8)
    if p > 0.75: rr(d, (300, 950, 780, 1050), 46, fill=(30, 30, 36)); text(d, (540, 1000), "NEXT EPISODE", 46, GOLD, True, "mm")
    return im


def laptop(p=1.0, mode="cards"):
    """the scammer's laptop (a 3D prop texture, 1280x800): mode 'cards' = the numbers coming in and claimed; 'wave' = the voice clone"""
    im = Image.new("RGB", (1280, 800), (14, 16, 24)); d = ImageDraw.Draw(im)
    if mode == "wave":
        rr(d, (300, 60, 980, 170), 40, fill=RED); text(d, (640, 115), "VOICE CLONE", 64, (255, 255, 255), True, "mm")
        for i in range(56):
            x = 80 + i * 20; a = 30 + 220 * abs(math.sin(i * 0.7 + p * 9)) * abs(math.sin(i * 0.23 + 1)); d.rectangle((x, 470 - a, x + 12, 470 + a), fill=(90, 200, 255))
        text(d, (640, 740), "“Grandma, it's me!”", 56, (255, 255, 255), True, "mm"); return im
    text(d, (60, 60), "INCOMING CARDS", 56, GOLD, True, "la")
    for i in range(5):
        k = clamp((p - i * 0.15) / 0.1)
        if k <= 0: continue
        y = 160 + i * 105; text(d, (60, y), f"6043 •••• {5512 + i * 37}   $100", 50, (230, 230, 240), True, "la")
        if p > 0.3 + i * 0.12: text(d, (1220, y), "CLAIMED", 46, (60, 220, 120), True, "ra")
    if p > 0.85: rr(d, (60, 700, 1220, 790), 30, fill=(60, 220, 120)); text(d, (640, 745), "+$500.00", 60, INK, True, "mm")
    return im


if __name__ == "__main__":
    import sys, os
    od = sys.argv[1]
    fs = [power(0.6), caller_says(1), balance(0.5), balance(1), call_ended(1), only_scammers(1), real_orgs(1), three_callers(1), grandson(0.6), wave(0.6),
          callback(0.1), callback(0.9), stay_on(0.6), stores_map(1), slow_down(1), gc_company(1), photo(1), report(1), say_no(1), mom_like(1), nephew_chat(1), charity(1)]
    sheet = Image.new("RGB", (11 * 216, 2 * 384))
    for i, f in enumerate(fs): sheet.paste(f.resize((216, 384)), ((i % 11) * 216, (i // 11) * 384))
    sheet.save(os.path.join(od, "gc_ui_sheet.jpg"))
    pr = Image.new("RGB", (1800, 800), (60, 60, 60)); pr.paste(card_front(1).resize((430, 270)), (10, 10)); pr.paste(card_back(0.5).resize((430, 270)), (450, 10))
    pr.paste(receipt().resize((210, 380)), (900, 10)); pr.paste(laptop(1).resize((640, 400)), (10, 330)); pr.paste(laptop(0.5, "wave").resize((640, 400)), (660, 330)); pr.save(os.path.join(od, "gc_props.jpg"))
