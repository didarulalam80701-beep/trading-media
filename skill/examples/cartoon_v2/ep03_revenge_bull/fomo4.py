"""Video 23: Revenge bull (DAY 3/30). Subclasses fomo3.V3 (keeps the DAY 2 bloom + speed lines).
New: angry/charging/sleepy bull villain, any-idea words 'ember particles' (rising glowing sparks around anger) and
'motion smear' (ghost trail behind the charging bull), balance ladder 500 -> 150, loss stamps, 2x/4x LOT bubbles,
2-loss STOP rule card, chai cup + journal + normal-size chip, Signal fox teaser, DAY 3 badge.
Usage: python3 fomo4.py spec.json out_dir [workers] | ONLY_FRAMES=.. python3 fomo4.py spec.json prev/"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fomo3 as P
from fomo3 import V, F, W, H, FPS, INK, clamp, ease_out, pop, put, headline, rr, shadowed, mtext, font, HEAD, GREEN, RED, BLUE, YEL, card

ORANGE = (255, 140, 30)


def fr(x):
    return x - math.floor(x)


# ---------------------------------------------------------------- any-idea word 1: ember particles
def embers(lay, t, cx, cy, w, h, n=40, k=1.0):
    """Sparks rising from the bottom of a box, computed from t only (deterministic)."""
    if k <= 0:
        return
    g = Image.new("RGBA", lay.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for i in range(n):
        per = 1.0 + 0.9 * fr(i * 0.377)
        ph = fr(t / per + fr(i * 0.618))
        x = cx + (fr(i * 0.731) - 0.5) * w + 40 * math.sin(t * 2.5 + i * 1.3) * ph
        y = cy + h / 2 - ph * h
        r = (7 + 11 * fr(i * 0.291)) * (1 - 0.6 * ph)
        col = (255, int(200 - 150 * ph), int(60 * (1 - ph)))
        a = int(255 * k * (1 - ph) ** 0.8)
        d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=col + (int(a * 0.35),))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 180, a))
    g = g.filter(ImageFilter.GaussianBlur(3))
    lay.alpha_composite(g)


# ---------------------------------------------------------------- the bull
def bull(lay, cx, cy, sc, t, mood="angry", sil=0.0, alpha=1.0):
    tmp = Image.new("RGBA", lay.size, (0, 0, 0, 0)) if alpha < 0.99 else lay
    d = ImageDraw.Draw(tmp)
    dark = sil >= 0.5
    body = (18, 12, 16) if dark else ((175, 45, 40) if mood != "calm" else (150, 80, 70))
    horn = (30, 22, 26) if dark else (245, 230, 200)
    bob = 10 * sc * math.sin(t * (9 if mood == "angry" else 2.5))
    cy = cy + bob
    for sgn in (-1, 1):  # horns
        pts = [(cx + sgn * 120 * sc, cy - 90 * sc), (cx + sgn * 260 * sc, cy - 150 * sc), (cx + sgn * 300 * sc, cy - 280 * sc),
               (cx + sgn * 250 * sc, cy - 170 * sc), (cx + sgn * 130 * sc, cy - 40 * sc)]
        d.polygon(pts, fill=horn + (255,), outline=INK + (255,), width=max(2, int(8 * sc)))
    for sgn in (-1, 1):  # ears
        d.ellipse((cx + sgn * 150 * sc - 45 * sc, cy - 60 * sc, cx + sgn * 150 * sc + 45 * sc, cy - 10 * sc), fill=body + (255,),
                  outline=INK + (255,), width=max(2, int(6 * sc)))
    d.ellipse((cx - 180 * sc, cy - 170 * sc, cx + 180 * sc, cy + 170 * sc), fill=body + (255,), outline=INK + (255,), width=max(2, int(10 * sc)))
    d.ellipse((cx - 125 * sc, cy + 40 * sc, cx + 125 * sc, cy + 195 * sc), fill=((30, 22, 26) if dark else (225, 125, 120)) + (255,),
              outline=INK + (255,), width=max(2, int(8 * sc)))
    if not dark:
        for ex in (-70, 70):
            if mood == "calm":
                d.arc((cx + (ex - 38) * sc, cy - 75 * sc, cx + (ex + 38) * sc, cy - 25 * sc), 20, 160, fill=INK + (255,), width=max(2, int(9 * sc)))
            else:
                d.ellipse((cx + (ex - 36) * sc, cy - 82 * sc, cx + (ex + 36) * sc, cy - 18 * sc), fill=(255, 255, 255, 255),
                          outline=INK + (255,), width=max(2, int(5 * sc)))
                d.ellipse((cx + (ex - 15) * sc, cy - 62 * sc, cx + (ex + 15) * sc, cy - 32 * sc), fill=(230, 20, 30, 255))
                sgn = -1 if ex < 0 else 1  # angry brows
                d.line([(cx + (ex - sgn * 45) * sc, cy - 105 * sc), (cx + (ex + sgn * 40) * sc, cy - 72 * sc)], fill=INK + (255,), width=max(3, int(16 * sc)))
    else:
        for ex in (-70, 70):
            d.polygon([(cx + (ex - 40) * sc, cy - 60 * sc), (cx + (ex + 40) * sc, cy - 60 * sc + (20 if ex < 0 else -20) * sc),
                       (cx + ex * sc, cy - 20 * sc)], fill=(255, 50, 50, 255))
    flare = 1 + (0.25 * max(0, math.sin(t * 12)) if mood == "angry" else 0)
    for nx in (-50, 50):
        r = 17 * sc * flare
        d.ellipse((cx + nx * sc - r, cy + 115 * sc - r * 1.2, cx + nx * sc + r, cy + 115 * sc + r * 1.2), fill=INK + (255,))
    d.arc((cx - 40 * sc, cy + 135 * sc, cx + 40 * sc, cy + 215 * sc), 200, 340, fill=YEL + (255,), width=max(3, int(12 * sc)))
    if mood == "laugh" and not dark:
        d.chord((cx - 70 * sc, cy + 140 * sc, cx + 70 * sc, cy + 190 * sc), 0, 180, fill=(90, 20, 30, 255))
    if mood == "angry" and not dark:  # steam from nostrils
        for k in range(5):
            q = fr(t * 1.6 + k / 5)
            for sgn in (-1, 1):
                x = cx + sgn * (150 + 150 * q) * sc; y = cy + (130 - 70 * q) * sc; r = (18 + 46 * q) * sc
                d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 235, 245, int(210 * (1 - q))))
    if mood == "calm" and not dark:  # Z z z
        for k in range(3):
            q = fr(t * 0.6 + k / 3)
            x = cx + (160 + 120 * q) * sc; y = cy - (180 + 220 * q) * sc
            d.text((x, y), "Z", font=font(HEAD, max(10, int((50 + 50 * q) * sc))), fill=(255, 255, 255, int(255 * (1 - q))), anchor="mm")
    if tmp is not lay:
        tmp.putalpha(tmp.split()[3].point(lambda v: int(v * alpha)))
        lay.alpha_composite(tmp)


# ---------------------------------------------------------------- any-idea word 2: motion smear
def bull_charge(lay, t, x, y, sc, vx):
    """Draw the bull with 4 fading ghost copies behind it along its motion (vx = px/s)."""
    if abs(vx) > 200:
        g = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        for k, a in ((4, 0.12), (3, 0.2), (2, 0.3), (1, 0.45)):
            bull(g, x - vx * 0.03 * k, y, sc, t, "angry", alpha=1.0)
            g2 = g.copy(); g2.putalpha(g2.split()[3].point(lambda v: int(v * a)))
            lay.alpha_composite(g2.filter(ImageFilter.GaussianBlur(4)))
            g = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for i in range(9):  # speed streaks
            yy = y - 220 * sc + i * 55 * sc
            L = (200 + 160 * fr(i * 0.37)) * sc
            x0 = x + math.copysign(200 * sc, vx)
            d.line([(x0, yy), (x0 + math.copysign(L, vx), yy)], fill=(255, 255, 255, 170), width=max(3, int(9 * sc)))
    bull(lay, x, y, sc, t, "angry")


# ---------------------------------------------------------------- the fox (DAY 4 teaser)
def fox(lay, cx, cy, sc, t, sil=0.0):
    d = ImageDraw.Draw(lay)
    dark = sil >= 0.5
    fur = (18, 12, 16) if dark else ORANGE
    for sgn in (-1, 1):
        d.polygon([(cx + sgn * 60 * sc, cy - 120 * sc), (cx + sgn * 190 * sc, cy - 300 * sc), (cx + sgn * 200 * sc, cy - 90 * sc)],
                  fill=fur + (255,), outline=INK + (255,), width=max(2, int(8 * sc)))
    d.polygon([(cx - 230 * sc, cy - 120 * sc), (cx + 230 * sc, cy - 120 * sc), (cx + 110 * sc, cy + 90 * sc), (cx, cy + 180 * sc),
               (cx - 110 * sc, cy + 90 * sc)], fill=fur + (255,), outline=INK + (255,), width=max(2, int(10 * sc)))
    if dark:
        for ex in (-80, 80):
            d.polygon([(cx + (ex - 40) * sc, cy - 40 * sc), (cx + (ex + 40) * sc, cy - 40 * sc), (cx + ex * sc, cy - 5 * sc)], fill=(255, 210, 40, 255))
        return
    d.polygon([(cx - 200 * sc, cy - 60 * sc), (cx - 30 * sc, cy + 40 * sc), (cx, cy + 180 * sc), (cx - 110 * sc, cy + 90 * sc)], fill=(255, 245, 235, 255))
    d.polygon([(cx + 200 * sc, cy - 60 * sc), (cx + 30 * sc, cy + 40 * sc), (cx, cy + 180 * sc), (cx + 110 * sc, cy + 90 * sc)], fill=(255, 245, 235, 255))
    for ex in (-85, 85):  # sly half-lid eyes
        d.ellipse((cx + (ex - 38) * sc, cy - 60 * sc, cx + (ex + 38) * sc, cy - 10 * sc), fill=(255, 255, 255, 255), outline=INK + (255,), width=max(2, int(5 * sc)))
        d.ellipse((cx + (ex - 14 + 8) * sc, cy - 48 * sc, cx + (ex + 14 + 8) * sc, cy - 20 * sc), fill=INK + (255,))
        d.rectangle((cx + (ex - 40) * sc, cy - 64 * sc, cx + (ex + 40) * sc, cy - 38 * sc), fill=fur + (255,))
    d.ellipse((cx - 26 * sc, cy + 150 * sc, cx + 26 * sc, cy + 190 * sc), fill=INK + (255,))
    d.arc((cx - 60 * sc, cy + 100 * sc, cx + 60 * sc, cy + 160 * sc), 20, 160, fill=INK + (255,), width=max(2, int(6 * sc)))
    sign = rr(420, 150, 30, (40, 205, 110, 255), outline=INK + (255,), width=8)
    ImageDraw.Draw(sign).text((210, 78), "SIGNAL", font=font(HEAD, 100), fill=(255, 255, 255), anchor="mm")
    put(lay, sign, cx, cy + 330 * sc + 10 * math.sin(t * 5), sc * 1.0, -6 + 4 * math.sin(t * 4))


# ---------------------------------------------------------------- props
def loss_card(v):
    im = rr(600, 230, 44, (226, 40, 50, 255), outline=(255, 255, 255, 255), width=10)
    ImageDraw.Draw(im).text((300, 118), f"-${v}", font=font(HEAD, 160), fill=(255, 255, 255), anchor="mm")
    return shadowed(im, 14, 12, 0.45)


def bal_card(v):
    im = card(600, 170); d = ImageDraw.Draw(im)
    mtext(d, (40, 85), "Balance", 52, (120, 120, 135), anchor="lm")
    d.text((560, 88), f"${v}", font=font(HEAD, 110), fill=RED if v < 500 else INK, anchor="rm")
    return shadowed(im, 12, 10, 0.4)


def lot_bubble(txt, col):
    im = Image.new("RGBA", (620, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 610, 230), 50, fill=(255, 255, 255, 255), outline=INK + (255,), width=9)
    d.polygon([(420, 222), (520, 222), (560, 292)], fill=(255, 255, 255, 255), outline=INK + (255,))
    d.rectangle((424, 214, 516, 228), fill=(255, 255, 255, 255))
    d.text((310, 122), txt, font=font(HEAD, 150), fill=col, anchor="mm")
    return shadowed(im, 12, 10, 0.4)


def rule_card(n_x, stop):
    im = card(900, 560); d = ImageDraw.Draw(im)
    mtext(d, (450, 72), "পরপর 2 loss হলে", 66, INK)
    for i in range(2):
        cx = 200 + i * 220
        d.ellipse((cx - 85, 160, cx + 85, 330), fill=(255, 225, 225, 255) if i >= n_x else RED + (255,), outline=INK + (255,), width=7)
        if i < n_x:
            d.line([(cx - 45, 200), (cx + 45, 290)], fill=(255, 255, 255, 255), width=22)
            d.line([(cx + 45, 200), (cx - 45, 290)], fill=(255, 255, 255, 255), width=22)
    if stop:
        cx, cy, r = 700, 245, 110
        pts = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        d.polygon(pts, fill=(220, 30, 40, 255), outline=(255, 255, 255, 255))
        d.text((cx, cy + 4), "STOP", font=font(HEAD, 74), fill=(255, 255, 255), anchor="mm")
    mtext(d, (450, 440), "আজকের মতো trading বন্ধ", 60, (200, 30, 40) if stop else (150, 150, 160))
    return shadowed(im, 16, 14, 0.4)


def chai(t):
    im = Image.new("RGBA", (360, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(3):
        q = fr(t * 0.7 + k / 3)
        x = 150 + k * 30 + 18 * math.sin(t * 3 + k * 2 + q * 6)
        d.line([(x, 150 - 120 * q), (x + 10 * math.sin(q * 9), 110 - 120 * q)], fill=(255, 255, 255, int(220 * (1 - q))), width=12)
    d.polygon([(60, 170), (300, 170), (270, 380), (90, 380)], fill=(255, 255, 255, 255), outline=INK + (255,))
    d.line([(60, 170), (300, 170), (270, 380), (90, 380), (60, 170)], fill=INK + (255,), width=9)
    d.ellipse((66, 158, 294, 200), fill=(150, 85, 40, 255), outline=INK + (255,), width=7)
    d.arc((260, 210, 350, 320), 270, 90, fill=INK + (255,), width=16)
    d.text((180, 290), "চা" if False else "", fill=INK)
    return im


def journal_card():
    im = card(470, 400, (255, 252, 235, 255)); d = ImageDraw.Draw(im)
    mtext(d, (235, 60), "Journal", 60, INK)
    for i, txt in enumerate(["loss: -$50", "রাগে trade", "আজ বন্ধ"]):
        y = 150 + i * 80
        d.line([(40, y + 34), (430, y + 34)], fill=(200, 200, 215, 255), width=4)
        mtext(d, (60, y), txt, 46, (60, 60, 80), anchor="lm")
    return shadowed(im, 12, 10, 0.4)


def size_chip():
    im = rr(560, 130, 65, (40, 205, 110, 255), outline=INK + (255,), width=8)
    mtext(ImageDraw.Draw(im), (280, 66), "1x normal size", 66, (255, 255, 255))
    return shadowed(im, 10, 8, 0.4)


def coin(sz):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, sz - 6, sz - 6), fill=(255, 210, 40, 255), outline=INK + (255,), width=max(4, sz // 30))
    d.ellipse((sz * 0.16, sz * 0.16, sz * 0.84, sz * 0.84), outline=INK + (255,), width=max(3, sz // 45))
    d.text((sz / 2, sz / 2 + sz * 0.03), "$", font=font(HEAD, int(sz * 0.55)), fill=INK, anchor="mm")
    return im


def day3():
    im = rr(200, 190, 30, (255, 255, 255, 255), outline=INK + (255,), width=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 199, 62), 30, fill=(226, 62, 62, 255)); d.rectangle((0, 34, 199, 62), fill=(226, 62, 62, 255))
    d.text((100, 33), "DAY", font=font(HEAD, 40), fill=(255, 255, 255), anchor="mm")
    d.text((100, 124), "3/30", font=font(HEAD, 82), fill=INK, anchor="mm")
    return shadowed(im, 8, 6, 0.35)


class V4(P.V3):
    def __init__(self, spec):
        P.V3.__init__(self, spec)
        self.day = day3()
        self.bals = {}
        self.loss = {v: loss_card(v) for v in (100, 200)}
        self.b2 = lot_bubble("2x LOT", RED); self.b4 = lot_bubble("4x LOT", RED)
        self.rules = {(n, s): rule_card(n, s) for n in range(3) for s in (False, True)}
        self.jr = journal_card(); self.chip = size_chip(); self.coin = coin(560)

    def balv(self, v):
        if v not in self.bals:
            self.bals[v] = bal_card(v)
        return self.bals[v]

    def lerp_bal(self, t, t0, t1, v0, v1):
        q = clamp((t - t0) / max(0.01, t1 - t0))
        return int(round((v0 + (v1 - v0) * q) / 10) * 10)

    def v2_hook(self, A, U, t, lt, B, flip):
        self.draw_rafi(A, t)
        embers(A, t, 330, 1350, 560, 900, 46, 0.6 + 0.4 * clamp(t / 0.5))
        if t < B["tinsho"]:
            v = self.lerp_bal(t, 0.2, 0.9, 500, 450)
        else:
            v = self.lerp_bal(t, B["tinsho"], B["tinsho"] + 0.5, 450, 150)
        bump = 0.1 if B["tinsho"] <= t < B["tinsho"] + 0.2 else 0
        put(U, self.balv(v), 540, 760, 1.0 + bump, 0, 1, key=("bal", v, bump))
        if t >= B["tinsho"]:
            self.dollars(A, t, 60, 1020, 400, 1900, red=True, fall=True, alpha=0.6)
        P.speed_lines(U, t, 0.2, 0.65, 560, 1080)

    def v2_name(self, A, U, t, lt, B, flip):
        A.alpha_composite(Image.new("RGBA", (W, H), (10, 5, 20, int(110 * clamp(lt / 0.6)))))
        rev = t >= B["rev"]
        s = pop(t, B["rev"] - 0.05, 0.3)[0] if rev else 1.0
        bull(A, 720, 1080, 1.15 * s, t, "angry", sil=0.0 if rev else 1.0)
        if rev:
            embers(A, t, 720, 1150, 700, 900, 30, 0.8)

    def v2_offer(self, A, U, t, lt, B, flip):
        bull(A, 820, 1400, 0.6, t, "angry")
        if t >= B["dabol"] - 0.1:
            s, al = pop(t, B["dabol"] - 0.1, 0.25)
            put(U, self.b2, 600, 820, s * (1 + 0.03 * math.sin(t * 9)), -4, al, key="b2")
        put(U, self.balv(450), 540, 1720, 0.85, 0, 1, key=("balS", 450))

    def v2_trade1(self, A, U, t, lt, B, flip):
        bull(A, 800, 1480, 0.5, t, "angry")
        v = self.lerp_bal(t, B["ek100"], B["ek100"] + 0.5, 450, 350)
        put(U, self.balv(v), 540, 760, 1.0, 0, 1, key=("bal", v, 0))
        if t >= B["ek100"]:
            s, al = pop(t, B["ek100"], 0.2)
            put(U, self.loss[100], 760, 1000, (1.4 - 0.4 * ease_out(clamp((t - B["ek100"]) / 0.2))) * 0.85, -6, al, key="l100")

    def v2_quad(self, A, U, t, lt, B, flip):
        a = self.S["quad"][0]
        if t < B["char"] - 0.6:
            bull(A, 800, 1350, 0.7 + 0.05 * clamp(lt / 1.5), t, "angry")
            embers(A, t, 800, 1350, 600, 800, 26, 0.6)
        else:
            q = clamp((t - (B["char"] - 0.6)) / 0.6)
            x = 800 - 260 * ease_out(q)
            vx = -260 / 0.6 * (1 - q) ** 1 * 2 if q < 1 else 0
            bull_charge(A, t, x, 1350, 0.8, vx)
            embers(A, t, x, 1350, 700, 900, 36, 1.0)
        if t >= B["char"]:
            s, al = pop(t, B["char"], 0.22)
            put(U, self.b4, 560, 820, s * (1 + 0.04 * math.sin(t * 10)), 5, al, key="b4")
        put(U, self.balv(350), 540, 1720, 0.85, 0, 1, key=("balS", 350))

    def v2_loss2(self, A, U, t, lt, B, flip):
        bull(A, 800, 1500, 0.5, t, "laugh" if t >= B["dui"] + 0.3 else "angry")
        v = self.lerp_bal(t, B["dui"], B["dui"] + 0.5, 350, 150)
        put(U, self.balv(v), 540, 760, 1.0 + (0.1 if B["dui"] <= t < B["dui"] + 0.2 else 0), 0, 1, key=("bal", v, t < B["dui"] + 0.2))
        if t >= B["dui"]:
            s, al = pop(t, B["dui"], 0.18)
            put(U, self.loss[200], 740, 1040, (1.5 - 0.5 * ease_out(clamp((t - B["dui"]) / 0.18))) * 0.85, 6, al, key="l200")
            self.dollars(A, t, 60, 1020, 300, 1900, red=True, fall=True, alpha=0.7)

    def v2_truth(self, A, U, t, lt, B, flip):
        if flip:
            q = ease_out(clamp((t - B["porer"]) / 0.45))
            c = self.coin
            put(U, c, 540 + 300 * (1 - q), 1380, 0.4 + 0.6 * q, 360 * (1 - q), 1, key=("coin", int(q * 30)))
            return
        if t < B["porer"]:
            bull(A, 700, 1480, 0.5, t, "angry")
            if t >= B["rag"]:
                embers(A, t, 700, 1450, 500, 700, 20, 0.7)
        else:
            q = clamp((t - B["flip_end"]) / 0.8)
            bull(A, 700 + 100 * q, 1480, 0.5 * (1 - 0.35 * q), t, "calm" if q > 0.5 else "angry")
            put(U, self.coin, 760, 950, 0.55 + 0.02 * math.sin(t * 4), 8 * math.sin(t * 2), 1, key=("coinS", 0))

    def v2_rule(self, A, U, t, lt, B, flip):
        n = 2 if t >= B["x2"] else (1 if t >= B["x1"] else 0)
        stop = t >= B["bondho"] - 0.6
        s, al = pop(t, self.S["rule"][0] + 0.1, 0.28)
        bump = 0.06 if (B["bondho"] - 0.6 <= t < B["bondho"] - 0.4) else 0
        put(U, self.rules[(n, stop)], 560, 980, s * (1 + bump + 0.012 * math.sin(t * 4)), 0, al, key=("rule", n, stop, bump > 0))

    def v2_calm(self, A, U, t, lt, B, flip):
        if t >= B["cha"] - 0.1:
            s, al = pop(t, B["cha"] - 0.1, 0.25)
            put(U, chai(t), 330, 880, s * 0.9, 0, al)
        if t >= B["journal"] - 0.1:
            s, al = pop(t, B["journal"] - 0.1, 0.25)
            put(U, self.jr, 780, 930, s * 0.85, 4, al, key="jr")
        if t >= B["normal"] - 0.1:
            s, al = pop(t, B["normal"] - 0.1, 0.25)
            put(U, self.chip, 700, 1260, s * 0.9, -3, al, key="chip")
        if t >= B["thanda"] - 0.1:
            s, al = pop(t, B["thanda"] - 0.1, 0.35)
            bull(A, 800, 1600, 0.5 * s, t, "calm")

    def v2_next(self, A, U, t, lt, B, flip):
        rev = t >= B["fox"]
        s = pop(t, B["fox"] - 0.05, 0.3)[0] if rev else 1.0
        fox(A, 560, 1150, 1.1 * s, t, sil=0.0 if rev else 1.0)
        if not rev:
            ImageDraw.Draw(U).text((540, 1650), "?", font=font(HEAD, 260), fill=(255, 255, 255, 200), anchor="mm")


def prepass(spec):
    v = V4.__new__(V4); v.R = spec["rafi"]
    keys = {}
    for f in range(int(round(spec["duration"] * FPS))):
        st, cur = v.rafi_state(f / FPS)
        if st is not None:
            keys[V.rafi_key(st)] = st
    os.makedirs(V.CACHE, exist_ok=True)
    todo = [st for k, st in keys.items() if not os.path.exists(os.path.join(V.CACHE, k + ".png"))]
    print("rafi states", len(keys), "to draw", len(todo), flush=True)
    with Pool(4) as pl:
        pl.map(V._render_key, todo)


def render_part(args):
    spec_path, out, f0, f1 = args
    v = V4(json.load(open(spec_path)))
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
    spec = json.load(open(spec_path)); prepass(spec)
    only = os.environ.get("ONLY_FRAMES")
    if only:
        v = V4(spec)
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
