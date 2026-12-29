"""Test scene in a 'cartoon world' style with our own art: Dhaka street at dusk, Rafi, FOMO ghost, big headline."""
import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, "/home/user/trading-channel/characters")
import chars
S = 2; W, H = 1080 * S, 1920 * S
FONT = "/usr/share/fonts/truetype/montserrat/Montserrat-Black.ttf"
import glob
LAYERS = {}
cands = glob.glob("/usr/share/fonts/**/Montserrat*Black*.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/Anton*.ttf", recursive=True) + glob.glob("/root/.claude/skills/trading-reel-video/**/*.ttf", recursive=True)
BN = [f for f in glob.glob("/usr/share/fonts/**/AnekBangla*.ttf", recursive=True) + glob.glob("/root/.claude/skills/trading-reel-video/**/AnekBangla*.ttf", recursive=True)]
def pick(names, pool):
    for n in names:
        for f in pool:
            if n.lower() in f.lower(): return f
    return pool[0]
HEAD = pick(["Anton", "Black", "ExtraBold"], cands)
BNF = pick(["ExtraBold", "Bold", ""], BN) if BN else HEAD
rnd = random.Random(7)

def vgrad(w, h, stops):
    y = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = ((y >= p0) & (y <= p1)).astype(float)
        k = np.clip((y - p0) / max(1e-6, p1 - p0), 0, 1)
        col = np.array(c0) * (1 - k[..., None]) + np.array(c1) * k[..., None]
        out += m[..., None] * col
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8).repeat(w, 1) if out.shape[1] == 1 else out.astype(np.uint8))

img = vgrad(1, H, [(0, (52, 34, 86)), (0.22, (150, 70, 110)), (0.40, (246, 150, 90)), (0.52, (255, 200, 130)), (1.0, (255, 200, 130))]).resize((W, H)).convert("RGBA")
d = ImageDraw.Draw(img)
# sun glow
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
gd.ellipse((W * 0.30, H * 0.30, W * 0.70, H * 0.52), fill=(255, 220, 150, 160)); g = g.filter(ImageFilter.GaussianBlur(120)); img.alpha_composite(g)
HOR = int(H * 0.50)

sd_ = ImageDraw.Draw(img)
for i in range(70):
    x = rnd.uniform(0, W); y = rnd.uniform(0, H * 0.25); r_ = rnd.uniform(1.5, 4) * S
    sd_.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(255, 240, 220, int(rnd.uniform(90, 220))))
mg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); mgd = ImageDraw.Draw(mg)
mgd.ellipse((W * 0.70, H * 0.20, W * 0.86, H * 0.29), fill=(255, 245, 220, 255)); mgd.ellipse((W * 0.74, H * 0.195, W * 0.90, H * 0.285), fill=(0, 0, 0, 0))
img.alpha_composite(mg.filter(ImageFilter.GaussianBlur(30))); img.alpha_composite(mg)
# mosque dome + minarets on the skyline
mq = Image.new("RGBA", (W, H), (0, 0, 0, 0)); md = ImageDraw.Draw(mq); mc = (84, 50, 88, 255)
bx, by = W * 0.50, H * 0.50 - 330 * S
md.rectangle((bx - 170 * S, by, bx + 170 * S, H * 0.50), fill=mc)
md.ellipse((bx - 130 * S, by - 150 * S, bx + 130 * S, by + 90 * S), fill=mc)
md.polygon([(bx - 12 * S, by - 140 * S), (bx, by - 220 * S), (bx + 12 * S, by - 140 * S)], fill=mc)
for mx in (bx - 230 * S, bx + 230 * S):
    md.rectangle((mx - 22 * S, by - 260 * S, mx + 22 * S, H * 0.50), fill=mc)
    md.polygon([(mx - 30 * S, by - 260 * S), (mx, by - 340 * S), (mx + 30 * S, by - 260 * S)], fill=mc)
    md.rectangle((mx - 34 * S, by - 120 * S, mx + 34 * S, by - 100 * S), fill=mc)
