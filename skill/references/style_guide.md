# Style guide: clean light UI reel

The owner picked this look from a reference reel. These are the style rules learned from it; the content, text and character are our own.

## Canvas and colour

- 1080x1920, 30 fps. Safe zone: no key text in the top 200 px, the bottom 200 px or the right 90 px (the Reels/Shorts buttons).
- Background: cream `#F3EFEA` with 4 big soft blobs (peach, pink, light blue, warm orange) that drift slowly. It is never plain and never dark.
- Ink `#1C2333` (body text), blue `#2C6DB0` (key terms, pills, numbers), accent `#E0643C` (emotional words), green `#22AA64` (profit, check, exit), red `#E23E3E` (loss, stop, warning), grey `#78808F` (English line, labels).

## Layout (top to bottom)

| Zone | y (px) | What goes there |
|---|---|---|
| Pill / headline | 250-470 | A numbered pill ("১ স্টপ লস কী?") or the CTA question |
| Main card | 450-1000 | One white UI card: a chart, checklist, plan or comment box |
| Character tile | 900-1250 | The talking character, at the centre (300 px) or bottom-right (220 px) |
| Caption | 1390-1600 | Bangla words, 70 px, max 900 px wide, with the English line under them |
| NFA | 1680-1750 | "Not financial advice" badge + "শুধু শিক্ষার জন্য" (last scene only) |

## Elements

- **Cards:** white, radius 34-36, a 2 px light border and a soft drop shadow (`shadowed`). They look like real app UI: title + small badge + "● 15m" + content. Badges are rounded rects with bold white text.
- **Pills:** white capsule with a blue numbered square: one per scene, numbered in order ("১", "২", "৩", "৪").
- **Floaters:** 6-8 small icons (taka note, diamond, fire, rocket, mini chart tile, coin) around the edges, gently bobbing; the far ones blurred (depth of field). They must never cover the headline or the card.
- **Character:** the owner's face in a white rounded tile. The mouth follows the voice loudness (6 shapes), it blinks about every 3.3 s and nods on each word. Its mood sticker: red "!" on shock (plus a shake), blue sweat drop on worry, gold sparkles otherwise.

## Motion

- Everything enters with a **blur-in**: it starts blurred, 86% size and transparent, and becomes sharp in about 0.35 s with a slight overshoot. It leaves with a quick blur-out (0.28 s). There are no hard cuts.
- Change the visual every 3-6 s at a sentence boundary.
- A number pops in with a small scale punch (1.12-1.25x decaying); a counter counts up or down; chart candles appear one by one; dashed lines draw left to right.
- CTA: the comment box types the answer letter by letter with a blinking cursor, then a ripple click lands on the send button.

## Captions

- Word by word: each word blurs in and rises 18 px at its spoken time. There is no karaoke highlight; colour carries the meaning.
- Normal words ink and bold. Key terms (the topic word, numbers that matter) blue and bold. One or two emotional words a group (ভুলে, মাত্র, ঝুঁকি, লাভ, হ্যাঁ) in orange Noto Serif Bengali, sheared into an italic.
- The English line is grey italic, 34 px, under the Bangla; it fades in with the group.
- A group holds 3-7 words, at most 2 lines.

## Sound

- No music. Code-made sfx only: a whoosh on each scene change, impact on the hook, pop on a sticker, chime on the key number, click on typing. Each sits 10-17 dB under the voice. The final mix is at -14 LUFS.

## Main card size (owner's request, 2026-12-19)

The main card fills the middle of the screen: about 820-860 px wide and 760 px tall, centred at y 820, so it runs from just under the progress dots (~440) down to ~1200. `chart_card` defaults to h=760. Lists, locked rows and blurred mystery cards spread their rows over the full height (no big empty band at the bottom). The small talking avatar sits at about (870, 1235), overlapping the card's bottom-right corner; captions start at ~1390.

## Two looks + the lime twist (owner approved, 2026-12-21)

Learned from 4 reference reels and scored out of 10; only ideas that scored 8+ are kept (scores: `references/reference_scores.md`). Style only: no creator's text, logo, character or design is copied.

| Slot | Look | How |
|---|---|---|
| Morning 11:00 (IG + TikTok + YouTube) | **Light**: cream with soft blobs, white cards, blue marker box on key words | default, `REEL_LOOK` unset |
| Evening 19:00 (IG + TikTok) | **Dark premium**: black-brown, warm glow top-left, blue glow bottom-right, faint floor grid, film grain, slow gold light trail, dark glass cards, gold key words in a dashed selection box | run the render with `REEL_LOOK=dark` |
| Every video, at the twist (Retention R6) | **Lime flip**: the whole background turns lime for 1-2 s | `spec["flips"] = [[t0, t1]]` |

In a scene file never hard-code light colours (`(255,255,255)`, `(246,246,250)`, `(238,248,241)`): use `L.CARD`, `L.ROW`, `L.INK`, `L.GREY`, `L.BLUE`, `L.ACC`, `L.GREEN`, `L.RED`, `L.EDGE`, `card()`, so the same scene works in both looks. Fade in from `L.FADE` (white in light, black in dark).

## Toolbox (use what fits the beat; never force one in, never pile them up)

| Tool | From | Score | Use it when | Limit per video |
|---|---|---|---|---|
| `fx.lock_box` "?" box that unlocks | B | 10 | The script holds back an answer (open loop) and pays it off later | 1 (2 for a 3-part list) |
| Serif italic accent (English/Hinglish words, automatic for `accent` tokens) | A, D | 9 | 1-2 emotional words a group | as captions rule |
| Dashed selection box on key words (dark look, automatic for `blue` tokens) | C | 9 | Key terms | as captions rule |
| `fx.strike_swap` old value struck, new value slams in | C | 9 | A before → after number (4 hours → 4 min, -$100 → -$10) | 1-2 |
| `fx.checklist` that grows with ticks + "k / n" counter | C | 9 | Rules, steps, a count (Retention R2) | 1 card |
| Chapter bar on top ("02 · STOP LOSS ● TWIST") | B | 9 | Every video: one chapter per scene; the right word names the beat (HOOK, STEP, TWIST, PAYOFF) | always |
| Lime flip | B | 9 | Only at the twist (R6), with `glitch` + `shake` | exactly 1 |
| `fx.rays` behind a reveal or stamp | B | 9 | The answer / the big rule | 2 |
| `fx.count_text` counting number | D | 9 | A loss or gain that grows (-17% → -99%) | 2 |
| Gold light trail | A | 9 | Dark look background (automatic) | — |
| Floor grid + film grain | C, B | 8 | Dark look background (automatic) | — |
| Red full-screen flash | A | 8 | The danger moment (account $0, stop hit) | `spec["red_flashes"]`, max 2 |
| `fx.confetti` | C | 8 | A win, "FREE", a correct answer | 1 |
| `fx.eyes` viewer eyes (the people watching) | B | 9 | Hook: they gather; the mistake / the early answer: they walk off; the rehook: they come back. Pupils can look at the card (`look_at`) | 1 scene group (2-3 moments) |
| Many-path / simulation chart | C | 8 | Probability, backtest, "1000 traders" topics | when the topic needs it |
| Voice waveform visual | A | 8 | A quote, a "call", a "what people say" line | 1 |

Not used: 3D glossy icons (cannot be drawn well by code, 6/10), fake share/follow screens (7/10), any static hold over 3 s.

**Banned:** `fx.structure_strip` (the bottom HOOK / 1 / 2 / 3 step bar). The owner rejected it on 2026-12-22: it means nothing to a viewer. Keep the bottom of the screen clean; the top progress bar and chapter bar already show progress.
