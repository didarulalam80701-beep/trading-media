#!/bin/bash
cd /home/user/trading-channel/batch
while pgrep -f "buildall8.sh" >/dev/null; do sleep 30; done
for d in s2c7[1-9]_* s2c80_* s2c8[1-9]_* s2c90_* s2c9[1-9]_* s2c100_*; do
  [ -f $d/out/qa.txt ] && continue
  pgrep -f "make_ep.sh $d" >/dev/null && continue
  echo "== $d $(date -u +%H:%M)"
  rm -f $d/out/part*.mp4
  engine/make_ep.sh $d || echo "FAIL $d"
done
echo ALLDONE9
