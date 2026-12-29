"""DAY 3 designed cover (IG/TikTok cover frame at the end; YouTube thumbnail)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fomo4 as M
from fomo4 import V, F, W, H, put, headline, Image, ImageDraw, rr, INK, font, HEAD, mtext, bull, embers
from PIL import ImageFilter
v = M.V4(json.load(open("spec.json")))
fr = v.layer_view(v.far, 1.15, 540, 980, 0.35, 0.5)
fr.alpha_composite(v.layer_view(v.mid, 1.15, 540, 980, 0.7, 0.8)); fr.alpha_composite(v.layer_view(v.near, 1.15, 540, 980, 1, 1))
fr.alpha_composite(Image.new("RGBA", (W, H), (30, 0, 5, 110)))
A = Image.new("RGBA", (W, H), (0, 0, 0, 0))
spr = v.rafi_sprite(["head", "head", 5, "shock", 0, 0, 0], False)
s2 = spr.resize((int(spr.width * 1.0), int(spr.height * 1.0)))
F._paste_clip(A, s2, int(300 - s2.width / 2), int(1990 - 1128))
bull(A, 800, 1330, 0.8, 0.3, "angry")
embers(A, 0.7, 540, 1450, 1000, 1000, 60, 1.0)
fr.alpha_composite(A); fr.alpha_composite(v.vig1)
put(fr, headline("-$350!", "red", 280), 540, 330)
put(fr, headline("রাগের trade", "white", 160), 540, 560)
put(fr, headline("সব খেল!", "yellow", 200), 540, 760)
put(fr, M.day3(), 140, 140)
pill = rr(660, 110, 55, (255, 210, 40, 255), outline=INK + (255,), width=6)
mtext(ImageDraw.Draw(pill), (330, 56), "Revenge ষাঁড়", 64, INK)
put(fr, pill, 540, 1810)
fr.convert("RGB").save("cover.png")
c = fr.convert("RGB"); yt = Image.new("RGB", (1280, 720))
yt.paste(c.resize((1280, 2276)).crop((0, 600, 1280, 1320)).filter(ImageFilter.GaussianBlur(18))); yt.paste(c.resize((405, 720)), (437, 0))
yt.save("thumb_yt.jpg", quality=92); print("ok")
