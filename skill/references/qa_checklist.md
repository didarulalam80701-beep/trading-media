# Check before upload (owner's rule: no mistakes go out)

Do every check. If one fails, fix it and check again. Never upload a video that fails a check. If it cannot be fixed without a second voice generation, stop and tell the owner instead of uploading.

## Script and facts
- [ ] Spelling: every Bangla word is correct and the same spelling as in the voice script. English trading words are in English letters.
- [ ] Facts are true and simple. A news video shows the source and date on screen.
- [ ] No "guaranteed profit", "100%", "sureshot" or income promise. No buy/sell signal for a real coin or stock.
- [ ] "Not financial advice" + "শুধু শিক্ষার জন্য" on the last scene.
- [ ] The hook's promise is paid off in the video (if it says "3 mistakes", all 3 are shown).
- [ ] Retention 7 (curiosity_playbook.md): promise in line 1, a count, best point last and teased early, no intro, a twist at 45-60 %, a rehook line at 40-50 %, the answer delayed (never in the line after the hook), the video ends within 3 s of the payoff (echo line + keyword CTA, no recap after it). All 7 marked R1-R7 in make_spec.

## Voice
- [ ] Listen through the word timestamps: no missing sentence, no repeated line, no tag read out loud (like "pause" spoken as a word).
- [ ] Voice length fits spec duration (voice end + about 1.5 s).

## Picture (preview sheet of 8-12 frames across the whole video, looked at by eye)
- [ ] No glyph boxes (□), no broken Bangla, no Bangla/English mixed in one sprite.
- [ ] Nothing overlaps: card vs big number, avatar vs caption, stamp vs headline, floaters vs text.
- [ ] The right words are blue/orange (print the indices; no off-by-one).
- [ ] Pill numbers are English digits; numbers in the cards match the voice (amounts, counts).
- [ ] Captions change in time with the voice (check 3 random words against their timestamps).
- [ ] Main cards are the tall size (760) and the progress bar is at the top.
- [ ] Look matches the slot (morning light, evening `REEL_LOOK=dark`); in the dark look no white rows or invisible text (scene files use `L.CARD`/`L.ROW`/theme colours).
- [ ] Exactly 1 lime flip, at the twist; chapter bar shown; toolbox tools within their limits (style_guide.md).
- [ ] Something changes on screen at least every 3 s (check scene/beat/punch times: no gap > 3 s).

## Final file
- [ ] ffprobe: 1080x1920, 30 fps, h264 + aac, length 30-40 s, file under 100 MB.
- [ ] Audio: voice clearly louder than the sfx; loudness near -14 LUFS; no silence gap at the start.
- [ ] Watch at least the first 3 s, the reveal and the last 3 s frames.

## Post
- [ ] Caption: curiosity line, comment CTA, "Not financial advice. শুধু শিক্ষার জন্য।", trading-only hashtags, no typos.
- [ ] Right channels and right time (11:00 = all 3; 19:00 = Instagram + TikTok only). YouTube title under 100 characters.
- [ ] After posting, get_post each post: status must be sent/scheduled, not error. Report any error to the owner.
- [ ] Nothing on screen that does not help the viewer understand. No fx.structure_strip bottom bar (banned by the owner).
