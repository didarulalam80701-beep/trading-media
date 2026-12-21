"""Light 'clean UI' style renderer: cream gradient with soft blobs, white shadowed cards,
numbered pills, floating blurred icons, an original bull mascot, blur-in word captions
(key words blue bold, emotional words orange serif italic).

Usage: python3 light_render.py spec.json out_dir [workers]
       ONLY_FRAMES=0,150 python3 light_render.py spec.json out_dir
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from render import FB, FEI, W, H, FPS, clamp, clusters, ease_in_out, ease_out, ease_out_back, font

# Fonts the owner chose on 2026-12-19: Anek Bangla (Bangla) + Montserrat (English), from assets/fonts.
_FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
FB = os.path.join(_FD, "AnekBangla-ExtraBold.ttf")         # Bangla bold (captions, headlines)
FBR = os.path.join(_FD, "AnekBangla-SemiBold.ttf")         # Bangla body
FSB = os.path.join(_FD, "Galada-Regular.ttf")              # Bangla accent (orange emotional words)
FEB = os.path.join(_FD, "Montserrat-ExtraBold.ttf")        # English bold (pure ASCII only)
FER = os.path.join(_FD, "Montserrat-SemiBold.ttf")         # English body
FEBI = os.path.join(_FD, "Montserrat-ExtraBoldItalic.ttf")  # English accent
FNUM = os.path.join(_FD, "Anton-Regular.ttf")              # big numbers and stamps
FSERI = os.path.join(_FD, "InstrumentSerif-Italic.ttf")    # English/Hinglish accent (serif italic, refs A + D)

# Look: "light" (cream, white cards; morning) or "dark" (black-brown, warm glow, glass cards; evening).
# Chosen per run with REEL_LOOK=dark, or spec["look"] (read before the scene file binds the colours).
LOOK = os.environ.get("REEL_LOOK", "light")

INK = (28, 35, 51)
BLUE = (44, 109, 176)
ACC = (224, 100, 60)
GREY = (120, 128, 145)
GREEN = (34, 170, 100)
RED = (226, 62, 62)
CARD = (255, 255, 255)
CREAM = np.array([243, 239, 234.0])
EDGE = (225, 225, 235)        # card / pill border
TRACK = (225, 228, 238)       # progress bar track
MARK = (222, 233, 255, 255)   # key-word marker box
FADE = 255                    # first frames fade in from this grey level
ROW = (246, 246, 250)         # inner rows / input boxes in a card
LIME = (200, 245, 0)          # twist flip colour (ref B)
if LOOK == "dark":
    INK = (244, 238, 230)
    BLUE = (255, 176, 96)      # key terms: warm gold
    ACC = (255, 112, 88)       # emotional words: coral
    GREY = (176, 164, 152)
    GREEN = (64, 214, 128)
    RED = (255, 84, 76)
    CARD = (30, 24, 20)
    EDGE = (120, 92, 66)
    TRACK = (62, 52, 44)
    MARK = (78, 56, 34, 255)
    FADE = 0
    ROW = (48, 40, 34)

BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


# ------------------------------------------------------------------ basic drawing
def tsprite(text, path, size, fill, pad=10, shear=0.0):
    f = font(path, size)
    l, t_, r, b = f.getbbox(text)
    img = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - l, pad - t_), text, font=f, fill=fill)
    if shear:
        extra = int(img.height * shear)
        img2 = Image.new("RGBA", (img.width + extra, img.height), (0, 0, 0, 0))
        img2.paste(img, (0, 0))
        img = img2.transform(img2.size, Image.AFFINE, (1, shear, -extra * 0.0, 0, 1, 0), Image.BICUBIC)
    return img


def shadowed(img, radius=28, off=18, alpha=0.16):
    """Add a soft drop shadow under an RGBA sprite."""
    pad = radius * 2 + off
    out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    a = img.getchannel("A").point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", img.size, (60, 50, 70, 0))
    sh.putalpha(a)
    out.alpha_composite(sh, (pad, pad + off))
    out = out.filter(ImageFilter.GaussianBlur(radius))
    out.alpha_composite(img, (pad, pad))
    return out


def card(w, h, r=36, fill=None):
    if LOOK == "dark" and fill is None:
        return glass_card(w, h, r)
    fill = CARD if fill is None else fill
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill + (255,), outline=(232, 228, 236, 255), width=2)
    return c


def glass_card(w, h, r=36):
    """Dark glass card (refs A + C): vertical gradient, thin warm edge."""
    g = np.linspace(1.3, 0.85, h)[:, None, None] * np.array(CARD, np.float32)[None, None, :]
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = np.clip(np.broadcast_to(g, (h, w, 3)), 0, 255).astype(np.uint8)
    c = Image.fromarray(arr)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=242)
    c.putalpha(m)
    ImageDraw.Draw(c).rounded_rectangle((1, 1, w - 2, h - 2), r, outline=EDGE + (150,), width=2)
    return c


def put(frame, sprite, cx, cy, p=1.0, scale=1.0, rot=0.0, blur_max=14, alpha=1.0):
    """Paste with a blur-in: p=0 -> blurred, small, transparent; p=1 -> sharp."""
    if p <= 0.01 or alpha <= 0.01:
        return
    e = ease_out(p)
    s = sprite
    sc = scale * (0.86 + 0.14 * ease_out_back(p, 1.4))
    if abs(sc - 1) > 0.005:
        s = s.resize((max(1, int(s.width * sc)), max(1, int(s.height * sc))), Image.BILINEAR)
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    br = (1 - e) * blur_max
    if br > 0.6:
        pad = int(br * 2)
        big = Image.new("RGBA", (s.width + 2 * pad, s.height + 2 * pad), (0, 0, 0, 0))
        big.paste(s, (pad, pad))
        s = big.filter(ImageFilter.GaussianBlur(br))
    a = e * alpha
    if a < 0.999:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    x, y = int(cx - s.width / 2), int(cy - s.height / 2)
    frame.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def vis(t, a, b, fin=0.35, fout=0.28):
    if t < a or t > b:
        return 0.0
    return min(clamp((t - a) / fin), clamp((b - t) / fout))


def pill(num, text):
    f = font(FEB if text.isascii() else FB, 36 if text.isascii() else 38)  # Hinglish / English pill text: Latin font
    tw = int(f.getlength(text))
    w, h = tw + 130, 78
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=CARD + (255,), outline=EDGE + (255,), width=2)
    d.rounded_rectangle((16, 15, 64, 63), 14, fill=BLUE + (255,))
    # Pill numbers are English digits (1, 2, 3), the owner's rule. ASCII uses the Latin font.
    num = num.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789"))
    nf = font(FEB if num.isascii() else FB, 34)
    l_, t_, r_, b_ = nf.getbbox(num)
    d.text((40 - (r_ - l_) / 2 - l_, 39 - (b_ - t_) / 2 - t_), num, font=nf, fill=(255, 255, 255) if LOOK != "dark" else (24, 18, 14))
    d.text((84, 10), text, font=f, fill=BLUE)
    return shadowed(c, 14, 8, 0.14)


def badge(text, bg, fg=(255, 255, 255), path=FEB, size=40, r=18):
    f = font(path, size)
    tw = int(f.getlength(text))
    l, t_, rr, b = f.getbbox(text)
    w, h = tw + 48, (b - t_) + 36
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=bg + (255,))
    d.text((24, 18 - t_), text, font=f, fill=fg)
    return c


# ------------------------------------------------------------------ icons (all drawn, original)
def icon_money(s=110):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, col in ((10, (60, 150, 80)), (0, (90, 190, 105))):
        d.rounded_rectangle((8 + k, 26 - k, s - 8 + k, s - 26 - k), 8, fill=col + (255,))
    d.ellipse((s / 2 - 16, s / 2 - 16, s / 2 + 16, s / 2 + 16), outline=(220, 255, 220, 255), width=5)
    return im.rotate(-12, expand=True, resample=Image.BICUBIC)


def icon_diamond(s=100):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(20, 35), (s - 20, 35), (s / 2, s - 12)], fill=(70, 140, 230, 255))
    d.polygon([(30, 15), (s - 30, 15), (s - 20, 35), (20, 35)], fill=(120, 185, 255, 255))
    d.polygon([(s / 2 - 12, 35), (s / 2 + 12, 35), (s / 2, s - 12)], fill=(150, 205, 255, 255))
    return im


def icon_fire(s=100):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((18, 38, s - 18, s - 6), fill=(255, 110, 40, 255))
    d.polygon([(22, 64), (s / 2, 4), (s - 22, 64)], fill=(255, 110, 40, 255))
    d.ellipse((34, 58, s - 34, s - 14), fill=(255, 190, 70, 255))
    d.polygon([(36, 74), (s / 2, 36), (s - 36, 74)], fill=(255, 190, 70, 255))
    return im


def icon_rocket(s=110):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((38, 10, 72, 90), fill=(235, 235, 245, 255), outline=(200, 80, 90, 255), width=4)
    d.polygon([(38, 62), (22, 86), (42, 80)], fill=(220, 70, 80, 255))
    d.polygon([(72, 62), (88, 86), (68, 80)], fill=(220, 70, 80, 255))
    d.ellipse((48, 34, 62, 48), fill=(80, 150, 230, 255))
    d.polygon([(46, 88), (55, 108), (64, 88)], fill=(255, 160, 50, 255))
    return im.rotate(-35, expand=True, resample=Image.BICUBIC)


def icon_chart(s=110):
    c = card(s, s, 22)
    d = ImageDraw.Draw(c)
    pts = [(18, 80), (38, 66), (54, 72), (72, 44), (92, 30)]
    d.line(pts, fill=BLUE + (255,), width=6, joint="curve")
    return c


def icon_coin(s=96):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((6, 10, s - 6, s - 2), fill=(200, 140, 30, 255))
    d.ellipse((6, 4, s - 6, s - 8), fill=(250, 190, 60, 255))
    f = font(FB, 44)
    d.text((s / 2 - f.getlength("৳") / 2, 12), "৳", font=f, fill=(170, 110, 20))
    return im


# ------------------------------------------------------------------ avatar (the owner's character, animated)
AVATAR_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "avatar_src.jpg")
AVATAR_BOX = (200, 10, 530, 340)


MOUTH_C = (368, 274)      # mouth centre in the source image
EYES = [(322, 211, 40, 26), (405, 203, 40, 26)]  # (cx, cy, w, h) in the source image
SKIN = (252, 208, 163)
_AV = {}


def face_variant(level, blink):
    """Source face with a mouth opened to `level` (0..5) and eyes open/closed."""
    im = Image.open(AVATAR_SRC).convert("RGBA")
    d = ImageDraw.Draw(im)
    mx, my = MOUTH_C
    # paint over the old mouth patch
    d.ellipse((mx - 26, my - 12, mx + 26, my + 14), fill=SKIN + (255,))
    if level == 0:
        d.arc((mx - 13, my - 8, mx + 13, my + 5), 25, 155, fill=(150, 70, 60, 255), width=3)
    else:
        w = 11 + level * 1.6
        h = 2 + level * 3.2
        d.ellipse((mx - w, my - h * 0.45, mx + w, my + h * 0.55), fill=(120, 40, 48, 255), outline=(95, 35, 35, 255), width=2)
        if level >= 2:
            d.chord((mx - w * 0.75, my - h * 0.45, mx + w * 0.75, my + h * 0.15), 180, 360, fill=(255, 255, 255, 255))
            d.chord((mx - w * 0.6, my, mx + w * 0.6, my + h * 0.55), 0, 180, fill=(220, 110, 115, 255))
    if blink:
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for (cx, cy, ew, eh) in EYES:
            ld.ellipse((cx - ew / 2 - 9, cy - eh / 2 - 7, cx + ew / 2 + 9, cy + eh / 2 + 7), fill=SKIN + (255,))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.6)))
        d = ImageDraw.Draw(im)
        for (cx, cy, ew, eh) in EYES:
            d.arc((cx - ew / 2 - 4, cy - eh / 2 - 6, cx + ew / 2 + 4, cy + eh / 2 + 2), 15, 165, fill=(40, 26, 22, 255), width=5)
    return im.crop(AVATAR_BOX)


def avatar(mood="normal", size=300, level=0, blink=0):
    """The owner's character face in a white rounded tile, with a small mood sticker."""
    key = (mood, size, level, blink)
    if key in _AV:
        return _AV[key]
    face = face_variant(level, blink)
    inner = int(size * 0.9)
    face = face.resize((inner, inner), Image.LANCZOS)
    tile = card(size, size, int(size * 0.24))
    m = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, inner - 1, inner - 1), int(size * 0.2), fill=255)
    tile.paste(face, ((size - inner) // 2, (size - inner) // 2), m)
    S = size + 80
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(tile, (40, 40))
    d = ImageDraw.Draw(out)
    r = int(size * 0.13)
    if mood == "shock":
        cx, cy = S - 40 - r // 2, 40 + r // 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,), outline=(255, 255, 255, 255), width=5)
        f = font(FEB, int(r * 1.4))
        d.text((cx - f.getlength("!") / 2, cy - r * 0.95), "!", font=f, fill=(255, 255, 255))
    elif mood == "worried":
        cx, cy = S - 40 - r // 3, 40 + r
        d.ellipse((cx - r * 0.7, cy - r * 0.2, cx + r * 0.7, cy + r * 1.2), fill=(110, 180, 245, 255), outline=(255, 255, 255, 255), width=4)
        d.polygon([(cx - r * 0.62, cy + r * 0.2), (cx, cy - r * 1.0), (cx + r * 0.62, cy + r * 0.2)], fill=(110, 180, 245, 255))
    else:
        for (sx, sy, k) in ((S - 46, 44, 1.0), (S - 20, 92, 0.6)):
            q = r * 0.55 * k
            d.polygon([(sx, sy - q), (sx + q * 0.3, sy - q * 0.3), (sx + q, sy), (sx + q * 0.3, sy + q * 0.3),
                       (sx, sy + q), (sx - q * 0.3, sy + q * 0.3), (sx - q, sy), (sx - q * 0.3, sy - q * 0.3)], fill=(255, 196, 60, 255))
    _AV[key] = shadowed(out, 22, 14, 0.18)
    return _AV[key]


def mouth_track(path, delay, fps=FPS):
    """Mouth level 0..5 per video frame from the voice loudness."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = len(a) // hop
    rms = np.sqrt(np.array([np.mean(a[i * hop:(i + 1) * hop] ** 2) for i in range(n)]))
    ref = np.percentile(rms, 92) + 1e-6
    v = np.clip(rms / ref, 0, 1)
    v = np.convolve(v, [0.25, 0.5, 0.25], mode="same")
    lv = np.where(v < 0.12, 0, np.clip(np.round(v * 5), 1, 5)).astype(int)
    pad = int(round(delay * fps))
    return [0] * pad + lv.tolist()


# ------------------------------------------------------------------ chart card
def to_y(v, lo, hi, y0, y1):
    return y1 - (v - lo) / (hi - lo) * (y1 - y0)


def chart_card(title, prices, k, lo, hi, lines=(), zone=None, grey_from=None, badge_txt=None, badge_col=GREEN, h=760):
    """Main chart card. Default height 760 fills the space from the progress dots (~440) to the avatar (~1200)."""
    w = 860
    c = card(w, h, 34)
    d = ImageDraw.Draw(c)
    tf = font(FEB, 34) if title.isascii() else font(FB, 34)
    d.text((36, 22 if title.isascii() else 18), title, font=tf, fill=INK)
    if badge_txt:
        b = badge(badge_txt, badge_col, size=24, r=12)
        c.alpha_composite(b, (40 + int(tf.getlength(title)) + 14, 28))
    d.ellipse((w - 140, 40, w - 126, 54), fill=(220, 80, 80))
    d.text((w - 116, 30), "15m", font=font(FER, 24), fill=(220, 80, 80))
    y0, y1, x0 = 110, h - 60, 50
    for gy in range(y0, y1 + 1, 75):
        d.line((30, gy, w - 30, gy), fill=(238, 238, 244, 255), width=2)
    if zone:
        a, b_, col = zone
        d.rectangle((30, to_y(a, lo, hi, y0, y1), w - 30, to_y(b_, lo, hi, y0, y1)), fill=col)
    for (val, col, prog) in lines:
        yy = to_y(val, lo, hi, y0, y1)
        x, xe = 30, 30 + (w - 60) * prog
        while x < xe:
            d.line((x, yy, min(x + 22, xe), yy), fill=col + (255,), width=4)
            x += 34
    cw, gap = 30, 14
    for i in range(1, min(k, len(prices))):
        o, cl = prices[i - 1], prices[i]
        col = GREEN if cl >= o else RED
        if grey_from is not None and i > grey_from:
            col = (190, 194, 205)
        x = x0 + (i - 1) * (cw + gap)
        yo, yc = to_y(o, lo, hi, y0, y1), to_y(cl, lo, hi, y0, y1)
        wig = abs(yo - yc) * 0.35 + 10
        d.line((x + cw / 2, min(yo, yc) - wig, x + cw / 2, max(yo, yc) + wig), fill=col + (255,), width=4)
        d.rounded_rectangle((x, min(yo, yc), x + cw, max(yo, yc) + 4), 4, fill=col + (255,))
    return c, (x0, y0, y1, cw + gap)


def price_path(start, steps, seed):
    rng = np.random.default_rng(seed)
    out, p = [start], start
    for cnt, drift, vol in steps:
        for _ in range(cnt):
            p += drift + rng.normal(0, vol)
            out.append(p)
    return out


# ------------------------------------------------------------------ captions
def hl_sprite(spr, col=None):
    """Key term: light look = soft marker box; dark look = dashed selection box with corner handles (ref C)."""
    col = MARK if col is None else col
    a = spr.getchannel("A").getbbox() or (0, 0, spr.width, spr.height)
    c = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    if LOOK == "dark":
        x0, y0, x1, y1 = a[0] - 10, a[1] - 6, a[2] + 10, a[3] + 8
        lc = BLUE + (255,)
        for x in range(x0, x1, 16):
            d.line((x, y0, min(x + 8, x1), y0), fill=lc, width=3)
            d.line((x, y1, min(x + 8, x1), y1), fill=lc, width=3)
        for y in range(y0, y1, 16):
            d.line((x0, y, x0, min(y + 8, y1)), fill=lc, width=3)
            d.line((x1, y, x1, min(y + 8, y1)), fill=lc, width=3)
        for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            d.rectangle((cx - 5, cy - 5, cx + 5, cy + 5), fill=(255, 255, 255, 255), outline=lc, width=2)
    else:
        d.rounded_rectangle((a[0] - 12, a[1] - 4, a[2] + 12, a[3] + 6), 16, fill=col)
    c.alpha_composite(spr)
    return c


class Captions:
    def __init__(self, chunks):
        self.chunks = []
        size = 70
        space = font(FB, size).getlength(" ")  # same gap for Bangla and English words
        maxw = 900
        for ci, ch in enumerate(chunks):
            toks = []
            for tk in ch["tokens"]:
                st = tk.get("style")
                # English words stay in English letters (owner's rule): ASCII tokens use the Latin fonts,
                # Bangla tokens the Bangla fonts. A token is one word, so scripts never mix in one sprite.
                lat = tk["text"].isascii()
                if st == "accent":
                    spr = (tsprite(tk["text"], FSERI, size + 16, ACC)
                           if lat else tsprite(tk["text"], FSB, size + 4, ACC))
                elif st == "blue":
                    spr = hl_sprite(tsprite(tk["text"], FEB if lat else FB, size - 6 if lat else size, BLUE))
                else:
                    spr = tsprite(tk["text"], FEB if lat else FB, size - 6 if lat else size, INK)
                toks.append({"t": tk["t"], "spr": spr, "style": st,
                             "w": spr.width - 20 + (14 if st == "accent" else 0) + (22 if st == "blue" and LOOK == "dark" else 0)})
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
            y0 = 1390
            for li, (ln, lw) in enumerate(lines):
                x = W / 2 - lw / 2
                for tk in ln:
                    tk["cx"] = x + tk["w"] / 2
                    tk["cy"] = y0 + li * 96
                    x += tk["w"] + space
            en = tsprite(ch["en"], FEI, 34, GREY, pad=8)
            nxt = chunks[ci + 1]["tokens"][0]["t"] - 0.1 if ci + 1 < len(chunks) else ch["end"] + 1.2
            self.chunks.append({"toks": toks, "start": toks[0]["t"] - 0.1, "end": nxt, "en": en,
                                "en_y": y0 + len(lines) * 96 + 6})

    def draw(self, fr, t):
        for ch in self.chunks:
            if not (ch["start"] <= t < ch["end"]):
                continue
            out = clamp((ch["end"] - t) / 0.16)
            for tk in ch["toks"]:
                if t < tk["t"] - 0.08:
                    continue
                p = clamp((t - tk["t"] + 0.08) / 0.26)
                e = ease_out(p)
                st = tk.get("style")
                dt = t - tk["t"]
                sc, dx, rot = 1.0, 0.0, 0.0
                if st in ("blue", "accent") and 0 <= dt < 0.35:
                    sc = 1.0 + 0.16 * math.sin(math.pi * dt / 0.35)  # pop punch on key words
                if st == "accent" and 0 <= dt < 0.4:
                    k = 1 - dt / 0.4
                    dx = 9 * k * math.sin(dt * 70)  # quick shake on emotional words
                    rot = 3 * k * math.sin(dt * 55)
                put(fr, tk["spr"], tk["cx"] + dx, tk["cy"] + (1 - e) * 18, p=p, scale=sc, rot=rot, blur_max=10, alpha=out)
            p = clamp((t - ch["start"]) / 0.4)
            put(fr, ch["en"], W / 2, ch["en_y"], p=p, blur_max=6, alpha=out * 0.95)


# ------------------------------------------------------------------ scene
def load_avatar(cfg, base="."):
    """Override the avatar settings from spec["avatar"] (paths relative to the spec's folder)."""
    global AVATAR_SRC, AVATAR_BOX, MOUTH_C, EYES, SKIN
    if not cfg:
        return
    if "src" in cfg:
        AVATAR_SRC = cfg["src"] if os.path.isabs(cfg["src"]) else os.path.join(base, cfg["src"])
    AVATAR_BOX = tuple(cfg.get("box", AVATAR_BOX))
    MOUTH_C = tuple(cfg.get("mouth", MOUTH_C))
    EYES = [tuple(e) for e in cfg.get("eyes", EYES)]
    SKIN = tuple(cfg.get("skin", SKIN))
    _AV.clear()


class Scene:
    def __init__(self, spec):
        self.spec = spec
        load_avatar(spec.get("avatar"), spec.get("_base", "."))
        self.dur = spec["duration"]
        self.S = spec["scenes"]
        self.B = spec["beats"]
        self.caps = Captions(spec["chunks"])
        self.mouth = mouth_track(os.path.join(spec.get("_base", "."), spec["voice"]), spec.get("voice_delay", 0.12)) if spec.get("voice") else []
        self.word_ts = [tk["t"] for ch in spec["chunks"] for tk in ch["tokens"]]
        rng = np.random.default_rng(4)
        kinds = [icon_money(), icon_diamond(), icon_fire(), icon_rocket(), icon_chart(), icon_coin()]
        spots = [(150, 380), (930, 330), (900, 1080), (140, 1130), (960, 760), (110, 760), (820, 230), (250, 230)]
        self.floaters = []
        for i, (x, y) in enumerate(spots):
            ic = kinds[i % len(kinds)]
            depth = rng.uniform(0, 1)
            blur = 0 if depth < 0.5 else 3 + depth * 5
            spr = shadowed(ic, 10, 6, 0.12)
            if blur:
                spr = spr.filter(ImageFilter.GaussianBlur(blur))
            sc = 0.75 + 0.35 * (1 - depth)
            spr = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.LANCZOS)
            self.floaters.append((spr, x, y, rng.uniform(0, 6.28), rng.uniform(0.6, 1.2)))
        self.blobs = [((1.0, 0.75, 0.62), 0.22, 0.18, 0.42), ((1.0, 0.68, 0.72), 0.82, 0.22, 0.36),
                      ((0.72, 0.82, 1.0), 0.80, 0.78, 0.42), ((1.0, 0.82, 0.62), 0.18, 0.82, 0.40)]
        self.pills = {"define": pill("১", "স্টপ লস কী?"), "example": pill("২", "একটা উদাহরণ"),
                      "rule": pill("৩", "ঝুঁকির নিয়ম"), "survive": pill("৪", "টিকে থাকা")}
        self.hook_prices = price_path(100, [(3, 1.2, 1.0), (14, -5.5, 1.8)], 11)
        self.def_prices = price_path(100, [(7, 0.9, 1.2), (10, -0.6, 1.6)], 5)
        self.ex_prices = price_path(100, [(4, 0.5, 0.5), (5, -1.2, 0.4), (8, -1.7, 0.8)], 9)
        self.hit_i = next(i for i, p in enumerate(self.ex_prices) if p <= 95)
        self.big_neg = tsprite("-৯৯%", FEB if False else FB, 190, RED, pad=20)
        self.nosl = badge("NO STOP-LOSS", RED, size=58, r=26)
        self.warn = self._warn_card()
        self.loss_card = shadowed(badge("লস মাত্র ৳৫", (255, 255, 255), ACC, FB, 56, 28), 18, 10, 0.18)
        self.pct = tsprite("১-২%", FB, 230, BLUE, pad=20)
        self.pct_sub = tsprite("max risk per trade", FEB, 44, GREY)
        self.shield = self._shield()
        self.nfa = shadowed(badge("Not financial advice", (28, 35, 51) if LOOK != "dark" else (244, 238, 230),
                                  (255, 255, 255) if LOOK != "dark" else (24, 18, 14), FEB, 28, 22), 10, 6, 0.15)
        nl = spec.get("nfa_line", "শুধু শিক্ষার জন্য")  # e.g. "Sirf education ke liye" in a Hindi video
        self.nfa_bn = tsprite(nl, FER if nl.isascii() else FB, 30, GREY)
        C = spec["cta"]
        cl = clusters(C["typed"])
        tf = FEB if C["typed"].isascii() else FB
        self.typed = [tsprite("".join(cl[:k]), tf, 76, RED) if k else None for k in range(len(cl) + 1)]
        self.cta_head = tsprite(C["headline"], FEB if C["headline"].isascii() else FB, 58, INK)
        hint = C.get("hint", "কমেন্ট লিখুন...")
        self.cta_hint = tsprite(hint, FER if hint.isascii() else FBR, 44, (170, 170, 185))

    def _warn_card(self):
        c = card(300, 300, 70)
        d = ImageDraw.Draw(c)
        d.polygon([(150, 52), (250, 232), (50, 232)], fill=RED + (255,))
        d.rounded_rectangle((138, 110, 162, 182), 8, fill=(255, 255, 255, 255))
        d.ellipse((136, 194, 164, 222), fill=(255, 255, 255, 255))
        return shadowed(c, 22, 14, 0.18)

    def _shield(self):
        c = card(240, 240, 60)
        d = ImageDraw.Draw(c)
        pts = [(120, 34), (196, 64), (190, 140), (120, 212), (50, 140), (44, 64)]
        d.polygon(pts, fill=GREEN + (255,))
        d.line([(86, 124), (112, 152), (160, 96)], fill=(255, 255, 255, 255), width=18, joint="curve")
        return shadowed(c, 18, 12, 0.18)

    # ---------------------------------------------------------- helpers
    def bull_at(self, fr, t, cx, cy, mood, v, small=False):
        f = int(t * FPS)
        level = self.mouth[f] if f < len(self.mouth) else 0
        blink = 1 if (t % 3.3) < 0.13 else 0
        spr = avatar(mood, 220 if small else 300, level, blink)
        bob = 8 * math.sin(t * 2.2)
        last = max([w for w in self.word_ts if w <= t] or [-9])
        nod = 7 * math.exp(-(t - last) * 9) if t - last < 0.5 else 0
        sh = 7 * math.sin(t * 40) * math.exp(-max(0, t - self.B["hook_impact"]) * 4) if mood == "shock" else 0
        rot = 2.5 * math.sin(t * 1.7) + (-4 if mood == "worried" else 0)
        put(fr, spr, cx + sh, cy + bob + nod, p=v, rot=rot)

    def background(self, t):
        for a, b in self.spec.get("flips", []):
            if a <= t < b:
                return self._lime_bg()
        if LOOK == "dark":
            return self._dark_bg(t)
        lw, lh = 108, 192
        yy, xx = np.mgrid[0:lh, 0:lw]
        arr = np.broadcast_to(CREAM, (lh, lw, 3)).astype(np.float32).copy()
        for i, (col, bx, by, r) in enumerate(self.blobs):
            cx = (bx + 0.05 * math.sin(t * 0.35 + i * 1.7)) * lw
            cy = (by + 0.04 * math.cos(t * 0.3 + i)) * lh
            d = np.sqrt(((xx - cx) / (r * lw)) ** 2 + ((yy - cy) / (r * lw)) ** 2)
            m = np.exp(-d ** 2 * 1.6)[..., None] * 0.55
            arr = arr * (1 - m) + np.array(col) * 255 * m * 0.98 + arr * m * 0.0
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        return img.convert("RGBA")

    def _lime_bg(self):
        """Twist flip (ref B): the whole background turns lime for 1-2 s. In the dark look a black plate
        keeps the light captions readable."""
        if not hasattr(self, "_lime"):
            im = Image.new("RGBA", (W, H), LIME + (255,))
            d = ImageDraw.Draw(im)
            if LOOK == "dark":
                d.rounded_rectangle((60, 1330, W - 60, 1660), 40, fill=(16, 14, 12, 235))
            self._lime = im
        return self._lime.copy()

    def _dark_bg(self, t):
        """Dark look (refs A + C): black-brown, warm glow top-left, blue glow bottom-right, faint floor grid,
        film grain, and a slow gold light trail."""
        if not hasattr(self, "_dark"):
            yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
            base = np.ones((H // 4, W // 4, 3), np.float32) * np.array([16, 12, 10], np.float32)
            for (cx, cy, r, col, a) in ((150, 260, 900, (214, 110, 40), 0.55), (980, 1650, 850, (40, 70, 160), 0.45)):
                d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
                m = (np.clip(1 - d, 0, 1) ** 2 * a)[..., None]
                base = base * (1 - m) + np.array(col, np.float32) * m
            img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            hz = 1180
            for i in range(-12, 13):
                gd.line((W / 2 + i * 40, hz, W / 2 + i * 260, H), fill=(255, 190, 120, 255), width=2)
            for j in range(1, 10):
                y = hz + (H - hz) * (j / 9) ** 1.8
                gd.line((0, y, W, y), fill=(255, 190, 120, 255), width=2)
            fade = np.clip((np.arange(H) - hz) / 500.0, 0, 1)[:, None] * 0.13
            gl.putalpha(Image.fromarray((np.asarray(gl.getchannel("A")) * fade).astype(np.uint8)))
            img.alpha_composite(gl)
            n = np.random.default_rng(1).normal(0, 7, (H, W, 1))
            arr = np.clip(np.asarray(img.convert("RGB")).astype(np.float32) + n, 0, 255).astype(np.uint8)
            self._dark = Image.fromarray(arr).convert("RGBA")
        img = self._dark.copy()
        tr = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
        ph = t * 0.6
        pts = [(W / 2 * u, (760 + 220 * math.sin(u * 4.2 + ph) - 120 * u) / 2) for u in np.linspace(0, 1, 120)]
        ImageDraw.Draw(tr).line(pts, fill=(255, 190, 110, 255), width=2)
        soft = tr.filter(ImageFilter.GaussianBlur(5))
        for layer in (soft, soft, tr):
            img.alpha_composite(layer.resize((W, H), Image.BILINEAR))
        return img

    # ---------------------------------------------------------- scenes
    def hook(self, fr, t, v):
        a, _ = self.S["hook"]
        k = int(2 + (t - a) / 0.2)
        p = ease_in_out(clamp((t - a - 0.3) / (self.B["hook_impact"] - a - 0.3)))
        bal = int(10000 * (1 - 0.99 * p))
        c, _ = chart_card("ব্যালেন্স ৳" + f"{bal:,}".translate(BN), self.hook_prices, k, 20, 110,
                          badge_txt=f"-{int(99 * p)}%", badge_col=RED)
        put(fr, shadowed(c), W / 2, 690, p=v)
        ti = self.B["hook_impact"]
        if t >= ti:
            sc = 1 + 0.25 * math.exp(-(t - ti) * 7)
            put(fr, self.big_neg, W / 2, 250, p=min(v, clamp((t - ti) / 0.2)), scale=sc)
        self.bull_at(fr, t, W / 2, 1120, "shock" if t > ti - 0.3 else "normal", v)

    def mistake(self, fr, t, v):
        a, _ = self.S["mistake"]
        put(fr, self.warn, W / 2 - 170, 600, p=min(v, clamp((t - a) / 0.3)), rot=-6)
        self.bull_at(fr, t, W / 2 + 150, 880, "worried", min(v, clamp((t - a - 0.1) / 0.3)))
        tx = self.B["mistake_x"]
        if t >= tx - 0.2:
            put(fr, self.nosl, W / 2, 1150, p=min(v, clamp((t - tx + 0.2) / 0.25)), rot=4 * math.exp(-(t - tx) * 3))

    def define(self, fr, t, v):
        a, _ = self.S["define"]
        put(fr, self.pills["define"], W / 2, 300, p=v)
        k = int(2 + (t - a) / 0.3)
        ts = self.B["sl_line"]
        lines = [(92, RED, ease_out((t - ts) / 0.7))] if t >= ts else []
        c, geo = chart_card("BTC / USDT", self.def_prices, k, 84, 112, lines=lines, badge_txt="LIVE")
        ysl = to_y(92, 84, 112, geo[1], geo[2])
        if t >= ts + 0.3:
            b = badge("STOP LOSS", RED, size=28, r=12)
            c.alpha_composite(b, (860 - b.width - 40, int(ysl) - b.height - 8))
        te = self.B["exit"]
        if t >= te:
            b = badge("EXIT", GREEN, size=28, r=12)
            c.alpha_composite(b, (40, int(ysl) + 12))
        put(fr, shadowed(c), W / 2, 700, p=v)
        self.bull_at(fr, t, 850, 1120, "normal", v, small=True)

    def example(self, fr, t, v):
        put(fr, self.pills["example"], W / 2, 300, p=v)
        lo, hi = 80, 106
        te, ts, tf, th = self.B["entry"], self.B["sl95"], self.B["fall"], self.B["hit"]
        lines, zone = [], None
        if t >= te:
            lines.append((100, GREEN, ease_out((t - te) / 0.6)))
        if t >= ts:
            lines.append((95, RED, ease_out((t - ts) / 0.6)))
            zone = (100, 95, (255, 80, 80, int(40 * clamp((t - ts) / 0.6))))
        k = 5 if t < tf else int(5 + (t - tf) / 0.2)
        c, geo = chart_card("কিনলাম ৳১০০", self.ex_prices, k, lo, hi, lines=lines, zone=zone,
                            grey_from=self.hit_i if t >= th else None, badge_txt="LONG")
        x0, y0, y1, step = geo
        ye, ys = to_y(100, lo, hi, y0, y1), to_y(95, lo, hi, y0, y1)
        if t >= te + 0.2:
            b = badge("BUY 100", GREEN, size=26, r=12)
            c.alpha_composite(b, (860 - b.width - 40, int(ye) - b.height - 6))
        if t >= ts + 0.2:
            b = badge("SL 95", RED, size=26, r=12)
            c.alpha_composite(b, (860 - b.width - 40, int(ys) + 8))
        if t >= th:
            xh = x0 + (self.hit_i - 1) * step + 15
            dd = ImageDraw.Draw(c)
            r = 26 + 50 * ease_out((t - th) / 0.5)
            al = int(255 * (1 - clamp((t - th) / 0.7)))
            dd.ellipse((xh - r, ys - r, xh + r, ys + r), outline=ACC + (al,), width=6)
            b = badge("EXIT ✓".replace(" ✓", ""), GREEN, size=26, r=12)
            c.alpha_composite(b, (int(xh) - b.width // 2, int(ys) + 20))
        put(fr, shadowed(c), W / 2, 700, p=v)
        tl = self.B["loss5"]
        if t >= tl:
            put(fr, self.loss_card, W / 2, 1110, p=min(v, clamp((t - tl) / 0.3)), rot=-3)
        else:
            self.bull_at(fr, t, 850, 1120, "normal", v, small=True)

    def rule(self, fr, t, v):
        a, _ = self.S["rule"]
        put(fr, self.pills["rule"], W / 2, 300, p=v)
        c = card(820, 400, 34)
        d = ImageDraw.Draw(c)
        d.text((36, 26), "RISK CHECK", font=font(FEB, 30), fill=GREY)
        rows = [("Account", "৳১০,০০০", a + 0.6), ("Max risk / trade", "২%", self.B["pct"] - 0.3),
                ("= Max loss", "৳২০০", self.B["pct"] + 0.9)]
        for i, (lab, val, tr) in enumerate(rows):
            y = 100 + i * 92
            d.rounded_rectangle((30, y, 790, y + 74), 18, fill=(246, 246, 250, 255))
            d.text((56, y + 16), lab, font=font(FER, 34), fill=INK)
            vf = font(FB, 38)
            d.text((640 - vf.getlength(val), y + 12), val, font=vf, fill=BLUE)
            if t >= tr:
                q = ease_out_back((t - tr) / 0.35)
                r = 20 * q
                d.ellipse((730 - r, y + 37 - r, 730 + r, y + 37 + r), fill=GREEN + (255,))
                if q > 0.6:
                    d.line([(720, y + 37), (728, y + 46), (742, y + 28)], fill=(255, 255, 255, 255), width=5)
        put(fr, shadowed(c), W / 2, 640, p=v)
        tp = self.B["pct"]
        if t >= tp:
            sc = 1 + 0.12 * math.exp(-(t - tp) * 6)
            put(fr, self.pct, W / 2 - 150, 1050, p=min(v, clamp((t - tp) / 0.3)), scale=sc)
            put(fr, self.pct_sub, W / 2 - 150, 1190, p=min(v, clamp((t - tp - 0.2) / 0.3)))
        self.bull_at(fr, t, 880, 1060, "normal", v, small=True)

    def survive(self, fr, t, v):
        a, _ = self.S["survive"]
        put(fr, self.pills["survive"], W / 2, 300, p=v)
        put(fr, self.shield, W / 2 + 230, 520, p=min(v, clamp((t - a - 0.15) / 0.3)), rot=8)
        self.bull_at(fr, t, W / 2 - 80, 560, "normal", v)
        tg = self.B["growth"]
        c = card(820, 380, 34)
        d = ImageDraw.Draw(c)
        d.text((36, 26), "YOUR PLAN", font=font(FEB, 32), fill=INK)
        b = badge("smart", GREEN, size=22, r=10)
        c.alpha_composite(b, (260, 30))
        pg = ease_out(clamp((t - tg) / 1.2))
        pts = [(50 + i * 72, 320 - 20 * i - 18 * math.sin(i * 1.4)) for i in range(11)]
        n = max(2, int(len(pts) * pg)) if t >= tg else 2
        d.line(pts[:n], fill=GREEN + (255,), width=8, joint="curve")
        for (x, y) in pts[:n]:
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=GREEN + (255,))
        put(fr, shadowed(c), W / 2, 1000, p=min(v, clamp((t - a - 0.3) / 0.35)))

    def cta(self, fr, t, v):
        a, b = self.S["cta"]
        put(fr, self.cta_head, W / 2, 470, p=v)
        c = card(880, 200, 34)
        d = ImageDraw.Draw(c)
        d.ellipse((32, 26, 60, 54), outline=GREY + (255,), width=3)
        d.text((74, 22), "Add a comment", font=font(FER, 28), fill=GREY)
        d.rounded_rectangle((28, 78, 852, 176), 22, fill=ROW + (255,))
        d.ellipse((770, 96, 830, 156), fill=BLUE + (255,))
        d.polygon([(790, 110), (818, 126), (790, 142)], fill=(255, 255, 255, 255))
        t0, t1 = self.B["typed"], self.B["typed_end"]
        n = len(self.typed) - 1
        kk = int(clamp((t - t0) / (t1 - t0)) * n) if t >= t0 else 0
        if kk:
            spr = self.typed[kk]
            c.alpha_composite(spr, (56, 127 - spr.height // 2))
            cx = 56 + spr.width
        else:
            hint = self.cta_hint
            c.alpha_composite(hint, (56, 127 - hint.height // 2))
            cx = 56
        if int(t * 3) % 2 == 0:
            d.rectangle((cx + 4, 100, cx + 9, 154), fill=INK + (255,))
        put(fr, shadowed(c), W / 2, 680, p=v)
        self.bull_at(fr, t, W / 2, 1040, "normal", v)
        # click ripple on send after typing
        tc = t1 + 0.6
        if t >= tc:
            q = clamp((t - tc) / 0.6)
            rp = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
            r = 30 + 90 * ease_out(q)
            ImageDraw.Draw(rp).ellipse((150 - r, 150 - r, 150 + r, 150 + r), outline=ACC + (int(220 * (1 - q)),), width=5)
            put(fr, rp, W / 2 - 440 + 800, 680 - 100 + 126, p=v)
        put(fr, self.nfa, W / 2, 1680, p=min(v, clamp((t - a - 0.5) / 0.4)))
        put(fr, self.nfa_bn, W / 2, 1750, p=min(v, clamp((t - a - 0.7) / 0.4)))

    # ---------------------------------------------------------- frame
    def frame(self, t):
        fr = self.background(t)
        for i, (spr, x, y, ph, sp) in enumerate(self.floaters):
            put(fr, spr, x + 10 * math.sin(t * sp + ph), y + 16 * math.sin(t * sp * 1.3 + ph), p=1.0,
                alpha=clamp(t / 0.6) * 0.95)
        for name, fn in (("hook", self.hook), ("mistake", self.mistake), ("define", self.define),
                         ("example", self.example), ("rule", self.rule), ("survive", self.survive), ("cta", self.cta)):
            a, b = self.S[name]
            v = vis(t, a, b)
            if v > 0:
                fn(fr, t, v)
        self.caps.draw(fr, t)
        fr = self.camera(fr, t)
        self.progress(fr, t)
        out = np.asarray(fr.convert("RGB")).astype(np.float32)
        out = out * clamp(t / 0.25) + FADE * (1 - clamp(t / 0.25))  # fade in (white light look, black dark look)
        out *= clamp((self.dur - t) / 0.4) * 0.15 + 0.85 if t > self.dur - 0.4 else 1.0
        return np.clip(out, 0, 255).astype(np.uint8)

    def camera(self, fr, t):
        """Punch zoom on spec["punches"] times and a short shake on spec["shakes"] (retention beats)."""
        z, sx, sy = 1.0, 0.0, 0.0
        for pt in self.spec.get("punches", []):
            d = t - pt
            if 0 <= d < 0.45:
                z = max(z, 1 + 0.06 * (1 - d / 0.45) ** 2)
        for st in self.spec.get("shakes", []):
            d = t - st
            if 0 <= d < 0.35:
                k = (1 - d / 0.35) * 14
                sx += k * math.sin(d * 90)
                sy += k * math.cos(d * 70)
        if z == 1.0 and sx == 0 and sy == 0:
            return fr
        w2, h2 = int(W * z), int(H * z)
        big = fr.resize((w2, h2), Image.BILINEAR) if z != 1.0 else fr
        x0 = int((w2 - W) / 2 - sx)
        y0 = int((h2 - H) / 2 - sy)
        out = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        out.alpha_composite(big, (max(0, -x0), max(0, -y0)), (max(0, x0), max(0, y0)))
        return out

    def progress(self, fr, t):
        """Thin top bar that fills to the end: viewers see how close the payoff is."""
        if self.spec.get("progress_bar", True) is False:
            return
        d = ImageDraw.Draw(fr)
        flip = any(a <= t < b for a, b in self.spec.get("flips", []))
        d.rounded_rectangle((60, 40, W - 60, 48), 4, fill=TRACK + (255,))
        x = 60 + (W - 120) * clamp(t / self.dur)
        if x > 64:
            d.rounded_rectangle((60, 40, int(x), 48), 4, fill=((16, 16, 16) if flip else BLUE) + (255,))
        self.overlays(fr, t, flip)

    def overlays(self, fr, t, flip=False):
        """Chapter bar (ref B) and red danger flash (ref A). Called from progress(), so every scene file gets them.
        spec["chapters"] = [[t0, "02 · STOP LOSS", "TWIST"], ...]; spec["red_flashes"] = [t, ...]."""
        ch = [c for c in self.spec.get("chapters", []) if c[0] <= t]
        if ch:
            _, left, right = ch[-1]
            col = (20, 30, 0) if flip else GREY
            d = ImageDraw.Draw(fr)
            f = font(FER, 24)
            d.text((60, 64), left, font=f, fill=col)
            if right:
                rw = f.getlength(right)
                d.text((W - 60 - rw, 64), right, font=f, fill=(20, 30, 0) if flip else BLUE)
                d.ellipse((W - 60 - rw - 26, 72, W - 60 - rw - 12, 86), fill=(20, 30, 0) if flip else BLUE)
        for rt in self.spec.get("red_flashes", []):
            dt = t - rt
            if 0 <= dt < 0.45:
                a = int(150 * (1 - dt / 0.45) ** 1.5)
                fr.alpha_composite(Image.new("RGBA", (W, H), (230, 40, 30, a)))

    def prepare(self):
        pass


def load_spec(path):
    spec = json.load(open(path))
    spec["_base"] = os.path.dirname(os.path.abspath(path))
    return spec


def render_part(args):
    spec_path, out_path, f0, f1 = args
    sc = Scene(load_spec(spec_path))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out_path],
                         stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(sc.frame(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return out_path


def main():
    spec_path, out_dir = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    spec = load_spec(spec_path)
    only = os.environ.get("ONLY_FRAMES")
    if only:
        sc = Scene(spec)
        for f in [int(x) for x in only.split(",")]:
            Image.fromarray(sc.frame(f / FPS)).save(os.path.join(out_dir, f"preview_{f:04d}.png"))
        return
    total = int(round(spec["duration"] * FPS))
    bounds = np.linspace(0, total, workers + 1).astype(int)
    jobs = [(spec_path, os.path.join(out_dir, f"lpart{i}.mp4"), bounds[i], bounds[i + 1]) for i in range(workers)]
    with Pool(workers) as pool:
        parts = pool.map(render_part, jobs)
    with open(os.path.join(out_dir, "lparts.txt"), "w") as fh:
        for pth in parts:
            fh.write(f"file '{os.path.abspath(pth)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(out_dir, "lparts.txt"),
                    "-c", "copy", os.path.join(out_dir, "light_silent.mp4")], check=True)


if __name__ == "__main__":
    main()
