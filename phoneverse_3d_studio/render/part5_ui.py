"""part5_ui.py: the phone, tablet and overlay screens for "Cheers, Biscuit" Part 5, "Hi Mum, new number" (PIL).
Same rules as Parts 1-4: props only, a generic look (no real app, bank or brand UI), no logos. The scam number is from
Ofcom's drama range (07700 900xxx), so it can never be a real person's. Phone screens are 1080x1920 portrait; the
tablet is 1600x1200; the £ ASKED counter is a 1080x300 RGBA overlay. Animated screens take progress values in 0..1."""
import math
from PIL import Image, ImageDraw, ImageFilter
from pvui import rr, text, clamp, font, INK, GREEN, RED, BLUE
from biscuit_ui import W, H

CLOCK = "11:42"                       # one clock for the whole episode (a Saturday morning in Mum's kitchen)
SCAM_NO = "+44 7700 900461"
HEART = "♥"
GREY = (150, 154, 165)
BUBBLE_IN = (236, 236, 241); BUBBLE_OUT = (52, 140, 255)

# the scam texts, in order (what Mum receives; the burner's outgoing copies are the same words)
MSGS = [
    "Hi Mumsie! I lost my phone AGAIN ☹ this is my new number...",
    "can u pay my phone bill? £85, new account's not set up x",
    "ta mum ❤ also need £340 for the flat deposit. still shaking after the market",
    "actually it's £1,250. landlord says TODAY or I lose it. pls don't ring, can't talk x",
    "camera's broken mum x",
]


def _status(d, dark=False):
    c = (255, 255, 255) if dark else INK
    text(d, (72, 70), CLOCK, 40, c, True, "la")
    for i in range(4):
        h = 12 + i * 9; x = 760 + i * 22; d.rectangle((x, 108 - h, x + 14, 108), fill=c)
    rr(d, (900, 76, 980, 108), 8, outline=c, width=4); rr(d, (906, 82, 960, 102), 4, fill=c)


def _wrap(d, s, size, maxw, bold=False):
    f = font(size, bold); words = s.split(); lines, cur = [], ""
    for w in words:
        tryl = (cur + " " + w).strip()
        if d.textlength(tryl, font=f) <= maxw: cur = tryl
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def _bubble(d, y, s, side, pop=1.0, size=50, colour=None):
    """one message bubble; returns the y below it. side 'in' (grey, left) or 'out' (blue, right)."""
    maxw = 700; lines = _wrap(d, s, size, maxw); f = font(size, False)
    tw = max(d.textlength(l, font=f) for l in lines); lh = int(size * 1.28); bh = lh * len(lines) + 44; bw = tw + 64
    sc = 0.6 + 0.4 * pop
    if side == "in":
        x0 = 60; col = colour or BUBBLE_IN; tc = INK
    else:
        x0 = W - 60 - bw; col = colour or BUBBLE_OUT; tc = (255, 255, 255)
    if pop < 1.0:   # pops in from its tail corner
        cx = x0 if side == "in" else x0 + bw; cy = y + bh
        bw2, bh2 = bw * sc, bh * sc
        box = (cx, cy - bh2, cx + bw2, cy) if side == "in" else (cx - bw2, cy - bh2, cx, cy)
        rr(d, box, 38, fill=col); return y + bh + 26
    rr(d, (x0, y, x0 + bw, y + bh), 38, fill=col)
    for i, l in enumerate(lines): d.text((x0 + 32, y + 22 + i * lh), l, font=f, fill=tc)
    return y + bh + 26


