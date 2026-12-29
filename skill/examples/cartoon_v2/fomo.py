"""Video 20 (Bangla): first 'cartoon world' style video (owner approved the style 2026-12-28, 'Code style e video').
Story format: Rafi, the FOMO ghost (our own villain), Dhaka night street, huge headlines, a new visual every ~1 s.
Usage: python3 fomo.py spec.json out_dir [workers]   |   ONLY_FRAMES=1,2,3 python3 fomo.py spec.json previews/"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, "/root/.claude/skills/trading-reel-video/scripts")
from render import clusters  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
FPS = int(os.environ.get("REEL_FPS", "60"))  # owner 2026-12-29: 60 fps (IG/TikTok/Shorts max)
FD = "/root/.claude/skills/trading-reel-video/assets/fonts/"
HEAD, BNF = FD + "Anton-Regular.ttf", FD + "AnekBangla-ExtraBold.ttf"
INK = (28, 18, 22)
GRADS = {"yellow": ((255, 242, 120), (255, 150, 30)), "red": ((255, 140, 120), (225, 30, 45)),
         "green": ((190, 255, 200), (40, 205, 110)), "white": ((255, 255, 255), (205, 228, 255)),
         "ink": ((30, 30, 36), (10, 10, 14))}
_fc = {}


def font(p, s):
    k = (p, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def back_out(x):
    x = clamp(x); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def segs(word):
    """Split a word into runs of ASCII / non-ASCII so each run gets a font that has its glyphs."""
    out, cur, asc = [], "", None
    for ch in word:
        a = ch.isascii()
        if cur and a != asc:
            out.append((cur, asc)); cur = ""
        cur += ch; asc = a
    if cur:
        out.append((cur, asc))
    return out


def text_mask(text, size, stroke=0):
    """Mixed-script text as an L mask (one font per script run). Returns mask, (w, h)."""
    runs = []
    for wi, w in enumerate(text.split(" ")):
        for s, a in segs(w):
            runs.append((s, a))
        runs.append((" ", True))
    runs = runs[:-1]
    pieces, x = [], 0
    for s, a in runs:
        f = font(HEAD if a else BNF, int(size * (1.0 if a else 0.78)))
        bb = f.getbbox(s, stroke_width=stroke)
        adv = f.getlength(s)
        pieces.append((s, f, x, bb))
        x += adv
    tw = int(x + stroke * 2 + 20)
    th = int(size * 1.5 + stroke * 2)
    m = Image.new("L", (tw, th), 0); d = ImageDraw.Draw(m)
    base = int(size * 1.12) + stroke
    for s, f, px, bb in pieces:
        d.text((px + stroke + 10, base), s, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    bb = m.getbbox() or (0, 0, 1, 1)
    return m, bb


def vgrad(w, h, c0, c1):
    k = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c0, np.float32) * (1 - k) + np.array(c1, np.float32) * k
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8))


_hc = {}


def headline(text, color="yellow", size=150, maxw=1000):
    key = (text, color, size)
    if key in _hc:
        return _hc[key]
    st = max(6, size // 14)
    fill, bb = text_mask(text, size, 0)
    strk, _ = text_mask(text, size, st)
    box = strk.getbbox()
    fill, strk = fill.crop(box), strk.crop(box)
    w, h = strk.size
    ext = max(4, size // 22)
    pad = 30
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2 + ext), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); shm = Image.new("L", out.size, 0); shm.paste(strk, (pad, pad + ext + 6))
    sh.putalpha(shm.point(lambda v: int(v * 0.55))); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    dark = (90, 30, 10) if color != "ink" else (255, 255, 255)
    olc = INK if color != "ink" else (255, 255, 255)
    for k in range(ext, 0, -1):
        lay = Image.new("RGBA", (w, h), dark + (255,)); lay.putalpha(strk); out.alpha_composite(lay, (pad, pad + k))
    lay = Image.new("RGBA", (w, h), olc + (255,)); lay.putalpha(strk); out.alpha_composite(lay, (pad, pad))
    g = vgrad(w, h, *GRADS[color]).convert("RGBA"); g.putalpha(fill); out.alpha_composite(g, (pad, pad))
    if out.width > maxw:
        k = maxw / out.width; out = out.resize((maxw, int(out.height * k)), Image.LANCZOS)
    _hc[key] = out
    return out


_sc = {}


def scaled(key, spr, sc):
    sc = round(sc, 3)
    if abs(sc - 1) < 0.004:
        return spr
    k = (key, sc)
    if k not in _sc:
        if len(_sc) > 600:
            _sc.clear()
        _sc[k] = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
    return _sc[k]


def put(fr, spr, cx, cy, sc=1.0, rot=0.0, alpha=1.0, key=None, anchor="c"):
    if alpha <= 0.01 or sc <= 0.01:
        return
    s = scaled(key or id(spr), spr, sc) if key or sc != 1 else spr
    if abs(rot) > 0.2:
        s = s.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 0.99:
        s = s.copy(); s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    x = int(cx - s.width / 2)
    y = int(cy - s.height / 2) if anchor == "c" else int(cy - s.height)
    fr.alpha_composite(s, (x, y)) if 0 <= x and 0 <= y and x + s.width <= W and y + s.height <= H else _paste_clip(fr, s, x, y)


def _paste_clip(fr, s, x, y):
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(s.width, W - x), min(s.height, H - y)
    if x1 <= x0 or y1 <= y0:
        return
    fr.alpha_composite(s.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def pop(t, t0, dur=0.22):
    """scale + alpha of a pop-in at t0."""
    if t < t0:
        return 0.0, 0.0
    q = (t - t0) / dur
    return (0.55 + 0.45 * back_out(q)) if q < 1 else 1.0, clamp(q * 3)


def rr(w, h, r, fill, outline=None, width=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=width)
    return im


def shadowed(im, blur=16, dy=14, op=0.45):
    pad = blur * 2 + abs(dy)
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(im.split()[3].point(lambda v: int(v * op)))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)) if False else sh, (pad, pad + dy))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


def mtext(d, xy, text, size, fill, anchor="mm"):
    """Draw mixed-script text centred at xy on a draw context (runs side by side)."""
    runs = []
    for w in text.split(" "):
        runs += segs(w); runs.append((" ", True))
    runs = runs[:-1]
    fs = [(s, font(HEAD if a else BNF, int(size * (1.0 if a else 0.8)))) for s, a in runs]
    tw = sum(f.getlength(s) for s, f in fs)
    x = xy[0] - tw / 2 if anchor == "mm" else xy[0]
    for s, f in fs:
        d.text((x, xy[1]), s, font=f, fill=fill, anchor="lm")
        x += f.getlength(s)


# ------------------------------------------------------------------ static art
def load(p):
    return Image.open(os.path.join(BASE, p)).convert("RGBA")


def make_station():
    im = vgrad(W, H, (40, 30, 80), (250, 150, 100)).convert("RGBA")
    d = ImageDraw.Draw(im)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((240, 700, 840, 1300), fill=(255, 210, 140, 170))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    r = np.random.default_rng(3); x = -20
    while x < W:  # far city
        bw = int(r.integers(60, 150)); bh = int(r.integers(120, 360))
        d.rectangle((x, 1000 - bh, x + bw, 1000), fill=(80, 50, 90))
        for wy in range(1000 - bh + 20, 990, 40):
            for wx in range(x + 10, x + bw - 14, 28):
                if r.random() < 0.4:
                    d.rectangle((wx, wy, wx + 10, wy + 16), fill=(255, 200, 120))
        x += bw + 4
    d.rectangle((0, 1000, W, 1120), fill=(70, 52, 70))  # ground behind tracks
    for y, c in ((1110, (90, 80, 90)), (1290, (90, 80, 90))):
        d.rectangle((0, y, W, y + 14), fill=(160, 160, 175))
    for x in range(-20, W, 60):
        d.rectangle((x, 1100, x + 26, 1320), fill=(70, 50, 45))
    for y in (1150, 1260):
        d.rectangle((0, y, W, y + 10), fill=(200, 200, 215))
    d.rectangle((0, 1330, W, H), fill=(120, 110, 125))  # platform
    d.rectangle((0, 1330, W, 1356), fill=(250, 210, 60))
    for x in range(0, W, 120):
        d.rectangle((x, 1356, x + 60, 1366), fill=(40, 30, 40))
    d.polygon([(0, 0), (W, 0), (W, 180), (0, 260)], fill=(50, 40, 60))  # roof
    for x in (120, 960):
        d.rectangle((x - 16, 200, x + 16, 1330), fill=(50, 40, 60))
    d.rounded_rectangle((330, 560, 750, 660), 16, fill=(20, 24, 40), outline=(255, 210, 90), width=5)
    mtext(d, (540, 610), "প্ল্যাটফর্ম ১", 54, (255, 220, 120))
    vy, vx = np.ogrid[:H, :W]
    rad = np.sqrt(((vx - W / 2) / (W / 2)) ** 2 + ((vy - H / 2) / (H / 2)) ** 2)
    dk = Image.new("RGBA", (W, H), (20, 10, 30, 255)); dk.putalpha(Image.fromarray(np.clip((rad - 0.7) * 260, 0, 170).astype(np.uint8)))
    im.alpha_composite(dk)
    return im


def make_train(col=(235, 235, 240), stripe=(220, 50, 60)):
    tw, th = 1700, 430
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 20, tw, th - 30), 60, fill=col + (255,), outline=INK + (255,), width=8)
    d.rectangle((0, 250, tw, 290), fill=stripe + (255,))
    for x in range(160, tw - 100, 170):
        d.rounded_rectangle((x, 80, x + 120, 200), 16, fill=(60, 90, 140, 255), outline=INK + (255,), width=5)
        d.rounded_rectangle((x + 14, 92, x + 50, 150), 10, fill=(140, 190, 240, 255))
    d.rounded_rectangle((30, 80, 130, 200), 30, fill=(60, 90, 140, 255), outline=INK + (255,), width=5)
    d.ellipse((40, 300, 90, 350), fill=(255, 240, 160, 255))
    for x in range(180, tw, 300):
        for dx in (0, 120):
            d.ellipse((x + dx, th - 70, x + dx + 70, th), fill=(40, 40, 50, 255))
    return im


def make_phone(w=640, h=1120):
    im = rr(w, h, 70, (18, 18, 26, 255))
    ImageDraw.Draw(im).rounded_rectangle((18, 18, w - 19, h - 19), 56, fill=(236, 229, 221, 255))
    return im


def bubble(text, name, mine=False, w=560):
    im = rr(w, 170, 32, ((220, 248, 198, 255) if mine else (255, 255, 255, 255)))
    d = ImageDraw.Draw(im)
    mtext(d, (30, 44), name, 34, (40, 140, 220), anchor="lm")
    mtext(d, (30, 114), text, 62, INK, anchor="lm")
    return shadowed(im, 6, 4, 0.25)


def candles(n_up=22, n_dn=12, seed=5):
    r = np.random.default_rng(seed); p = 100.0; out = []
    for i in range(n_up + n_dn):
        up = i < n_up
        mv = (r.uniform(1.0, 4.5) if r.random() < 0.82 else -r.uniform(0.5, 2)) if up else -r.uniform(4, 10) * (1.3 if i > n_up + 3 else 0.8)
        if not up and r.random() < 0.15:
            mv = r.uniform(0.5, 2)
        o = p; c = p + mv
        hi = max(o, c) + r.uniform(0.3, 1.8); lo = min(o, c) - r.uniform(0.3, 1.8)
        out.append((o, hi, lo, c)); p = c
    return out


CANDLES = candles()


def chart_img(w, h, n, buy_i=None, t_buy=-1, t=0, dark=(14, 18, 28), lo_hi=None, label=True):
    im = rr(w, h, 36, dark + (255,))
    d = ImageDraw.Draw(im)
    for k in range(1, 6):
        d.line([(30, h * k / 6), (w - 30, h * k / 6)], fill=(36, 44, 60, 255), width=2)
    cs = CANDLES[:max(1, int(math.ceil(n)))]
    lo = min(c[2] for c in CANDLES) - 4 if lo_hi is None else lo_hi[0]
    hi = max(c[1] for c in CANDLES) + 22 if lo_hi is None else lo_hi[1]
    Y = lambda v: 40 + (h - 80) * (1 - (v - lo) / (hi - lo))
    cw = (w - 80) / len(CANDLES)
    for i, (o, hh, ll, c) in enumerate(cs):
        frac = clamp(n - i) if i == len(cs) - 1 else 1
        cc = o + (c - o) * frac
        col = (40, 210, 110) if cc >= o else (235, 60, 70)
        x = 40 + i * cw + cw / 2
        d.line([(x, Y(max(o, cc) + (hh - max(o, c)) * frac)), (x, Y(min(o, cc) - (min(o, c) - ll) * frac))], fill=col + (255,), width=4)
        y0, y1 = sorted((Y(o), Y(cc)))
        d.rectangle((x - cw * 0.34, y0, x + cw * 0.34, max(y1, y0 + 3)), fill=col + (255,))
    if buy_i is not None and t >= t_buy and n > buy_i:
        o, hh, ll, c = CANDLES[buy_i]
        x = 40 + buy_i * cw + cw / 2; y = Y(hh) - 20
        s, a = pop(t, t_buy, 0.3)
        r = 22 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 140, 255, 255), outline=(255, 255, 255, 255), width=5)
        if label and a > 0.5:
            d.rounded_rectangle((x - 260, y + 30, x - 30, y + 104), 20, fill=(40, 140, 255, 255))
            mtext(d, (x - 145, y + 67), "Rafi BUY", 44, (255, 255, 255))
    return im


def save_icon():
    im = Image.new("RGBA", (420, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(40, 30), (380, 30), (380, 490), (210, 370), (40, 490)], fill=(255, 200, 40, 255), outline=INK + (255,))
    d.line([(40, 30), (380, 30), (380, 490), (210, 370), (40, 490), (40, 30)], fill=INK + (255,), width=14, joint="curve")
    d.polygon([(70, 50), (130, 50), (130, 420), (70, 460)], fill=(255, 235, 140, 255))
    return shadowed(im, 14, 12, 0.4)


def countdown_card(sec, w=420, h=170):
    im = rr(w, h, 34, (24, 12, 16, 240), outline=(255, 70, 70, 255), width=6)
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2 + 4), f"00:0{sec}", font=font(HEAD, 118), fill=(255, 80, 80), anchor="mm")
    return im


def buy_button(w=520, h=170):
    im = rr(w, h, 85, (40, 205, 110, 255), outline=INK + (255,), width=8)
    ImageDraw.Draw(im).text((w / 2, h / 2 + 4), "BUY NOW", font=font(HEAD, 96), fill=(255, 255, 255), anchor="mm")
    return shadowed(im, 12, 10, 0.4)


def x_stamp(s=420):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a, b in (((40, 40), (s - 40, s - 40)), ((s - 40, 40), (40, s - 40))):
        d.line([a, b], fill=INK + (255,), width=86); d.line([a, b], fill=(235, 45, 55, 255), width=62)
    return im


def question_card():
    w, h = 900, 520
    im = rr(w, h, 50, (255, 255, 255, 255), outline=INK + (255,), width=8); d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 70, 34, w / 2 + 70, 174), fill=(255, 200, 40, 255), outline=INK + (255,), width=6)
    d.text((w / 2, 108), "?", font=font(HEAD, 120), fill=INK, anchor="mm")
    mtext(d, (w / 2, 270), "আমার", 92, INK)
    mtext(d, (w / 2, 380), "STOP LOSS", 120, (225, 40, 50))
    mtext(d, (w / 2, 470), "কোথায়?", 80, INK)
    return shadowed(im, 16, 14, 0.4)


def comment_card(n, typed_cl):
    w, h = 900, 230
    im = rr(w, h, 36, (255, 255, 255, 255), outline=INK + (255,), width=6); d = ImageDraw.Draw(im)
    d.ellipse((30, 30, 80, 80), fill=(200, 200, 210, 255))
    mtext(d, (100, 56), "Add a comment", 38, (140, 140, 150), anchor="lm")
    d.rounded_rectangle((28, 104, w - 28, 204), 26, fill=(242, 242, 246, 255))
    txt = "".join(typed_cl[:n])
    if txt:
        d.text((60, 154), txt, font=font(BNF, 66), fill=(225, 40, 50), anchor="lm")
        cx = 60 + font(BNF, 66).getlength(txt)
    else:
        d.text((60, 154), "কমেন্ট লিখুন...", font=font(BNF, 44), fill=(170, 170, 185), anchor="lm"); cx = 60
    d.ellipse((w - 110, 120, w - 50, 180), fill=(40, 140, 255, 255))
    d.polygon([(w - 92, 134), (w - 62, 150), (w - 92, 166)], fill=(255, 255, 255, 255))
    return im, cx


def tg_card():
    w, h = 900, 560
    im = rr(w, h, 56, (38, 165, 228, 255), outline=INK + (255,), width=8); d = ImageDraw.Draw(im)
    d.ellipse((w / 2 - 95, 40, w / 2 + 95, 230), fill=(255, 255, 255, 255))
    cx, cy = w / 2, 135
    d.polygon([(cx - 60, cy), (cx + 58, cy - 48), (cx + 30, cy + 58), (cx + 2, cy + 20)], fill=(38, 165, 228, 255))
    d.polygon([(cx + 2, cy + 20), (cx + 58, cy - 48), (cx - 10, cy + 12)], fill=(20, 120, 190, 255))
    mtext(d, (w / 2, 300), "Telegram Community", 84, (255, 255, 255))
    mtext(d, (w / 2, 400), "একসাথে trading শিখি", 64, (230, 248, 255))
    mtext(d, (w / 2, 490), "Link bio-তে", 56, (255, 240, 150))
    return shadowed(im, 18, 14, 0.45)


def join_btn():
    im = rr(440, 150, 75, (255, 210, 40, 255), outline=INK + (255,), width=8)
    ImageDraw.Draw(im).text((220, 79), "JOIN", font=font(HEAD, 100), fill=INK, anchor="mm")
    return shadowed(im, 10, 8, 0.4)


def nfa_badge():
    im = rr(560, 120, 40, (20, 20, 28, 220)); d = ImageDraw.Draw(im)
    mtext(d, (280, 40), "Not financial advice", 40, (255, 255, 255))
    mtext(d, (280, 88), "শুধু শিক্ষার জন্য", 34, (200, 200, 210))
    return im


def day_badge():
    im = rr(200, 190, 30, (255, 255, 255, 255), outline=INK + (255,), width=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 199, 62), 30, fill=(226, 62, 62, 255)); d.rectangle((0, 34, 199, 62), fill=(226, 62, 62, 255))
    d.text((100, 33), "DAY", font=font(HEAD, 40), fill=(255, 255, 255), anchor="mm")
    d.text((100, 124), "1/30", font=font(HEAD, 82), fill=INK, anchor="mm")
    return shadowed(im, 8, 6, 0.35)


def dollar_parts(n=26, seed=2):
    r = np.random.default_rng(seed)
    return [(r.uniform(0, 1), r.uniform(0, 1), r.uniform(26, 70), r.uniform(0, 6.28), r.uniform(0.4, 1.0)) for _ in range(n)]


class Video:
    def __init__(self, spec):
        self.spec = spec; self.B = spec["beats"]; self.S = spec["scenes"]; self.dur = spec["duration"]
        self.street = Image.open(os.path.join(BASE, "bg_street.png")).convert("RGBA")
        self.street_big = self.street.resize((int(W * 1.12), int(H * 1.12)), Image.BILINEAR)
        dk = self.street.filter(ImageFilter.GaussianBlur(18))
        self.dark = Image.blend(dk.convert("RGB"), Image.new("RGB", (W, H), (12, 8, 20)), 0.62).convert("RGBA")
        self.station = make_station()
        self.lime = Image.new("RGBA", (W, H), (190, 255, 40, 255))
        self.train1, self.train2 = make_train(), make_train((250, 230, 120), (40, 140, 255))
        self.ghost = load("ghost_evil.png"); self.ghost_sc = load("ghost_scared.png")
        self.rafi = {f[5:-4]: load("sprites/" + f) for f in os.listdir(os.path.join(BASE, "sprites")) if f.startswith("rafi_")}
        self.phone = make_phone()
        self.bubbles = [bubble("আজ ডাবল হবে!", "Rocket Bhai"), bubble("100x coin!!", "Crypto King"),
                        bubble("এখনই কিনুন!", "Moon Boy"), bubble("আমি কিনে ফেলেছি", "Sabbir", True)]
        self.save = save_icon(); self.buy = buy_button(); self.xs = x_stamp(); self.qc = question_card()
        self.tg = tg_card(); self.jb = join_btn(); self.nfa = nfa_badge(); self.day = day_badge()
        self.cd = {s: countdown_card(s) for s in range(6)}
        self.parts = dollar_parts()
        self.typed = clusters("হ্যাঁ")
        dl = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        ImageDraw.Draw(dl).text((60, 60), "$", font=font(HEAD, 100), fill=(150, 255, 180, 255), anchor="mm")
        self.dollar = dl
        dr = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        ImageDraw.Draw(dr).text((60, 60), "$", font=font(HEAD, 100), fill=(255, 90, 90, 255), anchor="mm")
        self.dollar_red = dr
        self.heads = spec["heads"]
        self.order = list(self.S.keys())

    # ---------------------------------------------------------- helpers
    def scene_at(self, t):
        for k in self.order:
            a, b = self.S[k]
            if a <= t < b:
                return k, t - a, a, b
        k = self.order[-1]; return k, t - self.S[k][0], *self.S[k]

    def rafi_at(self, fr, t, key, cx, by=1890, sc=1.0, t0=0.0, flip=False):
        spr = self.rafi[key]
        if flip:
            spr = self.rafi.setdefault(key + "_f", spr.transpose(Image.FLIP_LEFT_RIGHT))
            key = key + "_f"
        q = clamp((t - t0) / 0.25)
        sq = 1 + 0.08 * (1 - ease_out(q)) * math.cos(q * 9)
        bob = 6 * math.sin(t * 2.4)
        s = sc * sq
        sp = scaled(key, spr, round(s, 2))
        fr.alpha_composite(sp, (int(cx - sp.width / 2), int(by - sp.height + bob))) if by - sp.height + bob >= 0 else _paste_clip(fr, sp, int(cx - sp.width / 2), int(by - sp.height + bob))

    def ghost_at(self, fr, t, cx, cy, sc=1.0, rot=0.0, alpha=1.0, scared=False):
        g = self.ghost_sc if scared else self.ghost
        cy += 18 * math.sin(t * 2.0); rot += 3 * math.sin(t * 1.3)
        s = sc * (1 + 0.025 * math.sin(t * 3.1))
        put(fr, g, cx, cy, round(s, 2), rot, alpha, key="gs" if scared else "g")

    def dollars(self, fr, t, x0, x1, y0, y1, red=False, fall=False, alpha=1.0):
        spr = self.dollar_red if red else self.dollar
        for (u, v, sz, ph, sp) in self.parts:
            if fall:
                yy = y0 + ((v + t * sp * 0.35) % 1) * (y1 - y0)
            else:
                yy = y1 - ((v + t * sp * 0.12) % 1) * (y1 - y0)
            xx = x0 + u * (x1 - x0) + 14 * math.sin(t * sp * 2 + ph)
            put(fr, spr, xx, yy, round(sz / 100, 2), 10 * math.sin(t + ph), alpha * 0.8, key=("dr" if red else "dg"))

    def heads_at(self, fr, t):
        sc_name = self.scene_at(t)[0]
        a, b = self.S[sc_name]
        for slot in ("main", "sub"):
            cur = None
            for h in self.heads:
                if h["slot"] == slot and a - 0.01 <= h["t"] <= t and h["t"] < b:
                    cur = h
            if cur is None:
                continue
            spr = headline(cur["text"], cur["color"], cur["size"])
            s, al = pop(t, cur["t"], 0.2)
            wob = 1 + 0.012 * math.sin((t - cur["t"]) * 5)
            put(fr, spr, W / 2, cur["y"], s * wob, 0, al, key=("h", cur["text"], cur["size"]))

    # ---------------------------------------------------------- scenes
    def bg_street(self, t, lt, a):
        z = 1.0 + 0.10 * clamp(lt / 6)
        bw = int(W * z); bh = int(H * z)
        img = self.street_big.resize((bw, bh), Image.BILINEAR) if abs(z - 1.12) > 0.005 else self.street_big
        x0 = (bw - W) // 2; y0 = (bh - H) // 2
        return img.crop((x0, y0, x0 + W, y0 + H))

    def frame(self, t):
        B = self.B
        name, lt, a, b = self.scene_at(t)
        flip = any(fa <= t < fb for fa, fb in self.spec["flips"])
        if flip:
            fr = self.lime.copy()
        elif name in ("group", "peak", "crash", "question", "truth"):
            fr = self.dark.copy()
        elif name == "train":
            fr = self.station.copy()
        else:
            fr = self.bg_street(t, lt, a)
        getattr(self, "sc_" + name)(fr, t, lt, B, flip)
        self.heads_at(fr, t)
        put(fr, self.day, 140, 140)
        # progress / chapter strip
        d = ImageDraw.Draw(fr)
        n = len(self.order)
        for i, k in enumerate(self.order):
            x0 = 20 + i * (W - 40) / n; x1 = x0 + (W - 40) / n - 6
            sa, sb = self.S[k]
            d.rounded_rectangle((x0, 8, x1, 16), 4, fill=(255, 255, 255, 80))
            q = clamp((t - sa) / (sb - sa))
            if q > 0:
                d.rounded_rectangle((x0, 8, x0 + (x1 - x0) * q, 16), 4, fill=(255, 210, 40, 255))
        fr = self.camera(fr, t)
        out = np.asarray(fr.convert("RGB")).astype(np.float32)
        for rt in self.spec["red_flashes"]:
            if 0 <= t - rt < 0.35:
                k = (1 - (t - rt) / 0.35) * 0.35
                out = out * (1 - k) + np.array([255, 30, 40]) * k
        for ft in [self.S[k][0] for k in self.order[1:]]:
            if 0 <= t - ft < 0.1:
                k = (1 - (t - ft) / 0.1) * 0.5
                out = out * (1 - k) + 255 * k
        out *= clamp(t / 0.15) * 0.0 + 1.0
        if t > self.dur - 0.4:
            out *= clamp((self.dur - t) / 0.4) * 0.3 + 0.7
        return np.clip(out, 0, 255).astype(np.uint8)

    def camera(self, fr, t):
        z, sx, sy = 1.0, 0.0, 0.0
        for k in self.order[1:]:
            d = t - self.S[k][0]
            if 0 <= d < 0.3:
                z = max(z, 1 + 0.07 * (1 - ease_out(d / 0.3)))
        for pt in self.spec["punches"]:
            d = t - pt
            if 0 <= d < 0.4:
                z = max(z, 1 + 0.07 * (1 - d / 0.4) ** 2)
        for st in self.spec["shakes"]:
            d = t - st
            if 0 <= d < 0.4:
                k = (1 - d / 0.4) * 18
                sx += k * math.sin(d * 85); sy += k * math.cos(d * 66)
        if z == 1.0 and sx == 0 and sy == 0:
            return fr
        w2, h2 = int(W * z), int(H * z)
        big = fr.resize((w2, h2), Image.BILINEAR) if z != 1.0 else fr
        x0 = int((w2 - W) / 2 - sx); y0 = int((h2 - H) / 2 - sy)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        out.alpha_composite(big.crop((max(0, x0), max(0, y0), max(0, x0) + W, max(0, y0) + H)), (max(0, -x0), max(0, -y0)))
        return out

    def sc_hook(self, fr, t, lt, B, flip):
        self.dollars(fr, t, 80, 1000, 500, 1900, red=True, fall=True, alpha=0.9)
        sh = 10 * math.sin(t * 45) * math.exp(-max(0, t - B["loss"]) * 5) if t >= B["loss"] else 6 * math.sin(t * 40) * math.exp(-t * 4)
        self.rafi_at(fr, t, "phone_shock", 540 + sh, sc=1.02)

    def sc_who(self, fr, t, lt, B, flip):
        a = self.S["who"][0]
        dk = Image.new("RGBA", (W, H), (10, 5, 20, int(150 * clamp(lt / 0.8)))); fr.alpha_composite(dk)
        if t >= B["ghost"]:
            q = ease_out((t - B["ghost"]) / 0.6)
            self.dollars(fr, t, 520, 1060, 620, 1500, alpha=q)
            self.ghost_at(fr, t, 730, 1900 - 1000 * q, 0.55 + 0.6 * q)
        self.rafi_at(fr, t, "head_worried" if t >= B["ghost"] else "stand_worried", 300, sc=0.92, t0=B["ghost"] if t >= B["ghost"] else a)

    def sc_group(self, fr, t, lt, B, flip):
        a = self.S["group"][0]
        fl = 10 * math.sin(t * 1.6)
        ph = self.phone.copy()
        d = ImageDraw.Draw(ph)
        d.rounded_rectangle((18, 18, ph.width - 19, 170), 56, fill=(30, 110, 90, 255)); d.rectangle((18, 110, ph.width - 19, 170), fill=(30, 110, 90, 255))
        mtext(d, (ph.width / 2, 78), "Crypto Profit Group", 46, (255, 255, 255))
        mtext(d, (ph.width / 2, 134), "1,248 members", 30, (200, 240, 230))
        if t < B["chart"]:
            ys = [330, 540, 750, 960]
            for i, bt in enumerate(B["bubbles"]):
                if t >= bt:
                    s, al = pop(t, bt, 0.25)
                    bb = self.bubbles[i]
                    bx = 30 if i != 3 else ph.width - bb.width - 30
                    bs = scaled(("bb", i), bb, round(s, 2))
                    ph.alpha_composite(bs, (int(bx + (bb.width - bs.width) / 2), int(ys[i] - bs.height / 2)))
        else:
            n = 2 + 20 * clamp((t - B["chart"]) / (B["kinche"] - B["chart"] + 0.4))
            ch = chart_img(ph.width - 60, ph.height - 260, n, lo_hi=(95, 190), dark=(14, 18, 28))
            ph.alpha_composite(ch, (30, 200))
        put(fr, shadowed(ph, 20, 16, 0.5), 540, 1180 + fl, 0.92, -2)
        if t >= B["kinche"]:
            for i in range(8):
                bt = B["kinche"] + i * 0.12
                if t >= bt:
                    s, al = pop(t, bt, 0.2)
                    put(fr, self.buy, [170, 910, 150, 930, 200, 880, 140, 940][i], 760 + i * 140, 0.42 * s, [-12, 10, 8, -9, -5, 12, 6, -10][i], al, key="buy")
        self.ghost_at(fr, t, 930, 1700, 0.42)

    def sc_whisper(self, fr, t, lt, B, flip):
        self.dollars(fr, t, 560, 1060, 700, 1600, alpha=0.7)
        lean = ease_out(lt / 0.6)
        self.ghost_at(fr, t, 820 - 120 * lean, 1020, 1.0, 10 * lean)
        if t >= B["kane"]:
            d = ImageDraw.Draw(fr)
            for k in range(3):
                ph = ((t - B["kane"]) * 1.6 + k / 3) % 1
                r = 40 + 120 * ph
                d.arc((560 - r, 1010 - r, 560 + r, 1010 + r), 150, 230, fill=(150, 255, 180, int(255 * (1 - ph))), width=8)
        face = "point_shock" if t >= B["ekhoni"] else "stand_worried"
        self.rafi_at(fr, t, face, 300, sc=0.95, t0=B["ekhoni"] if t >= B["ekhoni"] else self.S["whisper"][0])
        if t >= B["ekhoni"]:
            sec = max(0, 5 - int((t - B["ekhoni"]) / 0.45))
            s, al = pop(t, B["ekhoni"], 0.2)
            put(fr, self.cd[sec], 540, 760, s * (1 + 0.05 * math.sin(t * 14)), 0, al, key=("cd", sec))

    def sc_peak(self, fr, t, lt, B, flip):
        n = 10 + 12 * clamp(lt / 1.2)
        ch = chart_img(940, 1000, n, buy_i=21, t_buy=B["chura"], t=t)
        put(fr, shadowed(ch, 18, 14, 0.5), 540, 1040)
        self.rafi_at(fr, t, "cheer_happy", 860, by=1900, sc=0.55, t0=B["chura"])

    def sc_crash(self, fr, t, lt, B, flip):
        if t < B["dam"]:
            n = 22
        else:
            n = 22 + 12 * clamp((t - B["dam"]) / (B["aro"] + 0.5 - B["dam"]))
        ch = chart_img(940, 1000, n, buy_i=21, t_buy=-1, t=t)
        put(fr, shadowed(ch, 18, 14, 0.5), 540, 1040)
        if t < B["dam"]:  # pause: heartbeat pulse
            k = 0.5 + 0.5 * math.sin((t - self.S["crash"][0]) * 12)
            dk = Image.new("RGBA", (W, H), (0, 0, 0, int(70 * k))); fr.alpha_composite(dk)
        else:
            loss = int(300 * clamp((t - B["dam"]) / (B["aro"] + 0.4 - B["dam"])))
            spr = headline(f"-${loss}", "red", 150)
            put(fr, spr, 540, 1640, 1.0, 0, 1.0, key=("loss", loss))
            self.dollars(fr, t, 60, 1020, 300, 1900, red=True, fall=True, alpha=0.6)
        self.rafi_at(fr, t, "stand_sad", 170, by=1910, sc=0.5)

    def sc_save(self, fr, t, lt, B, flip):
        s, al = pop(t, B["save"] - 0.1, 0.3)
        put(fr, self.save, 640, 1120, s * (1 + 0.03 * math.sin(t * 4)), 6 * math.sin(t * 2), al, key="save")
        if t >= B["save"] + 0.4:
            q = clamp((t - B["save"] - 0.4) / 0.6)
            rp = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); r = 40 + 150 * ease_out(q)
            ImageDraw.Draw(rp).ellipse((200 - r, 200 - r, 200 + r, 200 + r), outline=(255, 255, 255, int(230 * (1 - q))), width=10)
            put(fr, rp, 640, 1120)
        self.rafi_at(fr, t, "point_happy", 230, sc=0.8, t0=self.S["save"][0])

    def sc_truth(self, fr, t, lt, B, flip):
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sp).polygon([(470, 0), (610, 0), (900, 1900), (180, 1900)], fill=(255, 240, 200, 70))
        fr.alpha_composite(sp.filter(ImageFilter.GaussianBlur(30)) if lt < 0.04 or not hasattr(self, "_spot") else self._spot)
        if not hasattr(self, "_spot"):
            self._spot = sp.filter(ImageFilter.GaussianBlur(30))
        self.rafi_at(fr, t, "stand_normal", 540, sc=0.95 + 0.03 * clamp(lt / 2), t0=self.S["truth"][0])

    def sc_train(self, fr, t, lt, B, flip):
        if flip:
            q = ease_out(clamp((t - B["porer"]) / 0.5))
            put(fr, self.train2, 540 + 900 * (1 - q) + 260, 1350, 0.62, 0, 1, key="t2s")
            return
        if t < B["porer"]:
            x = 540 - 1900 * ease_out(clamp((t - B["tren"] - 0.2) / 1.6)) ** 1.5
            put(fr, self.train1, x + 300, 1130)
            self.rafi_at(fr, t, "shrug_normal", 220, by=1880, sc=0.75, t0=B["miss"])
        else:
            q = ease_out(clamp((t - B["flip_end"]) / 1.0))
            x = 540 + 1900 * (1 - q)
            put(fr, self.train2, x + 300, 1130)
            self.rafi_at(fr, t, "cheer_happy", 220, by=1880, sc=0.75, t0=B["flip_end"])
            if t >= B["shujog"]:
                days = ["MON", "TUE", "WED", "THU", "FRI"]
                for i, dname in enumerate(days):
                    bt = B["shujog"] + 0.18 * i
                    if t >= bt:
                        s, al = pop(t, bt, 0.2)
                        c = rr(170, 190, 26, (255, 255, 255, 255), outline=INK + (255,), width=5)
                        dd = ImageDraw.Draw(c)
                        dd.text((85, 44), dname, font=font(HEAD, 46), fill=(226, 62, 62), anchor="mm")
                        dd.line([(45, 120), (78, 152), (130, 90)], fill=(40, 190, 100, 255), width=16, joint="curve")
                        put(fr, c, 140 + i * 200, 760, s, 0, al, key=("day", i))

    def sc_question(self, fr, t, lt, B, flip):
        if t >= B["amar"] - 0.05:
            s, al = pop(t, B["amar"] - 0.05, 0.3)
            put(fr, self.qc, 540, 1000, s * (1 + 0.02 * math.sin(t * 4)), 0, al, key="qc")
        self.rafi_at(fr, t, "head_worried", 540 if t < B["amar"] - 0.05 else 830, by=1910, sc=(0.95 if t < B["amar"] - 0.05 else 0.62))

    def sc_noanswer(self, fr, t, lt, B, flip):
        if t < B["bhut"]:
            put(fr, self.buy, 540, 1000, 1.25)
            if t >= B["kinben"]:
                s, al = pop(t, B["kinben"], 0.18)
                put(fr, self.xs, 540, 1000, 1.6 - 0.6 * ease_out((t - B["kinben"]) / 0.18), 0, al, key="xs")
            self.rafi_at(fr, t, "stand_normal", 540, by=1910, sc=0.55)
        else:
            q = clamp((t - B["bhut"]) / 1.2)
            self.ghost_at(fr, t, 640 + 520 * ease_out(q), 1050 - 820 * ease_out(q), 1.0 - 0.75 * q, 40 * q, 1 - q * 0.8, scared=True)
            self.rafi_at(fr, t, "cheer_happy", 330, by=1900, sc=0.9, t0=B["bhut"])

    def sc_cta(self, fr, t, lt, B, flip):
        self.rafi_at(fr, t, "point_happy", 260, by=1900, sc=0.75, t0=self.S["cta"][0])
        if t >= B["comment"] - 0.1:
            n = len(self.typed) if t >= B["typed_end"] else (int(clamp((t - B["typed"]) / (B["typed_end"] - B["typed"])) * len(self.typed)) if t >= B["typed"] else 0)
            c, cx = comment_card(n, self.typed)
            if int(t * 3) % 2 == 0 and n < len(self.typed):
                ImageDraw.Draw(c).rectangle((cx + 6, 126, cx + 12, 182), fill=INK + (255,))
            s, al = pop(t, B["comment"] - 0.1, 0.25)
            put(fr, shadowed(c, 14, 12, 0.4), 540, 980, s, 0, al)

    def sc_join(self, fr, t, lt, B, flip):
        a = self.S["join"][0]
        s, al = pop(t, a, 0.3)
        put(fr, self.tg, 540, 900, s * (1 + 0.015 * math.sin(t * 3)), 0, al, key="tg")
        if t >= B["j_now"]:
            s2, al2 = pop(t, B["j_now"], 0.25)
            put(fr, self.jb, 540, 1310, s2 * (1 + 0.06 * max(0, math.sin(t * 7))), 0, al2, key="jb")
        if t >= B["j_link"]:
            s3, al3 = pop(t, B["j_link"], 0.25)
            d = ImageDraw.Draw(fr)
            yy = 1480 + 14 * math.sin(t * 8)
            d.polygon([(540, yy - 60), (500, yy), (580, yy)], fill=(255, 210, 40, int(255 * al3)))
        self.rafi_at(fr, t, "point_happy", 870, by=1900, sc=0.5, t0=a, flip=True)
        put(fr, self.nfa, 390, 1730, 1.25, 0, clamp((t - a - 0.5) / 0.4))


def render_part(args):
    spec_path, out, f0, f1 = args
    spec = json.load(open(spec_path)); v = Video(spec)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(v.frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out


def main():
    spec_path, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    spec = json.load(open(spec_path))
    only = os.environ.get("ONLY_FRAMES")
    if only:
        v = Video(spec)
        for f in [int(x) for x in only.split(",")]:
            Image.fromarray(v.frame(f / FPS)).save(os.path.join(out_dir, f"p_{f:04d}.png"))
        return
    total = int(round(spec["duration"] * FPS))
    bounds = np.linspace(0, total, workers + 1).astype(int)
    jobs = [(spec_path, os.path.join(out_dir, f"part{i}.mp4"), bounds[i], bounds[i + 1]) for i in range(workers)]
    with Pool(workers) as pool:
        parts = pool.map(render_part, jobs)
    with open(os.path.join(out_dir, "parts.txt"), "w") as fh:
        for pth in parts:
            fh.write(f"file '{os.path.abspath(pth)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(out_dir, "parts.txt"),
                    "-c", "copy", os.path.join(out_dir, "silent.mp4")], check=True)


if __name__ == "__main__":
    main()
