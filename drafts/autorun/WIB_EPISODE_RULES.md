Make ONE What If Britain episode from start to finish: the episode named in this session's first message (EP = 23, 24, 25, 26 or 27; its topic is in section 3). There are no approval stops; the user has approved everything in advance. Other sessions are making the other episodes at the same time, so touch only your own episode's files (plus one line each in Root.tsx and ORDER.txt).

## 0. Set up first (fresh container)
- Permissions: the user granted every permission for this whole run. Never stop to ask, never wait for approval, and never end your turn with a question. If one approach is blocked, take the next-best one, note it in QC_LOG.md, and keep going until the episode is shipped. (`.claude/settings.json` pre-allows the tools.)
- Repo: winningtech442-droid/claude-animated-shorts. The latest work is on branch `claude/sharp-ritchie-5744u1`, not the default branch. First run `git fetch origin claude/sharp-ritchie-5744u1 && git merge --no-edit FETCH_HEAD` on this session's own branch. Commit and push to the branch this session's instructions name. Never open a PR. Never put model names in commits.
- In `what-if-britain/`: run `npm ci`.
- For the voice: `bash phoneverse_3d_studio/tools/setup_studio.sh` (only the `.venv_cb` part is needed; it's fine if the rest also installs). Then:
  `ln -sfn "$PWD/phoneverse_3d_studio/.venv_cb" /root/cb-venv && uv pip install --python phoneverse_3d_studio/.venv_cb/bin/python pyloudnorm pocketsphinx`
- Use `HF_HUB_DISABLE_XET=1` for anything from Hugging Face. www.ons.gov.uk is blocked by the proxy, so read ONS pages through Firecrawl.

## 1. Read before building
- The reference episode is `what-if-britain/src/ep/ep22/ep22.tsx` (Remotion + three.js, kit3 `makeEpisode3`, `caps:'centre'`), along with:
  - `src/episodes/ep22/voice.txt`
  - `SCRIPT.md`
  - `audio/ep22_sound.py`
  - `drafts/wib-ep22/POST.md`
- Copy that pipeline: `tools/cast_voice.py`, `tools/stills.mjs` and `tools/render_chunks.sh`, then the sound script, then mux.
- Register each new composition in `Root.tsx`, and add the episode to `src/episodes/ORDER.txt`.
- If they're installed, use these skills: faceless-shorts-script, faceless-shorts-studio-standards, faceless-shorts-qc, wib-daily-intel.

## 2. House rules (never break)
- **Look:** 3D animated charts in a real 3D world: pub, street, homes. Numbers become physical objects (glasses, stacks, towers). Characters are Alfie, Nan, Mate and the guests, with new looks per episode as needed.
- **Voice:**
  - Only the narrator is American: Michael, using Chatterbox cloning `voices/michael.wav`.
  - Characters keep British voices.
  - Exaggeration 0.6–1.2, with exclamations and excitement; the user rejected flat delivery. If a line sounds monotone, perform it again with higher exaggeration.
- **Script style:**
  - flowing sentences joined with and/but/so
  - plain explanation, casual tone, concrete stakes
  - a funny personal ending
  - simple global English with no UK slang ("pint" isn't global; say "beer")
  - line 1 is the hook
  - near the end: "send this to your <person> … and tell them to follow me", a one-line punchline, then a tease for the next episode, and a last line that loops back to line 1
- **Captions:** centred on screen, 1–2 words at a time, each appearing as it is spoken.
- **Length:** each video runs 62–70 s. Loudness -14 LUFS, true peak no higher than -1 dB. No black frames.
- **Show everything mentioned (the user's top complaint):** every object, person, action and scenario named in a line is visible while that line plays. That includes people working, an empty wallet, money flowing, a flashback for "in my day", letters for rent and pay, and so on. Before rendering, write `src/episodes/<ep>/SHOW_AUDIT.md`: one row per line, listing every noun, action and scenario in it and the shot that shows it. Any row without a match is a blocker.
- **Facts:**
  - Every number must be true and come from a primary UK source (ONS, Ofgem, ORR, gov.uk, Bank of England). Open the source in this session.
  - Write `facts.md` with the URL, the figure, the date and the geography (UK vs England and Wales).
  - Chart labels must match the years in the sources.
  - If a number can't be sourced, change the line.
- **Music and fonts:** no ripped or copyrighted music. Use `music_pluck.py` (PLUCK_PROG=wib) or the studio's synth.

## 2b. The time-travel spice (new; required whenever a past year is said)
Every time a line takes us back in time ("back in 1997", "in 1993", "in my day", "when your nan was young"), do this. Keep it short and fun, not a long effect:
1. **Rewind (about 0.6–0.9 s), starting just before the year word:**
   - The picture plays BACKWARDS fast, like a VHS tape rewinding. Remap time so the last ~2 s of the shot run in reverse at about 3x.
   - Add the tape look: horizontal tracking lines rolling up, slight RGB split, a little jitter, and a "◀◀ REWIND" OSD in the corner in a VCR-style font.
   - Sound: a synthesized tape-rewind whirr plus a click at the end. Make it yourself with numpy or ffmpeg; nothing ripped.
2. **The past:**
   - From the year word until the line goes back to "today", that scene is black and white: grayscale with a light film grain, a soft vignette, and a faint flicker.
   - Chart objects and labels can keep their colour so the numbers still pop. Decide per shot, and keep it readable.
3. **Funny old versions of the characters while in the past:** a small, comic change suited to the era, not a new character. For example:
   - Alfie with a big moustache, a flat cap or bowl haircut, and big glasses
   - Nan younger, with a beehive
   - Dad with sideburns and wide lapels
   - Mate with a shell suit or curtains haircut for the 90s
   Add these as accessory props or look overrides in the Person/Look system; don't swap the rig.
4. **Back to today:** a quick fast-forward (▶▶ FF, about 0.4 s, colour snapping back) when the script returns to "today" or "now".
5. **Build it once and reuse it:** put it in a shared module (for example `src/ep/kit/timeTravel.tsx`) with a single call, such as `pastRanges: [[tStart, tEnd, 'rewind']]`.
   - If another session already pushed one, merge and reuse it; otherwise write your own inside your episode folder, so parallel sessions don't conflict.
   - Captions stay in colour and stay readable throughout.
   - Add "rewind plays, B&W holds, old look visible, FF back" as a row in the show audit and in the QC loop.

## 2c. Already fixed on EP22: don't regress
- Voices were flat. Now Chatterbox uses exaggeration 0.6–1.2, with exclamations; the narrator is Michael (US) from `voices/michael.wav`; characters stay British.
- Every mentioned thing had to be shown: worker with payslip, empty wallet, money pouring into the house, both friends, Dad's speech bubble, Follow pop, RENT vs PAY letters.
- The phone chart card was too small. It's now about 780 px wide, with 52 px values and 54 px titles.
- A glass scaled to 0 left an orange disc. Hide anything below 0.05 scale.
- A friend was cut by the frame edge, and the rent letters were cut off. Check every guest's x position against the camera width.
- Caption colour: map speaker `michael` to `narrator`. `lines.json` uses the key `i`.
- The cover needs a solid bar so the burned-in caption doesn't show through.
- Stated geography: house-price ratios are England and Wales; chart years must match the source release.

## 3. Episodes
In order:
- **EP23: Why your rent goes up faster than your pay.** EP22 promised this one. Sources: ONS Price Index of Private Rents, and ONS average weekly earnings.
- **EP24: Your energy bill, then vs now.** Source: Ofgem price cap history, with the typical household figure.
- **EP25: The train ticket that grew faster than wages.** Sources: ORR regulated fares index, and ONS earnings.
- **EP26: Shrinkflation: same price, smaller snack.** Use ONS shrinkflation analysis. Use generic snacks, never brands.
- **EP27: Council tax since 1993.** Source: gov.uk average Band D council tax statistics.

Each episode teases the next one on this list at its end (EP27 teases "Next: what a pound bought in your birth year"). If your topic can't be sourced, keep the theme, change the angle, and say why. Don't take another session's topic.

## 4. Pipeline per episode
1. **Script:** `SCRIPT.md` and `voice.txt`, with rows `speaker|exaggeration|cfg|pause|text` and `{display|spoken}` tokens for numbers and £.
2. **Voice:** `/root/cb-venv/bin/python tools/cast_voice.py src/episodes/<ep>/voice.txt out/<ep>vo`, then copy `vo.wav` into `src/episodes/<ep>/`. If the total runs over 70 s, tighten the pauses or the wording.
3. **Code:** `lines.json` uses the key `i`, not `line`. Cast the words.json fields with `as unknown as`. Map speaker `michael` to `narrator` for caption colours.
4. **SHOW_AUDIT.md:** fix every gap.
5. **Episode TSX:** build it, then `npx tsc --noEmit`.
6. **Stills:** `node tools/stills.mjs <dir> <ep> <one time per line>`. Tile them and look at the sheet (QC loop).
7. **Render:** `OUT=out/<ep> bash tools/render_chunks.sh <ep> <frames> 6`. Delete old chunks first.
8. **Sound and mux:** run the sound script, then mux to `drafts/wib-<ep>/wib_<ep>_<slug>_v1.mp4`.
9. **QC loop, then ship.**

## 5. QC loop (run it after the stills, then again on the final MP4; up to 3 fix passes per episode)
Find these flaws, fix them, and check again:
- **Measured checks:**
  - duration 62–70 s
  - loudness -14 ±0.5 LUFS, peak ≤ -1 dB
  - `blackdetect` count 0
  - the sound script reports sync worst offset ≤ 1 frame
- **Show audit:** for each line, take a frame at that line's midpoint and confirm every object and scenario in its row is on screen. Look at the frame; don't trust the code.
- **Framing:**
  - characters cut by the edge of the frame
  - chart labels or values hidden behind a character or a caption
  - a prop scaled near 0 that still shows a disc (hide it below 0.05)
  - phone or chart text too small at 360 px wide
  - a new guest too small or too far back to notice
- **Overlays:**
  - a speech bubble, share sheet or follow pop overlapping the caption
  - an emoji lingering into the next shot
  - a caption showing the spoken form where the display form belongs ("£4.77", not "four pounds seventy-seven")
- **Voice:**
  - a flat line
  - a British character who sounds American, or the narrator not American
  - a gap of more than 0.4 s
  - a mispronounced number
- **Facts and labels:**
  - chart years and values match `facts.md`
  - the geography is stated correctly
- **Words:** no UK slang in narration.
- **Time travel:** each past year said gets a rewind that starts within 0.15 s of the year word, B&W that holds through the past section, old looks that are visible and funny at 360 px, and an FF back to colour on "today". Captions stay readable, and chart numbers stay legible in B&W. The rewind never runs longer than 0.9 s.

Log each pass in `src/episodes/<ep>/QC_LOG.md` as a list of what was found, what was fixed, and what is still open. After 3 passes, ship anyway and list the remaining flaws honestly.

## 6. Ship each episode
- Cover: a frame with a solid 2-line hook bar that hides any caption, saved as `drafts/wib-<ep>/wib_<ep>_cover.png`.
- `POST.md`, in the format of `drafts/wib-ep22/POST.md`:
  - caption line 1 word for word
  - fictional disclaimer
  - the numbers
  - sources
  - follow ask and share ask
  - 4 hashtags
  - pinned comment
  - cover
  - posting time in UK time
- Commit and push the episode code, JSON files, `facts.md`, `SHOW_AUDIT.md`, `QC_LOG.md`, MP4, cover and POST.md. Large regenerable WAVs and chunks go in .gitignore.
- Send the MP4 and cover with SendUserFile, and paste the post package in chat. Keep chat short and brutal: what's good, what's still weak, and one line on current demand and supply in UK money-explainer content.
- Done. Merge conflicts in Root.tsx or ORDER.txt are expected later, when the 5 branches are combined; keep both sides' lines.

Never post anything to social accounts. Never touch the Phoneverse accounts or data. Push only to this session's branch.