def chat(n=1, pop=1.0, who="mum", typing=0.0, highlight=None):
    """a generic messaging thread. who='mum': Mum's phone, texts arriving from an unknown number (grey, left).
    who='burner': Biscuit's burner, the same texts going out (blue, right) to the contact he saved as 'Mumsie'.
    n = how many of MSGS are shown; pop = the newest one's pop-in; typing (burner only) = how much of the next text is typed."""
    im = Image.new("RGB", (W, H), (255, 255, 255)) if who == "mum" else Image.new("RGB", (W, H), (18, 18, 22))
    d = ImageDraw.Draw(im); dark = who != "mum"
    _status(d, dark)
    hc = (247, 247, 250) if not dark else (30, 30, 36)
    d.rectangle((0, 130, W, 330), fill=hc)
    d.ellipse((470, 150, 610, 290), fill=(200, 200, 208) if not dark else (90, 60, 80))
    if who == "mum":
        text(d, (540, 220), "?", 70, (255, 255, 255), True, "mm"); text(d, (540, 310), SCAM_NO, 40, INK, True, "mm")
    else:
        text(d, (540, 220), "M", 66, (255, 255, 255), True, "mm"); text(d, (540, 310), "Mumsie " + HEART, 42, (255, 255, 255), True, "mm")
    # the thread on a tall sheet, bottom-aligned so the newest text sits just above the compose bar
    bottom = 1690 if who == "mum" else 1120
    sheet = Image.new("RGB", (W, 4000), im.getpixel((5, 600))); sd = ImageDraw.Draw(sheet)
    y = 40
    if who == "mum": text(sd, (540, y), "Today " + CLOCK, 32, GREY, False, "ma"); y += 70
    for i in range(n):
        side = "in" if who == "mum" else "out"
        y = _bubble(sd, y, MSGS[i], side, pop if i == n - 1 else 1.0)
    top = 345; off = max(0, y - (bottom - top))
    im.paste(sheet.crop((0, off, W, off + bottom - top)), (0, top)); d = ImageDraw.Draw(im)
    if who == "mum":   # no keyboard: she's reading; just the compose bar
        rr(d, (40, 1730, 900, 1810), 40, fill=(240, 240, 244)); d.ellipse((925, 1730, 1005, 1810), fill=BUBBLE_OUT)
        return im
    # the keyboard and compose bar
    kb = (210, 213, 220) if not dark else (40, 40, 46)
    d.rectangle((0, 1250, W, H), fill=kb)
    rr(d, (40, 1150, 900, 1230), 40, fill=(255, 255, 255) if not dark else (60, 60, 68))
    if who == "burner" and typing > 0 and n < len(MSGS):
        s = MSGS[n][: max(1, int(len(MSGS[n]) * typing))]
        f = font(40, False); s_show = s
        while d.textlength(s_show, font=f) > 820: s_show = s_show[1:]
        d.text((76, 1172), s_show + ("|" if int(typing * 20) % 2 == 0 else ""), font=f, fill=(255, 255, 255))
    d.ellipse((925, 1150, 1005, 1230), fill=BUBBLE_OUT)
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for r_, row in enumerate(rows):
        x0 = 30 + r_ * 50
        for k, ch in enumerate(row):
            x = x0 + k * 102; yk = 1300 + r_ * 150
            rr(d, (x, yk, x + 88, yk + 120), 14, fill=(255, 255, 255) if not dark else (80, 80, 90))
            text(d, (x + 44, yk + 60), ch, 44, INK if not dark else (235, 235, 240), False, "mm")
    rr(d, (230, 1760, 850, 1880), 14, fill=(255, 255, 255) if not dark else (80, 80, 90))
    return im


def bank_send(p=0.0, frozen=False, cancelled=0.0, amount="£1,250.00"):
    """a generic banking app's 'Send money' page: hold to send; the bar fills under her thumb; 99% then frozen; CANCELLED"""
    im = Image.new("RGB", (W, H), (244, 246, 250)); d = ImageDraw.Draw(im); _status(d)
    d.rectangle((0, 130, W, 300), fill=(26, 60, 120)); text(d, (540, 215), "Send money", 58, (255, 255, 255), True, "mm")
    rr(d, (60, 360, 1020, 620), 34, fill=(255, 255, 255))
    text(d, (110, 420), "To", 36, GREY, False, "la"); text(d, (110, 480), "J new account", 56, INK, True, "la")
    text(d, (110, 560), "Sort code 00-00-00  ·  New payee", 34, GREY, False, "la")
    rr(d, (60, 660, 1020, 900), 34, fill=(255, 255, 255))
    text(d, (110, 710), "Amount", 36, GREY, False, "la"); text(d, (110, 790), amount, 96, INK, True, "la")
    text(d, (110, 960), "Reference: phone bill + deposit", 36, GREY, False, "la")
    # the hold-to-send bar
    bx0, by0, bx1, by1 = 80, 1180, 1000, 1330
    rr(d, (bx0, by0, bx1, by1), 75, fill=(220, 224, 232))
    fillw = (bx1 - bx0) * clamp(p)
    col = (40, 160, 90) if not frozen else (235, 50, 60)
    if fillw > 150: rr(d, (bx0, by0, bx0 + fillw, by1), 75, fill=col)
    elif fillw > 0: d.ellipse((bx0, by0, bx0 + 150, by1), fill=col)
    pct = int(round(100 * clamp(p)))
    text(d, (540, 1255), ("HOLD TO SEND" if pct == 0 else f"SENDING… {pct}%"), 52, (255, 255, 255) if pct > 40 else INK, True, "mm")
    text(d, (540, 1420), "Keep your thumb on the button", 34, GREY, False, "mm")
    if cancelled > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        a_ = int(255 * clamp(cancelled)); sc = 1.0 + 0.4 * (1 - clamp(cancelled))
        stamp = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
        sd.rounded_rectangle((10, 10, 890, 250), 30, outline=(235, 50, 60, a_), width=16)
        sd.text((450, 130), "CANCELLED", font=font(140, True), fill=(235, 50, 60, a_), anchor="mm")
        stamp = stamp.resize((int(900 * sc), int(260 * sc))).rotate(12, expand=True, resample=Image.BICUBIC)
        im = im.convert("RGBA"); im.alpha_composite(stamp, (int(540 - stamp.width / 2), int(1000 - stamp.height / 2))); im = im.convert("RGB")
        # the bar cracks: a jagged white line across it
        d = ImageDraw.Draw(im); pts = [(bx0 + 40, 1255)]
        for k in range(1, 12): pts.append((bx0 + 40 + k * 76, 1255 + (24 if k % 2 else -22)))
        d.line(pts, fill=(255, 255, 255), width=10)
    return im


