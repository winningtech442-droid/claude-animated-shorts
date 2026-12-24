# EP24 show audit: every noun, action and scenario in each line, and the shot that shows it

| # | Line | Mentioned | Shown by (shot) | OK |
|---|---|---|---|---|
| 1 | On January first, the typical energy bill in Britain jumps to £2,166 a year! | January first; energy bill; Britain; jumps; £2,166 a year | A: wall calendar flips DEC 31 → JANUARY 1; smart meter reads ENERGY BILL £… A YEAR counting up; red bar rises out of the floor; tag "£2,166 · A YEAR · JAN 2027 · GB"; Alfie (Union Jack pin) shocked | ✓ |
| 2 | That's up 26% overnight, right in the middle of winter! | +26%; overnight; winter | A: red "+26% ▲" badge on the bar; night window with moon; snow falling; Alfie shivering, arms wrapped | ✓ |
| 3 | But back in 2019, when the price cap started, a typical home paid just £1,137. | back in 2019 (time travel); price cap started; typical home; £1,137 | REWIND (VHS ◀◀, 0.75 s, whirr + click) → B: B&W film look, calendar "2019 JAN", hipster 2019 Alfie (beard, man-bun, round glasses, fidget spinner); a literal PRICE CAP baseball cap drops onto the new blue bar; tag "£1,137 · A YEAR · JAN 2019" (colour); meter £1,137 | ✓ |
| 4 | Then in 2022, gas prices exploded, and the cap shot up to £3,549! | 2022 (second rewind); gas prices exploded; cap shot up; £3,549 | REWIND 2 → C: still B&W, calendar "2022 OCT", lockdown Alfie (huge mop hair, mask under chin, banana bread); the gas hob bursts into a fireball (boom, shake); red bar shoots up carrying the cap; tag counts to £3,549 | ✓ |
| 5 | So the government had to step in and pay part of everyone's bill. | government; step in; pay part; bill | D: B&W; a minister (suit, red trim) walks in with a fat envelope; banknotes pour from him into the 2022 bar; the top of the bar (above £2,500) turns green, tag "◀ GOV PAID PART"; Alfie relieved | ✓ |
| 6 | So we're fine now, right? | now (back to today) | FF ▶▶ (0.4 s, colour snaps back) → E: modern Alfie in colour, hopeful, fist up; calendar "TODAY" | ✓ |
| 7 | Not quite! Today it's £1,723, and in January, £2,166! | today £1,723; January £2,166 | F: amber NOW bar rises, tag "£1,723 · NOW · OCT 2026"; red JAN 2027 bar rises, tag "£2,166" | ✓ |
| 8 | That's almost double what it was when the cap started! | almost double; when the cap started | F wide: all four bars with tags; gold bracket "ALMOST ×2" from 2019 to Jan 2027; the 2019 price cap glows | ✓ |
| 9 | And here's the crazy part. The typical home now uses less energy, about 17% less gas! | home uses less energy; 17% less gas | G: close on the smart meter: GAS YOU USE 100% → -17%; the hob flames shrink; Alfie points at it | ✓ |
| 10 | So you use less, and you still pay more! | use less; pay more | G2: green USE ▼ bar sinks on "less", red PAY ▲ bar grows on "more"; Alfie looks from one to the other, hand on head | ✓ |
| 11 | Heating's been off since October, love. | heating off; since October | H: Nan in her kitchen, blanket round her, cold breath puffing, cup of tea; radiator with "OFF" sign; calendar "OCTOBER" | ✓ |
| 12 | Because gas prices have roughly tripled since the conflict in the Middle East began. | gas prices; tripled; conflict; Middle East | I: TV news map: MIDDLE EAST marked with a pulsing red zone and storm clouds, a gas pipeline line to the UK, banner "GAS PRICES ROUGHLY ×3"; three gas flames stack up one by one; Alfie watching, shocked | ✓ |
| 13 | There's £100 of help coming in January, but the jump is £443! | £100 help; January; jump £443 | J: a "£100 HELP" note flutters down into Alfie's hand; calendar JANUARY 1; the Jan bar's top glows gold "+£443" against the NOW bar; Alfie sad | ✓ |
| 14 | Send this to your mate who leaves the heating on all day, and tell him to follow me! | send; mate; heating on all day; follow | K: Mate in a T-shirt, sweating, fanning himself; radiator glowing; thermostat "28°C HEATING ON"; share sheet with "Mate" picked; "+ Follow" → "Following ✓" | ✓ |
| 15 | He calls it cosy. His bank calls it a crime! | cosy; bank; crime | L: Mate snug, bubble "So cosy!"; on "bank" a bank alert drops in "YOUR BANK: 🚨 Heating bill: this is a crime.", red siren light flashes, Mate shocked with phone | ✓ |
| 16 | Next, the train ticket that grew faster than your wages. | next; train; ticket grew; wages | M: toy train runs across; TRAIN TICKET card grows taller than the YOUR WAGES card; calendar "NEXT EP" | ✓ |
| 17 | So remember, on January first, | January first (loops to line 1) | N: calendar flips to JANUARY 1 again; the red bar starts to rise; cold Alfie | ✓ |

## Time travel row (rules 2b)
| Check | Where | OK |
|---|---|---|
| Rewind plays (picture backwards ~3x, tracking lines, RGB split, jitter, ◀◀ REWIND OSD, whirr + click), starts 0.1 s before "2019" and before "2022", 0.75 s each | timeTravel.tsx pictureTime / Tape; ep24_sound.py Rewind cues | see QC_LOG |
| B&W holds (grayscale, grain, vignette, flicker) from "2019" through line 5 | pastness(); Film | see QC_LOG |
| Old looks visible: 2019 hipster Alfie, 2022 lockdown Alfie | Hipster2019, Lockdown2022 | see QC_LOG |
| FF back (▶▶ FF, 0.4 s, colour snaps back) on line 6 ("now") | pictureTime / Tape kind ff | see QC_LOG |
| Captions in colour; chart tags in colour in B&W (HTML overlays outside the grade) | makeEpisodeTT | see QC_LOG |
