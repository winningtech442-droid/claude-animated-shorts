# EP23 QC log

## Pass 1: stills (placeholder timing, then the real voice), 24 Dec 2026
Found:
- Every camera far too tight (~1.3 m of frame width): characters, tower labels and the rate chart cut by the frame edge.
- Towers ~4 m tall (0.085 m per percentage point), running out of the top of the frame.
- "PLAY ▶ 2016" stamp overlapping "◀◀ REWIND" during the 2023 rewind (the stamp followed remapped scene time).
- Canvas labels (£1,415, YOU / RENT, slice labels) drawn in a serif fallback: Inter 900 wasn't loaded.
- £1,415 label's subline clipped; ENERGY letter clipped and sitting under the caption; rate-chart footnote over the year labels.
- Right-hand props (payslips, rent letter) mirrored and then upside down: the right-hand rig is scaled -1.
- 2016 old look (flat cap, moustache, big glasses) too small to read in the wide.
- Voice: 69.6 s (at the 70 s limit); gaps > 0.4 s inside lines 10 and 18; whisper heard "Ret jumped" on line 8.
Fixed:
- Re-framed all 15 shots by distance (frame width 2-3.4 m); towers 0.05 m/pt; pay/rent towers moved inside frame.
- Stamp uses real time (ctx.rt); hidden during rewinds.
- Episode loads Inter 700/900 and holds the render until loaded: all labels sans.
- Shorter sublines, text auto-fit on letters and slips, double-faced slips, right-hand props wrapped in scale [1,-1,1].
- 2016 shot ends with a push to Alfie + savings jar: old look reads at phone size.
- Pauses tightened (67.74 s voice, 67.89 s video); retakes of lines 8, 10, 18. Line 18 gap gone.
Open:
- Line 10 keeps a 0.48 s beat after "And today?" (deliberate question beat; 0.08 s over the rule).
- Mate's raised payslip in `share` is partly cut at the top right.

## Pass 2: final MP4
(see below)
