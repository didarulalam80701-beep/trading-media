"""Video 22: Leverage snake (DAY 2/30). Built on the cartoon_v2 pipeline (fomo2.V2) with new scenes and props:
animated snake villain (slither, tongue, lunge, laugh-bob, bounce-off), leverage slider 1x->100x, $100 -> $10,000 position card,
live price line falling to a liquidation line, LIQUIDATED stamp, risk 1-2% card, stop-loss shield, Revenge bull teaser.
Usage: python3 fomo3.py spec.json out_dir [workers] | ONLY_FRAMES=.. python3 fomo3.py spec.json prev/"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fomo2 as V
from fomo2 import F, W, H, FPS, INK, clamp, ease_out, pop, put, headline, rr, shadowed, mtext, font, HEAD, smooth

GREEN, RED, BLUE, YEL = (40, 205, 110), (230, 50, 60), (40, 140, 255), (255, 210, 40)


def snake(lay, t, cx, cy, sc, sil=0.0, mood="evil", lunge=0.0):
    """mood: evil | laugh | scared. lunge 0..1 pushes the head left."""
    d = ImageDraw.Draw(lay)
    n = 46; pts = []
    amp = 130 if mood != "scared" else 60
    spd = 4 if mood != "laugh" else 7
    for i in range(n):
        u = i / (n - 1)
        x = cx + (-420 + 760 * u) * sc - lunge * 260 * sc * (1 - u) ** 2
        y = cy + (amp * math.sin(u * 7.5 - t * spd) * (0.4 + 0.6 * u)) * sc
        pts.append((x, y))
    for i in range(n - 1, -1, -1):
        u = i / (n - 1); r = (78 - 52 * u) * sc; x, y = pts[i]
        c = (150, 70, 200) if (i // 3) % 2 == 0 else (255, 200, 40)
        if sil > 0:
            c = tuple(int(v * (1 - sil) + 15 * sil) for v in c)
        d.ellipse((x - r - 6 * sc, y - r - 6 * sc, x + r + 6 * sc, y + r + 6 * sc), fill=INK + (255,))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (255,))
    hx, hy = pts[0]; hx -= 40 * sc
    if mood == "laugh":
        hy += 14 * sc * math.sin(t * 16)
    d.ellipse((hx - 120 * sc, hy - 95 * sc, hx + 110 * sc, hy + 95 * sc), fill=INK + (255,))
    hc = (150, 70, 200) if sil <= 0 else (25, 18, 30)
    d.ellipse((hx - 110 * sc, hy - 85 * sc, hx + 100 * sc, hy + 85 * sc), fill=hc + (255,))
    if sil >= 0.5:
        for ex in (-50, 30):
            d.ellipse((hx + (ex - 16) * sc, hy - 46 * sc, hx + (ex + 16) * sc, hy - 18 * sc), fill=(255, 60, 60, 255))
        return (hx - 110 * sc, hy)
    for ex in (-50, 30):
        if mood == "scared":
            d.ellipse((hx + (ex - 30) * sc, hy - 66 * sc, hx + (ex + 30) * sc, hy - 4 * sc), fill=(255, 255, 255, 255), outline=INK + (255,), width=int(5 * sc))
            d.ellipse((hx + (ex - 8) * sc, hy - 44 * sc, hx + (ex + 8) * sc, hy - 28 * sc), fill=INK + (255,))
        else:
            d.ellipse((hx + (ex - 26) * sc, hy - 60 * sc, hx + (ex + 26) * sc, hy - 8 * sc), fill=(255, 230, 60, 255), outline=INK + (255,), width=int(5 * sc))
            d.ellipse((hx + (ex - 6) * sc, hy - 54 * sc, hx + (ex + 6) * sc, hy - 14 * sc), fill=INK + (255,))
            d.line([(hx + (ex - 30) * sc, hy - 74 * sc), (hx + (ex + 24) * sc, hy - 60 * sc if ex < 0 else hy - 82 * sc)], fill=INK + (255,), width=int(9 * sc))
    if mood in ("laugh", "evil") and lunge < 0.5:
        op = 30 if mood == "laugh" else 12
        d.chord((hx - 95 * sc, hy + (10 - op) * sc, hx + 30 * sc, hy + (60 + op) * sc), 0, 180, fill=(90, 20, 40, 255), outline=INK + (255,), width=int(4 * sc))
        for fx in (-70, -20):  # fangs
            d.polygon([(hx + fx * sc, hy + 34 * sc), (hx + (fx + 16) * sc, hy + 34 * sc), (hx + (fx + 8) * sc, hy + 62 * sc)], fill=(255, 255, 255, 255))
    if lunge >= 0.5:  # open jaws
        d.polygon([(hx - 100 * sc, hy + 10 * sc), (hx - 230 * sc, hy - 70 * sc), (hx - 220 * sc, hy + 110 * sc)], fill=(200, 40, 70, 255), outline=INK + (255,))
        for k in (-40, 70):
            d.polygon([(hx - 200 * sc, hy + k * sc * 0.6), (hx - 180 * sc, hy + k * sc * 0.6), (hx - 190 * sc, hy + (k * 0.6 + 34) * sc)], fill=(255, 255, 255, 255))
    elif math.sin(t * 9) > 0 and mood != "scared":
        d.line([(hx - 100 * sc, hy + 40 * sc), (hx - 190 * sc, hy + 50 * sc)], fill=(230, 40, 60, 255), width=int(10 * sc))
        d.line([(hx - 190 * sc, hy + 50 * sc), (hx - 220 * sc, hy + 30 * sc)], fill=(230, 40, 60, 255), width=int(8 * sc))
        d.line([(hx - 190 * sc, hy + 50 * sc), (hx - 220 * sc, hy + 74 * sc)], fill=(230, 40, 60, 255), width=int(8 * sc))
    if mood == "scared":
        for k in range(3):
            q = (t * 2 + k / 3) % 1
            d.ellipse((hx + 60 * sc, hy - 120 * sc + 40 * q * sc, hx + 78 * sc, hy - 96 * sc + 40 * q * sc), fill=(120, 200, 255, int(255 * (1 - q))))
    return (hx - 110 * sc, hy)


def bull(lay, cx, cy, sc, t, sil=1.0):
    d = ImageDraw.Draw(lay)
    body = (160, 40, 40) if sil < 0.5 else (18, 12, 16)
    horn = (245, 230, 200) if sil < 0.5 else (30, 22, 26)
    for sgn in (-1, 1):
        pts = [(cx + sgn * 120 * sc, cy - 90 * sc), (cx + sgn * 260 * sc, cy - 150 * sc), (cx + sgn * 300 * sc, cy - 280 * sc),
               (cx + sgn * 250 * sc, cy - 170 * sc), (cx + sgn * 130 * sc, cy - 40 * sc)]
        d.polygon(pts, fill=horn + (255,), outline=INK + (255,), width=int(8 * sc))
    d.ellipse((cx - 180 * sc, cy - 170 * sc, cx + 180 * sc, cy + 170 * sc), fill=body + (255,), outline=INK + (255,), width=int(10 * sc))
    d.ellipse((cx - 120 * sc, cy + 40 * sc, cx + 120 * sc, cy + 190 * sc), fill=(210, 110, 110, 255) if sil < 0.5 else (30, 22, 26, 255), outline=INK + (255,), width=int(8 * sc))
    for ex in (-70, 70):
        d.polygon([(cx + (ex - 40) * sc, cy - 60 * sc), (cx + (ex + 40) * sc, cy - 60 * sc + (20 if ex < 0 else -20) * sc), (cx + ex * sc, cy - 20 * sc)], fill=(255, 50, 50, 255))
    for nx in (-45, 45):
        d.ellipse((cx + (nx - 16) * sc, cy + 95 * sc, cx + (nx + 16) * sc, cy + 135 * sc), fill=INK + (255,))
    d.arc((cx - 40 * sc, cy + 130 * sc, cx + 40 * sc, cy + 210 * sc), 200, 340, fill=YEL + (255,), width=int(12 * sc))
    for k in range(4):  # steam
        q = (t * 1.5 + k / 4) % 1
        for sgn in (-1, 1):
            x = cx + sgn * (150 + 120 * q) * sc; y = cy + (120 - 60 * q) * sc; r = (20 + 40 * q) * sc
            d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 230, 240, int(200 * (1 - q))))


def card(w, h, fill=(255, 255, 255, 255)):
    return rr(w, h, 44, fill, outline=INK + (255,), width=8)


def lev_slider(v):
    im = card(900, 250); d = ImageDraw.Draw(im)
    mtext(d, (60, 62), "LEVERAGE", 58, INK, anchor="lm")
    d.text((840, 64), f"{v}x", font=font(HEAD, 92), fill=RED if v > 20 else INK, anchor="rm")
    d.rounded_rectangle((60, 150, 840, 190), 20, fill=(225, 225, 232, 255))
    k = (v - 1) / 99; x = 60 + 780 * k
    d.rounded_rectangle((60, 150, max(100, x), 190), 20, fill=(RED if v > 20 else GREEN) + (255,))
    d.ellipse((x - 38, 132, x + 38, 208), fill=(255, 255, 255, 255), outline=INK + (255,), width=7)
    return shadowed(im, 14, 12, 0.4)


def pos_card():
    im = card(900, 230); d = ImageDraw.Draw(im)
    d.text((70, 120), "$100", font=font(HEAD, 120), fill=INK, anchor="lm")
    d.polygon([(330, 95), (420, 95), (420, 70), (480, 120), (420, 170), (420, 145), (330, 145)], fill=BLUE + (255,), outline=INK + (255,))
    d.text((850, 120), "$10,000", font=font(HEAD, 120), fill=RED, anchor="rm")
    return shadowed(im, 14, 12, 0.4)


def profit_card():
    im = card(860, 230, (235, 255, 240, 255)); d = ImageDraw.Draw(im)
    d.text((430, 118), "+1%  =  +$100", font=font(HEAD, 128), fill=(20, 150, 80), anchor="mm")
    return shadowed(im, 14, 12, 0.4)


def liq_chart(w, h, prog, t):
    """price line from entry; falls to the liquidation line (-1%) as prog 0..1."""
    im = rr(w, h, 36, (14, 18, 28, 255)); d = ImageDraw.Draw(im)
    for k in range(1, 6):
        d.line([(30, h * k / 6), (w - 30, h * k / 6)], fill=(36, 44, 60, 255), width=2)
    ye, yl = h * 0.32, h * 0.80
    for x in range(40, w - 40, 44):  # liquidation dashed line
        d.line([(x, yl), (x + 24, yl)], fill=(255, 60, 60, 255), width=6)
    d.text((w - 50, yl + 44), "LIQUIDATION  -1%", font=font(HEAD, 44), fill=(255, 90, 90), anchor="rm")
    d.line([(40, ye), (w - 40, ye)], fill=(80, 140, 255, 150), width=3)
    mtext(d, (50, ye - 32), "ENTRY", 36, (140, 180, 255), anchor="lm")
    n = 60; pts = []
    for i in range(n + 1):
        u = i / n
        if u > max(0.02, prog):
            break
        base = ye + (yl - ye) * clamp((u - 0.25) / 0.75) ** 1.3
        y = base + 14 * math.sin(u * 40) * (1 - u * 0.5) - (30 * math.sin(u * 9) if u < 0.3 else 0)
        pts.append((40 + (w - 80) * u, min(y, yl)))
    if len(pts) > 1:
        d.line(pts, fill=(235, 60, 70, 255), width=9, joint="curve")
        x, y = pts[-1]
        r = 16 + 4 * math.sin(t * 12)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    return im


def liq_stamp():
    im = Image.new("RGBA", (980, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 970, 290), 40, fill=(226, 40, 50, 240), outline=(255, 255, 255, 255), width=12)
    d.text((490, 150), "LIQUIDATED", font=font(HEAD, 170), fill=(255, 255, 255), anchor="mm")
    return im


def bal_card(v):
    im = card(560, 170); d = ImageDraw.Draw(im)
    mtext(d, (40, 85), "Balance", 52, (120, 120, 135), anchor="lm")
    d.text((520, 88), f"${v}", font=font(HEAD, 110), fill=RED if v < 100 else INK, anchor="rm")
    return shadowed(im, 12, 10, 0.4)


def risk_card():
    im = card(880, 480); d = ImageDraw.Draw(im)
    mtext(d, (440, 70), "প্রতি trade-এ RISK", 66, INK)
    d.text((440, 215), "1-2%", font=font(HEAD, 190), fill=(20, 150, 80), anchor="mm")
    d.rounded_rectangle((70, 350, 810, 420), 30, fill=(225, 225, 232, 255), outline=INK + (255,), width=5)
    d.rounded_rectangle((70, 350, 70 + 740 * 0.06, 420), 30, fill=RED + (255,))
    mtext(d, (440, 455), "account-এর বাকি 98% নিরাপদ", 38, (90, 90, 105))
    return shadowed(im, 16, 14, 0.4)


def shield():
    im = Image.new("RGBA", (420, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(210, 20), (395, 80), (380, 290), (210, 480), (40, 290), (25, 80)]
    d.polygon(pts, fill=BLUE + (255,)); d.line(pts + [pts[0]], fill=INK + (255,), width=16, joint="curve")
    d.polygon([(210, 60), (355, 108), (345, 280), (210, 430), (75, 280), (65, 108)], fill=(90, 175, 255, 255))
    mtext(d, (210, 200), "STOP", 92, (255, 255, 255)); mtext(d, (210, 300), "LOSS", 92, (255, 255, 255))
    return shadowed(im, 14, 12, 0.4)


def lev_dial(v, crossed):
    im = card(420, 200); d = ImageDraw.Draw(im)
    d.text((210, 104), f"{v}x", font=font(HEAD, 140), fill=RED if v > 10 else (20, 150, 80), anchor="mm")
    if crossed:
        d.line([(40, 170), (380, 30)], fill=RED + (255,), width=18)
    return shadowed(im, 12, 10, 0.4)


def day2():
    im = rr(200, 190, 30, (255, 255, 255, 255), outline=INK + (255,), width=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 199, 62), 30, fill=(226, 62, 62, 255)); d.rectangle((0, 34, 199, 62), fill=(226, 62, 62, 255))
    d.text((100, 33), "DAY", font=font(HEAD, 40), fill=(255, 255, 255), anchor="mm")
    d.text((100, 124), "2/30", font=font(HEAD, 82), fill=INK, anchor="mm")
    return shadowed(im, 8, 6, 0.35)


class V3(V.V2):
    def __init__(self, spec):
        V.V2.__init__(self, spec)
        self.day = day2()
        self.sl = {v: lev_slider(v) for v in (1, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100)}
        self.pos = pos_card(); self.prof = profit_card(); self.stamp = liq_stamp(); self.risk = risk_card()
        self.shd = shield(); self.bal = {}
        self.dial = {(100, False): lev_dial(100, False), (100, True): lev_dial(100, True), (2, False): lev_dial(2, False)}

    def balance(self, v):
        if v not in self.bal:
            self.bal[v] = bal_card(v)
        return self.bal[v]

    def v2_hook(self, A, U, t, lt, B, flip):
        q = ease_out(clamp(t / 0.45))
        lunge = clamp((t - 0.35) / 0.15) * (1 - clamp((t - 0.8) / 0.3))
        self.draw_rafi(A, t)
        snake(A, t, 1300 - 420 * q, 1250, 0.8, mood="laugh" if t > 0.9 else "evil", lunge=lunge)
        if t < 0.5:
            px, py = self.rafi_pt(300, 525)
            put(A, self.mini_phone, px, py, 1.1, 0)
        v = 100 - int(100 * clamp((t - B["dam"]) / (B["sesh"] - B["dam"])))
        put(U, self.balance(v), 540, 760, 1.0 + (0.08 if t >= B["sesh"] and t < B["sesh"] + 0.2 else 0), 0, 1)
        self.dollars(A, t, 60, 1020, 400, 1900, red=True, fall=True, alpha=0.5)

    def v2_name(self, A, U, t, lt, B, flip):
        A.alpha_composite(Image.new("RGBA", (W, H), (10, 5, 20, int(110 * clamp(lt / 0.6)))))
        rev = t >= B["sap"]
        s = pop(t, B["sap"] - 0.05, 0.3)[0] if rev else 1.0
        snake(A, t, 760, 1050, 1.05 * s, sil=0.0 if rev else 1.0, mood="laugh" if rev else "evil")

    def v2_offer(self, A, U, t, lt, B, flip):
        snake(A, t, 820, 1560, 0.5, mood="evil")
        if t >= B["ek100"] - 0.1:
            s, al = pop(t, B["ek100"] - 0.1, 0.25)
            k = clamp((t - B["ek100"]) / (B["das"] - B["ek100"]))
            vals = sorted(self.sl); v = vals[min(len(vals) - 1, int(k * (len(vals) - 1) + 0.5))]
            put(U, self.sl[v], 540, 760, s, 0, al, key=("sl", v))
        if t >= B["das"]:
            s, al = pop(t, B["das"], 0.25)
            put(U, self.pos, 540, 1040, s * (1 + 0.02 * math.sin(t * 6)), 0, al, key="pos")

    def v2_dream(self, A, U, t, lt, B, flip):
        if t >= B["plus1"]:
            s, al = pop(t, B["plus1"], 0.25)
            put(U, self.prof, 540, 860, s * (1 + 0.03 * math.sin(t * 5)), -2, al, key="prof")
        if t >= B["labh"]:
            self.dollars(A, t, 80, 1000, 300, 1300, alpha=0.9)

    def v2_drop(self, A, U, t, lt, B, flip):
        if t < B["ulto"]:
            prog = 0.25 * clamp(lt / 0.8)
        elif t < B["matro"]:
            prog = 0.25 + 0.2 * clamp((t - B["ulto"]) / (B["matro"] - B["ulto"]))
        else:
            prog = 0.45 + 0.55 * clamp((t - B["matro"]) / (B["liqline"] - B["matro"]))
        put(U, shadowed(liq_chart(940, 1000, prog, t), 18, 14, 0.5), 540, 1080)
        if B["ulto"] + 0.6 < t < B["matro"]:  # suspense pause
            k = 0.5 + 0.5 * math.sin(lt * 12)
            U.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(60 * k))))
        v = 100 - int(100 * clamp(prog - 0.25) / 0.75)
        put(U, self.balance(v), 540, 1700, 0.9, 0, 1)

    def v2_liq(self, A, U, t, lt, B, flip):
        snake(A, t, 800, 1450, 0.6, mood="laugh")
        if t >= B["liq"]:
            s, al = pop(t, B["liq"], 0.18)
            put(U, self.stamp, 540, 700, 1.5 - 0.5 * ease_out(clamp((t - B["liq"]) / 0.18)), -6, al, key="stamp")
            self.dollars(A, t, 60, 1020, 300, 1900, red=True, fall=True, alpha=0.7)

    def v2_truth(self, A, U, t, lt, B, flip):
        if flip:
            q = ease_out(clamp((t - B["porer"]) / 0.4))
            box = rr(int(300 + 300 * q), int(300 + 300 * q), 30, (226, 50, 60, 255), outline=INK + (255,), width=10)
            put(U, box, 540, 1400, 1, 0, 1, key=("bx", int(q * 20)))
            return
        if t < B["porer"]:
            snake(A, t, 820, 1500, 0.55, mood="evil")
        else:
            q = clamp((t - B["flip_end"]) / 0.8)
            snake(A, t, 820 + 120 * q, 1500, 0.55 * (1 - 0.4 * q), mood="scared")
            put(U, rr(340, 340, 30, (226, 50, 60, 255), outline=INK + (255,), width=10), 580, 880, 1, 0, 1, key="big")
            put(U, rr(150, 150, 20, (40, 205, 110, 255), outline=INK + (255,), width=8), 900, 1000, 1, 0, clamp(q * 2), key="small")
            d = ImageDraw.Draw(U)
            mtext(d, (580, 880), "BIG", 110, (255, 255, 255))
            if q > 0.2:
                mtext(d, (900, 1120), "SMALL", 60, (255, 255, 255))
                d.line([(430, 730), (730, 1030)], fill=(255, 255, 255, 255), width=20)

    def v2_rule(self, A, U, t, lt, B, flip):
        if t >= B["risk"] - 0.1:
            s, al = pop(t, B["risk"] - 0.1, 0.28)
            put(U, self.risk, 540, 950, s * (1 + 0.015 * math.sin(t * 4)), 0, al, key="risk")

    def v2_shield(self, A, U, t, lt, B, flip):
        crossed = t >= B["lev"] + 0.3
        key = (2, False) if t >= B["lev"] + 0.7 else (100, crossed)
        s, al = pop(t, B["lev"] - 0.1, 0.25) if t >= B["lev"] - 0.1 else (0, 0)
        if al:
            put(U, self.dial[key], 760, 760, s, 4, al, key=("dial",) + key)
        if t >= B["stop"]:
            s2, al2 = pop(t, B["stop"], 0.25)
            bump = 0.12 if B["bounce"] <= t < B["bounce"] + 0.15 else 0
            put(A, self.shd, 560, 1500, (s2 + bump) * 0.85, 0, al2, key=("shd", round(s2 + bump, 2)))
        if t < B["bounce"]:
            q = clamp((t - B["bite"]) / (B["bounce"] - B["bite"]))
            snake(A, t, 1200 - 240 * ease_out(clamp(lt / 1.0)) - 60 * q, 1500, 0.55, mood="evil", lunge=q)
        else:
            q = clamp((t - B["bounce"]) / 1.0)
            snake(A, t, 960 + 500 * ease_out(q), 1500 - 200 * math.sin(q * math.pi), 0.55, mood="scared")

    def v2_next(self, A, U, t, lt, B, flip):
        rev = t >= B["bull"]
        s = pop(t, B["bull"] - 0.05, 0.3)[0] if rev else 1.0
        bull(A, 560, 1150, 1.1 * s, t, sil=0.0 if rev else 1.0)
        if not rev:
            ImageDraw.Draw(U).text((540, 1650), "?", font=font(HEAD, 260), fill=(255, 255, 255, 200), anchor="mm")


def prepass(spec):
    v = V3.__new__(V3); v.R = spec["rafi"]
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
    v = V3(json.load(open(spec_path)))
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
        v = V3(spec)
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



# ---- any-idea upgrades (DAY 2 v2): selective bloom + speed lines
_BLOOM = os.environ.get("BLOOM", "1") == "1"


def speed_lines(U, t, t0, t1, cx, cy, n=22):
    if not (t0 <= t < t1):
        return
    k = 1 - (t - t0) / (t1 - t0)
    d = ImageDraw.Draw(U)
    for i in range(n):
        a = i * 2 * math.pi / n + 0.3 * math.sin(i * 7.1)
        r0 = 330 + 60 * math.sin(i * 3.3 + t * 30)
        r1 = r0 + 260 + 120 * math.sin(i * 1.7)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=(255, 255, 255, int(200 * k)), width=10)


_orig_frame = V3.frame
_orig_hook = V3.v2_hook
_orig_shield = V3.v2_shield


def _hook(self, A, U, t, lt, B, flip):
    _orig_hook(self, A, U, t, lt, B, flip)
    speed_lines(U, t, 0.35, 0.8, 560, 1080)


def _shield(self, A, U, t, lt, B, flip):
    _orig_shield(self, A, U, t, lt, B, flip)
    speed_lines(U, t, B["bite"], B["bounce"] + 0.25, 600, 1350, 18)


def _frame(self, t):
    out = _orig_frame(self, t)
    if not _BLOOM:
        return out
    small = Image.fromarray(out).resize((W // 4, H // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True)
    br = a * np.clip((lum - 170) / 85, 0, 1)
    gl = np.asarray(Image.fromarray(br.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    return np.clip(out.astype(np.float32) + gl * 0.42, 0, 255).astype(np.uint8)


V3.v2_hook = _hook; V3.v2_shield = _shield; V3.frame = _frame


if __name__ == "__main__":
    main()
