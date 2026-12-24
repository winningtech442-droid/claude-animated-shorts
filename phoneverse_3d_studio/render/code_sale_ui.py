"""code_sale_ui.py: phone screens for Phoneverse EP3 "The Code Sale" (a fake buyer asks a seller for a verification code).
Generic look: no real OS, app, marketplace, bank or brand UI, no logos. Names and numbers are fictional (555 numbers).

  listing(p)        your couch listing, $150; messages pop in (p 0..1)
  chat(stage, p)    the buyer chat: 0 "I'll take it!", 1 "verify you're real", 2 "what's the code?", 3 you send it, 4 seen, no reply
  code_sms(p, x)    the incoming verification-code text; x 0..1 strikes it red ("don't share")
  ghosted(p)        the chat hours later: Seen, clock running, "Mike left the chat"
  linked(p)         a new phone number linking to YOUR number, a key icon locks in
  scam_out(p)       the scammer's screen: messages going out to strangers from the number tied to yours
  accounts(p)       "new account in your name" cards stacking up
  only_you(p)       the code with a lock: "only for you"
  ftc_card(p)       a plain browser card quoting the FTC: "That's a scam, every time."
  reclaim(p)        generic "reclaim your number" steps -> "Number is yours again"
  report(p)         a plain form at reportfraud.ftc.gov (not the site's design)
  neighbor(p)       a neighbour's chat, typing the code into the reply box
  mom_like(p)       Mom's phone: heart, Follow -> Following
  mom_sell(p)       Mom's listing: bread maker, $40, "please?" chat
  my_couch(p)       your listing again: $150 -> $10 -> FREE, still 0 messages
  bank_call(p)      incoming call "Fraud Team" (the next episode's tease)
"""
import math
from PIL import Image, ImageDraw
from pvui import rr, text, clamp, ease, INK

W, H = 1080, 1920
CLOCK = "18:40"
RED = (215, 40, 50); BLUE = (30, 100, 220); GREEN = (40, 175, 95); GREY = (110, 110, 120); BUBBLE = (229, 229, 234)
CODE = "482 913"


