#!/bin/bash
cd /home/user/trading-channel/batch
for d in ep24* ep25* ep26* ep27* ep28* ep29* ep30* s2c0* s2c10* s2c1[1-9]* s2c20*; do
  [ -f $d/out/qa.txt ] && continue
  rm -f $d/out/part*.mp4
  echo "== $d $(date -u +%H:%M)"; engine/make_ep.sh $d 2>&1 | tail -4
done
echo ALLDONE
