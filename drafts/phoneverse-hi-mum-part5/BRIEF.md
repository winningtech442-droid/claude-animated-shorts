# Phoneverse "Cheers, Biscuit" Part 5: hand-off brief

Written at the end of the Part 3 session (29 Nov 2026) so a fresh session can carry on with nothing lost.
Part 3 ("Free Upgrade", 74 s) is finished and delivered: `phoneverse_3d_studio/final/cheers_biscuit_part3.mp4`
(gitignored; regenerate with `render/compose_part3.py --encode 0 1784`).

**Part 4 already exists:** "Aeroplane Mode", made in a separate chat and rendering on branch `ccr-153d7de5-k0e2jn`.
Read its script before anything else:
`git fetch origin ccr-153d7de5-k0e2jn && git show FETCH_HEAD:drafts/phoneverse-cheers-biscuit-part4/SCRIPT.md`.
Part 5 must follow on from Part 4 and must not repeat it.

## Where we are
- The user approved **Part 5 = "Hi Mum, new number"**. Nothing else is decided yet.
- **Next step:** run the script questionnaire (skill `faceless-shorts-script`), **one question at a time, each with your
  recommended answer**, then write the full script. After that, the user makes line corrections, says "voice it", and
  later says "Approved". Only then animate (skill `faceless-shorts-studio-standards`, then QC with `faceless-shorts-qc`).
- First, set the studio up: `bash phoneverse_3d_studio/tools/setup_studio.sh`. The bpy venv, both voice venvs, ffmpeg and
  all Rocketbox characters and mocap clips are gitignored, so a fresh container has none of them. The script skips
  anything that already exists. The asset part was tested here. The venv part repeats the commands used in Parts 1-3,
  but under new venv names, so fix anything that fails.

## The user and how they work
- They follow on their **phone**, so show everything: send renders and contact sheets with SendUserFile, and keep chat replies short.
- They write casually and want casual replies. They choose; you recommend. They correct scripts line by line (exact wording).
- **Standing preferences:**
  - no dead space (keep visuals and audio moving);
  - lip sync on dialogue;
  - expressive voices;
  - **effects never louder than the voices**;
  - **repeated words are said twice: short, then dragged**;
  - **pet names ("babe") only between bonded characters** (Jess and You), never from callers or scammers.
- **"Keep me updated on current demand and supply niches."** In every major update, add a line on what's trending in UK
  scam and phone-safety short-form (demand), and how crowded each angle is (supply).
- Never repeat an earlier episode's scam or structure. The user caught a near-repeat in Part 3's first pitch.

## The series so far (each episode stands alone, with running callbacks)
| Part | Scam | Lesson | Shape and ending | Counter |
|---|---|---|---|---|
| 1 | Phone snatched on Oxford Street. Months later a fake "your phone's been found" text leads to a fake Apple login | The text is phishing. With your password they lift Activation Lock | Jess types You's password into the fake page. "JESS!" | — |
| 2 | Gang has the password. They use Find Devices on iCloud.com (no code needed) to erase her new phone | Change password, Remove Other Devices, sign out of browsers | Race against clicks. She wins and steals his line "Cheers, Biscuit." Threat text: "We know where Jess lives." Jess reveals her new password is **Biscuit124** | CLICKS TO ERASE 3→2→1, cracks |
| 3 | Fake network "free upgrade" call. Jess reads out a code, and it moves her number to his SIM (SIM swap) | Networks never ask you to read out a code. Ring your network from another phone using the official number, then your bank | Slow-motion mistake, then the fix. A "bank" rings and Jess hangs up to ring back: "Then they won't mind, will they?" | CODE READ OUT boxes, then NO SERVICE |
| 4 | **"Aeroplane Mode"** (separate chat). At a Christmas market at dusk, the hooded figure ("Biscuit") snatches both phones and switches Jess's to aeroplane mode from the lock screen. You's phone won't open, so it stays live | Turn off Control Centre on the lock screen (iPhone) and turn on Offline Device Lock (Android). Don't go round there yourself; ring the police | **You leads.** Her live dot leads to the den. Blue lights hit the window mid-line: "Cheers, Bisc–". Hard cut | LAST SEEN rows: JESS frozen grey, YOU ● LIVE |

**Already used, so don't reuse:**
- phishing links and password pages (1-2);
- reading out codes (3). The WhatsApp "send me the code" takeover was rejected for this reason;
- lock-screen settings and a physical snatch (4).

**Part 4 left the gang with police at the den door.** Part 5's premise has to account for that. For example:
- Biscuit is out on bail;
- someone else in the gang sends the texts;
- the texts come from phone data they'd already harvested.

Put the options to the user.

