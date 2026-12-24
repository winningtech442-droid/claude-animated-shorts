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

## Pass 2: final MP4 (v1 mux)
Measured on drafts/wib-ep23/wib_ep23_rent_vs_pay_v1.mp4:
- Length 67.89 s (target 62-70): pass
- Loudness -13.7 LUFS integrated, true peak -1.2 dBFS (target -14 ±0.5, TP <= -1): pass
- blackdetect (d 0.1, pix 0.1): 0 events: pass
- Sync: 65 cues, worst offset 0.0 ms: pass
- Time travel: rewind starts 0.10 s before "2016" (11.73) and "2023" (20.34), 0.8 s long; B&W holds 2016 -> today; FF on "today" (28.82) back to colour: pass
- Frame sheet, 20 line midpoints + 6 time-travel frames, checked against SHOW_AUDIT: every line shows what it says.

Found: at 27.8 s (alfie2023, "Two years in a row?!") the camera sat on the rent tower edge, so its % tags were cut off at the left of frame.
Fixed: shot moved 0.9 m right (camera + Alfie x 1.0 -> 1.9); tower now out of frame. Chunk 2 re-rendered, re-muxed.

## Pass 3: re-check after fix
Re-measured after re-mux (see numbers in commit): length, loudness, black frames unchanged; 27.8 s frame clean.

Still open (accepted):
- Line 10 has a 0.48 s gap mid-line after "today?" (reads as a beat, not a glitch).
- Wide shots keep the characters small; tower data reads, faces don't.
- Premise is a 4-year claim: over 10 years pay (+52%) still beat rent (+46%). Script never claims otherwise; post copy says so.
