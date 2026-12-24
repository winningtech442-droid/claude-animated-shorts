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
