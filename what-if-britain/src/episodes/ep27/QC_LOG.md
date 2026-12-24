# EP27 QC log

## Pass 1 (stills at every line midpoint + rewind/FF moments)
Found: opener tower and tag cropped; tags (£568, £47) sitting on the centred caption; 1993 shot too tight (Grandad and the tower off-frame); £568 tower cut at the left edge in the 4.2× shot; year bars hidden behind the garden wall and 1993/2026 labels off-frame; teen Alfie and Mate off-frame in 2003; +£111 pin off-frame; BINS label and services props off-frame, street lamp too far away; Nan facing away at the post office; grudge close-up too tight (bill not visible).
Fixed: everything moved forward onto the pavement (z 1.0-1.4), cameras pulled back/widened, bars moved in front of the wall and compressed to fit the width, monthly tags raised above the caption band, own street lamp beside the bins, post-office camera moved to see Nan's face, grudge camera pulled back.

## Pass 2 (stills)
Found: £47 tag cut at the left; navy 568 tower still clipped at the start of the "today" shot; 2003 jump didn't read in B&W; BINS pin under the caption; post-office sign cut; cash and the old bill too small; "council tax bill" and "council tax started" not shown as words.
Fixed: £47 block moved next to Nan; "today" camera recentred and widened; red "+12.9%" pin drawn above the B&W film (stays in colour); BINS pin moved below the bins; second POST OFFICE sign; cash 2x, bill 2.4x; "COUNCIL TAX BILL" and "COUNCIL TAX STARTS · 1993" pins.

## Pass 3 (final MP4: frames pulled from the muxed file)
Measured: duration 62.86 s (62-70 ✓); loudness -13.8 LUFS integrated (✓ within ±0.5); true peak -1.4 dB (✓ ≤ -1); blackdetect 0 (✓); sound sync worst offset 0.50 frame (✓, all cues placed from word times).
Time travel: 1993 rewind starts 0.10 s before "1993", lasts 0.75 s, picture runs backwards at 3x with tracking lines, RGB fringe, jitter and ◀◀ REWIND; B&W with grain, vignette and flicker holds until "today"; young Nan's beehive and Grandad's moustache visible; ▶▶ FF 0.4 s back to colour. Same for 2003 (bucket hat + giant glasses on Alfie, curtains + shell suit on Mate) back on "this year". Captions stay in colour.
Found: £568 tower off-frame on "just £568"; the 568 tag clipped on the "today" shot; 1993 bar label clipped; two overlapping, cut-off post-office signs.
Fixed: 1993 camera holds wide until after "£568", navy tower moved in, bars shifted right, one sign kept in frame. Re-rendered and re-muxed; checks unchanged (62.86 s, -13.8 LUFS, -1.4 dB, 0 black).

## Still open (shipping anyway, as the rules say after 3 passes)
- On "just £568" the £568 tag is still half off the left edge (readable as "£568 1993" but tight).
- Mate's curtains haircut is hard to see in B&W against his dark skin and the dark shell suit; the bucket hat on Alfie carries the 2003 gag.
- The rewind replays the previous shot backwards, but those shots are fairly static, so the "backwards" reads mostly through the VHS overlay rather than the motion.
- In the bars shot (line 9), Alfie is mostly off the right edge; the line is about the bars, so it's acceptable.
- The voice wasn't re-listened by ear for flat lines; it was performed at exaggeration 0.7-1.2 and aligned automatically (pocketsphinx flagged 5 alignment grammar warnings, no misplaced words seen in the captions).