**Retention data from the Part 4 chat:** the channel's theft videos hold 52-58% at 3 s; scam explainers hold 18-43%.
"Hi Mum" is a scam, so it needs a very strong visual hook in the first 3 s. Raise this with the user early in the questionnaire.

**Callbacks the audience knows:**
- **"PART N" tag** for 2 s on the cold open.
- **"Oi, camera!"** Someone orders the camera and it dives through a phone, earpiece, screen or watch into the gang's **den**. It has happened four times and is the series' signature move. In Part 4 Jess said it for the first time.
- **The den:** hooded figure (Rocketbox Male_Adult_06, hood, gloves, headset), **face never shown**. He's called "Biscuit" from Part 4 on.
- **The flinch:** a cyclist in Part 3 and a kid on a scooter in Part 4. You clutches her phone after the Part 1 snatch.
- **"Cheers, Biscuit":** the catchphrase was cut off by blue lights at the end of Part 4.
- **Biscuit123/124:** Jess's predictable passwords. The payoff is pitched as the Biscuit124 email takeover, now a **Part 6** candidate.
- **No spoken "Part N+1" tease.** Instead, a pinned comment asks viewers what the gang should try on Jess next.

**Cast:**

| Character | Rocketbox model | Look | Kokoro voice |
|---|---|---|---|
| Jess | Female_Adult_15 | navy shirt | `bf_isabella` +0.5 |
| You | Female_Adult_01 | pink shirt | `bf_emma` |
| Hooded figure | Male_Adult_06 | — | `bm_fable`: real voice -3; "official" voice +2 semitones, faster, phone filter |

Big emotional lines use Chatterbox, cloned from the Kokoro refs.

## Part 5 pitch (as approved, for the questionnaire to shape)
- **Premise:** the gang texts **Jess's mum**: "Hi Mum, lost my phone again, this is my new number. Can you pay this bill
  for me?" After Parts 1-4 it's completely believable, because Jess really does keep losing phones and numbers. Mum is
  about to pay, and Jess and You have to stop her in time.
- **Lesson:** never pay a "new number" without a voice check. Ring the old number, or ask something only they'd know,
  such as a **family code word**. Report scam texts by forwarding them to **7726**.
