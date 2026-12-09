# Prompt 3: Clean up the studio repo

Paste everything below the line into a new Claude Code session on the repository winningtech442-droid/claude-animated-shorts, with push access. Attach TikTok-Growth-Playbook-v2.md to that message.

---

Clean up my TikTok studio repository so each new chat finds one current studio per page and one rule book. Work carefully: nothing may be lost.

## Safety rules (follow all of them)
- Before you change or delete anything, show me the full plan and wait for my "go".
- Before deleting any branch, create a tag on its tip named `archive/<branch-name>` and push the tags. Also tag main as `archive/main-2026-12-09`.
- Never force-push main. Never rewrite history.
- Don't delete any GitHub repository yourself. Tell me which ones to archive and I'll do it.
- Don't render full videos. Only run the quick checks below.
- If something is ambiguous, list it under "Needs your decision" instead of guessing.

## Step 1: Inventory (report, change nothing)
1. List every branch with its last commit date and message, and what it has that main doesn't (`git log main..<branch> --oneline` and `git diff --stat main...<branch>`).
2. Identify the newest working studio for each page. My guesses, to check: What If Britain on `ccr-53cd0396-s1pnzj` (EP28, 8 Dec); Phoneverse on `ccr-fa4d33f0-tffq3l` (7 Dec) or `ccr-2199333f-ldki1k`.
3. List folders and files that look dead or duplicated (for example `phoneverse_fix12_studio` against `phoneverse_3d_studio`, finished drafts, stray renders, large binary files), and anything large that should be in .gitignore.
4. Check the other repositories I own: `Real-WIB`, `wib-studio`, `what-if-britain-studio`. Report whether each holds anything that isn't in this repo.
5. This repo is a public fork, so anyone can read it. Plan a move into a private repository: push main and all `archive/*` tags to an empty private repo (reusing `wib-studio` if it's empty apart from a README, or a new one), then tell me how to archive the public fork.

## Step 2: The plan (wait for my "go")
Propose the target layout. Start from this:
```
README.md                      what's where, how to start an episode on each page, posting times
docs/PLAYBOOK.md               TikTok-Growth-Playbook-v2.md, unchanged
docs/HANDOFF-what-if-britain.md   current state of the WIB studio (replaces old handoffs)
docs/HANDOFF-phoneverse.md        current state of the Phoneverse studio
what-if-britain/               the studio
  RULES.md                     v4 rules, written from docs/PLAYBOOK.md (format, episode shape, opening, picture, captions, post pack, QC)
  claude/episode-archive.md    kept; add a line "v4 format starts 9 Dec 2026"
  archive/old-format/          STUDIO-RULES.md v3.1, SCRIPT-TEMPLATE.md, LORE.md, CTA-BANK.md, SERIES-WORLD-WANTS.md, old handoffs
phoneverse_3d_studio/          the studio
  RULES.md                     v1 rules, written from docs/PLAYBOOK.md
  archive/                     superseded drafts and notes
references/                    reference videos and their analysis
.gitignore                     renders, chunks, node_modules, out/, final/, large media
```

## Step 3: Do it (after my "go")
1. Create the archive tags and push them.
2. Merge the newest working studio for each page into main. Where files conflict, keep the newest working version and list every conflict you resolved.
3. Move old-format files into the archive folders (use `git mv`, so history is kept). Don't delete episode source code that renders past episodes; move it if it's in the way.
4. Write what-if-britain/RULES.md and phoneverse_3d_studio/RULES.md from docs/PLAYBOOK.md. Keep them short: they summarise the playbook for the studio and point to it for detail. Where an old tool or check enforces a retired rule (61-68 s length, the Booth, the "What if Britain...?" line, 3.5-4 words a second, cuts 5+ s apart), update the check or list it under "Needs your decision".
5. Write README.md and the two HANDOFF files.
6. Update .gitignore. Remove large generated files from the tree (not from history).
7. Quick checks: What If Britain, `npm ci` then render one still from the newest episode with `node tools/stills.mjs`; Phoneverse, import the render scripts and render a single frame at low samples. Report pass or fail.
8. Delete merged branches only after their tags are pushed, and list them.
9. Do the private-repo move from Step 1.5.

## Step 4: Report
In chat, short enough for a phone: what moved where, what was archived, the tags created, the branches deleted, how to restore anything (`git checkout archive/<name>`), check results, and "Needs your decision".
