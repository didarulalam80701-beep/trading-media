"""Designed cover (IG/TikTok cover frame, YouTube thumbnail image)."""
import os, sys, json
os.environ["REEL_FPS"] = os.environ.get("REEL_FPS", "60")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fomo3 as V3m
from fomo3 import V, F, W, H, put, headline, snake, Image, ImageDraw, rr, INK, font, HEAD, mtext, day2, shadowed
spec = json.load(open("spec.json"))
v = V3m.V3(spec)
fr = v.layer_view(v.far, 1.15, 540, 980, 0.35, 0.5)
fr.alpha_composite(v.layer_view(v.mid, 1.15, 540, 980, 0.7, 0.8)); fr.alpha_composite(v.layer_view(v.near, 1.15, 540, 980, 1, 1))
fr.alpha_composite(Image.new("RGBA", (W, H), (20, 0, 10, 90)))
A = Image.new("RGBA", (W, H), (0, 0, 0, 0))
st = ["head", "head", 5, "shock", 0, 0, 0]
spr = v.rafi_sprite(st, False); s2 = spr.resize((int(spr.width * 1.05), int(spr.height * 1.05)))
F._paste_clip(A, s2, int(330 - s2.width / 2), int(1990 - 1128 * 1.05))
snake(A, 0.35, 980, 1450, 0.75, mood="laugh", lunge=0.0)
fr.alpha_composite(A); fr.alpha_composite(v.vig1)
put(fr, headline("100x", "red", 300), 540, 330)
put(fr, headline("মাত্র 1%-এ", "white", 170), 540, 560)
put(fr, headline("সব শেষ!", "yellow", 210), 540, 760)
tag = rr(560, 150, 40, (226, 40, 50, 255), outline=(255, 255, 255, 255), width=8)
ImageDraw.Draw(tag).text((280, 78), "-$100", font=font(HEAD, 120), fill=(255, 255, 255), anchor="mm")
put(fr, tag, 760, 1000, 1, -6)
put(fr, day2(), 140, 140)
pill = rr(620, 110, 55, (255, 210, 40, 255), outline=INK + (255,), width=6)
mtext(ImageDraw.Draw(pill), (310, 56), "Leverage সাপ", 64, INK)
put(fr, pill, 540, 1810)
fr.convert("RGB").save("cover.png"); fr.convert("RGB").resize((1280, 2276)).crop((0, 0, 1280, 2276))
# YouTube 16:9 thumbnail version
yt = Image.new("RGB", (1280, 720), (20, 10, 20)); c = fr.convert("RGB")
bg = c.resize((1280, 2276)).crop((0, 600, 1280, 1320)).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(18)); yt.paste(bg)
yt.paste(c.resize((405, 720)), (437, 0)); yt.save("thumb_yt.jpg", quality=92)
print("ok")
