# EP4 Safe Account: QC log

## Pre-render
- Voice: 25 lines, whisper base.en clean (L09 retaken: "A. So once" -> clean). reportfraud.ftc.gov read correctly.
- Fit: speech 62.99 s, tempo x1.000, gaps 0.12 s, T_END 66.42 s (window 61-68).
- Test stills (6 samples, 33 shots): all mean luma > 25.
- Fixes: mirrored bank sign and laptop (scale.x -1); floating phone in danger/reverse; danger camera inside the head (dark); card-flip edge-on -> faces camera; neighbours cropped -> moved closer; opening frame 6 camera inside red car -> new dolly path. Opening lumas f0-36: 103-151.
- NB2 Female_Adult_08 has no facial rig -> Female_Adult_15.
- Mix: -14.1 LUFS integrated, true peak -1.9 dB, 47 cues synced (worst 0.0 ms).
- Rough comp f0-84: chips at the top band, centred captions readable. Some captions are 3 words ("and your money", "is in danger") because of the filler rule. A 2-word split would end a caption on a filler word, which is the harder rule, so they stay. The caption sits over the phone's status bar in the ring shot: minor, accepted.

## Render pass 1 (frames 0-648)
- FAIL: "reverse" shot start (f492-520) camera inside her head, luma 25-28, brown blur. c_phone 0.36->0.28 changed to 0.22->0.20. Test frames at 4 samples: luma 125, the screen fills the frame. The 65 reverse frames were deleted so they re-render.
- The hood is still a grey blob in the over-the-shoulder scammer shot (accepted weak spot).

## Render pass 2 (frames 649-1309)
- Luma scan, every 3rd frame: no frame < 45.
- Weak, accepted: phone at her ear clips into her cheek (callnow/truth), from the arm/IK weak spot. In mom_face we see the plain blue back of Mom's phone; the next shot (mom_phone) shows its screen.

## Render pass 3 + compose
- All 1596 frames rendered (3 background chunks; chunk 1 and 2 killed at the 2 h limit and resumed).

## QC pass 1 (safe_account_v1.mp4)
- Measured: 66.33 s video / 66.34 s audio, -14.2 LUFS, TP -1.9 dB, 0 black segments, min luma 80.7 (f831), 0 frames < 25. PASS.
- Midpoint sheet (one frame per line): every noun is on screen (caller ID, hacker, safe account, phone at ear + tell no one, scammer, faked caller ID, transfer + hard to reverse, gone, real bank, card back, number on the back, reportfraud.ftc.gov form, neighbours, Mom, shopping bags, piggy bank, gift-card tease).
- FAIL: the caption sits over the caller-ID name field on the laptop (L07 "He faked", L19 "name"). Fix: in the laptop shots (17.55-20.4 s, 47.48-48.58 s (same2; first pass wrongly used same1, the wide shot)) the caption drops to 74% of the height.
- FAIL (misleading): L16 chip "YOUR MONEY IS SAFE" promises something the real bank can't for someone already scammed. Changed to "THE REAL BANK".
- Accepted: the L01 caption crosses the phone's status bar; in the L22 Mom shot the phone's back is plain blue.
- Cover: frame 150 (YOUR BANK / Verified / 1-800-555-0199) + hook "YOUR BANK IS CALLING / IT'S NOT YOUR BANK".

## QC pass 2
- L07 fixed (caption below the fields). L19 still overlapped: the laptop close-up is same2, not same1. Window moved to 47.48-48.58 s.
## QC pass 3 (final)
- Measured: 66.33 s, -14.2 LUFS, TP -1.9 dB, 0 black, min luma 80.7. PASS.
- Laptop shots: captions are clear of the caller-ID fields; "THE REAL BANK" chip in place. SHIP.
