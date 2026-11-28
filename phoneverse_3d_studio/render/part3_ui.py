"""part3_ui.py: the phone and laptop screens for "Cheers, Biscuit" Part 3, "Free Upgrade" (PIL). Same rules as Parts 1-2:
props only, generic look, no logos, no real network, bank or brand names. Phone screens are 1080x1920 portrait; laptop
screens are 1600x1000; posters are 800x1100. Animated screens take progress values in 0..1."""
import math
from PIL import Image, ImageDraw, ImageFilter
from pvui import font, rr, text, clamp, ease, INK, BLUE, GREEN, RED, YELLOW
from biscuit_ui import _lock, _grad, CLOCK, W, H

LW, LH = 1600, 1000
CODE = "482913"


def _bars(d, bars, dark=True, nosvc=False):
    """status bar: clock, signal bars (0..4) or 'No Service', battery"""
    c = (255, 255, 255) if dark else INK
    text(d, (72, 128), CLOCK, 40, c, True, "la")
    if nosvc:
        text(d, (880, 128), "No Service", 40, RED, True, "ra")
    else:
        for i in range(4):
            h = 12 + i * 9; x = 760 + i * 22
            d.rectangle((x, 166 - h, x + 14, 166), fill=c if i < bars else (c[0] // 3, c[1] // 3, c[2] // 3))
    rr(d, (900, 134, 980, 166), 8, outline=c, width=4); rr(d, (906, 140, 960, 160), 4, fill=c)


def _call_bg():
    return _grad((30, 34, 48), (60, 72, 96))


def _call_buttons(d, speaker=False):
    labels = ("mute", "keypad", "speaker")
    for i, lab in enumerate(labels):
        cx = 250 + i * 290; cy = 1240
        on = lab == "speaker" and speaker
        d.ellipse((cx - 100, cy - 100, cx + 100, cy + 100), fill=(255, 255, 255) if on else (80, 88, 110))
        text(d, (cx, cy + 150), lab, 36, (230, 232, 240), False, "mm")
        if lab == "speaker":   # a little speaker glyph
            g = INK if on else (255, 255, 255)
            d.polygon([(cx - 40, cy - 18), (cx - 14, cy - 18), (cx + 16, cy - 44), (cx + 16, cy + 44), (cx - 14, cy + 18), (cx - 40, cy + 18)], fill=g)
        elif lab == "keypad":
            for r_ in range(3):
                for c_ in range(3):
                    x_, y_ = cx - 40 + c_ * 40, cy - 40 + r_ * 40; d.ellipse((x_ - 9, y_ - 9, x_ + 9, y_ + 9), fill=(255, 255, 255))
        else:   # a microphone glyph
            d.rounded_rectangle((cx - 18, cy - 46, cx + 18, cy + 10), 18, fill=(255, 255, 255))
            d.arc((cx - 34, cy - 22, cx + 34, cy + 30), 0, 180, fill=(255, 255, 255), width=7)
            d.line((cx, cy + 30, cx, cy + 46), fill=(255, 255, 255), width=7)
    d.ellipse((540 - 105, 1560 - 105, 540 + 105, 1560 + 105), fill=RED)
    text(d, (540, 1560), "✆", 90, (255, 255, 255), True, "mm")


def call_screen(secs=0, speaker=False, name="Network Offers", sub="mobile", bars=4):
    """Jess's in-call screen: the 'network' on the line, the call timer"""
    im, d = _call_bg(); _bars(d, bars)
    d.ellipse((540 - 130, 330 - 130, 540 + 130, 330 + 130), fill=(110, 120, 150)); text(d, (540, 330), name[0], 130, (255, 255, 255), True, "mm")
    text(d, (540, 560), name, 70, (255, 255, 255), True, "mm"); text(d, (540, 645), sub, 40, (190, 196, 210), False, "mm")
    text(d, (540, 720), f"{int(secs) // 60:02d}:{int(secs) % 60:02d}", 46, (210, 215, 225), False, "mm")
    _call_buttons(d, speaker)
    return im


def code_text(p=1.0, read=0, never=0.0, secs=40):
    """the code text drops over the call screen: 'Your security code is 482 913. Never share this code.'
    read = digits Jess has read out (each turns yellow); never = the 'Never share' line glowing (0..1)"""
    im = call_screen(secs, speaker=True); s = ease(clamp(p))
    y0 = int(-420 + s * 640)                       # slides down from the top
    box = (40, y0, 1040, y0 + 470)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((box[0], box[1] + 18, box[2], box[3] + 18), 50, fill=(0, 0, 0, 140))
    im = Image.alpha_composite(im.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(20))).convert("RGB"); d = ImageDraw.Draw(im)
    rr(d, box, 50, fill=(248, 248, 252))
    rr(d, (box[0] + 36, box[1] + 36, box[0] + 126, box[1] + 126), 24, fill=GREEN); text(d, (box[0] + 81, box[1] + 81), "✉", 56, (255, 255, 255), True, "mm")
    text(d, (box[0] + 156, box[1] + 56), "Messages", 42, INK, True, "lm"); text(d, (box[2] - 40, box[1] + 56), "now", 34, (120, 120, 130), False, "rm")
    text(d, (box[0] + 40, box[1] + 175), "Your security code is", 46, INK, False, "lm")
    x = box[0] + 40; y = box[1] + 255
    for i, ch in enumerate(CODE):
        if i == 3:
            x += 34
        w_ = 70
        if i < read:
            rr(d, (x - 6, y - 52, x + w_ - 4, y + 46), 14, fill=YELLOW)
        text(d, (x + w_ / 2 - 5, y), ch, 92, INK, True, "mm"); x += w_
    nv = clamp(never)
    if nv > 0:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.rounded_rectangle((box[0] + 20, box[1] + 330, box[2] - 20, box[1] + 440), 30, fill=(255, 70, 60, int(120 * nv)))
        im = Image.alpha_composite(im.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(14))).convert("RGB"); d = ImageDraw.Draw(im)
    text(d, (box[0] + 40, box[1] + 362), "Never share this code.", 44, RED if nv > 0 else INK, True, "lm")
    text(d, (box[0] + 40, box[1] + 416), "We will never ask you for it.", 38, (90, 90, 100), False, "lm")
    return im


