#!/usr/bin/env bash
# Fonts and checks for the trading reel renderer.
set -e
if ! fc-list | grep -q "NotoSansBengali-Bold"; then
  apt-get update -qq && apt-get install -y -qq fonts-noto-core fonts-noto-ui-core >/dev/null
fi
for f in NotoSansBengali-Bold NotoSansBengali-Regular NotoSerifBengali-Regular NotoSans-Bold NotoSans-Regular NotoSans-Italic; do
  fc-list | grep -q "$f" || echo "MISSING FONT: $f"
done
python3 -c "from PIL import features; assert features.check('raqm'), 'Pillow needs raqm for Bangla shaping'; print('raqm ok')"
python3 -c "import numpy, PIL; print('numpy + pillow ok')"
command -v ffmpeg >/dev/null && echo "ffmpeg ok" || echo "MISSING: ffmpeg (apt-get install -y ffmpeg)"

# any-idea skill (owner approved 2026-12-29): graphics-upgrade words, optional three.js plates
[ -f /root/.claude/skills/any-idea/SKILL.md ] || bash "$(dirname "$0")/setup_any_idea.sh"