img.alpha_composite(mq)
# far skyline
def skyline(base, hmin, hmax, col, win, seed, step=(60, 160)):
    r = random.Random(seed); x = -40
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    while x < W:
        bw = r.randint(*step) * S; bh = r.randint(hmin, hmax) * S
        ld.rectangle((x, base - bh, x + bw, base), fill=col)
        if r.random() < 0.3: ld.rectangle((x + bw * 0.3, base - bh - 40 * S, x + bw * 0.38, base - bh), fill=col)  # water tank pipe
        if win:
            for wy in range(base - bh + 24 * S, base - 20 * S, 46 * S):
                for wx in range(int(x + 14 * S), int(x + bw - 20 * S), 34 * S):
                    if r.random() < 0.45:
                        ld.rectangle((wx, wy, wx + 14 * S, wy + 20 * S), fill=(255, 196, 110, 255) if r.random() < 0.8 else (150, 220, 255, 255))
        x += bw + r.randint(0, 6) * S
    return lay
img.alpha_composite(skyline(HOR, 120, 330, (92, 58, 92, 255), True, 1))
haze = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(haze).rectangle((0, HOR - 200 * S, W, HOR), fill=(255, 170, 120, 70))
img.alpha_composite(haze.filter(ImageFilter.GaussianBlur(60)))

LAYERS['far'] = img; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
# near buildings both sides with perspective
d = ImageDraw.Draw(img)
def side(left):
    for k in range(3, -1, -1):
        wdt = int(W * (0.13 + 0.05 * k)); top = int(H * (0.30 - 0.06 * k)); bot = int(HOR + (H - HOR) * (0.15 + 0.22 * k))
        x0 = int(W * 0.30 - sum(W * (0.13 + 0.05 * j) for j in range(k + 1)) + W * 0.0)
        x0 = int(W * (0.36 - 0.12 * k)) - wdt if left else int(W * (0.64 + 0.12 * k))
        shade = 70 - 10 * k
        d.rectangle((x0, top, x0 + wdt, bot), fill=(shade + 30, shade, shade + 34, 255))
        d.rectangle((x0 - 10 * S, top - 16 * S, x0 + wdt + 10 * S, top), fill=(shade + 10, shade - 14, shade + 16, 255))
        r2 = random.Random(k * 3 + left)
        for wy in range(top + 60 * S, bot - 120 * S, int((110 + 30 * k) * S)):
            for j in range(2):
                fx = x0 + wdt * (0.14 + 0.46 * j); fw = wdt * 0.32; fh = (60 + 20 * k) * S
                lit = r2.random() < 0.6
                d.rectangle((fx, wy, fx + fw, wy + fh), fill=(255, 190, 100, 255) if lit else (40, 30, 50, 255))
                d.rectangle((fx - 6 * S, wy + fh, fx + fw + 6 * S, wy + fh + 12 * S), fill=(30, 22, 36, 255))
for left in (True, False): side(left)
# road with perspective
d.polygon([(0, H), (W, H), (W * 0.62, HOR), (W * 0.38, HOR)], fill=(70, 56, 72, 255))
for i in range(14):
    y0 = HOR + (H - HOR) * (i / 14) ** 1.6; y1 = HOR + (H - HOR) * ((i + 0.5) / 14) ** 1.6
    wd = 6 + 30 * (i / 14)
    d.polygon([(W / 2 - wd * S / 2 * (y0 - HOR) / (H - HOR) * 3, y0), (W / 2 + wd * S / 2 * (y0 - HOR) / (H - HOR) * 3, y0),
               (W / 2 + wd * S / 2 * (y1 - HOR) / (H - HOR) * 3, y1), (W / 2 - wd * S / 2 * (y1 - HOR) / (H - HOR) * 3, y1)], fill=(240, 210, 150, 200))
# wet reflections
ref = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(ref)
for i in range(40):
    x = rnd.uniform(W * 0.15, W * 0.85); y = rnd.uniform(HOR + 100 * S, H)
    rd.ellipse((x - 30 * S, y - 4 * S, x + 30 * S, y + 4 * S), fill=(255, 190, 120, 90))
img.alpha_composite(ref.filter(ImageFilter.GaussianBlur(6)))

