---
name: trading-reel-video
description: Make a 30-60 s vertical (1080x1920) Bangla trading-education reel in the owner's approved "clean light UI" style, with their talking anime character, blur-in Bangla captions with an English line, white UI cards (charts, checklists, comment box) and code-made sound. Use whenever the owner asks for a trading video, reel or short ("trading vdo banao", "aj er video", "notun reel"), for Instagram Reels or YouTube Shorts.
---

# Trading reel video

This skill makes one finished MP4 per call, in the exact style the owner approved on 2026-12-17. Everything on screen is drawn by code (PIL + numpy + ffmpeg); Cartesia makes only the voice (owner's choice 2026-12-24; ElevenLabs is no longer used). Talk to the owner in Banglish (Bangla in Latin letters), short and concrete.

Read `references/curiosity_playbook.md` before writing any script or voice prompt: every video must use a curiosity hook, open loops and voice tags. Read `references/style_guide.md` before writing a scene. It holds the look the owner chose, taken from their reference reel. Learn the style only; never copy another creator's text, character or video.

## Fixed decisions

| Item | Value |
|---|---|
| Voice | Cartesia `sonic-3.6`, the owner's voice "My Voice3" `e592441d-a3ff-4b1c-9e35-35cfdc2bdd93` (owner picked it 2026-12-28 over My Voice 2), made one line at a time with `scripts/cartesia_voice.py` |
| Language | Morning (11:00): Bangla voice and caption. Evening (19:00): Hindi voice, Hinglish caption (owner's 7-day test from 2026-12-22). English line under each caption group in both |
| Length | up to 60 s (owner 2026-12-24). Never speed the voice up with atempo |
| Character | The owner's anime boy, `assets/avatar_src.jpg`, configured in `assets/avatar.json`. The mouth is drawn by code (the image has none), so he talks, blinks and nods |
| Platforms | Instagram Reels, YouTube Shorts and TikTok, posted through Buffer (YouTube: 1 post a day) |
| Topics | Beginner education, trading psychology, market news/recap, myths & mistakes |

## Content rules (never break)

- No "guaranteed profit", "sureshot", "100%" or income promises.
- No buy/sell signal for a real coin or stock. Teach the idea with a neutral example (৳100 buy, ৳95 stop).
- "Not financial advice" + "শুধু শিক্ষার জন্য" on the last scene of every video.
- News videos show the source and date on screen.
- Never use another creator's character, voice, text or clips.

## Growth rules (owner approved 2026-12-28) - these override older lines where they differ

Why: from 2026-12-24 Instagram reach fell to 1-3 a video and TikTok to 50-100 (the 18K candle video was paid promotion, not organic). The videos fail TikTok's first test pool, so the first seconds and the variety must change.

1. **No fixed template.** Every day try a different format and rotate: (a) story/analogy with a code-drawn character (`/home/user/trading-channel/characters/chars.py` cast), (b) myth vs truth, (c) show the maths ("$10 diye shuru korle ashole ki hoy?"), (d) 3 mistakes/reasons (only sometimes, never two days running), (e) teach in 10 seconds ("bishwash hocche na? ekhoni dekhacchi"), (f) short meme 10-20 s, (g) a save-worthy list/checklist. Never the same format two posts in a row.
2. **First 1 second:** movement + a big money number or a shock line on screen and in the first spoken word. No intro, no greeting.
3. **Length 30-40 s before the Telegram end line** (the end line adds about 8 s; memes 10-20 s). About 75-100 words. Never speed the voice up.
4. **One language per account:** from 2026-12-29 both daily slots are BANGLA (the Hindi test ended 2026-12-28). Evening slot keeps the dark look.
5. **Voice:** Cartesia My Voice3. Delivery like a storyteller: very short lines, 0.45-0.6 s pause before a reveal, fast in the story part, slow on the rule, loud on the hook, low on the mystery, questions to the viewer.
6. **Music bed** under the voice (code-made, low, ducked under speech), plus sfx on key words. Recipe: examples/music_bed.py, then the ffmpeg sidechain line in examples/before_after_bn/README.md.
   **Before/after format** (owner liked it 2026-12-28): one change at a time with a glowing wipe line; example examples/before_after_bn/ (make_spec.py, ba_render.py, lines.json).
7. **Mid-video CTA** once ("save kore rakho" or a comment word) besides the end CTA.
8. **Series:** "Day N/30: shunno theke trading" tag on story/teach formats; each episode stands alone with a strong money hook and ends with the next episode's question.
9. **Review every 3 days:** Buffer list_posts includeMetrics for IG + TikTok, per format; after 2 weeks do the best 2-3 formats more. Repost a flop after 5-7 days with a new hook.
10. Retention 7, content rules, NFA line, Telegram end line + JOIN card, trading-only hashtags and AI labels stay as before.


## Cartoon world style (owner approved 2026-12-28) - DEFAULT for every video from 2026-12-29

Use examples/cartoon_v2 (README there) for BOTH slots, morning and evening, Bangla. It replaces the light/dark card look and the
anime avatar for new videos. Story-led episodes of the series "DAY N/30: shunno theke trading" with Rafi and one villain per
trading mistake (FOMO ghost, Leverage snake, ...). Each episode ends with a teaser of the next one, and the next post must be that
episode. Growth rules still apply (first second shock + money number + movement, one mid CTA save, lime flip once at the twist,
comment CTA, Telegram end line + JOIN + NFA). Improve one visible thing every day (new character, new place, better motion,
new sound) and say what was improved in the note to the owner.


## any-idea upgrades (owner approved 2026-12-29)

Every run: if /root/.claude/skills/any-idea is missing, run `bash scripts/setup_any_idea.sh` (if it fails, carry on with the normal pipeline).
It serves the rule "improve one visible thing every day" inside the cartoon world style; it never changes the look, Rafi, voice,
language, length, content rules, NFA, Telegram end line or schedule.
- ADD mode on the cartoon_v2 code: look at a preview frame, list the graphics/motion words already used (see references/upgrade_log.md),
  pick 1-2 NEW words that change the most on a phone (anticipation, overshoot, smear frames, rim light, volumetric beam, bloom,
  depth of field, particles, motion trails...), build them in the PIL code, compare the same frame before/after, keep only if visible.
- Optional: one three.js shot per video (money or chart moment, or a background plate) with
  `ANY_IDEA_BROWSER=/root/.local/bin/headless-shell-anyidea python3 /root/.claude/skills/any-idea/scripts/render.py WORK --seconds N`
  (copy assets/template with vendor/ to WORK first), composited UNDER Rafi, headlines and cards. No Bangla text or sound in it. CPU only:
  test with short stills; skip if slow.
- Before the final render: its "find the 5 worst faults" self-review, plus qa_checklist.md.
- Scheduled runs: nobody approves levels; judge the before/after yourself. Add the word(s) to references/upgrade_log.md and name them in
  the note to the owner (Banglish).


## 60 fps + designed cover/thumbnail (owner order 2026-12-29: "shob shomoi korbe")

- Render every video at 60 fps (fomo.py FPS = REEL_FPS env, default 60; Instagram, TikTok and Shorts accept at most 60, so never 90).
  Render time doubles (about 4 min wall on 4 CPUs): plan for it.
- Never let the platform pick a random frame as the cover. For every video design a cover by code (see
  examples/cartoon_v2/ep02_leverage_snake/cover.py): episode background, Rafi with a strong face, the villain, 2-3 huge words
  (money number + shock), a red money tag, DAY N/30 badge, episode name pill; nothing important near the bottom 15%.
  Look at it at 360x640 before use.
- Append the cover as the last 0.1 s of the video (after the NFA/JOIN scene; concat cover.mp4, mux audio with apad and -t total),
  then set assets[].video.metadata.thumbnailOffset to (total - 0.06 s) in ms on Instagram and TikTok. The first second stays the hook.
- YouTube: Buffer cannot upload a custom thumbnail. Make thumb_yt.jpg (1280x720) too; after the Short is live, try vidIQ
  vidiq_update_video_thumbnail; if the channel is not connected there, tell the owner once.

## All rules together (owner, 2026-12-21)

Every video follows ALL of these at once. None is dropped to make room for another, and none is overused: each tool goes where it fits the beat.

0. **Growth rules 2026-12-28** (above) first.
1. **Fixed decisions + content rules** (above): voice, model, length, no promises, no signals, NFA on the last scene.
2. **Language**: English trading words in English letters; a little Banglish is fine. (Evening video = Hindi, see "Hindi evening video" below.)
3. **Curiosity playbook**: hook in the first words, open loops, voice tags.
4. **Retention 7** (curiosity_playbook.md): all 7 in every script, marked `# R1`…`# R7` in make_spec.
5. **Look by slot** (style_guide.md): light in the morning, dark (`REEL_LOOK=dark`) in the evening, lime flip at the twist.
6. **Toolbox** (style_guide.md): pick the tools the script needs, within the limits in the table.
7. **House style**: Anek Bangla + Montserrat (+ Instrument Serif italic for English accents), tall 760 px cards, English digits in pills, progress bar + chapter bar, punches and shakes, curiosity sfx.
8. **QA** (qa_checklist.md): every item, before every upload.

## Steps

1. **Setup (once per container):** `bash scripts/setup.sh`. It installs Bangla fonts and checks Pillow raqm and ffmpeg.
2. **Topic and script** (do "Topic and script first" below in full before any voice or scene work): pick a topic from the owner's request or that day's research. Write 70-90 Bangla words: a hook with a number or a mistake in the first line, one idea, one simple example, one rule, then end within 3 s of the payoff with the echo line and a one-keyword comment CTA ("কমেন্টে লিখুন RULE"; no PDF/DM promises). Write one English line per caption group (3-7 words a group).
3. **Credits:** call `account_get_usage`. Free plan = 10,000 credits a month, and a 33 s video costs about 430.
4. **Voice:** write the lines to `lines.json` ([text, emotion, speed, volume, pause_after] each; emotion excited/angry/sad/scared/content, speed 0.98-1.15, volume 1.0-1.4, pause 0.25-0.5 s), then `python3 scripts/cartesia_voice.py lines.json <work> bn` (`hi` for Hindi). It writes `voice.mp3` (loudnorm -14) and `words.json` with the word times. The key is a network secret on api.cartesia.ai: send no auth header. The owner said the first try sounded like reading: write SPOKEN language (short lines, '!', '...', questions, talk to the viewer), give each line the emotion it needs, no ElevenLabs tags. Never speed the voice up. If Cartesia answers 402 or a quota error, skip the video and tell the owner. Example: `examples/voice_lines_ten_dollar.py`, `examples/make_spec_ten_dollar.py`, `examples/scenes_ten_dollar.py`.
   **End line (owner 2026-12-24):** after the comment CTA, end with the Telegram line, Bangla "আমার সাথে trading শিখতে, আর একসাথে trading করতে... এখনই join করুন আমার Telegram community-তে! Link bio-তে দেওয়া আছে।" (Hindi: "मेरे साथ trading सीखने के लिए, और साथ में trading करने के लिए... अभी join करो मेरी Telegram community! Link bio में है।"), shown with the JOIN card scene (`join` in examples/scenes_ten_dollar.py) and the NFA badge. Add "Telegram community-তে join করুন, link bio-তে" to the IG/TikTok caption.
5. **Spec:** copy `examples/make_spec_stoploss.py` into the work folder and edit it:
   - `words`: (text, start) from step 4, in your script's spelling.
   - `groups`: (first_index, end_index, "English line").
   - `BLUE_I`: the key-term word indices (blue bold). `ACC_I`: 1-2 emotional words a group (orange serif italic). Print the indices first and check them, because an off-by-one colours the wrong word.
   - `scenes`: one scene per 3-6 s, names mapped to start/end seconds at the sentence boundaries.
   - `beats`: the times when things pop (a number, a line, a check), taken from the word times.
   - `cta`, `sfx`.
   Run it to write `spec.json`.
6. **Scenes:** `scripts/light_render.py` holds the building blocks and the stop-loss video's scenes (`hook`, `mistake`, `define`, `example`, `rule`, `survive`, `cta`). For a new topic, copy the file into the work folder (keep `render.py` and `sfx.py` importable: `sys.path.insert(0, "<skill>/scripts")`). Write new scene methods that use the blocks, and list them in `frame()`. Keep: the background, floaters, `Captions`, `put` blur-in, `avatar`/`bull_at` (the talking character), `pill`, `badge`, `card`, `chart_card`, the icons, the CTA comment box and the NFA badge.
7. **Check by eye:** `ONLY_FRAMES=60,200,400,600,800,960 python3 light_render.py spec.json previews/` renders PNGs. Join them into one sheet and look at it before the full render. Common bugs: glyph boxes (a Latin font given Bangla text or "·"/"●"/"@", or a Bangla font given Latin text: use `FEB` for pure ASCII, `FB` for Bangla, and never mix scripts in one sprite), a card overlapping a big number, a floating icon covering a headline, a wrong word coloured.
8. **Render:** `python3 light_render.py spec.json out/ 4` (about 1-3 minutes on 4 CPUs) writes `out/light_silent.mp4`.
9. **Mix:** `python3 scripts/mix.py spec.json out/light_silent.mp4 out/final.mp4`. It adds a whoosh on every scene change plus the spec's sfx, then mixes at loudnorm -14 LUFS, AAC 192k.
9b. **Check:** go through `references/qa_checklist.md` item by item. Never upload a video that fails a check.
10. **Deliver:** send the MP4 to the owner (SendUserFile, display render), and say in 3-5 Banglish lines what each scene shows. If the owner is building an auto channel, add a line to the post log.

## A new character

If the owner gives a new picture: save it as `assets/avatar_src.jpg` (or point `avatar.json` `src` at it). Find the face box (square, hair to chin), the mouth centre, each eye's centre and size, and a skin colour sampled beside the mouth. Write them to `avatar.json`, then run `python3 scripts/calibrate_avatar.py assets/avatar.json check.png` and look at it: the mouth must sit on the face, and the blink patches must cover the eyes. Only use a picture the owner says is theirs (their own art, photo or logo).

## Files

- `scripts/light_render.py`: the renderer (blocks + the example scenes).
- `scripts/render.py`: shared helpers (fonts, easing, clusters) that light_render imports.
- `scripts/sfx.py`: code-made sounds (whoosh, impact, chime, click, pop, riser, tick, heartbeat, drop, ding, glitch, swoosh_up).
- `scripts/fx.py`: lock box, strike-swap, rays, confetti, count-up, growing checklist.
- `scripts/mix.py`: sfx track + voice mix to the final MP4.
- `scripts/calibrate_avatar.py`: checks an avatar config.
- `scripts/setup.sh`: fonts and checks.
- `assets/avatar_src.jpg`, `assets/avatar.json`: the owner's character.
- `examples/make_spec_stoploss.py`: the spec of the approved first video.
- `examples/make_spec_revenge_hindi.py`, `examples/scenes_revenge_hindi.py`: the Hindi evening example.
- `references/curiosity_playbook.md`: hook, open-loop, Retention 7 and ElevenLabs voice-tag rules.
- `references/style_guide.md`: the visual rules, the two looks, the lime twist and the toolbox.
- `references/reference_scores.md`: the reference reels' ideas scored out of 10.
- `references/qa_checklist.md`: the checks every video must pass before upload.

## Hindi evening video (owner, 2026-12-21: 7-day test from 2026-12-22)

The morning video stays Bangla. The evening video (Instagram + TikTok, 19:00) is Hindi, on the same accounts, for a 7-day test (2026-12-22 to 2026-12-28) that compares Hindi with Bangla. YouTube gets only the morning Bangla video. After the test, keep the evening in Hindi until the owner says otherwise.

- **Voice:** the same Cartesia My Voice3, `scripts/cartesia_voice.py lines.json <work> hi`. Write the script in Devanagari Hindi with English trading words in Latin letters (Stop Loss, Lot, Leverage).
- **Length:** up to 60 s. Never speed the voice up.
- **On screen:** every caption token is Hinglish (Hindi in Latin letters), one token per voice word, so the word times map 1:1. The small English line goes under each group as usual. Pills, cards and stamps are in English or Hinglish (all ASCII, which the Latin fonts render).
- **Spec:** `"nfa_line": "Sirf education ke liye"`, and the CTA `{"typed": "<KEYWORD, e.g. RULE>", "hint": "Add a comment...", "headline": "Comment mein likho RULE"}` (one keyword, no PDF/DM promise; the example video still used "Haan").
- **Post caption:** English, with a comment CTA, "For education only. Not financial advice.", and trading hashtags with some for Hindi viewers (#tradinghindi #sharemarket #stockmarketindia, plus #forextrading #tradingpsychology ...).
- **Example:** `examples/make_spec_revenge_hindi.py` and `examples/scenes_revenge_hindi.py` (Revenge Trading, 2026-12-21, dark look). Every other rule (Retention 7, dark look, toolbox, QA) applies as usual.

## Topic and script first (owner, 2026-12-21)

Finish this whole step before the credits check, the voice, the spec or any scene. No voice is made until the script passes the score.

1. **Viral research.** Run 3-4 WebSearch queries (mode standard) in one turn:
   - which trading topics are going viral this week on TikTok, Reels and Shorts;
   - today's market news (BTC, gold, USD, the Fed, big moves);
   - what beginners keep asking (r/Forex, Quora, comments).

   Note 3 candidate topics, each with its evidence: the source and why people care about it now. Pick the one with the strongest evidence that has not been posted yet (Buffer list_posts) and that fits the rotation. If nothing trending fits safely, take a proven evergreen hook (a mistake, a myth, a number) and say so. Take only the topic and angle from other creators, never their script. Write the topic, the evidence and the angle as a comment at the top of make_spec.py.
2. **Draft.** Write 3 hooks and pick the strongest: a number or a mistake, a curiosity gap, inside the first 1.5 s. Then write the full script with R1-R7 (curiosity_playbook.md "Retention 7").
3. **Score out of 10:**
   - hook;
   - curiosity / open loops;
   - clarity for a beginner;
   - one simple example;
   - facts correct and safe (content rules);
   - all 7 retention rules;
   - length;
   - CTA.

   Rewrite any part that scores under 8 and score it again, for at most 3 rounds. Write the final scores in the make_spec.py comment.
4. **Voice read.** Use short sentences. Write numbers the way the voice should say them. Put v4 tags where the emotion changes. English trading words stay in English letters.
5. Only then: credits, voice, spec, scenes. In the note to the owner, give the topic and one line on why (the evidence).