def video_call(state="calling", dots=0):
    """'Video calling Jessica ♥…' (her real contact, the new number), then 'Call declined'"""
    im = Image.new("RGB", (W, H), (22, 26, 34)); d = ImageDraw.Draw(im); _status(d, True)
    d.ellipse((380, 420, 700, 740), fill=(120, 70, 100)); text(d, (540, 580), "?", 150, (255, 255, 255), True, "mm")
    text(d, (540, 820), SCAM_NO, 56, (255, 255, 255), True, "mm")
    if state == "calling":
        text(d, (540, 905), "Video calling" + "." * (1 + dots % 3), 46, (190, 195, 210), False, "mm")
        d.ellipse((450, 1560, 630, 1740), fill=(235, 50, 60)); text(d, (540, 1650), "✕", 80, (255, 255, 255), True, "mm")
    else:
        text(d, (540, 905), "Call declined", 52, (235, 70, 80), True, "mm")
    rr(d, (720, 1180, 1000, 1560), 30, fill=(48, 52, 62))   # her own camera preview (blank)
    return im


def forward_7726(p=0.0, sent=False):
    """forwarding the scam text to 7726 (free): the quoted message, the number, Send glowing"""
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); _status(d)
    d.rectangle((0, 130, W, 300), fill=(247, 247, 250)); text(d, (540, 215), "Forward message", 52, INK, True, "mm")
    text(d, (80, 360), "To:", 46, GREY, False, "la")
    typed = "7726"[: int(round(4 * clamp(p * 2)))]
    rr(d, (190, 345, 1000, 425), 20, fill=(240, 244, 255)); text(d, (220, 385), typed, 58, INK, True, "lm")
    text(d, (80, 470), "Free  ·  reports scam texts to your network", 32, GREY, False, "la")
    y = _bubble(d, 560, MSGS[3], "in")
    g = clamp((p - 0.5) * 2)
    rr(d, (680, 1180, 1000, 1290), 55, fill=(52, 140, 255) if not sent else GREEN)
    text(d, (840, 1235), "SENT ✓" if sent else "Send", 50, (255, 255, 255), True, "mm")
    if g > 0 and not sent:
        im = im.convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((660, 1160, 1020, 1310), 70, outline=(255, 214, 10, int(255 * g)), width=12)
        im.alpha_composite(ov); im = im.convert("RGB")
    return im


