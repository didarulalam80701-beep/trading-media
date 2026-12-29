#!/bin/bash
cd /home/user/trading-channel/batch
for d in s2c11[1-9]_* s2c120_*; do
  [ -f $d/words.json ] && continue
  echo "== $d $(date -u +%H:%M)"
  python3 ~/.claude/skills/trading-reel-video/scripts/cartesia_voice.py $d/lines.json $d bn || { echo "VOICEFAIL $d"; exit 1; }
done
echo VOICEDONE11
