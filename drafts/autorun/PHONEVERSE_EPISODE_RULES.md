Make ONE Phoneverse episode from start to finish: the episode named in this session's first message (EP = 1, 2, 3, 4 or 5; its topic is in section 3). There are no approval stops; the user has approved everything in advance. Other sessions are making the other episodes at the same time, so work only in your own folders: `drafts/phoneverse-<slug>/`, `render/<slug>_*.py`, and `build/<slug>*`.

## 0. Set up first (fresh container)
- Permissions: the user granted every permission for this whole run. Never stop to ask, never wait for approval, and never end your turn with a question. If one approach is blocked, take the next-best one, note it in QC_LOG.md, and keep going until the episode is shipped. (`.claude/settings.json` pre-allows the tools.)
- Repo: winningtech442-droid/claude-animated-shorts. The latest work is on branch `claude/sharp-ritchie-5744u1`, not the default branch. First run `git fetch origin claude/sharp-ritchie-5744u1 && git merge --no-edit FETCH_HEAD` on this session's own branch. Commit and push to the branch this session's instructions name. Never open a PR. Never put model names in commits.
- `bash phoneverse_3d_studio/tools/setup_studio.sh` (Blender bpy venv, Chatterbox venv, Rocketbox characters). Use `HF_HUB_DISABLE_XET=1` for anything from Hugging Face.
- `ln -sfn "$PWD/phoneverse_3d_studio/.venv_cb" /root/cb-venv && uv pip install --python phoneverse_3d_studio/.venv_cb/bin/python pyloudnorm pocketsphinx`
- In `what-if-britain/`: run `npm ci`. Only `tools/cast_voice.py` is needed from there; it is the voice tool.
- If a host is blocked, use read_documentation (environment.network) and carry on with what works.

## 1. Read before building
- The reference build is `phoneverse_3d_studio/render/qr_scene4.py`, `qr_ui2.py`, `compose_qr4.py` and `fit_vo4.py`. Copy its pipeline; don't invent a new one.
- Rules and pitfalls: `drafts/HANDOFF_next_episode.md` and `phoneverse_3d_studio/BUILD_BRIEF.md`.
- Posting-pack format: `drafts/phoneverse-qr-parking/POST.md`.
- If they're installed, use these skills: faceless-shorts-script, faceless-shorts-studio-standards, faceless-shorts-qc, phoneverse-daily-intel.

## 2. House rules (never break)
- **Look:** Blender 3D, Rocketbox characters, real sets. Phone UI and QR codes appear only on phone screens. Any QR code drawn is fake and can't be scanned.
- **Cast:** the main character is "You": Female_Adult_01, the lady in the pink dress. Other people are new Rocketbox characters.
- **Voice:** the narrator is Puck (US). Use Chatterbox cloning `what-if-britain/voices/puck.wav`, with exaggeration 0.7–1.2. Write lines with exclamations and excitement; the user rejected flat delivery. If a line sounds monotone in the whisper check, perform it again with higher exaggeration.
- **Captions:** centred on screen, 1–2 words at a time, each appearing as it is spoken. A chunk never ends on a filler word, and long words shrink to fit the screen.
- **Length:** every video runs 61–68 s. Loudness -14 LUFS, true peak no higher than -1 dB. No black or dark frames.
- **Script style:**
  - flowing sentences joined with and/but/so
  - plain explanation, casual tone, concrete stakes
  - a funny personal ending
  - simple global English, no slang
  - line 1 is the hook
  - end with "share with your mom / like and follow me", then a tease for the next episode
