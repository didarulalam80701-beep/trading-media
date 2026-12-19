"""Check an avatar config: saves a sheet with the crop box, mouth and eye marks, and the
mouth-open / blink variants. Usage: python3 calibrate_avatar.py avatar.json out.png"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw  # noqa: E402
import light_render as L  # noqa: E402

cfg_path, out = sys.argv[1], sys.argv[2]
L.load_avatar(json.load(open(cfg_path)), os.path.dirname(os.path.abspath(cfg_path)))
src = Image.open(L.AVATAR_SRC).convert("RGB")
d = ImageDraw.Draw(src)
d.rectangle(L.AVATAR_BOX, outline=(0, 120, 255), width=3)
mx, my = L.MOUTH_C
d.ellipse((mx - 5, my - 5, mx + 5, my + 5), fill=(255, 0, 0))
for (cx, cy, w, h) in L.EYES:
    d.ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), outline=(0, 200, 0), width=2)
crop = src.crop(L.AVATAR_BOX).resize((330, 330))
vs = [L.face_variant(lv, b).convert("RGB").resize((330, 330)) for lv, b in ((0, 0), (3, 0), (5, 0), (0, 1))]
sheet = Image.new("RGB", (330 * 5, 330), "white")
for i, im in enumerate([crop] + vs):
    sheet.paste(im, (i * 330, 0))
sheet.save(out)
print("saved", out)
