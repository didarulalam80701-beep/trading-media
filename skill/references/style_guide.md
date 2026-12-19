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
