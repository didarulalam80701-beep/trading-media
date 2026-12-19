"""Renders the sample TikTok video: night-sky scenes, karaoke Bangla captions with English,
an animated balance scale, a lantern, Arabic reveal, a reference card and a comment CTA.

Usage: python3 render.py <script.json> <out_dir> [workers]
"""
import json
import math
import os
import subprocess
import sys
import unicodedata
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
FBR = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
FE = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FEI = "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"
FA = "/usr/share/fonts/opentype/fonts-hosny-amiri/Amiri-Bold.ttf"

GOLD = (255, 205, 96)
WHITE = (255, 255, 255)
SOFT = (205, 208, 235)

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return _font_cache[key]


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_back(x, s=1.9):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def window(t, a, b, fade=0.3):
    """0..1 visibility of something shown between a and b."""
    if t < a or t > b:
        return 0.0
    return min(ease_out((t - a) / fade), ease_out((b - t) / fade))


def spring(t, t0, frm, to, k=5.0, w=11.0):
    if t < t0:
        return frm
    d = t - t0
    return to + (frm - to) * math.exp(-k * d) * math.cos(w * d)


# ---------------------------------------------------------------- sprites
def text_sprite(text, path, size, fill, stroke=0, stroke_fill=(10, 8, 30), direction=None, lang=None, pad=24):
    f = font(path, size)
    kw = {}
    if direction:
        kw["direction"] = direction
    if lang:
        kw["language"] = lang
    l, t_, r, b = f.getbbox(text, stroke_width=stroke, **kw)
    img = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((pad - l, pad - t_), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, **kw)
    return img


def glow_of(sprite, color, radius, strength=1.0):
    a = sprite.getchannel("A")
    g = Image.new("RGBA", sprite.size, color + (0,))
    g.putalpha(a.point(lambda v: int(v * strength)))
    pad = radius * 3
    big = Image.new("RGBA", (sprite.width + 2 * pad, sprite.height + 2 * pad), color + (0,))
    big.paste(g, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(radius))
    return big, pad


def paste_center(frame, sprite, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    s = sprite
    if abs(scale - 1) > 0.005:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx - s.width / 2), int(cy - s.height / 2)
    frame.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def radial_kernel(r, color, power=2.2):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    d = np.sqrt(xx ** 2 + yy ** 2) / r
    k = np.clip(1 - d, 0, 1) ** power
    return k[..., None] * np.array(color, dtype=np.float32)[None, None, :]


def add_kernel(arr, k, cx, cy, amt):
    r = k.shape[0] // 2
    x0, y0 = int(cx) - r, int(cy) - r
    x1, y1 = x0 + k.shape[1], y0 + k.shape[0]
    if x1 <= 0 or y1 <= 0 or x0 >= arr.shape[1] or y0 >= arr.shape[0]:
        return
    kx0, ky0 = max(0, -x0), max(0, -y0)
    kx1 = k.shape[1] - max(0, x1 - arr.shape[1])
    ky1 = k.shape[0] - max(0, y1 - arr.shape[0])
    arr[max(0, y0):min(arr.shape[0], y1), max(0, x0):min(arr.shape[1], x1)] += k[ky0:ky1, kx0:kx1] * amt


