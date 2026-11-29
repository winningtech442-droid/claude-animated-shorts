# Phoneverse: "Cheers, Biscuit" Part 5, "Hi Mum, new number" (draft 1, 29 Nov)

**Premise:** Biscuit's out on bail, and he's still got Jess's contacts. First stop: Mum.

**Real safety point:**
1. A "new number" text asking for money: **call that new number, voice or video, and hear them.** If they can't or won't, don't pay.
2. Don't rely on ringing the old number. It may really be lost, which is exactly why the scam works.
3. Agree a **family code word**.
4. Forward the scam text to **7726** (free).

**Decisions (questionnaire, 29 Nov):** see BRIEF.md, Q1-Q7. Mum leads; Mum's kitchen and the den; "the text knows things"; £ ASKED counter and a SEND bar that freezes at 99%; Mum saves herself; ends on the code word.

**Length:** 172 spoken words. At Part 2-4's pace (3.24 words a second while talking) that's about 53 s of speech. Add about 16 s of action (text pings, the dive, the call, the burst-in), so it comes to **about 70 s**. If it runs over 78 s, cut L06 first, then L22-L23.

## Cast
| Character | Model | Voice | Engine |
|---|---|---|---|
| **Mum** (leads) | Rocketbox **Female_Adult_02** (approved), white jumper and denim skirt, Christmas apron, reading glasses on her head | `bf_alice` -1 semitone, warm, a bit posh (to test) | Kokoro; Chatterbox for L07, L12 and L19 |
| **Jess** | Female_Adult_15, navy shirt + bobble hat, arms full of presents | `bf_isabella` +0.5 | Kokoro; Chatterbox for L17 and L21 |
| **You** | Female_Adult_01, pink shirt, winter coat | `bf_emma` | Kokoro |
| **Biscuit** | Male_Adult_06, hood and gloves, **ankle tag**, face never shown | `bm_fable` -3, real voice | Kokoro |

