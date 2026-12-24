# EP24 QC log: Your energy bill, then vs now

## Pass 1: 24 stills (one per beat) plus voice timing
Found:
- Voice ran 71.9 s, over the 70 s limit.
- Characters cut by the frame edge in several shots.
- The hipster beard covered the whole face.
- The hob boom and the minister were off-frame.
- Nan's radiator and calendar were off-frame.
- Captions sat over the meter, the TV map and the wide-shot tags.
- The bar tag was cut off.

Fixed:
- Pauses capped at 0.12 s, spoken forms shortened, tempo 1.06 on lines 3/4/7/9/12. Now 68.72 s.
- Home layout params added (calPos, thermoPos, radX, meterOn).
- Re-framed cameras and positions in every shot listed above.
- Beard resized.

## Pass 2: stills after the fixes
Found:
- The 2022 boom was invisible once graded to B&W.
- The TV news flames read as blue cones.
- The +£443 tag was clipped at the right edge.
- The train was off-frame.
- Calendar edges were cut.
- A caption overlapped the J27 tag.
- Voice pitch check (pyin): line 8 was flat at 5.3 semitones; the rest were 8 to 20.

Fixed:
- Colour 🔥 "BOOM!" overlay drawn outside the grade.
- 3 colour flame overlays on the news map.
- Left-side tag for +£443.
- Train moved onto the worktop.
- Wide camera tilted.
- calPos, minister and Alfie nudged.
- OFF sign lowered.
- Line 8 recast as take 3, "Whoa! ... DOUBLE": now 17.0 semitones.

## Pass 3: final MP4 measured
- Length 68.73 s (target 62 to 70): PASS
- Integrated loudness -13.9 LUFS (target -14 ±0.5): PASS
- True peak -1.2 dBFS (target ≤ -1): PASS
- Black frames 0 (blackdetect d=0.03, pix_th=0.08): PASS
- Sound sync: 39 cues, worst offset 0.0 ms: PASS
- Frames: 2062 video frames at 30 fps; AAC 192k.
- Time travel:
  - Rewinds start 0.1 s before "2019" and "2022" and last 0.75 s at 3x reverse.
  - B&W hold through lines 3 to 5.
  - Hipster 2019 and lockdown 2022 looks.
  - FF back to colour on Alfie's "now" line.
  - Captions stay in colour and readable.
  - Checked in stills at 10.1, 13, 17, 22 and 25.1 s: PASS
- Spot sheet at 1.5/10.1/13/17/22/25.1/34/40/47/52/58/66 s: no edge cuts and no caption over key text.
- tsc clean.

## Still open (minor, not blocking)
- Nan's blanket reads as a blob at phone size.
- The FF OSD sits near the £3,549 tag for about 0.3 s.
- Mate's close-up (shot K) is very large in frame.
- The Flame component in ep24.tsx is unused (replaced by the Fire overlays).

## v2: PRICE CAP label fix
- Cause: the flat label plane sat inside the dome's curve (sphere radius 0.141 m at label height vs plane z 0.137), so the crown poked through the middle of the text: "PRI◆CAP".
- Fix: the label is now a curved sphere patch (r 0.164) wrapped just outside the crown.
- Checked in stills at 12.5 s (2019), 18.5 s (2022) and 35 s (wide shot): reads "PRICE CAP" in full.
- v2 measured: 68.73 s, -13.9 LUFS, true peak -1.2 dBFS, 0 black frames, 2062 frames: PASS. Cover rebuilt with the fixed cap.
