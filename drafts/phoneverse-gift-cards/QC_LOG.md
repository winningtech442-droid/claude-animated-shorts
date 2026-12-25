# EP5 Gift cards — QC log

Tool: `phoneverse_3d_studio/render/gift-cards_qc.py` (measured) + line-midpoint contact sheet (eyes) + raw-frame sheets every 12th frame during render.

## Pass 0 — raw render sheets (during render)
- Frames 0–1548, every 12th: min mean luma 95 (rule ≥ 25). No dark/black frames.
- Every shot matches SCRIPT.md: rush, power countdown, scratch, $500 → $0, empty cards, scammer, three crossed-out callers, grandson call, voice clone, callback, stay-on-line, 3-store map, slow down, card company, keep receipt, report form, gifts under tree, "NO.", Mom, nephew, charity tease.
- Noted, not fixed (would need a ~1.5 h re-render each): laptop row thin in scammer wide; "empty" cards read plain white (chip carries it); scammer only seen from behind; Mom's phone shows its blank back.

## Pass 1 — v1 compose
Measured: video 64.46 s / audio 64.48 s · -14.1 LUFS · TP -1.4 dB · blackdetect 0 · min luma 91.6 · 0 frames < 25 → all PASS.
Midpoint sheet found:
1. L19 — "SEND TO MOM" chip at y=470 sat across Mom's face. **Fix:** per-chip y override; this chip moved to H/2+240 (under the caption, clear of face).
2. L03 / L10 — captions over phone/card text (card digits, contacts list) looked busy. **Fix:** soft dark halo (blurred, 50 % alpha) behind visible caption words, all shots.
Checked and fine: "$500 IN GIFT CARDS", "MY NEPHEW LEO", "THANK YOU: NEVER" chips clear of faces and captions; 🙄 ends at the L22 cut; no chunk ends on a filler.

## Pass 2 — v1 recompose (--redo)
(see below)
