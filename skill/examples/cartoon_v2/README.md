# Cartoon world style v2 (owner approved 2026-12-28: "Code style e video", then the "10/10" pass)

DEFAULT style for every video from 2026-12-29 (morning and evening). First video: FOMO ghost, DAY 1/30 (posted 2026-12-28 19:00).

What it has (keep all of it, improve a little every day):
- Dhaka night street in 3 parallax layers (far/mid/near), dark blurred street for chart/phone scenes, a train station, lime twist flip (once).
- Animated Rafi (characters/chars.py with arm_ovr tweening between poses, blink, sway, breathing, squash on change, rim light),
  our own villain (FOMO ghost: tail wave frames, laugh/evil/scared moods, holds a phone). New villains per episode in the same
  flat style (e.g. Leverage snake, draw_snake in fomo2.py).
- Moving camera per scene (zoom/pan keys in spec "cam"), close-up on emotion beats; world goes through the camera, headlines/cards
  stay sharp on a UI layer. Punch zooms, shakes, red flash on loss, white flash on cuts.
- Huge 3D outlined gradient headlines (2-3 words) changing about every second, mixed-script safe (Anton for ASCII, AnekBangla for Bangla).
- DAY N/30 badge top-left, chapter/progress strip at the top, phone chat mockups, live chart (pump/crash), countdown, BUY button with X,
  comment box typing, Telegram card + JOIN + NFA on the last scene.
- Sound: skill sfx + custom (ghost laugh with echo, coins, train, horn, hiss) in audio.py, music bed with an energy envelope
  (near-silent on the suspense pause, lifts after the twist), low drone in tense parts, sidechain-ducked under the voice.
- Next-episode teaser before the Telegram line ("porer porbe: ..."), then make that episode next.

Run (in a new work folder):
  cp ~/.claude/skills/trading-reel-video/examples/cartoon_v2/* . && python3 build_assets.py
  write lines.json -> python3 ~/.claude/skills/trading-reel-video/scripts/cartesia_voice.py lines.json . bn
  edit make_spec2.py (scenes by word index, beats, rafi keyframes, cam keys, bg, heads, sfx/sfx2) -> python3 make_spec2.py
  write new scene methods v2_<scene> in fomo2.py for a new story; preview: ONLY_FRAMES=.. python3 fomo2.py spec.json prev/
  python3 audio.py && python3 fomo2.py spec.json out/ 4   (about 10 min CPU, 3 min wall)
  ffmpeg mix (voice delay 120 ms + sfx_all.wav + music.wav sidechain, loudnorm -14, -t duration): see the command in this README's history
    ffmpeg -y -i out/silent.mp4 -i voice.mp3 -i sfx_all.wav -i music.wav -filter_complex "[1:a]adelay=120|120,aformat=channel_layouts=stereo,apad[v];[2:a]aformat=channel_layouts=stereo[s];[3:a]volume=0.22,aformat=channel_layouts=stereo[m];[v]asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[s][v2][md]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t <duration> out/final.mp4
60 fps and a designed cover frame at the end: see SKILL.md "60 fps + designed cover".
Length: story 30-35 s + teaser + Telegram line (about 45 s total). Never speed up the voice.
