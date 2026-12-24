# SHOW_AUDIT: Toll Road Text (EP1)

Every noun, action and scenario in each line, and the shot or overlay that shows it. Shots are the ids in `render/toll_scene.py`; overlays are drawn in `render/compose_toll.py`.

| Line | Named on screen | Shown by |
|---|---|---|
| L01 text, you, owe $12.51, tolls | text arrives; You; $12.51 ringed; a toll road | `rush`: a car under the TOLL ROAD gantry, then You lifts her phone. `amount`: the SMS, with $12.51 ringed. Chip: "$12.51 UNPAID TOLL?" |
| L02 pay today, $50 late fee | TODAY and $50.00 ringed, "+$50 LATE FEE" | `fee` (phone UI) |
| L03 tap the link, looks like the toll site | finger on the link, then the fake TOLL SERVICES page | `tap`, `site` |
| L04 type your card number | the card number being typed; her bank card in her other hand | `card` |
| L05 driver's license | the license field filling in; the license card in her hand | `lic` |
| L06 not the toll company, a scammer | the hooded scammer in his den: burner phones, laptop | `den`. Chip: "NOT THE TOLL COMPANY" |
| L07 he has your card and license | his phone: "New payment" with the card and the license; the physical card and license in his hand | `got` |
| L08 FBI, over 2,000 complaints, a few weeks | three people reading the same text; a counter running 0 to 2,000+ with complaint sheets | `crowd`. Overlay counter "FBI COMPLAINTS". Chip: "FBI IC3 · MAR-APR 2024" |
| L09 scammers pretend to be toll agencies, coast to coast | his phone: texts sent as "Atlantic Toll Notice", "Pacific Toll Services" and others, east coast to west coast | `sent`. Chip: "FAKE TOLL AGENCIES · COAST TO COAST" |
| L10 stop, don't tap the link | You's shocked face on "stop", then a red X over the link and "DON'T TAP" | `stop`, `dont` |
| L11 pretends to be your state's toll site | the link ringed red: "is NOT your state's toll website" | `fake` |
| L12 open the toll website you already know | "My Toll Account" from her bookmarks, signing in | `real` |
| L13 call the number on your real account | a call to "Toll customer service", "number from your real account" | `tcall` |
| L14 $0 owed, never a late fee | "$0.00, No unpaid tolls · No late fees"; her relieved face | `zero`, `nofee`. Chip: "LATE FEE: NEVER EXISTED" |
| L15 report it as junk, forward to 7726 | the Report junk menu item, then forwarding to 7726, SENT | `junk`, `fwd` |
| L16 delete it | the text swiped to Delete, then "Deleted ✓" | `del` |
| L17 typed your card, call your bank tonight | a call to "Your bank" ("Block my card"), her card in her other hand, CARD BLOCKED | `bank` |
| L18 dispute any charge you don't know | the bank app: the TOLLSERVICE-PAY $12.51 charge, "Dispute sent ✓" | `disp` |
| L19 report it at ic3.gov | the ic3.gov complaint form with the number and the link | `ic3` |
| L20 your neighbor paid, a road he never drove | the neighbor smiling at his phone, then "Payment successful $12.51 · Road: ... (never driven)" | `nb`, `nbpaid`. Chip: "A ROAD HE NEVER DROVE" |
| L21 You didn't | You smiling, holding her phone | `didnt` |
| L22 send to your mom, like and follow me | a share sheet with Mom; Mom's face; Mom's phone: heart, then Follow to Following | `share`, `momface`, `momlike` |
| L23 my mom paid one once, a road in a state she's never been to | Mom's receipt: "$12.51 · Sunshine Bay Turnpike · 1,900 miles from home · Times Mom drove there: 0 · NEVER BEEN THERE"; Mom's facepalm and 🤦 | `mompaid`, `momfp`, emoji pop |
| L24 next, the missed package text | the "package could not be delivered" text, NEXT EPISODE; a cardboard box at her feet | `next`, `nextwide`. Chip: "NEXT: THE MISSED PACKAGE TEXT" |

No gaps. Checked against the 6-sample test stills (`build/toll_test`, `toll_test2`, `toll_test3`).
