# QC_LOG: Phoneverse EP3 "The Code Sale"

## Pass 0: voice and test stills (low-res)
Found → fixed:
- VO 78 s (over 68): cut "Same couch, same buyer…" line, merged old L13/L14, trimmed L01/L05/L09/L10/L16/L19/L20/L21/L23; whole-voice atempo 1.1 (≤1.25, pitch kept) → 67.21 s.
- L05 take had stray vocal tails ("Oh!", "Watch!") and whisper misheard it → reworded "And he never, ever comes to pick up the couch!"; whisper now exact.
- L09 and L12 flat (pitch SD 4.0–4.2 st) → re-performed at exaggeration 1.1 / 1.0 → 5.4–5.7 st.
- Den camera lerp doubled the DX offset (camera at x=49, empty frame) → parenthesised; c_real fixed the same way.
- Grey sky visible through sets → ceilings + walls added to room, den and kitchen.
- Kitchen camera inside the plant → kitchen cast turned to face -y. FREE sign mirrored → rotation fixed. Bread maker blocked by Mom's arm → c_bread moved left. Rush showed You from behind → camera comes from the couch side.
- Listing row name/message overlapped in code_sale_ui.listing → spacing fixed.
Tools: cast_voice needed soundfile/pyloudnorm/pocketsphinx in system python (installed).

## Pass 1: test stills at 540x960, 6 samples (build/code_sale_sheet.jpg)
- 39 stills incl. frames 4/8/12; no traceback; no frame under luma 25.
- Opening: FOR SALE $150 sign sweeps across the lens in frames 4–8 while the camera rushes in; reads cleanly (the earlier doubled "FODR SALE" was the low-res motion smear, gone at 6 samples).
- SHOW_AUDIT re-checked against stills: all 23 lines show their nouns (SHOW_AUDIT.md updated to final 23-line numbering, SCRIPT.md too).
- Open/accepted: the fake buyer's hood is a plain low-poly cap (face unseen on purpose); L19 share sheet phone is small in frame; pink phone backs (blank) in rush/stop are the case, not a missing screen.
- Whisper: all 23 lines intelligible; "Google's steps" heard as "Google Steps" (minor, caption shows the right text). Lowest pitch SD L08 4.2 st (accepted: it's a setup line).

## Pass 1b: compose smoke test on the test stills (scratch dir)
Found → fixed:
- Chunker (copied from QR4) allowed 3 words and left 7 mid-line chunks ending on fillers ("your couch for", lone "It", "And with more", "so", "and report it", "at", "send this") → rewritten: 1-2 words, never ends on a connector (articles, prepositions, conjunctions, determiners, subject pronouns); never strands a phrase's last word; tiny strays rejoin ("and report it"). Result: 110 chunks, 0 filler endings. 29 are 3 words, each forced (X + connector + noun, e.g. "to your phone", "in your name"): logged exception, since splitting would end on a connector.
- All chunks fit: tightest margin 26 px ("Because that code", "at reportfraud.ftc.gov" shown in display form).
- 😩 pop triggered on the END of "it" = 0.05 s before the cut → now pops on "Nobody", clipped at the cut to the tease; moved to y=H/2+380 so it clears the centre caption even at overshoot.
- Mix: -13.9 LUFS integrated, true peak -1.5 dB, 42 SFX cues, worst offset 0 ms.
- Cover script added (raw frame + 2-line red hook bar "A BUYER WANTS YOUR CODE / DON'T READ IT").

## Pass 2: full render + compose
- Mid-render luma scan (frames 0-949, every 5th): frames 639-650 dark (luma 11-27, min 25). Cause: the `accounts` phone close-up on the fake buyer's phone opened before the phone was raised; the camera saw the unlit den wall for ~0.5 s.
  Fix: new `den2` shot (den wide, fake buyer + phone, covers "he") from L10 start-0.1 to L10+0.45, then the phone close-up. Frames 639-651 moved aside and re-rendered after the main pass.
- Rest of the 0-949 contact sheet OK: listing, chat, den, key, accounts list, real buyer.
- Re-rendered 639-651: luma now 88-96 (den wide); the accounts close-up opens at luma 58 with the phone already in frame.
- Frames 950-1614: every 3rd frame scanned, min luma 136. Contact sheet OK.
- Final MP4 (1080x1920, 24 fps): 67.21 s; -14.0 LUFS; true peak -1.3 dBTP; blackdetect 0. Audio was 0.09 s short of the video, so it was padded and remuxed and both streams are now 67.208 s. 42 SFX cues, worst offset 0 ms.
- Midpoints of all 23 lines checked against SHOW_AUDIT: every named noun is on screen, chips stay in the band, captions are centred. Lone "and"/"who" on two midpoint frames were mid-reveal of 3-word chunks (word-by-word build), not separate chunks. 109 chunks, none ending on a filler.
- Known weak spots, shipped: reclaim screen is low-contrast at phone size; mom half out of frame in the bread shot; 540 render upscaled to 1080 is a bit soft.
- Cover rebuilt from full-render frame 0198.
- VERDICT: ship.