def status(d, c=INK, clock=CLOCK):
    text(d, (72, 128), clock, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 166 - h, x + 14, 166), fill=c)
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def couch_pic(w, h, bg=(232, 222, 205)):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    d.rectangle((0, int(h * 0.72), w, h), fill=(190, 160, 120))
    c = (120, 125, 135); dk = (95, 100, 110)
    rr(d, (int(w * .12), int(h * .28), int(w * .88), int(h * .58)), 30, fill=dk)                  # back
    rr(d, (int(w * .1), int(h * .5), int(w * .9), int(h * .74)), 26, fill=c)                     # seat
    rr(d, (int(w * .06), int(h * .38), int(w * .17), int(h * .76)), 24, fill=dk); rr(d, (int(w * .83), int(h * .38), int(w * .94), int(h * .76)), 24, fill=dk)
    d.line((w // 2, int(h * .52), w // 2, int(h * .72)), fill=dk, width=6)
    for x in (.16, .84): d.rectangle((int(w * x) - 8, int(h * .76), int(w * x) + 8, int(h * .82)), fill=(60, 45, 30))
    return im


def _top(d, title, sub=None, back=True):
    d.rectangle((0, 190, W, 360), fill=(246, 246, 249)); d.line((0, 360, W, 360), fill=(220, 220, 226), width=3)
    if back: text(d, (60, 275), "‹", 90, BLUE, True, "lm")
    d.ellipse((150, 220, 260, 330), fill=(90, 120, 170)); text(d, (205, 277), title[0], 60, (255, 255, 255), True, "mm")
    text(d, (290, 255 if sub else 275), title, 50, INK, True, "lm")
    if sub: text(d, (290, 315), sub, 34, GREY, False, "lm")


def _bubble(d, y, lines, me=False, k=1.0, size=44, col=None):
    if k <= 0: return y
    wmax = max(d.textlength(s, font=__import__("pvui").font(size, False)) for s in lines)
    bw = int(wmax + 80); bh = 40 + len(lines) * int(size * 1.35)
    x0 = W - 60 - bw if me else 60; yy = y + int(40 * (1 - k))
    rr(d, (x0, yy, x0 + bw, yy + bh), 40, fill=col or (BLUE if me else BUBBLE))
    for i, s in enumerate(lines): text(d, (x0 + 40, yy + 22 + i * int(size * 1.35)), s, size, (255, 255, 255) if me else INK, False, "la")
    return y + bh + 30


def listing(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); status(d)
    text(d, (60, 250), "Your listing", 54, INK, True, "lm")
    im.paste(couch_pic(960, 640), (60, 320)); d = ImageDraw.Draw(im)
    text(d, (60, 1020), "$150", 120, INK, True, "la"); text(d, (60, 1170), "Gray couch · like new · pick up only", 42, GREY, False, "la")
    n = int(clamp((p - 0.15) / 0.6) * 3.99)
    for i in range(n):
        y = 1300 + i * 150; rr(d, (60, y, W - 60, y + 130), 34, fill=(236, 240, 250))
        d.ellipse((90, y + 25, 170, y + 105), fill=(90, 120, 170) if i == 0 else (170, 130, 90)); text(d, (130, y + 66), "MJT"[i % 3], 40, (255, 255, 255), True, "mm")
        text(d, (200, y + 18), ["Mike", "Jen", "Tom"][i % 3], 40, INK, True, "la"); text(d, (200, y + 96), ["I'll take it!", "Still for sale?", "Is it available?"][i % 3], 34, GREY, False, "lm")
    if n: d.ellipse((W - 150, 1240, W - 70, 1320), fill=RED); text(d, (W - 110, 1280), str(n), 46, (255, 255, 255), True, "mm")
    return im


def chat(stage=0, p=1.0, clock=CLOCK):
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); status(d, clock=clock); _top(d, "Mike", "Buyer · Gray couch")
    y = 420
    y = _bubble(d, y, ["Hi! Still available?", "I'll take it!"], k=1.0)
    if stage >= 1: y = _bubble(d, y, ["First I need to check", "you're a real person.", "I'm sending a code", "to your phone."], k=ease(clamp(p / 0.4)) if stage == 1 else 1)
    if stage >= 2: y = _bubble(d, y, ["What's the code?", "Just read it back."], k=ease(clamp(p / 0.4)) if stage == 2 else 1)
    if stage >= 3:
        k = ease(clamp(p / 0.35)) if stage == 3 else 1; y = _bubble(d, y, [CODE], me=True, k=k, size=70)
        if k >= 1: text(d, (W - 70, y - 18), "Delivered" if stage == 3 and p < 0.8 else "Seen", 32, GREY, False, "ra")
    # reply box
    rr(d, (40, H - 210, W - 40, H - 100), 55, outline=(210, 210, 216), width=4, fill=(250, 250, 252))
    typing = stage == 3 and p < 0.4
    text(d, (100, H - 155), (CODE[: max(0, int(len(CODE) * p / 0.3))] if typing else "Message…"), 44, INK if typing else (160, 160, 168), False, "lm")
    return im


def code_sms(p=1.0, x=0.0):
    """the verification text arriving on the lock screen; x strikes it red"""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for yy in range(0, H, 6): d.rectangle((0, yy, W, yy + 5), fill=(int(40 + 40 * yy / H), int(60 + 30 * yy / H), int(110 + 50 * yy / H)))
    status(d, (255, 255, 255)); text(d, (W // 2, 420), "18:41", 210, (255, 255, 255), True, "mm")
    k = ease(clamp(p / 0.35)); y0 = 700 - int(120 * (1 - k))
    if k > 0:
        rr(d, (50, y0, W - 50, y0 + 470), 48, fill=(245, 245, 248))
        text(d, (100, y0 + 60), "Text · 22000", 36, GREY, True, "la"); text(d, (W - 100, y0 + 60), "now", 34, GREY, False, "ra")
        text(d, (100, y0 + 130), "Your Voice verification", 46, INK, True, "la"); text(d, (100, y0 + 195), "code is:", 46, INK, True, "la")
        text(d, (W // 2, y0 + 320), CODE, 130, INK, True, "mm")
        text(d, (W // 2, y0 + 425), "Don't share this code with anyone.", 34, GREY, False, "mm")
        if x > 0:
            c = ease(clamp(x / 0.5)); d.line((150, y0 + 320, 150 + int(780 * c), y0 + 320), fill=RED, width=22)
            if x > 0.5: rr(d, (190, y0 + 540, W - 190, y0 + 660), 50, fill=RED); text(d, (W // 2, y0 + 600), "DON'T SHARE IT", 54, (255, 255, 255), True, "mm")
    return im


def ghosted(p=1.0):
    hrs = ["18:42", "19:30", "20:55", "22:10", "23:47"]; clock = hrs[min(4, int(p * 5))]
    im = chat(3, 1.0, clock); d = ImageDraw.Draw(im)
    rr(d, (W // 2 - 240, 1200, W // 2 + 240, 1290), 45, fill=(240, 240, 244)); text(d, (W // 2, 1245), clock, 46, GREY, True, "mm")
    if p > 0.6: text(d, (W // 2, 1370), "Mike left the chat", 44, RED, True, "mm")
    return im


def linked(p=1.0):
    im = Image.new("RGB", (W, H), (20, 24, 34)); d = ImageDraw.Draw(im); status(d, (255, 255, 255))
    text(d, (W // 2, 300), "New calling number", 54, (255, 255, 255), True, "mm")
    k = ease(clamp(p / 0.3)); rr(d, (90, 400, W - 90, 560), 40, fill=(40, 50, 70)); text(d, (W // 2, 480), "(318) 555-0192", 70, (255, 255, 255), True, "mm")
    c = ease(clamp((p - 0.2) / 0.35))
    for i in range(6):
        yy = 600 + i * 60
        if i / 6 < c: d.ellipse((W // 2 - 18, yy, W // 2 + 18, yy + 36), outline=(255, 214, 60), width=8)
    rr(d, (90, 980, W - 90, 1140), 40, fill=(60, 40, 50) if c >= 1 else (40, 50, 70)); text(d, (W // 2, 1035), "linked to", 36, (200, 200, 210), False, "mm")
    text(d, (W // 2, 1095), "YOUR number", 64, (255, 214, 60), True, "mm")
    if p > 0.6:
        cx, cy = W // 2, 1390; s = ease(clamp((p - 0.6) / 0.2))
        d.ellipse((cx - int(110 * s), cy - int(110 * s), cx + int(110 * s), cy + int(110 * s)), fill=(255, 214, 60))
        if s > 0.5:
            d.ellipse((cx - 70, cy - 40, cx - 10, cy + 20), outline=INK, width=14); d.line((cx - 10, cy - 10, cx + 70, cy - 10), fill=INK, width=14)
            d.line((cx + 45, cy - 10, cx + 45, cy + 20), fill=INK, width=12); d.line((cx + 65, cy - 10, cx + 65, cy + 14), fill=INK, width=12)
        text(d, (cx, cy + 180), "Code accepted", 50, (255, 255, 255), True, "mm")
    return im


def scam_out(p=1.0):
    im = Image.new("RGB", (W, H), (16, 18, 24)); d = ImageDraw.Draw(im); status(d, (255, 255, 255))
    text(d, (60, 260), "From (318) 555-0192", 46, (255, 214, 60), True, "lm"); text(d, (60, 320), "(linked to YOUR number)", 36, (200, 120, 120), False, "lm")
    rows = [("Jen", "Puppy for sale, deposit first"), ("Ana", "Your package is held, pay $3"), ("Ray", "Concert tickets, half price"),
            ("Lee", "Send the deposit to hold it"), ("Kim", "Click to claim your prize")]
    for i, (n, m) in enumerate(rows):
        k = clamp((p - i * 0.16) / 0.12)
        if k <= 0: continue
        y = 420 + i * 230 + int(30 * (1 - k)); rr(d, (50, y, W - 50, y + 200), 36, fill=(36, 40, 52))
        d.ellipse((80, y + 50, 180, y + 150), fill=(120, 90, 160)); text(d, (130, y + 100), n[0], 54, (255, 255, 255), True, "mm")
        text(d, (210, y + 60), n, 46, (255, 255, 255), True, "lm"); text(d, (210, y + 130), m, 38, (190, 190, 200), False, "lm")
        text(d, (W - 80, y + 60), "Sent", 32, (120, 200, 140), True, "rm")
    return im


def accounts(p=1.0):
    im = Image.new("RGB", (W, H), (246, 246, 250)); d = ImageDraw.Draw(im); status(d)
    text(d, (W // 2, 270), "Opened in YOUR name", 58, RED, True, "mm")
    cards = [("Credit card", "Approved", (40, 60, 120)), ("Store card", "Approved", (140, 40, 90)), ("Phone plan", "Active", (30, 110, 90)), ("Loan", "Pending", (150, 90, 20))]
    for i, (n, s, c) in enumerate(cards):
        k = ease(clamp((p - i * 0.2) / 0.18))
        if k <= 0: continue
        y = 400 + i * 330 - int(200 * (1 - k)); rr(d, (90, y, W - 90, y + 290), 40, fill=c)
        text(d, (140, y + 70), n, 56, (255, 255, 255), True, "lm"); text(d, (140, y + 150), "Name: YOU", 42, (230, 230, 240), False, "lm")
        rr(d, (W - 400, y + 190, W - 130, y + 260), 30, fill=(255, 255, 255)); text(d, (W - 265, y + 225), s, 40, c, True, "mm")
    return im


def only_you(p=1.0):
    im = code_sms(1.0); d = ImageDraw.Draw(im); k = ease(clamp(p / 0.4))
    cx, cy = W // 2, 1420; r = int(130 * (0.6 + 0.4 * k))
    rr(d, (cx - r, cy - int(r * 0.6), cx + r, cy + r), 30, fill=(255, 214, 60))
    d.arc((cx - int(r * 0.6), cy - int(r * 1.5), cx + int(r * 0.6), cy - int(r * 0.2)), 180, 360, fill=(255, 214, 60), width=30)
    d.ellipse((cx - 22, cy + 10, cx + 22, cy + 54), fill=INK)
    if p > 0.4: rr(d, (180, 1640, W - 180, 1760), 50, fill=(30, 30, 36)); text(d, (W // 2, 1700), "ONLY FOR YOU", 56, (255, 255, 255), True, "mm")
    return im


def ftc_card(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); status(d)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "consumer.ftc.gov", 46, INK, True, "mm")
    text(d, (80, 400), "Consumer alert", 44, GREY, True, "la"); text(d, (80, 470), "The verification", 64, INK, True, "la"); text(d, (80, 550), "code scam", 64, INK, True, "la")
    for i in range(5): rr(d, (80, 680 + i * 60, W - 80 - (i % 2) * 180, 710 + i * 60), 12, fill=(220, 222, 228))
    k = ease(clamp(p / 0.4)); y = 1080 + int(80 * (1 - k))
    if k > 0:
        rr(d, (60, y, W - 60, y + 400), 40, fill=(255, 246, 200), outline=(230, 180, 40), width=8)
        text(d, (W // 2, y + 110), "“That's a scam,", 78, INK, True, "mm"); text(d, (W // 2, y + 220), "every time.”", 78, RED, True, "mm")
        text(d, (W // 2, y + 330), "FTC consumer alert", 38, GREY, False, "mm")
    return im


def reclaim(p=1.0):
    im = Image.new("RGB", (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); status(d)
    text(d, (80, 280), "Take your number back", 60, INK, True, "lm")
    steps = ["Open the calling app's help page", "Choose “my number was claimed”", "Verify with YOUR phone"]
    for i, s in enumerate(steps):
        k = clamp((p - i * 0.22) / 0.2); y = 420 + i * 220; done = k >= 1
        rr(d, (60, y, W - 60, y + 180), 36, fill=(255, 255, 255))
        d.ellipse((100, y + 50, 180, y + 130), fill=GREEN if done else (200, 200, 210)); text(d, (140, y + 90), "✓" if done else str(i + 1), 46, (255, 255, 255), True, "mm")
        text(d, (210, y + 90), s, 40, INK if k > 0 else (170, 170, 178), True, "lm")
    if p > 0.75:
        R = 120; cx, cy = W // 2, 1300; d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GREEN)
        d.line([(cx - 55, cy + 5), (cx - 15, cy + 45), (cx + 65, cy - 45)], fill=(255, 255, 255), width=28, joint="curve")
        text(d, (cx, cy + 200), "Your number is yours again", 50, INK, True, "mm")
    return im


def report(p=1.0):
    im = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(im); status(d)
    rr(d, (40, 200, W - 40, 300), 40, fill=(232, 233, 238)); text(d, (W // 2, 250), "reportfraud.ftc.gov", 50, INK, True, "mm")
    text(d, (80, 400), "Report fraud", 80, INK, True, "la")
    rows = [("What happened?", "Buyer asked for my code"), ("Where?", "Online listing · couch"), ("Their number?", "(318) 555-0192")]
    for i, (q, a) in enumerate(rows):
        y = 560 + i * 280; k = ease(clamp((p - i * 0.22) / 0.25))
        text(d, (80, y), q, 44, (90, 90, 100), True, "la"); rr(d, (80, y + 65, W - 80, y + 185), 24, outline=(200, 200, 210), width=4, fill=(255, 255, 255))
        text(d, (115, y + 125), a[: int(len(a) * k)], 44, INK, False, "lm")
    hot = p > 0.85; rr(d, (80, 1460, W - 80, 1590), 40, fill=(30, 90, 200) if hot else (120, 150, 210)); text(d, (W // 2, 1525), "Submit", 56, (255, 255, 255), True, "mm")
    return im


def neighbor(p=1.0):
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); status(d); _top(d, "Buyer", "Bike · $90")
    y = _bubble(d, 420, ["Need to check you're real.", "What's the code?"])
    typed = "905 117"[: int(7 * clamp(p / 0.7))]
    rr(d, (40, H - 210, W - 40, H - 100), 55, outline=RED if p > 0.3 else (210, 210, 216), width=6, fill=(250, 250, 252))
    text(d, (100, H - 155), typed or "Message…", 50, INK if typed else (160, 160, 168), True, "lm")
    if p > 0.75: rr(d, (W - 260, H - 200, W - 60, H - 110), 45, fill=BLUE); text(d, (W - 160, H - 155), "Send", 44, (255, 255, 255), True, "mm")
    return im


def mom_like(p=1.0):
    im = Image.new("RGB", (W, H), (18, 18, 22)); d = ImageDraw.Draw(im); status(d, (255, 255, 255))
    rr(d, (60, 260, W - 60, 1420), 40, fill=(70, 80, 100)); im.paste(couch_pic(760, 500, (90, 100, 120)), (160, 520)); d = ImageDraw.Draw(im)
    text(d, (W // 2, 1340), "Phoneverse · the code sale", 44, (235, 235, 245), True, "mm")
    lk = ease(clamp((p - 0.15) / 0.2)); x, y = W - 150, 1000
    c = (240, 50, 80) if lk > 0.5 else (235, 235, 245); r = int(70 + 40 * math.sin(math.pi * lk))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 40, 48)); text(d, (x, y + 6), "♥", int(r * 1.4), c, True, "mm")
    fo = p > 0.6; rr(d, (150, 1520, W - 150, 1680), 60, fill=(60, 60, 70) if fo else (240, 50, 80))
    text(d, (W // 2, 1600), "Following ✓" if fo else "Follow", 64, (255, 255, 255), True, "mm")
    return im


def mom_sell(p=1.0):
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); status(d); _top(d, "Buyer", "Bread maker · $40")
    rr(d, (60, 400, W - 60, 760), 30, fill=(240, 236, 228))
    rr(d, (330, 470, 750, 700), 40, fill=(235, 235, 240)); rr(d, (360, 440, 720, 520), 30, fill=(200, 200, 208)); rr(d, (420, 600, 660, 660), 16, fill=(60, 60, 70))
    y = _bubble(d, 800, ["Can you read me", "the code, please? 🙏"] if False else ["Can you read me", "the code, please?"], k=ease(clamp(p / 0.3)))
    if p > 0.45: _bubble(d, y, ["Of course, dear!", "It's 7 3 1..."], me=True, k=ease(clamp((p - 0.45) / 0.25)))
    return im


def my_couch(p=1.0):
    im = listing(0.0); d = ImageDraw.Draw(im); d.rectangle((50, 1000, W, 1290), fill=(250, 250, 252))
    price = "$150" if p < 0.3 else ("$10" if p < 0.6 else "FREE")
    text(d, (60, 1020), price, 120, RED if p >= 0.6 else INK, True, "la")
    if p >= 0.3: text(d, (520, 1080), "$150", 60, GREY, False, "lm"); d.line((515, 1080, 680, 1080), fill=RED, width=8)
    text(d, (60, 1170), "Gray couch · please take it", 42, GREY, False, "la")
    rr(d, (60, 1330, W - 60, 1480), 34, fill=(240, 240, 244)); text(d, (W // 2, 1405), "0 messages", 56, GREY, True, "mm")
    return im


def bank_call(p=1.0):
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); status(d, (255, 255, 255))
    r = int(150 + 18 * math.sin(p * 30)); d.ellipse((W // 2 - r, 560 - r, W // 2 + r, 560 + r), outline=(60, 110, 200), width=10)
    d.ellipse((W // 2 - 130, 430, W // 2 + 130, 690), fill=(60, 110, 200)); text(d, (W // 2, 560), "$", 150, (255, 255, 255), True, "mm")
    text(d, (W // 2, 820), "“Your bank”", 84, (255, 255, 255), True, "mm"); text(d, (W // 2, 910), "Fraud Team · incoming", 46, (170, 175, 190), False, "mm")
    rr(d, (120, 1050, W - 120, 1180), 40, fill=(40, 46, 60)); text(d, (W // 2, 1115), "“Move it to a safe account”", 44, (255, 214, 60), True, "mm")
    d.ellipse((180, 1580, 380, 1780), fill=RED); text(d, (280, 1680), "✕", 80, (255, 255, 255), True, "mm")
    d.ellipse((W - 380, 1580, W - 180, 1780), fill=GREEN); text(d, (W - 280, 1680), "✆", 80, (255, 255, 255), True, "mm")
    return im


if __name__ == "__main__":
    import sys, os
    od = sys.argv[1]
    fs = [listing(1), chat(1, 1), chat(2, 1), chat(3, 0.2), chat(3, 1), code_sms(1), code_sms(1, 1), ghosted(1), linked(1), scam_out(1), accounts(1),
          only_you(1), ftc_card(1), reclaim(1), report(1), neighbor(1), mom_like(1), mom_sell(1), my_couch(1), bank_call(1)]
    sheet = Image.new("RGB", (10 * 216, 2 * 384))
    for i, f in enumerate(fs): sheet.paste(f.resize((216, 384)), ((i % 10) * 216, (i // 10) * 384))
    sheet.save(os.path.join(od, "code_sale_ui_sheet.jpg")); print("ok")