## Script with emotion direction
Lips: **ON** = mouth visible and synced. **OFF** = voice-over, insert or back of the head.
`*word*` = the key word that turns yellow in the captions.
`[TEXT]` = a message bubble on screen (it isn't spoken).

### Beat 1: cold open (0:00-0:03)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| L01 | BISCUIT | Hi Mumsie! I lost my phone AGAIN 🙄 this is my *new* number... | Reading it aloud as he types, in a sickly-sweet put-on "daughter" voice, smug underneath. "AGAIN" dragged with an eye-roll. Over gloved thumbs typing on a cheap burner phone. Propped beside it: **Jess's old iPad** (bobble-hat sticker on the case) showing her synced chats with "Mumsie 💕". The ankle tag blinks blinking at the bottom of frame. (The emoji is on screen only; strip it from the TTS text) | OFF |

### Beat 2: the kitchen (0:03-0:13)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| — | [TEXT] | "Hi Mumsie! I lost my phone AGAIN 🙄 this is my new number..." | Ping. Mum's phone, propped on the kettle, lights up | — |
| L02 | MUM | Lost her phone *again*. Course she has. | Fond eye-roll, sliding mince pies out of the oven | **ON** |
| L03 | MUM | *Mumsie*?.. | Picking the phone up, a puzzled squint that melts into a soft smile. **The text knows things, part 1**: the smile says only Jess calls her that | **ON** |
| — | [TEXT] | "can u pay my phone bill? £85, new account's not set up x" | Ping. **£ ASKED: £85** | — |
| L04 | MUM | Eighty-five quid. Fine. I *know* how phones work. | Proud, already opening the bank app | **ON** |

### Beat 3: the text knows (0:13-0:22)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| — | [TEXT] | "ta mum ❤️ also need £340 for the flat deposit. still shaking after the market 😢" | Ping. **£ ASKED: £340** | — |
| L05 | MUM | The market! She *told* me about the market. | Worried now, hand on her chest. **The text knows things, part 2** | **ON** |
| L06 | BISCUIT | It's all in her messages. Every little *thing*. | Smug voice-over. Insert: a gloved finger scrolling Jess's synced chats on her old iPad (market photos, "Mumsie 💕") | OFF |

### Beat 4: the push (0:22-0:33)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| — | [TEXT] | "actually it's £1,250. landlord says TODAY or I lose it. pls don't ring, can't talk x" | Ping. **£ ASKED: £1,250**. The SEND bar starts filling under Mum's thumb | — |
| L07 | MUM | One thousand two hundred and fifty… *today*? | Gulping. The thumb keeps holding | **ON** |
| L08 | MUM | Can't ring her old number. That got *nicked*. | Reasoning it out, convincing herself. **This is where the usual advice fails** | **ON** |
| L09 | MUM | "Don't ring." Why can't I ring the *new* one? | Thumb slows down. Squinting. Through the window behind her, Jess and You are coming up the path with presents | **ON** |

### Beat 5: Oi, camera (0:33-0:42)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| L10 | MUM | Right. Oi, camera. Who *is* this? | An order, glaring down the lens over her glasses. **The first time Mum says it** | **ON** |
| L11 | BISCUIT | Come on, Mumsie. Press *send*. | Den. Leaning into the burner phone, Jess's iPad glowing beside it, the ankle tag blinking green | OFF |
| L12 | BISCUIT | Cheers, Bisc– | His own ankle tag **BEEPS** and cuts him off. He glares at it | OFF |

### Beat 6: the check (0:42-0:52)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| L13 | MUM | No. If it's Jess, she'll *pick up*. | Kitchen. The SEND bar is **frozen at 99%**. Her thumb lifts off and she taps **video call** | **ON** |
| — | [SCREEN] | "Video calling Jessica 💕…" | Den: the phone buzzes in his glove; he panics and hits decline | — |
| — | [TEXT] | "camera's broken mum x" | Ping | — |
| L14 | MUM | Camera's broken. Phone's lost. Money's *urgent*. | Counting the red flags off on her fingers, a little more deadly with each one | **ON** |
| — | [SCREEN] | Payment **CANCELLED** | The SEND bar cracks and drops out. **The £ ASKED counter freezes and greys out** | — |

### Beat 7: the fix (0:52-1:00)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| L15 | MUM | New number wants money? Call it. Hear their *voice*. | Straight down the lens, teacher mode | **ON** |
| L16 | MUM | Then forward the text to seven-seven-two-*six*. | Insert: the message being forwarded to 7726 | OFF: screen insert |

### Beat 8: too late (1:00-1:11)
| # | Who | Line | Emotion | Lips |
|---|---|---|---|---|
| L17 | JESS | MUM! Don't pay *anything*! | The back door bursts open; presents everywhere. Full shriek | **ON** |
| L18 | YOU | It's not Jess, it's– | Breathless. **Flinches** as the kettle clicks off behind her | **ON** |
| L19 | MUM | Sorted it. Ages *ago*. | Biting a mince pie. Smug | **ON** |
| L20 | MUM | Code word, *Jessica*. | Eyes narrowing. Deadly calm | **ON** |
| L21 | JESS | …We've got a *code word*? | Tiny voice, frozen mid-step | **ON** |
| L22 | JESS | Ooh! Can it be *Biscuit*? | Brightening instantly | **ON** |
| L23 | MUM + YOU | No. *Nooo*. | In unison, flat, then dragged. **Hard cut to black** | **ON** |

## Beat table (what the viewer sees)
| Beat | Time | What happens on screen | Camera | Counter | Sound | Faces and poses |
|---|---|---|---|---|---|---|
| 1. Cold open | 0:00-0:03 | **Frame 1, already moving:** gloved thumbs typing "Hi Mumsie" on a burner, Jess's old iPad propped beside it showing her chats; the ankle tag blinks green at the bottom of frame | Extreme close-up, slow push-in on the thumbs | **£ ASKED: £0** (white) shows from frame 1 | Keyboard ticks; one tag-blink beep | Hood never shown |
| 2. Kitchen | 0:03-0:13 | Bright Christmas kitchen: cards on the fridge, a tray of mince pies. The phone on the kettle lights up with the bubble. Mum picks it up, charmed | **Opening shot:** a crane down past fairy lights over the window onto Mum; push-in on the phone | £0 → **£85** (counts up on the ping) | Phone ping (generic); oven door; tray clatter | Mum: fond → proud |
| 3. Text knows | 0:13-0:22 | Bubble 2 arrives. Mum's hand goes to her chest. Insert: gloved thumb scrolling Jess's real chats (market photos, the "Mumsie" contact) | Over Mum's shoulder onto the screen; insert of the gloved thumb | **£340** | Ping; heartbeat thud on "market" | Mum: worried |
| 4. The push | 0:22-0:33 | Bubble 3. The bank app opens and the SEND bar fills under her thumb. Through the window, Jess and You come up the path with presents | Slow push-in on the thumb; rack focus to the window | **£1,250** in red; SEND bar 0 → 80% | Ping; a rising tone under the bar | Mum: gulp → doubt |
| 5. Oi, camera | 0:33-0:42 | Mum glares down the lens. **The camera dives into the "Mumsie 💕" bubble** and comes out of the burner's screen in the den. Biscuit leans in; the tag beeps mid-catchphrase | **One continuous dive** (1.2 s), then over his shoulder | Counter stays; bar at 95% | Bubble-pop whoosh; laptop hum; **tag BEEP** cuts the line | Hood never shown |
| 6. The check | 0:42-0:52 | Kitchen: **bar frozen at 99%**. Mum lifts her thumb and taps video call. Den: the phone buzzes; he declines in a panic. Kitchen: "camera's broken" bubble. Mum counts on her fingers. CANCELLED | Hard cut back; close-up on the thumb; 1 s den insert; push-in on Mum | Bar **99%** → cracks, CANCELLED; counter greys out | Video-call ring (generic); decline blip; glass-crack on CANCELLED | Mum: suspicion → deadly |
| 7. The fix | 0:52-1:00 | Mum to camera; insert: the message forwarded to 7726 | Slow push-in on Mum; full-screen insert | Counter greyed | Whoosh on the forward | Mum: teacher |
| 8. Too late | 1:00-1:11 | Door bursts open; Jess drops the presents. You flinches at the kettle click. Mum bites a mince pie. "Code word." Jess freezes, then brightens. Mum and You: "No." | Wide two-shot of the door; whip to Mum; push-in on Jess; **hard cut to black** on "Nooo" | Counter fades out | Door bang; presents thud; kettle click; **music stops dead** on the cut | Jess: panic → small → delight. You: wary. Mum: smug |

**Screens to build** (PIL, generic, no real bank or messaging logos):
- *Den:* a burner phone typing to Mum; **Jess's old iPad** (bobble-hat sticker) showing her synced chats with "Mumsie 💕" and market photos.
- *L03 overlay:* a quick pop-up label beside Mum's face, "Only Jess calls her: Mumsie 💕" (about 1.2 s).
- *Mum's phone:* message bubbles from an unknown number (+44 7… shown, not saved as a contact); a generic bank app with a **SEND £1,250** bar; "Video calling…"; CANCELLED; forward to 7726.
- *Counter:* £ ASKED in the top third, white → red at £1,250 → grey after the cancel.

**Kitchen dressing:** a window over the sink with the garden path outside; a kettle; a mince-pie tray; Christmas cards on the fridge; a fairy-light string over the window; an apron on Mum.
**Den (reuse from Parts 2-4):** add an ankle tag on Biscuit and a pile of phones from Part 4.

## Sound
- **Music:**
  - the series theme in a cosy, festive kitchen version;
  - it tightens under the SEND bar;
  - it drops out on "Why can't I ring the *new* one?";
  - it lifts back in for the dive;
  - it stops dead on "Nooo".
- **Sound effects:** generic pings, the tag beep, a video-call ring, a glass crack on CANCELLED, a door bang. Effects stay under the voices.
- **Mix:** -14 LUFS, true peak ≤ -1 dBTP.

## Facts and sources
| Line | Claim | Source |
|---|---|---|
| Premise | "Hi Mum" new-number texts asking for money are still going round in the UK; some versions come from hijacked accounts and use real details | [The Takeback scam alerts](https://thetakeback.co.uk/scam-alerts/); [What Consumer](https://whatconsumer.co.uk/top-scams-2026/) |
| L15 | Check by calling and hearing the person before paying | Standard police and bank advice (Action Fraud / Take Five). **Confirm the exact wording on actionfraud.police.uk before posting** |
| L16 | Forward scam texts to 7726, which is free | [Connection Technologies guide](https://connection-technologies.co.uk/blog/scam-texts-uk-how-to-spot-check-report); **confirm on ofcom.org.uk before posting** |
| L20 | Families agreeing a code word (a "safe phrase") | Promoted by UK banks' safe-phrase campaigns. **Find a current source before captioning** |

**Dramatised (flag):**
- **Decided (a):** Biscuit reads Jess's chats on her **old iPad**, which is still signed in and syncing her messages. It sits beside the burner he texts from. That's real: messages sync to every device signed into the same account. The caption tip is to sign out old tablets and laptops too.
- Mum's bank would also show a "could this be a scam?" warning. That's real; we skip it for pace.

**Caption (draft):** "'Hi Mum, new number' texts often know real details, and your kid may really have a new number. So don't ring the old one; call the NEW number and hear their voice. Can't or won't talk? Don't pay. Agree a family code word. Forward scam texts to 7726 (free). And sign out of old tablets and laptops: your messages may still be syncing to them. Mum, Jess and the bloke on bail are fictional. The scam isn't."

**Pinned comment:** "Does YOUR family have a code word? (Don't tell us what it is 👀)"

## Verdict
| Section | Verdict | Why |
|---|---|---|
| Hook (L01) | **Keep with a flag** | A threat to the viewer, with "your" and "you" and moving thumbs, plus a £ sign in frame 1. It's still a scam, not a theft. Measure the 3-second hold against Part 4 |
| Ladder (beats 2-6) | **Worth keeping** | £85 → £340 → £1,250 with something new every 3 s; the text knows more each time; the classic advice fails (L08); the bar freezes at 99% |
| Lead (Mum) | **Worth keeping** | She's the one who works it out, not a victim. "I *know* how phones work" sets up the reversal |
| Ending | **Worth keeping** | A payoff, not a recap. The code word is genuinely arguable in the comments. The Biscuit tease seeds Part 6 without spending it |
| Facts | **Keep with a flag** | 7726 and the code-word source need first-party links before posting |
| Continuity | **Worth keeping** | The old iPad explains how the text knows things, and it's a real, bonus tip |
| Length | **Keep with a flag** | About 70 s estimated. Measure after voicing |

**Overall: Worth keeping.**

**Fix list:**
1. ~~Locked-phone hole~~ Decided: Jess's old iPad, still syncing.
2. ~~Mum's model~~ Female_Adult_02 approved. Test `bf_alice` -1 for her voice.
3. Confirm the 7726, Action Fraud and code-word sources.
4. Chatterbox for L07, L12 (chopped mid-word), L17, L19 and L21, in lowercase.
5. "Cheers, Bisc–": render the full line in Kokoro and chop it at the "c", as in Part 4, then put the tag beep over the cut.

*Log: 29 Nov 2026 · Phoneverse "Cheers, Biscuit" Part 5 · "Hi Mum" new-number scam, where the text knows real details; call the new number, code word, 7726 · target 70 s · Worth keeping (old-iPad sync).*

## Voicing notes (29 Nov)
- **Rough mix:** 64.8 s with voices and music beds (no SFX yet). On the AAC preview it measures -14.8 LUFS, true peak -2.3 dBTP and loudness range 4.2 LU.
- **Voices:**
  - Kokoro for most lines.
  - Chatterbox for L07, L17, L19 and L21 (4 takes each; Whisper picked the best).
  - Drag pieces for You's L23b.
- **L01:** Biscuit's put-on "daughter" voice is `bm_fable` at -3 +5 = **+2 semitones**.
- **L23 (Mum):** Chatterbox's Mum clone mangled the drag (Whisper heard "Chin-hoo"), and so did plain Kokoro "no. no." (heard as a swear). The fix:
  1. one Kokoro "no." take, onset trimmed;
  2. the same take again, time-stretched to 0.95 s with the pitch kept.

  Whisper now hears "No! No!".
- **Mix:** the limiter ceiling is -2.5 dB, because Jess's L17 shriek overshot by 1.3 dB after AAC.
- **Whisper flags left as they are (spelling only):** "Mumsy", "85 quids", "codeword", "7-726".