def no_service(drain=1.0, big=1.0):
    """the call has ended; her signal bars drain one by one, then 'No Service'"""
    im, d = _call_bg()
    bars = max(0, 4 - int(round(4 * clamp(drain))))
    _bars(d, bars, nosvc=drain >= 1.0)
    text(d, (540, 560), "Call ended", 64, (210, 215, 225), True, "mm")
    if drain >= 1.0:
        k = ease(clamp(big)); cx, cy = 540, 1000
        col = (int(255 * k + 60 * (1 - k)), int(80 * k + 72 * (1 - k)), int(80 * k + 96 * (1 - k)))
        for i in range(4):   # a signal icon with a slash through it
            h = 70 + i * 55; x = cx - 150 + i * 80; d.rounded_rectangle((x, cy + 120 - h, x + 50, cy + 120), 10, fill=(120, 126, 145))
        d.line((cx - 200, cy + 150, cx + 200, cy - 150), fill=col, width=26)
        text(d, (540, 1300), "No Service", 96, col, True, "mm")
        text(d, (540, 1410), "SIM not available", 44, (190, 196, 210), False, "mm")
    return im


def bars_back(n=4):
    """her number is hers again: bars return on the lock screen"""
    im, d = _lock(); _bars(d, n)
    return im


def incoming(pulse=0.0, name="Your Bank?"):
    """an incoming call: 'Your Bank?' (is it real? we never find out)"""
    im, d = _grad((24, 60, 54), (40, 120, 100)); _bars(d, 4)
    text(d, (540, 470), name, 84, (255, 255, 255), True, "mm"); text(d, (540, 570), "mobile", 44, (210, 235, 228), False, "mm")
    r = 120 + 50 * pulse
    for cx, colr, glyph in ((270, RED, "✆"), (810, GREEN, "✆")):
        if colr == GREEN:
            d.ellipse((cx - r, 1500 - r, cx + r, 1500 + r), outline=(120, 230, 160), width=6)
        d.ellipse((cx - 110, 1500 - 110, cx + 110, 1500 + 110), fill=colr); text(d, (cx, 1500), glyph, 90, (255, 255, 255), True, "mm")
    text(d, (270, 1680), "Decline", 40, (255, 255, 255), False, "mm"); text(d, (810, 1680), "Accept", 40, (255, 255, 255), False, "mm")
    return im