def clusters(s):
    """Split Bangla text into typing steps without breaking a conjunct."""
    out, cur = [], ""
    for ch in s:
        if cur and unicodedata.category(ch) not in ("Mn", "Mc") and not cur.endswith("\u09cd") and ch != "\u200d":
            out.append(cur)
            cur = ""
        cur += ch
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- the world (sky, moon, mosque)
def build_world():
    Z = 1.12
    ww, wh = int(W * Z), int(H * Z)
    y = np.linspace(0, 1, wh)[:, None]
    top = np.array([6, 8, 26.0])
    mid = np.array([20, 18, 62.0])
    low = np.array([58, 30, 78.0])
    col = np.where(y < 0.62, top + (mid - top) * (y / 0.62), mid + (low - mid) * ((y - 0.62) / 0.38))
    sky = np.broadcast_to(col[:, None, :].reshape(wh, 1, 3), (wh, ww, 3)).astype(np.float32).copy()
    # moon glow
    mx, my = int(ww * 0.72), int(wh * 0.16)
    yy, xx = np.mgrid[0:wh, 0:ww]
    d = np.sqrt((xx - mx) ** 2 + (yy - my) ** 2)
    sky += (np.exp(-(d / 260) ** 2) * 55)[..., None] * np.array([0.9, 0.85, 1.0])
    sky += (np.exp(-(d / 700) ** 2) * 22)[..., None] * np.array([0.6, 0.5, 1.0])
    world = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert("RGBA")
    d2 = ImageDraw.Draw(world)
    # crescent moon
    R = 92
    moon = Image.new("RGBA", (2 * R + 4, 2 * R + 4), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse((2, 2, 2 * R + 2, 2 * R + 2), fill=(255, 240, 200, 255))
    md.ellipse((2 + 46, 2 - 18, 2 * R + 2 + 46, 2 * R + 2 - 18), fill=(0, 0, 0, 0))
    mg, mp = glow_of(moon, (255, 225, 160), 26, 0.9)
    world.alpha_composite(mg, (mx - R - 2 - mp, my - R - 2 - mp))
    world.alpha_composite(moon, (mx - R - 2, my - R - 2))
    # mosque silhouette
    sil = (12, 9, 30, 255)
    base_y = wh - 170
    d2.rectangle((0, base_y, ww, wh), fill=sil)
    cx = ww // 2
    d2.rectangle((cx - 300, base_y - 220, cx + 300, base_y), fill=sil)
    d2.ellipse((cx - 190, base_y - 520, cx + 190, base_y - 150), fill=sil)
    d2.polygon([(cx - 22, base_y - 505), (cx, base_y - 600), (cx + 22, base_y - 505)], fill=sil)
    for sx in (-1, 1):
        x = cx + sx * 245
        d2.ellipse((x - 85, base_y - 330, x + 85, base_y - 170), fill=sil)
        mxn = cx + sx * 410
        d2.rectangle((mxn - 30, base_y - 640, mxn + 30, base_y), fill=sil)
        d2.rectangle((mxn - 44, base_y - 470, mxn + 44, base_y - 450), fill=sil)
        d2.polygon([(mxn - 30, base_y - 640), (mxn, base_y - 740), (mxn + 30, base_y - 640)], fill=sil)
    for x0 in range(0, ww, 140):
        d2.rectangle((x0, base_y - 70 - (x0 * 37 % 60), x0 + 110, base_y), fill=sil)
    # lit windows (arched)
    warm = (255, 196, 110, 255)
    warm = (190, 140, 80, 255)
    for i in range(-3, 4):
        x = cx + i * 74
        d2.rectangle((x - 9, base_y - 120, x + 9, base_y - 78), fill=warm)
        d2.ellipse((x - 9, base_y - 129, x + 9, base_y - 111), fill=warm)
    win = world.filter(ImageFilter.GaussianBlur(14))
    return world, win, Z


# ---------------------------------------------------------------- props
def draw_scale(theta, glow_amt, orb_amt):
    lw, lh = 760, 700
    lay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    g = GOLD + (255,)
    px, py = lw // 2, 150
    L = 270
    d.polygon([(px - 120, 640), (px + 120, 640), (px + 60, 600), (px - 60, 600)], fill=g)
    d.rectangle((px - 10, py, px + 10, 610), fill=g)
    d.ellipse((px - 22, py - 50, px + 22, py - 6), fill=g)
    lx, ly = px - L * math.cos(theta), py + L * math.sin(theta)
    rx, ry = px + L * math.cos(theta), py - L * math.sin(theta)
    d.line((lx, ly, rx, ry), fill=g, width=14)
    d.ellipse((px - 18, py - 18, px + 18, py + 18), fill=(255, 235, 170, 255))
    for (ex, ey) in ((lx, ly), (rx, ry)):
        d.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=g)
        by = ey + 190
        d.line((ex, ey, ex - 95, by), fill=g, width=4)
        d.line((ex, ey, ex + 95, by), fill=g, width=4)
        d.chord((ex - 110, by - 50, ex + 110, by + 50), 0, 180, fill=g)
    gl, gp = glow_of(lay, (255, 190, 80), 16, 0.7 * glow_amt)
    out = Image.new("RGBA", gl.size, (0, 0, 0, 0))
    out.alpha_composite(gl)
    out.alpha_composite(lay, (gp, gp))
    if orb_amt > 0:
        orb = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        ImageDraw.Draw(orb).ellipse((30, 30, 90, 90), fill=(255, 250, 225, 255))
        og, op = glow_of(orb, (255, 220, 140), 22, 1.0)
        a = orb_amt
        og.putalpha(og.getchannel("A").point(lambda v: int(v * a)))
        orb.putalpha(orb.getchannel("A").point(lambda v: int(v * a)))
        ox, oy = int(lx + gp - 60), int(ly + 190 + gp - 100)
        out.alpha_composite(og, (ox - op, oy - op))
        out.alpha_composite(orb, (ox, oy))
    return out


