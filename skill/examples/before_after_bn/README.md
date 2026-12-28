Before/after video 2026-12-28 (posted). After mix.py writes out/mixed.mp4, add the music bed:
python3 ../music_bed.py <duration+0.2> music.wav
ffmpeg -y -i out/mixed.mp4 -i music.wav -filter_complex "[1:a]volume=0.2,aformat=channel_layouts=stereo[m];[0:a]asplit[a1][a2];[m][a1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[a2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k out/final.mp4
