"""Preview sheet: python3 preview.py <ep_dir> -> prev/sheet.png (24 frames: every scene + key beats)."""
import json, os, sys, subprocess
from PIL import Image, ImageDraw
ep = os.path.abspath(sys.argv[1]); s = json.load(open(os.path.join(ep, "spec.json"))); B = s["beats"]; S = s["scenes"]; FPS = 60
ts = [0.05, 0.5]
for n, (a, b) in S.items():
    ts.append(a + 0.35); ts.append(min(b - 0.1, a + (b - a) * 0.75))
for k in ("drop", "rev", "offer", "loss1", "esc", "loss2", "flip", "flip_end", "big", "defeat", "nextv"):
    ts.append(B[k] + 0.3)
ts = sorted(set(round(t, 2) for t in ts if t < s["duration"]))
fr = [int(t * FPS) for t in ts]
env = dict(os.environ, ONLY_FRAMES=",".join(map(str, fr)))
subprocess.run(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ep_engine.py"), "render", ep], env=env, check=True)
cols = 8; w, h = 270, 480; rows = (len(fr) + cols - 1) // cols
sh = Image.new("RGB", (cols * w, rows * (h + 24)), (20, 20, 20)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fr):
    im = Image.open(os.path.join(ep, "prev", f"p_{f:04d}.png")).resize((w, h))
    x, y = (i % cols) * w, (i // cols) * (h + 24); sh.paste(im, (x, y + 24)); d.text((x + 4, y + 4), f"{f / FPS:.2f}s", fill=(255, 255, 0))
sh.save(os.path.join(ep, "prev", "sheet.png")); print(len(fr), "frames")