- **Opening:** something big moves in frames 1–12, and the camera moves too. No shot holds still for more than 1 s in the first 5 s.
- **Show everything mentioned (the user's top complaint):** every object, person, action and scenario named in a line is visible on screen while that line plays. Before rendering, write `drafts/<ep>/SHOW_AUDIT.md`: one row per line, listing every noun, action and scenario in it and the shot or overlay that shows it. Any row without a match is a blocker.
- **Facts:** every claim must be true and sourced from a primary source (FTC, FBI IC3, police, banks). Open the source page in this session with Firecrawl. Never copy claims from other creators. If a fact can't be sourced, change the line.
- **Music and fonts:** no ripped or copyrighted music. Use `music_pluck.py` or the studio's synth beds.
- **Weak spots the user said to leave alone:** the boxy car, arm blur, the striped polo.

## 2c. Already fixed on QR Parking v2: don't regress
- The voice was flat. Now it's Chatterbox Puck at exaggeration 0.7–1.2, with exclamations; each line is fitted to its slot at no more than 1.25x.
- Every mentioned thing had to be shown: the thief holding the bank card, a 10-second stopwatch on "ten seconds", Mom liking and following on her own phone, the scammers' Christmas party set, a card lost in snow for "last year", a toll gantry, an account draining to $0.
- Compose silently reused old frames. Always pass `--redo`, or clear `build/<slug>_comp`.
- A stopwatch overlapped a chip. Keep overlays below the chip band (y > 600 on 1080x1920) and away from the caption at the centre.
- The 🤦 emoji lingered into the next shot. Emoji pops end at their shot cut.
- A camera inside geometry gave dark frames. Check mean luma on every test still.
- Set dressing was hidden behind the subject (the tree). Place set pieces relative to the camera's view direction, then verify on the still.
- Captions: "$12" and "reportfraud.ftc.gov" show in display form; long words shrink to fit; no chunk ends on a filler word.
- The cover is a raw render frame (no burned caption) plus a 2-line hook bar.

## 3. Episodes (US audience)
In order:
1. **Toll road text that empties accounts.** The QR Parking video promised this one. Sources: FTC and FBI IC3 alerts on unpaid-toll smishing.
2. **"Missed package" delivery text.** Sources: USPS and FTC smishing guidance.
3. **The Marketplace seller who asks for a "verification code"** (Google Voice takeover). Source: FTC.
4. **"Your bank's fraud team" call that asks you to move money to a "safe account".** Source: FTC bank impersonation guidance.
5. **"Pay with gift cards" holiday scam.** Source: FTC, "only scammers ask for gift cards".

Each episode teases the next one on this list at its end (EP5 teases "Next: the fake charity text"). If your topic's facts can't be sourced, keep the theme, change the angle, and say why. Don't take another session's topic.

## 4. Pipeline per episode
1. **Script:** 22–26 lines. Save `drafts/phoneverse-<slug>/SCRIPT.md` and `audio/voice.txt` (puck rows, with `{display|spoken}` tokens for numbers and URLs).
2. **Voice:** run `cast_voice.py`.
3. **Whisper check:** every line is intelligible and the total is 61–68 s. Re-perform any failing line.
4. **SHOW_AUDIT.md:** fix every gap.
5. **Scene and UI:** write `<slug>_scene.py` and `<slug>_ui.py`.
6. **Test render:** one still per shot (`--test --samples 6`). Tile the stills and look at the sheet (see the QC loop below).
7. **Full render:** 540x960, 16 samples, in the background with `--frames`. It's resumable, so if it is killed at 2 h, restart the same command. Run one render at a time; there are only 4 CPUs.
8. **Compose:** captions, chips, SFX and mix, then encode. **Always pass `--redo`, or delete `build/<slug>_comp`, after changing anything.** Otherwise old composited frames are silently reused; this happened before.
9. **QC loop, then ship.**

## 5. QC loop (run it after the test stills, then again on the final MP4; up to 3 fix passes per episode)
Find these flaws, fix them, and check again:
- **Measured checks:**
  - duration 61–68 s
  - loudness -14 ±0.5 LUFS, peak ≤ -1 dB
  - `blackdetect` count 0, and no frame darker than mean luma 25 (this catches cameras inside geometry)
  - audio and video the same length
  - every cue within 1 frame
- **Show audit:** every row has its object or scenario visible on a frame sampled at that line's midpoint. Check by looking at the frame, not by trusting the code.
- **Framing:**
  - characters cut by the edge of the frame
  - props too small to read at phone size (view the sheet at 360 px wide)
  - phone text too small
  - a prop scaled to 0 that still shows a disc
  - a set dressing that is hidden behind the subject
- **Overlays:**
  - a chip overlapping a stopwatch, emoji or caption
  - an emoji lingering into the next shot (more than 0.3 s past its line)
  - a caption overflowing the screen
  - a caption ending on a filler word
  - a caption showing the spoken form ("twelve dollars") where the display form ("$12") belongs
- **Voice:**
  - a flat line
  - a line sped up more than 1.25x
  - a gap of more than 0.35 s between lines
  - mispronounced numbers or URLs (check the whisper transcript)
- **Continuity:**
  - "You" always in the pink outfit
  - the same phone model
  - UI values that match the script (amounts, names, times)
- **Facts:** each number in the script matches the source you opened.

Log each pass in `drafts/<slug>/QC_LOG.md` as a list of what was found, what was fixed, and what is still open. After 3 passes, ship anyway and list the remaining flaws honestly.

## 6. Ship each episode
- Final file: `drafts/phoneverse-<slug>/<slug>_v1.mp4`.
- Cover: a raw render frame plus a 2-line hook, saved as `<slug>_cover.png`.
- `POST.md`, in the same format as `drafts/phoneverse-qr-parking/POST.md`:
  - caption line 1 word for word
  - fictional disclaimer
  - settings paths
  - sources
  - follow ask and share ask
  - 4 hashtags
  - pinned comment
  - cover
  - posting time in ET and UK
- Commit and push: scripts, JSON files, MP4, cover and POST.md. Large regenerable WAVs and build frames go in .gitignore.
- Send the MP4 and cover with SendUserFile, and paste the post package in chat. Keep chat short and brutal: what's good, what's still weak, and one line on current demand and supply in phone-scam content.
- Done.

Never post anything to social accounts. Never touch the What If Britain accounts or data. Push only to this session's branch.
