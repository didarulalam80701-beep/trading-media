# Batch episodes (owner order 2026-12-29)

Videos are made 10 at a time, back to back, and each batch is scheduled with vidIQ as soon as it passes QA. Nobody waits for posts or views. This continues past 100 videos (up to 150-200) until the Cartesia credit runs out.

## Work folder

The work folder is `/home/user/trading-channel/batch`.

The `engine/` folder holds the code and the assets:
- `ep_engine.py`, `villains.py`, `audio_ep.py`, `preview.py`
- `fomo2.py`, `fomo3.py`, `fomo4.py`, `art2.py` from ep03
- `L_*.png`, `ghost/`, `rafi_cache/`

`episodes.py` holds the configs for one batch, as an `EPS` list.

If `engine/` is missing (new container), rebuild it:
1. Copy `fomo2.py`, `fomo3_bloom.py` (as `fomo3.py`) and `fomo4.py` from `ep03_revenge_bull`.
2. Run `build_assets.py` to make the `L_*.png` and `ghost/` assets.
3. Add the files from this folder's `engine/` (it is the current copy of the code).

## Story template (13 lines = 13 scenes)

| # | Scene | What it shows |
|---|---|---|
| 1 | hook | money number + shock |
| 2 | name | villain reveal |
| 3 | offer | villain bubble 1 |
| 4 | trade1 | first loss |
| 5 | quad | villain escalates (bubble 2, motion-smear lunge) |
| 6 | loss2 | second loss |
| 7 | save | save CTA |
| 8 | truth | twist with the lime flip |
| 9 | rule | rule card |
| 10 | calm | 3 fix chips, villain defeated |
| 11 | cta | comment CTA |
| 12 | next | next-episode teaser |
| 13 | join | Telegram line |

`ep.json` gives:
- the lines
- `anch`: [line, word substring, nth]
- `heads`
- `bal` (3 balances) and `loss` (2 losses)
- `offer1` / `offer2`
- `rule`: [title, big ASCII text, bottom text]
- `chips`
- `twist`, `cover`, `title`, `caption`

Each villain in `villains.py` has the moods evil, laugh and sad, plus a silhouette. Each villain also brings its own theme effect, an any-idea word (`FXWORD` in `ep_engine.py`).

## Steps for one episode

```
python3 episodes.py
python3 ~/.claude/skills/trading-reel-video/scripts/cartesia_voice.py epX/lines.json epX bn
```
Check that each line's word count matches its segs.

```
python3 engine/ep_engine.py spec epX
python3 engine/preview.py epX
```
Look at `prev/sheet.png` by eye.

```
python3 engine/ep_engine.py render epX 4
python3 engine/audio_ep.py epX
python3 engine/ep_engine.py cover epX
```
Then append the 0.1 s cover, mix (SKILL.md command) and run QA: ffprobe, freezedetect, loudness about -14 LUFS.

## Scheduling

1. Upload with `vidiq_video_upload`.
2. Create a draft with `vidiq_social_post_draft_create` for IG, TikTok and YouTube (title, categoryId 27, `privacyStatus` public, `containsSyntheticMedia` true).
3. TikTok settings: `PUBLIC_TO_EVERYONE`, `allowComment` true, `musicUsageConfirmed` true (owner accepted 2026-12-29), `isAiGenerated` true.
4. Publish with `vidiq_social_post_publish`.
5. Slots: 11:00 and 19:00 Dhaka, the next free ones.

## Batches so far
- `episodes.py` DAY 4-13, `episodes2.py` DAY 14-23, `episodes3.py` DAY 24-30 (series 1 "শূন্য থেকে trading").
- `episodes_s2.py` series 2 "Chart গোয়েন্দা" CASE 1-10: same template, plus `badge`, `helper: detective`, the lens at the twist and `caption2`.
- `engine/postinfo.py <ep>` prints the QA, title and captions; `engine/vidiq_put.sh` sends the file to vidIQ's upload URL.
