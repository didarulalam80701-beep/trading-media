# Curiosity playbook (script + voice)

This playbook comes from the 2026-12-19 research on trading Shorts, Reels and TikToks that are going viral.
Use it for every script. The rule is to copy the mechanism, never someone's script.

## What makes them go viral
1. **The hook is the main reason.** Viewers decide in the first 1 to 3 seconds. Videos that went viral open with:
   - a curiosity gap: a promise with the key part held back ("আসল কারণটা... একদম অন্য জায়গায়");
   - a "stop doing X" line or a contrarian claim, which beats "how to";
   - a shocking result or a number ("-৯৯%").
2. **Open loops keep people watching to the end.**
   - Promise a payoff early ("৩ নম্বর ভুলটা প্রায় সবাই করে") and deliver it only near the end.
   - Add one small cliff every 6 to 8 seconds: "কিন্তু এখানেই আসল ট্যুইস্ট...".
3. **Share trigger.** People share content that makes them think "this is me" (relatable losses, emotions) or that is useful enough to save (a rule, a checklist). The CTA should give a reason: "যে বন্ধু স্টপ লস দেয় না, তাকে পাঠান".
4. **Do not copy what doesn't cause the success.** A big account, a famous trader or a lucky trend is not part of the mechanism.

## Script structure (30 to 40 s)
| Time | Beat | Example line |
|---|---|---|
| 0 to 3 s | Whisper or shock hook plus the held-back answer | "[whispers] একটা কথা বলি... কেউ আপনাকে এটা বলবে না।" |
| 3 to 8 s | Raise the stakes: why it matters, what the loss is | "বেশিরভাগ নতুন ট্রেডার টাকা হারায়..." |
| 8 to 25 s | 2 or 3 points, with an open loop after each one | "কিন্তু তিন নম্বরটা? ওটাই আসল।" |
| 25 to 32 s | Payoff: the held-back answer and one clear rule | "১-২% এর বেশি রিস্ক না।" |
| 32 to 36 s | CTA with a reason, plus a one-word comment prompt | "কমেন্টে লিখুন: হ্যাঁ / না" |

## Voice (ElevenLabs eleven_v4; the owner chose v4 on 2026-12-19)
- Tags:
  - `[whispers]` on the secret line in the hook;
  - `[curious]` on questions;
  - `[excited]` on reveals;
  - `[sighs]` on a loss;
  - `[mischievously]` on a "trap" or myth line.
  Use 3 to 5 tags in a 35 s script. More than that sounds unstable.
- Pauses: `...` gives a hesitant suspense pause before a reveal, and `—` gives a short break. Put one before every reveal word.
- Emphasis: write the key English term in CAPS, for example "STOP LOSS". Bangla has no case, so give a Bangla key word its own short sentence instead.
- Sentences: keep them short, about 6 to 10 words. End questions with `?` so the pitch rises.
- Generate one take only (generations_count 1) and never retry a call. A tagged read costs about 15 to 20% more characters than an untagged one.
- Tags are not spoken, but they show up in the word timestamps, and some are split across tokens ("[short" "pause]"). Drop every token from a "[" up to the next "]" before you build the captions.
- v4 also takes `[pause]`, `[short pause]`, `[long pause]`, `[dramatically]`, `[gasps]` and `[surprised]`. Stack two tags for layered emotion, for example `[whispers] [mischievously]`.
- Bangla sounds flatter than Hindi on Hindi-trained voices. Prefer a native Bengali voice or the owner's clone if they give one.

## Visual curiosity (renderer)
- Before a reveal, blur or cover the answer with "?" and reveal it on the beat with a flash and a whoosh.
- Show a "৩টি ভুল" counter on screen as 1/3 → 2/3 → 3/3, so viewers stay to see the last one.
- Put a progress bar or "শেষে আসল টিপস 👀" in the top bar for the first 3 s.
- The cover and the first frame should state the curiosity question, not the answer.

## Sound design for curiosity (added 2026-12-19, owner's request)

Sound must build tension before every payoff, then release it. Kinds in `scripts/sfx.py`:

| Moment | Sound | Gain |
|---|---|---|
| Hook / secret, under the whisper | `tick` every 0.5 s (4-6 ticks) | -20 dB |
| 1.6 s before any reveal or big number | `riser` (start at reveal - 1.6) | -13 to -15 |
| The reveal itself | `drop` + `impact` (+ `chime_hi` 0.05 s later) | -7 / -11 |
| Mystery "???" wait | `tick` from the question to the reveal, slowly louder | -18 → -15 |
| Loss, wrong move | `glitch` | -15 to -18 |
| Fear, worry, money at risk | `heartbeat` | -10 |
| Text slamming in | `swoosh_up` + `pop` | -14 / -12 |
| Rule, check, counter step | `ding`, then `ding_hi` | -14 / -15 |