def hung_up():
    """she has hung up on the 'bank'"""
    im, d = _grad((24, 60, 54), (40, 120, 100)); _bars(d, 4)
    text(d, (540, 470), "Your Bank?", 84, (255, 255, 255), True, "mm"); text(d, (540, 600), "Call ended", 54, (210, 235, 228), True, "mm")
    return im


# ------------------------------------------------------------------ You's phone (Jess borrows it)
def network_site(tap=0.0):
    """a generic mobile network's help page: lost SIM / fraud, call us"""
    im = Image.new("RGB", (W, H), (248, 248, 252)); d = ImageDraw.Draw(im); _bars(d, 4, dark=False)
    rr(d, (60, 190, 1020, 270), 40, fill=(232, 232, 238)); text(d, (110, 230), "your network · help", 38, (90, 90, 100), False, "lm")
    rr(d, (0, 300, W, 480), 0, fill=(70, 40, 160)); text(d, (90, 390), "Help & support", 72, (255, 255, 255), True, "lm")
    text(d, (90, 600), "Lost your number", 62, INK, True, "lm"); text(d, (90, 680), "or think it's fraud?", 62, INK, True, "lm")
    text(d, (90, 790), "Call our fraud team, 24/7.", 46, (90, 90, 100), False, "lm")
    b = (70, 900, 1010, 1060)
    if tap > 0:
        rr(d, (b[0] - 12, b[1] - 12, b[2] + 12, b[3] + 12), 90, outline=(255, 200, 80), width=12)
    rr(d, b, 80, fill=(200, 30, 40) if tap > 0 else RED); text(d, (540, 980), "Call fraud team", 56, (255, 255, 255), True, "mm")
    for i, lab in enumerate(("Block my SIM", "Report a scam call", "Track a repair")):
        y = 1140 + i * 150; rr(d, (70, y, 1010, y + 120), 30, fill=(255, 255, 255)); text(d, (120, y + 60), lab, 44, INK, False, "lm")
    return im


def dialing(secs=0, name="Fraud team"):
    return call_screen(secs, False, name, "your network")


# ------------------------------------------------------------------ his laptop and his phone
def _lap(title=None):
    im = Image.new("RGB", (LW, LH), (24, 24, 30)); d = ImageDraw.Draw(im)
    rr(d, (0, 0, LW, 64), 0, fill=(40, 40, 48)); rr(d, (200, 14, 1400, 50), 18, fill=(60, 60, 70))
    text(d, (240, 32), "account · sim replacement", 26, (170, 170, 180), False, "lm")
    if title:
        text(d, (LW / 2, 160), title, 60, (240, 240, 245), True, "mm")
    return im, d


