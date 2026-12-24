# QC_LOG: Phoneverse EP2 "The Missed Package Text"

## Pass 1: test stills (one per shot, 6 samples) + overlay test
Found:
- Over-the-shoulder shots (ots, scam, browser, share, type, cardhand) at lens 32-36: phone too small to read at phone size.
- type / cardhand: her left arm reached at the camera and hid the bank card; the phone showed its back.
- charges: camera placed along the scammer's phone normal = inside his head. Black frame (mean luma 0).
- van: the van filled the frame, mailbox and porch hidden.
- town: no neighbours visible ("all over town" not shown).
- Opening: the van never entered frame (camera passed its lane first); frame 3 camera inside the van (luma 5); frame 9 inside the mailbox.
- Caption chunker (QR4 copy) ended chunks on "he", "from", "at", "this".
- $1.99 hook tag in front of the phone in the ots shot.
Fixed:
- ots lens 46-52; type/cardhand moved to over-the-shoulder with the card held left of the phone (card + form both readable).
- charges: camera behind the hood, lens 52 (luma 103).
- van: camera from the lawn, van side with MAIL, mailbox in frame.
- town: low angle along the street: neighbour's porch, You's porch, a second neighbour on the sidewalk, phones in hand.
- Opening: van crosses frames 0-6 (MAIL readable), camera dollies then rushes after the van passes; mailbox moved off the camera path. Frames 0-16 all luma >= 114.
- New chunker: 1-2 words, 3-4 only to avoid a filler ending or to keep the URL whole; zero chunks end on a filler without line punctuation.
- Tag moved beside the phone, left.
Still open (accepted):
- Her right hand sits under the phone rather than gripping it in close phone shots (rig limit; "arm blur" class of weak spot).
- The scammer's hood reads as a dark beanie; striped polo left alone per the user.
- Neighbor shot: You is not visible behind him (the audit row only needs the neighbour tapping).

## Pass 2: show audit on the composited frames (25% and 75% of every line, L01-L23)
- Each of the 46 frames shows what the line says: tag + text (L01), form typed (L03-L04), the scammer at his phone (L04-L05), night charges at 23:58 (L06), the van (L08), the store app / typing the site / forward to 7726 (L11-L13), the report form with reportfraud.ftc.gov (L16), all over town (L17), neighbour tapping (L18), share to Mom (L20), the box on the porch (L21), the Marketplace code tease (L22), Save this (L23).
- Chips never collide with captions (chip y=470, caption centre); the facepalm emoji ends 0.1 s before L22.
- Nothing to fix. Weak: the L22 Marketplace screen is near-blank for its first second (fades in).

## Pass 3: measured, final encode package_v1.mp4
- Duration: video 66.38 s, audio 66.41 s (61-68 OK; streams within 0.04 s).
- Loudness: -14.0 LUFS integrated, true peak -1.7 dBFS, LRA 3.4 LU.
- blackdetect: 0 events. Per-frame mean luma: min 96.5, 0 of 1593 frames below 25.
- SFX sync: 46 cues, worst offset 0.0 ms.
- Opening: van with MAIL crosses frames 1-3, camera dollies forward through frame 12.
Verdict: ship.