- **What's new:** no link, no password, no code, no snatch. It's a money scam aimed at someone else. New character (**Mum**: pick
  an older-looking Rocketbox model from the preview PNGs at
  `raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/Adults/<Name>/<Name>.png`, then add it
  with `RBX_EXTRA="<Name>:facial" bash .../setup_studio.sh rbx`). New main set (Mum's kitchen), plus the den. At most two locations.
- **Ideas to put to the user, not decided:**
  - Counter idea: "£ SENT" or a payment progress bar that freezes.
  - Ending idea: the code word catches the scammer.
  - Ending idea: Mum turns out to be scam-savvy and Jess is the one who learns.

## Demand and supply (checked 29 Nov 2026)
- **Vodafone press release:**
  - Brits are more likely to open scam messages at Christmas.
  - "Hi Mum/Hi Dad" texts are among the most reported scams.
  - Spam reports peak around **1 December**.
  - vodafone.co.uk/newscentre/press-release/brits-more-likely-to-open-scam-messages-at-christmas/
- **Which? scam alerts:** "Hi mum" text doing the rounds again (13 Oct), with the "very upset, need to talk, WhatsApp this
  number" version. which.co.uk/news/article/the-latest-scam-alerts-from-which-aBRLy2b02WkC
- **Supply:** plenty of bank and network warnings, almost no story-driven animated shorts on it. That's the gap.
- **Timing:** aim to post in early or mid December, while Christmas money requests are common.
- **Unverified:** a Facebook post claimed SIM swaps were up 400%, but the original data wasn't found. Keep it out of captions.

## Pipeline (copy Part 3's files as templates; Part 4's `render/part4_scene.py` on its branch is the newest)
**Audio**, in `drafts/phoneverse-cheers-biscuit-part3/audio/`:
- `make_audio.py`: Kokoro lines, stems, mix and timeline.json. Run it in `.venv_kokoro`.
- `chatterbox_lines.py`: 4 takes per big line; Whisper picks the best. Run it in `.venv_cb`.
- `check_lines.py`: Whisper check on every line.
- `visemes.py`: lip sync. Writes visemes.json and words.json.
- `sfx_part3.py`.

**3D**, in `phoneverse_3d_studio/render/`:
- `rig.py`: characters, IK, faces and visemes. Set `PV_EP` to the episode's `audio/out`.
- `part3_scene.py`: sets, choreography, a shot list driving the camera, phone screens via `part3_ui.py`. Run as `--frames A B --threads 2 --out build/p4`.
- `compose_part3.py`: captions, counter and overlays. Upscales 540×960 to 1080×1920 and encodes with `--encode 0 N --name final/x.mp4`.

**QC:** `phoneverse_3d_studio/tools/qc.py`, `tools/phone_size_sheet.py`.

**Render settings:**
- Blender 5.0.1 as a Python module, Cycles CPU, 540×960, 16 samples, AgX Punchy.
- Each frame is set up twice: `set_frame(t); set_cam(t); set_frame(t, cam.location); set_cam(t)`.
- Always `PYTHONHASHSEED=0`.
- 4 cores means 2 jobs × 2 threads at about 27-32 s a frame each. 74 s of video took about 8-9 hours of rendering.

## Hard-won gotchas (check these before the full render)
- Render jobs skip existing PNGs but still call `set_frame`, which keeps pose smoothing (rig.PREV) continuous. Start a fix job
  ~10 frames early. A head's look-at needs ~15 frames to settle, so split jobs at shot cuts, never mid-shot.
  Frame-diff each join (an outlier against its neighbours means a jump).
- Compose skips frames already in the output folder. Delete stale outputs whenever raw frames or overlays change.
- Container restarts kill `nohup` jobs; relaunch them. Background Bash waiters need `timeout` up to 7200000 or they die at 30 min.
- Problems QC caught in Part 3, so look for them:
  - **cameras starting inside a body** at a shot's first frames (black frames). Aim the camera at where a prop ends up, not where it is;
  - **an arm crossing the lens** when a hand reaches toward the head in an over-the-shoulder shot;
  - **overlays over eyes:** frame by head-top and chin, not head centre;
  - **close-ups sitting under TikTok's top bar;**
  - **a static camera held over 2 s:** add a slow push.
- **Framing:**

  | Element | Where it sits |
  |---|---|
  | Faces | 30-60% of frame height |
  | Counter | about 17-26% |
  | Captions | 70% |
  | Top 9% | keep clear (app UI) |
  | Bottom 20% | no key action |

- **Mix:** -14 ±1 LUFS integrated, true peak ≤ -1 dBTP after AAC, loudness range ≥ 3 LU. Measure it on the final mp4 with ebur128.
- **Commits:** commit and push as you go. Final mp4s are gitignored, so send them with SendUserFile.

## Questionnaire decisions (this session, 29 Nov)
| # | Question | Decision |
|---|---|---|
| 1 | Premise | "Biscuit's out on bail, and he's still got Jess's contacts. First stop: Mum." (He took Jess's phone in Part 4, so he has Mum's number. It's personal.) |
| 2 | Main character | **Mum leads.** Not a passive victim: proud, gossipy, "I know how phones work, Jessica." Jess and You are the race to stop her |
| 3 | Place | **Mum's kitchen** (bright, Christmassy: mince pies, cards on the fridge, phone propped on the kettle) + **the den** (Biscuit texting, ankle tag = bail gag). Jess and You burst into the kitchen mid-scene with presents. Twist: Jess really did get a new number after Part 4 |
| 4 | Hottest angle | **"The text knows things."** Biscuit has Jess's real phone (Part 4), so the texts use real details (Mum's nickname, the market, "lost my phone AGAIN"). "Ring the old number" FAILS because Jess really changed numbers, so the real fix is a voice or video call to the new number, or a family code word, then forward to 7726. Sources: thetakeback.co.uk/scam-alerts, whatconsumer.co.uk/top-scams-2026. Keep the ~£3k average loss off screen (single source) |
| 5 | Counter | **£ ASKED** in the top third, rising with each text (£85 phone bill → £340 "deposit" → £1,250 "urgent, Mum"), plus a banking-app **SEND** bar under Mum's thumb that **freezes at 99%**. £ sign in frame one for the hook |
| 6 | Ending | **Mum saves herself.** Bar at 99%, she video-calls the "new number", Biscuit declines ("camera's broken mum x"), she cancels. Jess and You burst in too late. Mum: "Code word, Jessica." Jess: "…we've got a *code word*?" Hard cut. Comment bait: does YOUR family have one? Keep the video call under 3 s (Part 3 already ended on a call-back check) |
| 7 | Series | PART 5 tag; **Mum says "Oi, camera!"** (dive through the "Jessica 💕" text bubble into the den); ankle tag beeps and blinks; "Cheers, Bisc–" cut off by his own tag (running gag); You flinches at the kettle clicking off; Part 6 seed: Jess "Ooh, can it be *Biscuit*?" / Mum + You "NO." (first cut if long); no spoken tease, pinned comment "What should Biscuit try on Jess next?" |
| — | Script decisions | Locked-phone hole: **Jess's old iPad, still syncing** (burner phone for texting). Mum = **Female_Adult_02**. L03 gets a "Only Jess calls her: Mumsie 💕" pop-up label |