def draw_lantern(swing, flicker):
    lw, lh = 420, 760
    lay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx = lw // 2
    g = GOLD + (255,)
    d.line((cx, 0, cx, 200), fill=g, width=4)
    d.polygon([(cx - 70, 290), (cx, 205), (cx + 70, 290)], fill=g)
    d.ellipse((cx - 14, 190, cx + 14, 218), fill=g)
    body = [(cx - 95, 300), (cx + 95, 300), (cx + 120, 420), (cx + 80, 560), (cx - 80, 560), (cx - 120, 420)]
    d.polygon(body, fill=(255, 170, 70, 120), outline=g, width=7)
    d.line((cx, 300, cx, 560), fill=g, width=5)
    d.line((cx - 120, 420, cx + 120, 420), fill=g, width=5)
    fl = int(225 + 30 * flicker)
    d.ellipse((cx - 34, 380, cx + 34, 470), fill=(255, fl, 150, 255))
    d.polygon([(cx - 80, 560), (cx + 80, 560), (cx + 40, 610), (cx - 40, 610)], fill=g)
    d.polygon([(cx - 20, 610), (cx + 20, 610), (cx, 650)], fill=g)
    rot = lay.rotate(swing, resample=Image.BICUBIC, center=(cx, 0))
    gl, gp = glow_of(rot, (255, 170, 70), 30, 0.85)
    out = Image.new("RGBA", gl.size, (0, 0, 0, 0))
    out.alpha_composite(gl)
    out.alpha_composite(rot, (gp, gp))
    return out


def rounded_card(w, h, radius=36, fill=(20, 16, 52, 215), border=GOLD):
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius, fill=fill, outline=border + (255,), width=4)
    return c


