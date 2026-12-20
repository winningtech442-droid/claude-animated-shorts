# Builds qr_parking_storyboard.jpg from storyboard/frames (3 columns, readable on a phone).
import os, textwrap
from PIL import Image, ImageDraw, ImageFont
I = '/usr/share/fonts/opentype/inter/'
B = I + ('Inter-Black.otf' if os.path.exists(I + 'Inter-Black.otf') else 'Inter-ExtraBold.otf')
def f(w, s): return ImageFont.truetype({'b': B, 'r': I + 'Inter-Regular.otf', 's': I + 'Inter-SemiBold.otf'}[w], s)
S = [('0–3 s', '"You scanned a QR code to pay for parking."', 'Camera already rushing in on a meter at night. QR dead centre.', 'QR square grows into a phone screen.'),
     ('3–6 s', '"It said payment successful."', 'Green tick lands, then cracks. Soft chime, then a crack sound.', 'The cracked tick slides away; a ticket slides up.'),
     ('6–10 s', '"Then a ticket showed up anyway. The city never got a cent."', 'Ticket slides up over the phone. $65, paid to city $0.00.', 'Ticket flips into the meter shot.'),
     ('10–16 s', '"That code wasn\'t the city\'s. It was a sticker, slapped over the real one."', 'Slow pull back. A gloved hand peels the sticker; the real Zone plate shows.', 'The peeled sticker flips toward the lens.'),
     ('16–21 s', '"But wait. Stop. Don\'t delete your parking app."', 'Red X slams on with a hit. Meter dims. Slow push in.', 'The X opens; camera dives to the sticker edge.'),
     ('21–29 s', '"Here\'s the 10-second check. Run your thumb over the code. A sticker has an edge."', 'Thumb glides across; the raised edge glows yellow. Mid-video + Follow pill pops.', 'The QR turns into the phone camera view.'),
     ('29–38 s', '"Before you tap, read the link. If it isn\'t the city\'s site or official app, close it."', 'Phone scans; the link preview drops in with the fake address in yellow.', 'The fake page fills the phone.'),
     ('38–46 s', '"Never type your card into a page a sticker sent you to."', 'Card slides toward the form and bounces off a red lock.', 'The card flips into the bank call screen.'),
     ('46–56 s', '"Already paid? Call your bank tonight. Then tell the city, and report it at reportfraud.ftc.gov."', 'Call screen; green REPORTED stamp lands.', 'Stamp shrinks into the logo.'),
     ('56–66 s', '"Don\'t send this to your mom. Actually… do. Follow for one phone trap a day."', 'End card: logo, + Follow tap, share ask, next-episode tease. Camera dead still.', 'End.')]
CW, TH, cols, pad, textH, hdr = 420, 747, 3, 36, 430, 330
rows = (len(S) + cols - 1) // cols; Wd = cols * CW + (cols + 1) * pad
im = Image.new('RGB', (Wd, hdr + rows * (TH + textH + pad) + 500), (11, 11, 16)); d = ImageDraw.Draw(im)
d.text((pad, 40), 'Phoneverse · QR parking sticker', font=f('b', 58), fill='white')
d.text((pad, 118), 'Storyboard v1 · 66 s · 9:16 · one American male narrator · about 2.5 words/sec', font=f('s', 30), fill=(185, 185, 195))
d.text((pad, 162), 'Version B stills (our changes: hands in frame, house captions, CTAs).', font=f('r', 28), fill=(185, 185, 195))
d.text((pad, 200), 'Version A (skill as written) = the same shots with no hands, slower voice, no mid-video Follow pill.', font=f('r', 28), fill=(185, 185, 195))
d.text((pad, hdr - 50), 'Blue = voiceover   Yellow = what moves   Green = how it becomes the next shot', font=f('s', 26), fill=(140, 140, 150))
for i, (t, vo, mv, tr) in enumerate(S):
    c, r = i % cols, i // cols; x = pad + c * (CW + pad); y = hdr + r * (TH + textH + pad)
    im.paste(Image.open(f'storyboard/frames/shot{i + 1:02d}.png').resize((CW, TH), Image.LANCZOS), (x, y))
    d.ellipse((x + 14, y + 14, x + 80, y + 80), fill='white'); d.text((x + 47, y + 47), str(i + 1), font=f('b', 34), fill='black', anchor='mm')
    yy = y + TH + 14; d.text((x, yy), t, font=f('s', 26), fill=(125, 125, 135)); yy += 40
    for txt, col, fn in ((vo, (139, 165, 253), f('s', 27)), (mv, (245, 208, 78), f('r', 25)), ('→ ' + tr, (31, 227, 154), f('r', 25))):
        for ln in textwrap.wrap(txt, 30): d.text((x, yy), ln, font=fn, fill=col); yy += 34
        yy += 10
yb = hdr + rows * (TH + textH + pad) + 10
notes = ['US + UK version (alternative): swap the line in shot 9 for "In the UK,', 'councils say they don\'t use QR codes on machines. Report it to Report Fraud."', '',
         'Facts: FTC consumer alert (Dec 2023) on stickers over parking-meter QR codes;', 'San Antonio and Austin police warnings (2022); BBC, 21 May 2026 (Cheltenham,',
         'Swindon councils); Dorset Council warning.', '', 'The QR pattern drawn here is fake on purpose: nothing can be scanned from it.']
for n in notes: d.text((pad, yb), n, font=f('r', 28), fill=(185, 185, 195)); yb += 42
im.crop((0, 0, Wd, yb + 30)).save('qr_parking_storyboard.jpg', quality=88)