def lap_swap(n=0, done=0.0, caret=True):
    """'Replace SIM': six boxes for the code the customer reads out; then 'SIM activated'"""
    im, d = _lap("Replace SIM")
    text(d, (LW / 2, 250), "Enter the code sent to the customer's phone", 34, (170, 170, 180), False, "mm")
    for i in range(6):
        x = 330 + i * 160; box = (x, 360, x + 130, 520)
        on = i < n
        rr(d, box, 22, fill=(48, 48, 58), outline=(90, 170, 255) if (i == n and caret and done <= 0) else (70, 70, 82), width=6)
        if on:
            text(d, (x + 65, 440), CODE[i], 96, (255, 255, 255), True, "mm")
    if done > 0:
        k = ease(clamp(done))
        rr(d, (450, 620, 1150, 760), 70, fill=(int(40 + 0 * k), int(150 + 40 * k), int(80 + 20 * k)))
        text(d, (LW / 2, 690), "✓  SIM activated", 56, (255, 255, 255), True, "mm")
        text(d, (LW / 2, 830), "Number moved to new SIM", 34, (170, 220, 180), False, "mm")
    else:
        rr(d, (450, 620, 1150, 760), 70, fill=(60, 60, 72)); text(d, (LW / 2, 690), "Activate", 56, (150, 150, 160), True, "mm")
    return im


def his_phone(state="off"):
    """his cheap phone on the desk: 'on' = Jess's number is live on it; 'dead' = No Service, SIM deactivated"""
    im, d = _grad((10, 10, 14), (30, 30, 40))
    if state == "off":
        return Image.new("RGB", (W, H), (4, 4, 6))
    if state == "on":
        _bars(d, 4)
        text(d, (540, 360), CLOCK, 180, (255, 255, 255), True, "mm")
        rr(d, (60, 700, 1020, 1000), 40, fill=(240, 240, 245))
        text(d, (110, 790), "SIM activated", 50, INK, True, "lm"); text(d, (110, 880), "07••• ••• 913", 54, INK, True, "lm")
        text(d, (980, 790), "now", 34, (120, 120, 130), False, "rm")
    else:
        _bars(d, 0, nosvc=True)
        text(d, (540, 360), CLOCK, 180, (255, 255, 255), True, "mm")
        rr(d, (60, 700, 1020, 1000), 40, fill=(70, 20, 24))
        text(d, (110, 790), "No Service", 54, (255, 255, 255), True, "lm"); text(d, (110, 880), "SIM deactivated", 46, (255, 200, 200), False, "lm")
    return im


# ------------------------------------------------------------------ Black Friday posters (shop windows)
def poster(kind=0):
    PW, PH = 800, 1100
    palettes = [((14, 14, 16), (255, 255, 255), RED), ((200, 20, 30), (255, 255, 255), (20, 20, 20)), ((14, 14, 16), YELLOW, (255, 255, 255))]
    bg, fg, ac = palettes[kind % 3]
    im = Image.new("RGB", (PW, PH), bg); d = ImageDraw.Draw(im)
    text(d, (PW / 2, 230), "BLACK", 190, fg, True, "mm"); text(d, (PW / 2, 420), "FRIDAY", 190, fg, True, "mm")
    rr(d, (60, 560, PW - 60, 820), 30, fill=ac)
    big = ["UP TO 70% OFF", "SALE NOW ON", "DEALS INSIDE"][kind % 3]
    text(d, (PW / 2, 690), big, 74, bg if ac != (20, 20, 20) else (255, 255, 255), True, "mm")
    text(d, (PW / 2, 950), "THIS WEEKEND ONLY", 56, fg, True, "mm")
    return im


if __name__ == "__main__":   # preview sheet
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "p3_ui_preview.png")
    shots = [call_screen(12), code_text(1.0, 2, 0.0), code_text(1.0, 3, 1.0), no_service(0.5), no_service(1.0, 1.0), incoming(0.5),
             network_site(1.0), his_phone("on"), his_phone("dead")]
    sheet = Image.new("RGB", (270 * len(shots), 480 + 330), (30, 30, 30))
    for i, s in enumerate(shots):
        sheet.paste(s.resize((270, 480)), (i * 270, 0))
    for i, s in enumerate((lap_swap(4), lap_swap(6, 1.0))):
        sheet.paste(s.resize((480, 300)), (i * 490, 500))
    for i in range(3):
        sheet.paste(poster(i).resize((220, 302)), (1000 + i * 230, 500))
    sheet.save(out); print(out)