def book_icon():
    ic = Image.new("RGBA", (200, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    g = GOLD + (255,)
    d.polygon([(100, 30), (10, 10), (10, 120), (100, 135)], outline=g, fill=(255, 205, 96, 60), width=6)
    d.polygon([(100, 30), (190, 10), (190, 120), (100, 135)], outline=g, fill=(255, 205, 96, 60), width=6)
    for k in range(3):
        d.line((28, 42 + k * 24, 82, 52 + k * 24), fill=g, width=4)
        d.line((118, 52 + k * 24, 172, 42 + k * 24), fill=g, width=4)
    return ic


def share_icon():
    ic = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(ic)
    g = GOLD + (255,)
    pts = [(95, 28), (35, 65), (95, 102)]
    d.line(pts[:2], fill=g, width=8)
    d.line(pts[1:], fill=g, width=8)
    for (x, y) in pts:
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=g)
    return ic


# ---------------------------------------------------------------- caption layout
class Captions:
    def __init__(self, chunks):
        self.chunks = []
        size = 76
        space = font(FB, size).getlength(" ")
        maxw = 820
        for ci, ch in enumerate(chunks):
            toks = []
            for tk in ch["tokens"]:
                path = FA if tk.get("arabic") else FB
                sz = 64 if tk.get("arabic") else size
                white = text_sprite(tk["text"], path, sz, WHITE, stroke=4)
                gold = text_sprite(tk["text"], path, sz, GOLD, stroke=4)
                gg, gp = glow_of(gold, (255, 170, 60), 14, 0.9)
                toks.append({"t": tk["t"], "white": white, "gold": gold, "glow": gg, "gp": gp, "w": white.width - 48})
            lines, cur, cw = [], [], 0
            for tk in toks:
                need = tk["w"] + (space if cur else 0)
                if cur and cw + need > maxw:
                    lines.append((cur, cw))
                    cur, cw = [], 0
                    need = tk["w"]
                cur.append(tk)
                cw += need
            if cur:
                lines.append((cur, cw))
            y0 = 1340
            for li, (ln, lwid) in enumerate(lines):
                x = 520 - lwid / 2
                for tk in ln:
                    tk["cx"] = x + tk["w"] / 2
                    tk["cy"] = y0 + li * 104
                    x += tk["w"] + space
            en = self._en_block(ch["en"])
            nxt = chunks[ci + 1]["tokens"][0]["t"] - 0.12 if ci + 1 < len(chunks) else ch["end"] + 1.0
            self.chunks.append({"toks": toks, "start": toks[0]["t"] - 0.12, "end": nxt,
                                "en": en, "en_y": y0 + len(lines) * 104 - 30 + en.height / 2})

    @staticmethod
    def _en_block(text, maxw=860):
        f = font(FEI, 40)
        words, lines, cur = text.split(), [], ""
        for w_ in words:
            trial = (cur + " " + w_).strip()
            if cur and f.getlength(trial) > maxw:
                lines.append(cur)
                cur = w_
            else:
                cur = trial
        lines.append(cur)
        sprites = [text_sprite(l, FEI, 40, SOFT, stroke=3, pad=12) for l in lines]
        img = Image.new("RGBA", (max(s.width for s in sprites), sum(s.height - 6 for s in sprites) + 6), (0, 0, 0, 0))
        y = 0
        for s in sprites:
            img.alpha_composite(s, ((img.width - s.width) // 2, y))
            y += s.height - 6
        return img

    def draw(self, frame, t):
        for ch in self.chunks:
            if not (ch["start"] <= t < ch["end"]):
                continue
            out = clamp((ch["end"] - t) / 0.18)
            lift = (1 - out) * 30
            toks = ch["toks"]
            for i, tk in enumerate(toks):
                if t < tk["t"] - 0.05:
                    continue
                p = (t - tk["t"] + 0.05) / 0.28
                sc = 0.55 + 0.45 * ease_out_back(p)
                al = clamp(p * 2.5) * out
                nxt = toks[i + 1]["t"] if i + 1 < len(toks) else tk["t"] + 0.6
                active = tk["t"] - 0.05 <= t < nxt
                cy = tk["cy"] - lift
                if active:
                    paste_center(frame, tk["glow"], tk["cx"], cy, sc * 1.06, al)
                    paste_center(frame, tk["gold"], tk["cx"], cy, sc * 1.06, al)
                else:
                    paste_center(frame, tk["white"], tk["cx"], cy, sc, al)
            ea = clamp((t - ch["start"]) / 0.35) * out
            paste_center(frame, ch["en"], 520, ch["en_y"] - lift + (1 - ease_out((t - ch["start"]) / 0.35)) * 20, 1.0, ea)


# ---------------------------------------------------------------- the renderer
class Scene:
    def __init__(self, spec):
        self.spec = spec
        self.dur = spec["duration"]
        self.world, self.world_glow, self.Z = build_world()
        rng = np.random.default_rng(7)
        self.stars = [(rng.uniform(0, W), rng.uniform(0, H * 0.7), rng.uniform(0.3, 1.0), rng.uniform(0, 6.28), rng.uniform(1.5, 4.0)) for _ in range(240)]
        self.parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 90), rng.uniform(0, 6.28), rng.uniform(0.4, 1.0)) for _ in range(70)]
        self.k_star = radial_kernel(5, (255, 255, 255), 2.5)
        self.k_star_big = radial_kernel(11, (220, 225, 255), 3.0)
        self.k_part = radial_kernel(14, (255, 200, 110), 2.0)
        self.caps = Captions(spec["chunks"])
        self.pill = self._pill(spec["pill"])
        A = spec["arabic"]
        self.ar = [self._arabic(A["line1"]), self._arabic(A["line2"])]
        self.rahman = text_sprite(spec["rahman"], FA, 210, GOLD, direction="rtl", lang="ar")
        self.rahman_glow = glow_of(self.rahman, (255, 170, 60), 34, 1.0)
        self.rahman_en = text_sprite("Ar-Rahman · The Most Merciful", FE, 38, SOFT, stroke=2)
        R = spec["reference"]
        self.card = self._ref_card(R)
        self.cta = self._cta(spec["cta"])
        self.share = share_icon()
        self.rays = self._rays()

    def _pill(self, text):
        f = font(FB, 36)
        tw = int(f.getlength(text))
        p = rounded_card(tw + 70, 76, 38, fill=(255, 205, 96, 40))
        ImageDraw.Draw(p).text((35, 6), text, font=f, fill=GOLD)
        return p

    def _arabic(self, text):
        sz = 150
        while True:
            s = text_sprite(text, FA, sz, WHITE, direction="rtl", lang="ar", pad=40)
            if s.width <= 900 or sz < 70:
                break
            sz -= 6
        g = glow_of(s, (255, 190, 90), 24, 1.0)
        return s, g

    def _ref_card(self, R):
        c = rounded_card(820, 520)
        ic = book_icon()
        c.alpha_composite(ic, ((820 - ic.width) // 2, 40))
        l1 = text_sprite(R["bn1"], FB, 64, GOLD)
        l2 = text_sprite(R["bn2"], FB, 50, WHITE)
        l3 = text_sprite(R["en"], FE, 34, SOFT)
        for spr, y in ((l1, 230), (l2, 320), (l3, 400)):
            c.alpha_composite(spr, ((820 - spr.width) // 2, y))
        return c

    def _cta(self, C):
        top = text_sprite(C["headline"], FB, 70, WHITE, stroke=4)
        top_en = text_sprite(C["headline_en"], FEI, 38, SOFT, stroke=2)
        box = rounded_card(820, 150, 75, fill=(255, 255, 255, 235), border=GOLD)
        typed = [text_sprite(C["typed"][:0] + "".join(clusters(C["typed"])[:k]), FB, 60, (40, 30, 80)) if k else None
                 for k in range(len(clusters(C["typed"])) + 1)]
        hint = text_sprite(C["hint"], FBR, 50, (150, 150, 170))
        return {"top": top, "top_en": top_en, "box": box, "typed": typed, "hint": hint}

    def _rays(self):
        r = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
        d = ImageDraw.Draw(r)
        c = 800
        for k in range(18):
            a0 = k * 2 * math.pi / 18
            a1 = a0 + 0.09
            d.polygon([(c, c), (c + 900 * math.cos(a0), c + 900 * math.sin(a0)), (c + 900 * math.cos(a1), c + 900 * math.sin(a1))], fill=(255, 220, 150, 40))
        return r.filter(ImageFilter.GaussianBlur(10))

    # ------------------------------------------------------------
    def frame(self, t):
        S = self.spec["timeline"]
        # camera: slow push-in + shake on impacts
        z = 1.0 + 0.07 * ease_in_out(t / self.dur)
        shake = 0.0
        for ti in S["impacts"]:
            if 0 <= t - ti < 0.5:
                shake = max(shake, 18 * math.exp(-(t - ti) * 9))
        sx = shake * math.sin(t * 91)
        sy = shake * math.cos(t * 77)
        ww, wh = self.world.size
        cw, chh = W / z, H / z
        x0 = (ww - cw) / 2 + sx
        y0 = (wh - chh) / 2 + sy + 30 * (1 - ease_in_out(t / self.dur))
        bg = self.world.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
        arr = np.asarray(bg.convert("RGB")).astype(np.float32)
        # stars
        for (x, y, b, ph, sp) in self.stars:
            a = b * (0.55 + 0.45 * math.sin(t * sp + ph))
            add_kernel(arr, self.k_star, x, y, a * 0.9)
            if b > 0.93:
                add_kernel(arr, self.k_star_big, x, y, a * 0.35)
        # rising light particles
        for (x, y, spd, ph, b) in self.parts:
            yy = (y - spd * t) % (H + 200) - 100
            xx = x + 25 * math.sin(t * 0.8 + ph)
            add_kernel(arr, self.k_part, xx, yy, 0.45 * b * (0.6 + 0.4 * math.sin(t * 2 + ph)))
        fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")

        # light rays behind the centre during the "Prophet said" and reveal scenes
        ra = max(window(t, *S["rays1"], 0.5), window(t, *S["rays2"], 0.5))
        if ra > 0:
            rr = self.rays.rotate(t * 6, resample=Image.BILINEAR)
            paste_center(fr, rr, W / 2, 820, 1.0, ra)

        # balance scale
        for (a, b, t_drop, start, end, orb) in S["scale"]:
            v = window(t, a, b, 0.3)
            if v > 0:
                th = spring(t, t_drop, start, end)
                sc = 0.6 + 0.4 * ease_out_back((t - a) / 0.5)
                lay = draw_scale(th, 1.0, orb)
                paste_center(fr, lay, W / 2, 800, sc, v)

        # lantern
        a, b = S["lantern"]
        v = window(t, a, b, 0.35)
        if v > 0:
            lan = draw_lantern(6 * math.sin(t * 1.6), math.sin(t * 13) * 0.5 + 0.5)
            paste_center(fr, lan, W / 2, 760 + 30 * (1 - ease_out((t - a) / 0.8)), 1.0, v)

        # Ar-Rahman
        a, b, beat = S["rahman"]
        v = window(t, a, b, 0.35)
        if v > 0:
            pulse = 1 + 0.08 * math.exp(-max(0, t - beat) * 4) * (t >= beat)
            sc = (0.7 + 0.3 * ease_out_back((t - a) / 0.6)) * pulse
            g, gp = self.rahman_glow
            paste_center(fr, g, W / 2, 760, sc, v * (0.75 + 0.25 * math.sin(t * 3)))
            paste_center(fr, self.rahman, W / 2, 760, sc, v)
            paste_center(fr, self.rahman_en, W / 2, 1000, 1.0, v * clamp((t - a - 0.4) / 0.4))

        # Arabic reveal (right to left) with a shimmer sweep
        a, b = S["arabic"]
        v = window(t, a, b, 0.35)
        if v > 0:
            for (spr, gl), t0, cy in zip(self.ar, S["arabic_lines"], (640, 900)):
                if t < t0:
                    continue
                p = ease_in_out((t - t0) / 1.0)
                w_ = spr.width
                cut = int(w_ * (1 - p))
                part = spr.copy()
                m = Image.new("L", spr.size, 0)
                ImageDraw.Draw(m).rectangle((cut, 0, w_, spr.height), fill=255)
                part.putalpha(Image.fromarray(np.minimum(np.asarray(part.getchannel("A")), np.asarray(m))))
                # shimmer
                pos = (t - t0 - 0.9) / 1.2
                if 0 < pos < 1:
                    xs = np.arange(w_)
                    band = np.exp(-((xs - (1 - pos) * w_) / 60.0) ** 2)
                    al = np.asarray(part.getchannel("A")).astype(np.float32) / 255
                    sh = (al * band[None, :] * 255).astype(np.uint8)
                    gold = Image.new("RGBA", spr.size, GOLD + (0,))
                    gold.putalpha(Image.fromarray(sh))
                    part.alpha_composite(gold)
                g, gp = gl
                paste_center(fr, g, W / 2, cy, 1.0, v * p * (0.8 + 0.2 * math.sin(t * 4)))
                paste_center(fr, part, W / 2, cy, 1.0 + 0.04 * (1 - p), v)

        # reference card
        a, b = S["card"]
        v = window(t, a, b, 0.3)
        if v > 0:
            sc = ease_out_back((t - a) / 0.55, 2.2)
            paste_center(fr, self.card, W / 2, 790, max(0.01, sc), v)

        # CTA
        a, b, t_type, t_type_end, t_share = S["cta"]
        v = window(t, a, b, 0.3)
        if v > 0:
            C = self.cta
            paste_center(fr, C["top"], 520, 560, 0.7 + 0.3 * ease_out_back((t - a) / 0.5), v)
            paste_center(fr, C["top_en"], 520, 660, 1.0, v * clamp((t - a - 0.3) / 0.4))
            by = 860 + 60 * (1 - ease_out((t - a - 0.2) / 0.5))
            paste_center(fr, C["box"], 520, by, 1.0, v * clamp((t - a - 0.2) / 0.3))
            n = len(C["typed"]) - 1
            k = int(clamp((t - t_type) / (t_type_end - t_type)) * n) if t >= t_type else 0
            if k == 0:
                paste_center(fr, C["hint"], 520, by, 1.0, v * 0.9)
            else:
                spr = C["typed"][k]
                paste_center(fr, spr, 520, by, 1.0, v)
                if t < t_type_end + 0.6 and int(t * 4) % 2 == 0:
                    cur = Image.new("RGBA", (6, 70), (40, 30, 80, 255))
                    paste_center(fr, cur, 520 + spr.width / 2 - 14, by, 1.0, v)
            if t >= t_share:
                sc = ease_out_back((t - t_share) / 0.5, 2.6)
                paste_center(fr, self.share, 520, 1080, max(0.01, sc), v)

        # top pill
        paste_center(fr, self.pill, W / 2, 300, 1.0, clamp(t / 0.6) * clamp((self.dur - t) / 0.4))
        # captions
        self.caps.draw(fr, t)

        # transition flash
        fl = 0.0
        for ti in S["flashes"]:
            d = t - ti
            if -0.08 < d < 0.3:
                fl = max(fl, 0.42 * math.exp(-max(0, d) * 10) if d >= 0 else 0.42 * (1 + d / 0.08))
        out = np.asarray(fr.convert("RGB")).astype(np.float32)
        if fl > 0:
            out = out * (1 - fl) + np.array([255, 238, 205]) * fl
        # vignette + fade in/out
        out *= self.vig
        out *= clamp(t / 0.35) * clamp((self.dur - t) / 0.45)
        return np.clip(out, 0, 255).astype(np.uint8)

    def prepare(self):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        self.vig = np.clip(1.08 - 0.45 * d ** 2, 0.55, 1.0)[..., None].astype(np.float32)


def render_part(args):
    spec_path, out_path, f0, f1 = args
    spec = json.load(open(spec_path))
    sc = Scene(spec)
    sc.prepare()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out_path], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(sc.frame(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return out_path


def main():
    spec_path, out_dir = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    spec = json.load(open(spec_path))
    total = int(round(spec["duration"] * FPS))
    only = os.environ.get("ONLY_FRAMES")
    if only:
        sc = Scene(spec)
        sc.prepare()
        for f in [int(x) for x in only.split(",")]:
            Image.fromarray(sc.frame(f / FPS)).save(os.path.join(out_dir, f"preview_{f:04d}.png"))
        return
    bounds = np.linspace(0, total, workers + 1).astype(int)
    jobs = [(spec_path, os.path.join(out_dir, f"part{i}.mp4"), bounds[i], bounds[i + 1]) for i in range(workers)]
    with Pool(workers) as pool:
        parts = pool.map(render_part, jobs)
    with open(os.path.join(out_dir, "parts.txt"), "w") as fh:
        for pth in parts:
            fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(out_dir, "parts.txt"), "-c", "copy", os.path.join(out_dir, "video_silent.mp4")], check=True)


if __name__ == "__main__":
    main()
