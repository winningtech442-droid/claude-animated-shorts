# EP26 QC log

## Voice
- Take 1 ran 80.95 s: too long. Cut the "not crazy" line and trimmed lines 6, 7, 12, 13 and 16, bringing it to 69.36 s.
- Whisper check per line: line 9 was heard as "shrinkin' than grow it", so it was retaken (take=2), which came back clean. Line 11's "//" is a whisper artefact; the audio is clean.
- Largest gap between lines was 0.43 s, over the 0.4 s limit. Line 8's pause went to 0.08 s, bringing it to 0.37 s.

## Pass 1: stills at each line's midpoint
Findings:
- Alfie cut at the frame edge (alfie).
- Scale shot unreadable.
- Alfie-2015 never on screen.
- Label shot cut off.
- Aisle sign cut off.
- Mum cut at the edge.
- Tax letter text garbled.

Fixes:
- Re-aimed those cameras.
- Rebuilt `scale`: upright bar, SAME PRICE top-left, PER GRAM block top-right, keeper whistling.
- Rebuilt `label`: shelf at z 0.9, label at (0, 0.37, 1.13).
- Moved the cards to top 120 and the 2.6× card to top 1420.

## Pass 2: stills
Mostly good. Minor fixes:
- Alfie-2015 covered the BIGGER bin and the aisle sign. Moved him to x 0.66 / z 2.0 in bins and x 0.45 in aisle; sign to x -0.3.
- Label slightly cut. Camera z 2.75 → 2.42.
- Nan cut off. Camera shifted.
- "COUNCIL TA" clipped. Font cut to 62.

## Pass 3: final MP4
Measured:

| Check | Target | Result | |
|---|---|---|---|
| Length | 62-70 s | 69.56 s | PASS |
| Loudness | -14 LUFS | -14.0 LUFS | PASS |
| True peak | ≤ -1 dB | -1.4 dBTP (after remux) | PASS |
| Black frames | 0 | 0 (blackdetect) | PASS |
| SFX sync | 0 ms | worst offset 0.0 ms over 73 cues | PASS |
| Time travel | rewind before "2015" | rewind audio at 20.2 s, 0.15 s before "2015" (20.35 s); 0.8 s long | PASS |
| | B&W through the past | holds lines 6-11 | PASS |
| | FF on "today" | FF at 39.47 s, on "today" (39.52 s) | PASS |
| | Old look visible | Alfie-2015 visible in checker / bins / aisle | PASS |

Frame sheet (19 frames) findings:
- BLOCKER: the shelf label read "SAME PRICI" because the text overflowed its texture. Fixed (font 96 → 74, 54 → 46, strike line re-centred). Chunks c3 and c4 were re-rendered and remuxed; the fix was checked on stills at 41.0 s and 45.5 s.
- Everything else matches SHOW_AUDIT.md.

Open flaws, not fixed (pass limit reached):
- The bar in Alfie's hand is half-hidden in `shop`.
- Mum's build is close to Alfie's.
- Biscuit and crisp bag read small at phone size.
- The `tax` shot is thin: an empty room and a small letter.
- The US narrator says "mum" like "mom".
- The data is 2015-2017: ONS has no newer shrinkflation count. The post says the years.
