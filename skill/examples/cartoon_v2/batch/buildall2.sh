#!/bin/bash
cd /home/user/trading-channel/batch
until grep -q ALLDONE build7.log 2>/dev/null; do sleep 30; done
for d in s2c2[1-9]_* s2c30_*; do
  [ -f $d/out/qa.txt ] && continue
  rm -f $d/out/part*.mp4
  echo "== $d $(date -u +%H:%M)"; engine/make_ep.sh $d 2>&1 | tail -4
done
echo ALLDONE2