TW, TH = 1600, 1200
def tablet(scroll=0.0, glow=0.0):
    """Jess's old tablet, still signed in: her messages with Mumsie (the details the scammer is copying)"""
    im = Image.new("RGB", (TW, TH), (250, 250, 252)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 520, TH), fill=(240, 240, 244)); text(d, (40, 50), "Messages", 54, INK, True, "la")
    rows = [("Mumsie " + HEART, "Course love x"), ("You", "where are uuu"), ("Tasha", "lol"), ("Dentist", "Reminder: Tue 9:40")]
    for i, (nm, last) in enumerate(rows):
        y = 150 + i * 150
        if i == 0: d.rectangle((0, y - 10, 520, y + 130), fill=(52, 140, 255))
        c = (255, 255, 255) if i == 0 else INK
        d.ellipse((30, y + 15, 120, y + 105), fill=(200, 120, 160) if i == 0 else (190, 190, 200))
        text(d, (145, y + 25), nm, 40, c, True, "la"); text(d, (145, y + 80), last, 32, c if i == 0 else GREY, False, "la")
    d.rectangle((520, 0, TW, 120), fill=(247, 247, 250)); text(d, (1060, 60), "Mumsie " + HEART, 46, INK, True, "mm")
    convo = [("in", "Did you get to the Christmas market love?"), ("out", "Yes!! Phone got nicked AGAIN ☹ still shaking"),
             ("in", "Oh Jess. Not again! x"), ("out", "Love you Mumsie x"), ("in", "Course love x")]
    sub = Image.new("RGB", (TW - 520, 1600), (250, 250, 252)); sd = ImageDraw.Draw(sub)
    y = 40
    for side, s in convo:
        lines = _wrap(sd, s, 40, 640); f = font(40, False); tw = max(sd.textlength(l, font=f) for l in lines)
        bh = 52 * len(lines) + 36; bw = tw + 56
        x0 = 40 if side == "in" else (TW - 520) - 40 - bw
        sd.rounded_rectangle((x0, y, x0 + bw, y + bh), 30, fill=BUBBLE_IN if side == "in" else BUBBLE_OUT)
        for i, l in enumerate(lines): sd.text((x0 + 28, y + 18 + i * 52), l, font=f, fill=INK if side == "in" else (255, 255, 255))
        if glow > 0 and ("market" in s or "Mumsie" in s):
            sd.rounded_rectangle((x0 - 10, y - 10, x0 + bw + 10, y + bh + 10), 36, outline=(255, 214, 10), width=8)
        y += bh + 30
    off = int(140 * clamp(scroll))
    im.paste(sub.crop((0, off, TW - 520, off + TH - 120)), (520, 120))
    return im


def counter(amount="£0", state="white", alpha=1.0, pop=0.0):
    """top-third overlay: £ ASKED and the running total. state: white, red (£1,250), grey (after CANCELLED)"""
    CW, CH = 1080, 300
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (150, 20, 930, 280), 50, fill=(12, 12, 18, int(205 * alpha)))
    col = {"white": (255, 255, 255), "red": (255, 70, 70), "grey": (140, 140, 150)}[state]
    text(d, (540, 72), "£ ASKED", 40, col + (int(255 * alpha),), True, "mm")
    d.text((540, 185), amount, font=font(int(118 * (1 + 0.12 * pop)), True), fill=col + (int(255 * alpha),), anchor="mm")
    if state == "grey":
        d.line((230, 190, 850, 175), fill=(235, 50, 60, int(255 * alpha)), width=12)
    return im


def label(s, alpha=1.0):
    """one pop-up label (3 words-ish), 64 px, white on a dark pill"""
    f = font(60, True); tmp = ImageDraw.Draw(Image.new("RGB", (10, 10))); w_ = int(tmp.textlength(s, font=f))
    im = Image.new("RGBA", (w_ + 100, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, w_ + 100, 130), 60, fill=(20, 20, 26, int(215 * alpha)))
    d.text((50, 65), s, font=f, fill=(255, 255, 255, int(255 * alpha)), anchor="lm")
    return im


if __name__ == "__main__":   # preview sheet
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "p5_ui_preview.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shots = [chat(1, who="burner", typing=0.6), chat(1), chat(3), chat(4, highlight=None), bank_send(0.6), bank_send(0.99, True),
             bank_send(0.99, True, 1.0), video_call("calling", 2), video_call("declined"), chat(5), forward_7726(0.8)]
    sheet = Image.new("RGB", (270 * 6, 480 * 2 + 20 + 300 + 200), (30, 30, 30))
    for i, s in enumerate(shots): sheet.paste(s.resize((270, 480)), ((i % 6) * 270, (i // 6) * 480))
    sheet.paste(tablet(0.5, 1.0).resize((400, 300)), (0, 980))
    c = counter("£1,250", "red"); sheet.paste(c.resize((432, 120)), (420, 980), c.resize((432, 120)))
    c = counter("£1,250", "grey"); sheet.paste(c.resize((432, 120)), (420, 1110), c.resize((432, 120)))
    lb = label("Only Jess calls her: Mumsie " + HEART); sheet.paste(lb.resize((lb.width // 2, lb.height // 2)), (880, 1000), lb.resize((lb.width // 2, lb.height // 2)))
    sheet.save(out); print(out)
