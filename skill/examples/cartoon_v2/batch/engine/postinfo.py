import json, os, sys
from PIL import Image
d = sys.argv[1]; e = json.load(open(f"{d}/ep.json")); q = open(f"{d}/out/qa.txt").read()
print([l for l in q.splitlines() if "duration" in l or "freez" in l or "LUFS" in l])
print("size", os.path.getsize(f"{d}/out/final.mp4"))
print("title", e["title"] + " #shorts")
c = e["caption"]; y = c.replace("Telegram community-তে join করুন, link bio-তে।\n\n", "") + " #shorts"
print("CAP", json.dumps(c, ensure_ascii=False)); print("YT", json.dumps(y, ensure_ascii=False))
Image.open(f"{d}/cover.png").resize((300, 533)).save(f"/tmp/claude-0/s/238039904347/scratchpad/{d[:4]}.png")