LAYERS['mid'] = img; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
# power lines (Dhaka)
d = ImageDraw.Draw(img)
for k in range(5):
    pts = [(x, H * 0.16 + k * 26 * S + 120 * S * math.sin(math.pi * x / W)) for x in range(0, W + 20, 40)]
    d.line(pts, fill=(25, 18, 30, 255), width=3 * S)
d.rectangle((W * 0.93, H * 0.10, W * 0.93 + 22 * S, H * 0.86), fill=(30, 22, 34, 255))

# string lights across the street
sl_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sld = ImageDraw.Draw(sl_)
for row, (yb, sag) in enumerate(((H * 0.33, 70 * S), (H * 0.40, 50 * S))):
    pts = [(x, yb + sag * math.sin(math.pi * x / W)) for x in range(0, W + 1, 8 * S)]
    sld.line(pts, fill=(40, 26, 40, 255), width=2 * S)
    for i, (x, y) in enumerate(pts[::6]):
        col = [(255, 210, 90), (255, 120, 90), (120, 230, 160), (120, 190, 255)][(i + row) % 4]
        sld.ellipse((x - 9 * S, y, x + 9 * S, y + 18 * S), fill=col + (255,))
glow_ = sl_.filter(ImageFilter.GaussianBlur(14)); img.alpha_composite(glow_); img.alpha_composite(sl_)
# Bangla shop signs on the left buildings
d = ImageDraw.Draw(img)
for (x, y, w_, txt, bg) in ():
    d.rounded_rectangle((x, y, x + w_ * S, y + 80 * S), 12 * S, fill=bg + (255,), outline=(255, 240, 200, 255), width=4 * S)
    d.text((x + w_ * S / 2, y + 40 * S), txt, font=ImageFont.truetype(BNF, 40 * S), fill=(255, 255, 255, 255), anchor="mm")
# street lamps
lp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lpd = ImageDraw.Draw(lp)
for (x, top) in ((W * 0.34, H * 0.47), (W * 0.66, H * 0.47)):
    lpd.ellipse((x - 90 * S, top - 80 * S, x + 90 * S, top + 80 * S), fill=(255, 200, 110, 140))
img.alpha_composite(lp.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(img)
for (x, top) in ((W * 0.34, H * 0.47), (W * 0.66, H * 0.47)):
    d.rectangle((x - 5 * S, top, x + 5 * S, HOR + 150 * S), fill=(30, 22, 34, 255)); d.ellipse((x - 20 * S, top - 16 * S, x + 20 * S, top + 16 * S), fill=(255, 230, 160, 255))
# tea stall on the left
sx, sy = int(W * 0.70), int(H * 0.70)
d.rectangle((sx, sy, sx + 300 * S, sy + 200 * S), fill=(120, 70, 40, 255))
d.polygon([(sx - 30 * S, sy), (sx + 330 * S, sy), (sx + 300 * S, sy - 60 * S), (sx, sy - 60 * S)], fill=(200, 60, 50, 255))
for j in range(6): d.rectangle((sx - 30 * S + j * 60 * S, sy - 4 * S, sx + j * 60 * S, sy + 26 * S), fill=(240, 230, 210, 255) if j % 2 else (200, 60, 50, 255))
d.text((sx + 150 * S, sy + 80 * S), "চা", font=ImageFont.truetype(BNF, 70 * S), fill=(255, 220, 150, 255), anchor="mm")
lamp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lamp).ellipse((sx + 60 * S, sy - 40 * S, sx + 240 * S, sy + 120 * S), fill=(255, 200, 100, 120))
img.alpha_composite(lamp.filter(ImageFilter.GaussianBlur(40)))

LAYERS['near'] = img; img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
# vignette
vy, vx = np.ogrid[:H, :W]; r = np.sqrt(((vx - W / 2) / (W / 2)) ** 2 + ((vy - H / 2) / (H / 2)) ** 2)
vig = Image.fromarray((np.clip((r - 0.6) * 220, 0, 170)).astype(np.uint8))
dark = Image.new("RGBA", (W, H), (20, 10, 30, 255)); dark.putalpha(vig); img.alpha_composite(dark)


LAYERS['vig'] = img

