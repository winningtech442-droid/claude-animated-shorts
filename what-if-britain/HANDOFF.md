# Handoff for the next chat (written 6 Dec 2026, after EP26)

Read this first, then STUDIO-RULES.md, SERIES-WORLD-WANTS.md, LORE.md and claude/episode-archive.md.
Work on branch `ccr-390c752c-o9xpft`. No PR unless asked. Never post or schedule anything: the user posts.

## The user's standing preferences
- Brutal honesty. Keep them updated on current demand and supply niches.
- Two approvals per episode: the script, then a 10-20 s test render. Then the full episode for final approval.
- When delivering a video, ALWAYS paste the description, hashtags and pinned comment in the chat message (ready to
  copy), not only the post.md path.
- Keep their email and private details out of anything sent to outside services.

## Where things stand
- EP25 (Christmas Money Traps, Part 1): approved, ready to post (`out/ep25.mp4`, `src/episodes/ep25/post.md`).
- EP26 Golden Britain (What the World Wants, gold): full episode rendered (`out/ep26.mp4`, 61.6 s, -14.3 LUFS).
  Description and hashtags were given to the user. Final approval not given in words; the user moved on to EP27.
  Open offers: (1) a close-up insert so the crumb is visible, (2) a less "hands-up" holding pose. Before posting,
  gold must be £2,550-£3,030/oz or Nan's lines and the fact card need redoing.

## The kinetic test (EP26 onwards, until the user judges it)
- Alfie bounces the WHOLE episode: `bounce: 1` on every 'lead' actor (kit3 `Actor.bounce`, ~2.1 Hz, phased on episode
  time). The user asked for the bigger bounce (current values in kit3 `kinetic()`).
- Money shuffle: momentary, only on money/price beats (`Actor.shuffle: [[t0, t1]]`).
- Fidget: momentary bar/prop toss and catch (see `toss()` in src/ep/ep26/act2.tsx).
- Never the pelvic thrust (TikTok counts it as sexually suggestive: off For You).
- The user will judge EP26 against EP25. If it wins, keep the bounce for good. To isolate it, EP27 should change
  nothing else (log any other change in the archive as a confound).

## Next: EP27 (What the World Wants, Part 3)
- Topic per SERIES-WORLD-WANTS.md: electricity for AI data centres. "What if Britain had to choose between data
  centres and homes?" Wallet angle: power bills, grid costs. Target post ~7 Dec (already tight).
- Re-check live trend and supply/demand data first (wib-daily-intel skill), refresh facts within 2 days, write
  SCRIPT.md + facts.md, get approval 1.
- Lore: last beat was EP26's cliffhanger: Grandad's 1911 gold sovereign has Alfie's pin hand-engraved on the back
  ("on a coin older than Gran-"). Advance the pin/Grandad thread at least every 4 episodes.
- Reuse: kit3 (bounce, shuffle), `Person` hand 'two', audio/ep26_sound.py as the sound template, tools/render_chunks.sh
  (delete out/chunks/c*.mp4 first or it reuses old chunks), tools/finish.sh, tools/stills.mjs + tools/sheet.py.
- Camera lesson from EP26: `cam()` fov is vertical; medium shots need ~2-2.5 m distance; keep the camera inside the
  set's walls; shoot short stooped characters (Nan) at their eye height.
