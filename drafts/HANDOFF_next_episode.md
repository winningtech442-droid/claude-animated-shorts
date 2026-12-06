# Handoff: Phoneverse next episode (written 6 Dec 2026)

## Rules from the user (always)
- Phoneverse (Winning.tech) only. Windsor account `_0005vy95vBj_snX55LhnsK5lP7SXG5Wkx9M`. Never pull What If Britain data. Phoneverse is not in Metricool.
- Be brutal. Keep them updated on demand and supply niches. They decide, I recommend.
- They follow on a phone: send renders and sheets with SendUserFile, keep chat short.
- Every video gets a description and hashtags in chat, every time (caption line 1 word for word, fictional disclaimer, settings paths, sources, follow ask, share ask; 4 hashtags; pinned comment; cover; time).
- Every video is over 60 s (Creator Rewards). Simple, relatable dialect. One bleeped swear at most.
- Opening rule (v8): something big moves in frames 1 to 12 and the camera moves too. No shot holds still more than 1 s in the first 5 s. A parked phone on a table fails.
- Standalone discovery videos: "You" is the page's brand. Jess, Mum, Biscuit are series characters, so use new Rocketbox characters.
- Push only to branch `ccr-2199333f-ldki1k`. No PRs unless asked. No model names in commits. Commit trailers per the session reminder.

## State
- Q4 plan doc (Claude Docs): `d48cd4bc-3688-4f47-96dc-b55303fb6def`, tab node `0b2a0de5-1472`. Calendar, script template and the v8 opening rule are in it. 19 Dec is now the car park QR sticker scam (line 1: "That QR code on the parking machine isn't from the council."). Facts to open at source first: Hartlepool Council 25 Mar 2026 warning, Citizens Advice 2.5 million figure, Action Fraud's current name.
- Done: The Menu Trick (5 Dec). Script in `drafts/phoneverse-menu-trick/`, build in `phoneverse_3d_studio/render/menu_scene.py`, `compose_menu.py`, `menu_ui.py`. Posting pack: `phoneverse_3d_studio/docs/posting_pack_menu_trick.md`. Final MP4 `phoneverse_3d_studio/final/menu_trick.mp4` is gitignored.
- The snatch cold open (street, run-by thief, slow motion, freeze, red X, smash cut) is reusable code in menu_scene.py (`snatch_frame`, `eff`) and compose_menu.py (`fake_out`).

## Pipeline gotchas
- Blender 5.0.1 bpy, Cycles CPU, 540x960 at 16 samples, upscaled to 1080x1920 in compose. About 26 to 40 s per frame with two jobs running; a full 65 s video takes roughly 4 h.
- Always `PYTHONHASHSEED=0`. Set `HF_HUB_DISABLE_XET=1` for model downloads.
- Render jobs must be launched as `run_in_background` Bash tasks whose foreground command is the python call itself (timeout 7200000). `nohup ... &` jobs die when the turn ends. Relaunch resumable ranges (`--frames a b`, existing frames are skipped).
- Audio: Kokoro for British voices, Chatterbox for emotional lines (Whisper picks the best take), visemes.py for lip sync, sfx_menu.py mixes to -14 LUFS with a -2.5 dB limiter. Audio venv is system python3 for sfx; `.venv` for Blender.
- `tools/qc.py` is series-specific; QC by hand with ffmpeg (length, loudness, frames at phone size).
- vidIQ is out of credits. Windsor trial plan has no `force_refresh`.

## Posting-time test
Alternates 12:30 and 18:30 UK until 17 Dec. From 18 Dec every post goes at the winning slot. Account: 20 followers.

## Next
Pick the next episode from the calendar (confirm what is next after 5 Dec and 6 Dec), write the script with the v8 opening, get the user's approval, then voice and render.