def ghost(mood='evil', phase=0.0):
    gw, gh = 560 * S, 760 * S
    gimg = Image.new("RGBA", (gw, gh), (0, 0, 0, 0)); gd = ImageDraw.Draw(gimg)
    body = [(gw * 0.5 + gw * 0.42 * math.cos(a), gh * 0.36 + gh * 0.30 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 40)]
    tail = []
    for i in range(41):
        x = gw * 0.92 - i * gw * 0.84 / 40
        y = gh * 0.72 + 40 * S * math.sin(i * 0.9 + phase)
        tail.append((x, y))
    poly = body + [(gw * 0.92, gh * 0.36)] + tail + [(gw * 0.08, gh * 0.36)]
    glow = Image.new("RGBA", (gw, gh), (0, 0, 0, 0)); ImageDraw.Draw(glow).polygon(poly, fill=(80, 255, 140, 200))
    gimg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    for ax in (0.075, 0.925):
        gd.ellipse((gw * ax - 36 * S, gh * 0.42, gw * ax + 36 * S, gh * 0.42 + 80 * S), fill=(150, 255, 190, 255))
    gd.polygon(poly, fill=(150, 255, 190, 255))
    # dollar eyes
    for ex in ((0.36, 0.64) if mood != 'laugh' else ()):
        cx, cy = gw * ex, gh * 0.30
        gd.ellipse((cx - 62 * S, cy - 70 * S, cx + 62 * S, cy + 70 * S), fill=(255, 255, 255, 255), outline=(20, 60, 40, 255), width=6 * S)
        gd.text((cx, cy), "$", font=ImageFont.truetype(HEAD, 110 * S), fill=(20, 150, 70, 255), anchor="mm")
    if mood == 'laugh':
        for ex in (0.36, 0.64):
            cx, cy = gw * ex, gh * 0.30
            gd.arc((cx - 60 * S, cy - 40 * S, cx + 60 * S, cy + 50 * S), 200, 340, fill=(20, 60, 40, 255), width=16 * S)
        gd.chord((gw * 0.26, gh * 0.33, gw * 0.74, gh * 0.64), 0, 180, fill=(40, 20, 40, 255))
        gd.ellipse((gw * 0.40, gh * 0.52, gw * 0.60, gh * 0.62), fill=(230, 80, 100, 255))
        for i in range(7):
            x = gw * 0.29 + i * gw * 0.06
            gd.polygon([(x, gh * 0.485), (x + gw * 0.03, gh * 0.54), (x + gw * 0.06, gh * 0.485)], fill=(255, 255, 255, 255))
    elif mood == 'evil':
        gd.line([(gw * 0.24, gh * 0.15), (gw * 0.44, gh * 0.21)], fill=(20, 60, 40, 255), width=16 * S)
        gd.line([(gw * 0.76, gh * 0.15), (gw * 0.56, gh * 0.21)], fill=(20, 60, 40, 255), width=16 * S)
        gd.chord((gw * 0.30, gh * 0.36, gw * 0.70, gh * 0.56), 0, 180, fill=(40, 20, 40, 255))
        for i in range(6):
            x = gw * 0.33 + i * gw * 0.065
            gd.polygon([(x, gh * 0.46), (x + gw * 0.03, gh * 0.53), (x + gw * 0.06, gh * 0.46)], fill=(255, 255, 255, 255))
    else:
        gd.line([(gw * 0.24, gh * 0.20), (gw * 0.44, gh * 0.14)], fill=(20, 60, 40, 255), width=16 * S)
        gd.line([(gw * 0.76, gh * 0.20), (gw * 0.56, gh * 0.14)], fill=(20, 60, 40, 255), width=16 * S)
        gd.ellipse((gw * 0.43, gh * 0.40, gw * 0.57, gh * 0.54), fill=(40, 20, 40, 255))
        gd.ellipse((gw * 0.80, gh * 0.12, gw * 0.86, gh * 0.20), fill=(120, 200, 255, 255))
    # outline
    a = gimg.split()[3].point(lambda v: 255 if v > 200 else 0).filter(ImageFilter.MaxFilter(9))
    ol = Image.new("RGBA", (gw, gh), (20, 60, 40, 255)); ol.putalpha(a)
    ol.alpha_composite(gimg)
    return ol