Never leave more than 3 s without a sound cue, but keep cues under the voice (voice stays clearly on top).

## Retention visuals (in `light_render.py`)

- `spec["punches"]`: list of times; the whole frame punch-zooms 6 % and settles (use on the hook number, each mistake, the reveal, the rule).
- `spec["shakes"]`: list of times; a short screen shake (loss, revenge, danger).
- A thin blue progress bar at the top fills to the end (turn off with `"progress_bar": false`).
- Captions: blue key terms sit on a soft blue highlight box and pop (scale punch); orange accent words pop and shake.
- Pill numbers are always English digits (1, 2, 3); `pill()` converts Bangla digits automatically. A teaser pill uses "!".

## Language mix (owner's rule, 2026-12-19)

- English trading words stay in English letters in the script and captions: Stop Loss, Lot, Revenge Trade, Risk, Profit, Chart, Support, Resistance, Breakout, FOMO. Write the rest in Bangla script.
- A little Banglish/English talk is fine where people really say it ("bro", "simple", "one rule", "full account gone"), at most 1-2 short phrases a video.
- In `make_spec`, keep each English word as its own token (e.g. "Stop", "Loss"), so the renderer draws it with the Latin font. Never join Bangla and English in one token.
- For the voice, write English terms in English too; v4 reads them naturally inside Bangla.

## Retention 7 (added 2026-12-21, from the owner's reference reel "Part 2 · Retention")

Hook stops the viewer; retention needs **a reason to keep watching every second**. Every script must use all 7. Learn the mechanism only; never copy that creator's lines or design.

| # | Rule | How to do it in our reel |
|---|---|---|
| 1 | **Promise first** | Line 1 says what the viewer gets at the END ("শেষে বলবো কোন ১টা Rule আমার account বাঁচিয়েছে"). |
| 2 | **Counting** | Say a count ("৩টা ভুল") and show the 1/3 → 2/3 → 3/3 counter. Viewers wait for the count to finish. |
| 3 | **Best last, announced early** | Keep the strongest point last and tease it at the start ("৩ নম্বরটা প্রায় সবাই করে"). |
| 4 | **Change every 3 s** | Something new on screen every 2-3 s: new card, punch zoom, chart, number pop, "?" box. Never hold one static layout > 3 s. |
| 5 | **No intro** | Never "আসসালামু আলাইকুম / আজকে আমরা কথা বলবো…". The first word is the hook. |
| 6 | **Twist + rehook in the middle** | Around 40-50 % of the video, one **rehook line** reminds the viewer what they are waiting for, or what they miss if they leave ("আর শেষের Rule-টা না দেখলে এগুলো সব বৃথা…"). Then around 45-60 %, where attention dips, add a contrarian line: "সবাই বলে ___… কিন্তু আসলে ___" with `glitch` + `shake`. |
| 7 | **End on the payoff, with a loop** | Once the payoff (the answer / the rule) is said, the video ends within **3 s**: one line that echoes the first line's words ("…এটাই ছিল সেই ১টা ভুল") and the comment CTA together, then stop. No recap, no filler after the payoff: every second after it pulls the graph down. |

**Delay the answer (ref B):** never answer the hook in the next line. Before each answer, open one more question or hold the solution back a little ("কিন্তু তার আগে…"). The later the answer, the flatter the retention graph.

**Comment keyword CTA (ref B):** the CTA asks for ONE keyword tied to the topic ("কমেন্টে লিখুন RULE", "কমেন্টে লিখুন SL"), which is easier to answer than a question, or a one-word yes/no. Never promise a PDF, a DM or a gift: no one sends them.

Script check before voice: mark each of the 7 in the script (write `# R1`…`# R7` comments in make_spec). If one is missing, rewrite.

### Telegram / community CTA
Grow followers into a free learning community, without hype:
- Caption and last scene may say "ফ্রি শেখার জন্য Telegram channel — link bio-তে" only if the owner has given a Telegram link (`assets/links.json` key `telegram`). If no link is set, use the normal comment CTA.
- Never promise signals, profit or "VIP" results to push people to Telegram. Education only; "Not financial advice" stays.
