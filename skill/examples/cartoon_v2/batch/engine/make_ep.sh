#!/bin/bash
# full build of one episode after spec + preview check: render, audio, cover, mix, QA -> out/final.mp4 + out/qa.txt
set -e
EP=$(cd "$1" && pwd); ENG=$(cd "$(dirname "$0")" && pwd)
python3 $ENG/ep_engine.py render $EP 4
python3 $ENG/audio_ep.py $EP
python3 $ENG/ep_engine.py cover $EP
cd $EP
DUR=$(python3 -c "import json;print(json.load(open('spec.json'))['duration'])")
ffmpeg -v error -y -loop 1 -i cover.png -t 0.1 -r 60 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p out/cover.mp4
printf "file '%s'\nfile '%s'\n" $EP/out/silent.mp4 $EP/out/cover.mp4 > out/cc.txt
ffmpeg -v error -y -f concat -safe 0 -i out/cc.txt -c copy out/silent_c.mp4
T=$(python3 -c "print($DUR+0.1)")
ffmpeg -v error -y -i out/silent_c.mp4 -i voice.mp3 -i sfx_all.wav -i music.wav -filter_complex "[1:a]adelay=120|120,aformat=channel_layouts=stereo,apad[v];[2:a]aformat=channel_layouts=stereo,apad[s];[3:a]volume=0.22,aformat=channel_layouts=stereo,apad[m];[v]asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[s][v2][md]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t $T out/final.mp4
{
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration,size -of compact out/final.mp4
ffmpeg -i out/final.mp4 -vf freezedetect=n=0.003:d=3 -map 0:v -f null - 2>&1 | grep -c freeze_start | sed 's/^/freezes=/'
ffmpeg -i out/final.mp4 -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
} > out/qa.txt
cat out/qa.txt
rm -f out/part*.mp4
