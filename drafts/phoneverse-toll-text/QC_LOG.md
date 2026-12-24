# QC log: Toll Road Text (EP1)

## Pass 1: test stills (6 samples, one per shot) and the audio
Found:
- `card`, `lic`, `bank`, `got`: black frames (mean luma 0-3). The camera sat along the screen normal, inside the holder's head.
- `crowd`: Mom cut by the right edge of the frame; the car filled half the frame.
- `tap`, `real`, `del`, `share`: over-the-shoulder phones too small to read at 360 px.
- Whisper: L14 had a stray "A"; L15 read as "77726"; L17 started with "Ugh"; L24 said "miss package".
- Captions: 3-word chunks, and chunks ending on "a" or "in" ("or there's a", "complaints in").
Fixed:
- `c_hands` moved off the screen normal, to the side at 0.23-0.27 m. All four shots now read: luma 93-126.
- `crowd` camera re-aimed with a 22 mm lens. All three people are in frame; the car is cut back to the lower-left corner (a boxy car the user said to leave alone).
- The four small over-the-shoulder shots are now phone close-ups.
- Re-performed L14, L17 and L24 (take 2). L15 was spoken as "seven, seven, two, six"; whisper now reads "7726". Whisper check on all 24 lines: intelligible. Total voice 64.51 s, no gap between lines over 0.12 s, no line sped up (1.00x).
- New chunker: no caption chunk ends on a filler word.
Open:
- Eight chunks are 3 words, where two short function words lead into a content word ("in your card", "for a road", "to your mom"). Splitting them would end a chunk on a filler word, which is the harder rule, so they stay.
- Centred captions cover the sender line of the phone texts in the close-ups. The message body stays visible.
- No automated test for a flat line. Every line was performed at exaggeration 0.75-1.2. A listen is still needed.

## Pass 2: the final MP4 (toll_text_v1.mp4, full render at 16 samples)
Measured:
- Length 64.58 s (video) and 64.61 s (audio). The gap is under one frame.
- Loudness -13.8 LUFS integrated, true peak -1.2 dBTP.
- Blackdetect found 0 black spans. The darkest frame has mean luma 76.8, frame by frame across all 1550; no frame is under 25.
- SFX: 47 cues, worst offset 0 ms.
- Opening: the rush shot (a dolly onto You, buzzing) moves from frame 1, then cuts at 1.35 s to a close-up of the text that pushes in. No hold of 1 s or more in the first 5 s.
Show audit (one frame at the midpoint of each line, as a 6x2 sheet at 270 px): each line's nouns and actions are on screen. Chips are in the band, the counter sits below it at y 620-830 and stays clear of the caption, and captions are centred.
Found:
- L24 `nextwide`: the camera framed You from the chest down, so her head was cropped for the whole 1.7 s end shot.
Fixed:
- `c_next` pulled back (from 2.1 m to 2.6 m) and re-aimed higher. You (head to toe), the phone, the package and the TOLL ROAD gantry are all in frame. Re-rendered frames 1518-1558 and re-composed with --redo.
Accepted (logged, not fixed):
- In L14, L21 and L22 the phone faces away from camera, so its grey back shows. That's how a held phone looks in those shots; the screen content is carried by the close-ups either side.
- The centred caption still covers the sender line or form header in some close-ups (L01, L03, L04, L13). The fact the line is about stays visible every time.

## Pass 3: the end shot again
Found:
- After the pass 2 fix, the "NEXT: THE MISSED PACKAGE TEXT" chip covered You's face in `nextwide`.
Fixed:
- `c_next` aim moved (lerp 0.33 toward the package, +0.1 m) so her head sits between the chip band and the centre caption. The package and gantry stay in frame. Re-rendered 1518-1558, re-composed with --redo, and re-measured.
