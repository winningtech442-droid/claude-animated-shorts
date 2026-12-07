# Handoff: Phoneverse next episode (updated 7 Dec 2026)

## Rules from the user (always)
- Phoneverse (Winning.tech) only. Windsor account `_0005vy95vBj_snX55LhnsK5lP7SXG5Wkx9M`. Never pull What If Britain data. Phoneverse is not in Metricool.
- Be brutal. Keep them updated on demand and supply niches. They decide, I recommend.
- They follow on a phone: send renders and sheets with SendUserFile, keep chat short.
- Every video gets a description and hashtags in chat, every time (caption line 1 word for word, fictional disclaimer, settings paths, sources, follow ask, share ask; 4 hashtags; pinned comment; cover; time).
- Every video is over 60 s (Creator Rewards). Simple, relatable dialect. One bleeped swear at most.
- Opening rule (v8): something big moves in frames 1 to 12 and the camera moves too. No shot holds still more than 1 s in the first 5 s. A parked phone on a table fails.
- Standalone discovery videos: "You" is the page's brand. Jess, Mum, Biscuit are series characters, so use new Rocketbox characters.
- Push only to the branch the session reminder names (7 Dec: `ccr-fa4d33f0-tffq3l`). No PRs unless asked. No model names in commits. Commit trailers per the session reminder.

## State
- Q4 plan doc (Claude Docs): `d48cd4bc-3688-4f47-96dc-b55303fb6def`, tab node `0b2a0de5-1472`. Calendar, script template and the v8 opening rule are in it. 19 Dec is now the car park QR sticker scam (line 1: "That QR code on the parking machine isn't from the council."). Facts to open at source first: Hartlepool Council 25 Mar 2026 warning, Citizens Advice 2.5 million figure, Action Fraud's current name.
- Done: The Menu Trick (5 Dec). Script in `drafts/phoneverse-menu-trick/`, build in `phoneverse_3d_studio/render/menu_scene.py`, `compose_menu.py`, `menu_ui.py`. Posting pack: `phoneverse_3d_studio/docs/posting_pack_menu_trick.md`. Final MP4 `phoneverse_3d_studio/final/menu_trick.mp4` is gitignored.
- Run the `phoneverse-daily-intel` skill BEFORE any script or render, every production day. The user caught it being skipped on 7 Dec.
- In progress 7 Dec: The Ten Minutes (e-bike snatch, fake "found" text, Lost Mode / bank / network / report). Script and audio in `drafts/phoneverse-ten-minutes/audio/` (`make_audio.py`, `sfx_tm.py`), build `render/tm_scene.py`, `compose_tm.py`, `tm_ui.py`. 62.0 s. Post 19:30, no "Part" in the caption.
- In progress 7 Dec: Never a Parcel (posts 8 Dec, 19:30). Frame 1 = her front door banging open, dutch angle, label THERE WAS NEVER A PARCEL; she runs out, skids, the phone tumbles at the lens in slow motion, empty street. Audio `drafts/phoneverse-never-a-parcel/audio/` (`make_audio.py`, `sfx_parcel.py`), build `render/parcel_scene.py`, `compose_parcel.py`, `parcel_ui.py`. 63.5 s. Texter = Male_Adult_05 facial (added to setup_studio.sh). Render: `--frames 0 1600 --samples 12` into build/parcel (resumable), then `compose_parcel.py --frames 0 1600` and `--encode 0 <F_END>`.
- Intel 7 Dec: the v8 snatch open held 62% at 3 s (Menu Trick) vs 30-31% before. Thief-side stories win; settings-only fix lists lose four in five viewers by 3 s.
- The snatch cold open (street, run-by thief, slow motion, freeze, red X, smash cut) is reusable code in menu_scene.py (`snatch_frame`, `eff`) and compose_menu.py (`fake_out`).

## Pipeline gotchas
- Blender 5.0.1 bpy, Cycles CPU, 540x960 at 12 samples (inserts at 4), upscaled to 1080x1920 in compose. About 11 s per frame with one job; a 62 s video (about 1,500 frames) takes about 4.6 h, so plan for two or three 2 h relaunches.
- Always `PYTHONHASHSEED=0`. Set `HF_HUB_DISABLE_XET=1` for model downloads.
- Render jobs must be launched as `run_in_background` Bash tasks whose foreground command is the python call itself (timeout 7200000). `nohup ... &` jobs die when the turn ends. Relaunch resumable ranges (`--frames a b`, existing frames are skipped).
- Text on screens: no emoji in PIL (they render as boxes); draw icons.
- Audio: Kokoro for British voices, Chatterbox for emotional lines (Whisper picks the best take), visemes.py for lip sync, sfx_menu.py mixes to -14 LUFS with a -2.5 dB limiter. Audio venv is system python3 for sfx; `.venv` for Blender.
- `tools/qc.py` is series-specific; QC by hand with ffmpeg (length, loudness, frames at phone size).
- vidIQ is out of credits. Windsor trial plan has no `force_refresh`.

## Posting-time test
Alternates 12:30 and 18:30 UK until 17 Dec. From 18 Dec every post goes at the winning slot. Account: 20 followers.

## Next
Finish Never a Parcel's render, compose, QC, deliver with the caption pack. Then carry on with the calendar in the Q4 plan doc.
