"""Code-drawn villains for the batch episodes (DAY 4+), same flat cartoon style as the snake/bull/fox.
Every villain: fn(lay, cx, cy, sc, t, mood="evil"|"laugh"|"sad", sil=0.0). sil>=0.5 draws a black silhouette with glowing eyes.
Each villain also has a theme effect (any-idea word) in fx.py."""
import math
from PIL import Image, ImageDraw, ImageFilter
from fomo3 import INK, font, HEAD, rr, put, mtext

WHITE = (255, 255, 255, 255)


def fr(x):
    return x - math.floor(x)


def lw(sc, k=8):
    return max(2, int(k * sc))


def P(cx, cy, sc, pts):
    return [(cx + x * sc, cy + y * sc) for x, y in pts]


def eyes(d, cx, cy, sc, mood, dx=70, dy=-50, r=36, iris=(20, 20, 30), body=(0, 0, 0), sil=False, glow=(255, 60, 60)):
    for sgn in (-1, 1):
        ex, ey = cx + sgn * dx * sc, cy + dy * sc
        if sil:
            d.polygon([(ex - r * sc, ey - 10 * sc), (ex + r * sc, ey - 10 * sc + sgn * 14 * sc), (ex, ey + 22 * sc)], fill=glow + (255,))
            continue
        if mood == "laugh":
            d.arc((ex - r * sc, ey - r * 0.6 * sc, ex + r * sc, ey + r * 0.9 * sc), 200, 340, fill=INK + (255,), width=lw(sc, 10))
        elif mood == "sad":
            d.arc((ex - r * sc, ey - r * 0.4 * sc, ex + r * sc, ey + r * 0.8 * sc), 20, 160, fill=INK + (255,), width=lw(sc, 9))
            d.line([(ex - sgn * r * sc, ey - r * 1.0 * sc), (ex + sgn * r * 0.9 * sc, ey - r * 1.5 * sc)], fill=INK + (255,), width=lw(sc, 9))
        else:
            d.ellipse((ex - r * sc, ey - r * 0.85 * sc, ex + r * sc, ey + r * 0.85 * sc), fill=WHITE, outline=INK + (255,), width=lw(sc, 5))
            ir = r * 0.45
            d.ellipse((ex - ir * sc + 6 * sc, ey - ir * sc, ex + ir * sc + 6 * sc, ey + ir * sc), fill=iris + (255,))
            d.ellipse((ex + 2 * sc, ey - ir * 0.7 * sc, ex + 12 * sc, ey - ir * 0.2 * sc), fill=WHITE)
            # sly brow
            d.line([(ex - sgn * r * 1.2 * sc, ey - r * 1.35 * sc), (ex + sgn * r * 1.0 * sc, ey - r * 0.75 * sc)], fill=INK + (255,), width=lw(sc, 14))


def mouth(d, cx, cy, sc, mood, w=70, sil=False, teeth=False):
    if sil:
        return
    if mood == "laugh":
        d.chord((cx - w * sc, cy - 30 * sc, cx + w * sc, cy + 60 * sc), 0, 180, fill=(110, 20, 35, 255), outline=INK + (255,), width=lw(sc, 6))
        d.chord((cx - w * 0.5 * sc, cy + 25 * sc, cx + w * 0.5 * sc, cy + 58 * sc), 180, 360, fill=(240, 100, 120, 255))
    elif mood == "sad":
        d.arc((cx - w * 0.7 * sc, cy, cx + w * 0.7 * sc, cy + 60 * sc), 200, 340, fill=INK + (255,), width=lw(sc, 9))
    else:
        d.arc((cx - w * sc, cy - 40 * sc, cx + w * sc, cy + 30 * sc), 20, 150, fill=INK + (255,), width=lw(sc, 10))
        if teeth:
            for k in range(3):
                x = cx - w * 0.5 * sc + k * w * 0.45 * sc
                d.polygon([(x, cy + 18 * sc), (x + 22 * sc, cy + 18 * sc), (x + 11 * sc, cy + 42 * sc)], fill=WHITE)


def col(c, sil):
    return ((18, 12, 18) if sil else c) + (255,)


# ------------------------------------------------------------------ DAY 4 fox (moods)
def fox(lay, cx, cy, sc, t, mood="evil", sil=0.0, sign=True):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    fur = col((255, 140, 30), s); o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 60, -120), (sgn * 190, -300), (sgn * 200, -90)]), fill=fur, outline=o, width=lw(sc))
        if not s:
            d.polygon(P(cx, cy, sc, [(sgn * 95, -130), (sgn * 175, -250), (sgn * 180, -120)]), fill=(255, 220, 200, 255))
    d.polygon(P(cx, cy, sc, [(-230, -120), (230, -120), (110, 90), (0, 180), (-110, 90)]), fill=fur, outline=o, width=lw(sc, 10))
    if not s:
        for sgn in (-1, 1):
            d.polygon(P(cx, cy, sc, [(sgn * 200, -60), (sgn * 30, 40), (0, 180), (sgn * 110, 90)]), fill=(255, 245, 235, 255))
    eyes(d, cx, cy, sc, mood, 85, -35, 34, (30, 20, 10), sil=s, glow=(255, 210, 40))
    if not s:
        d.ellipse((cx - 26 * sc, cy + 150 * sc, cx + 26 * sc, cy + 190 * sc), fill=INK + (255,))
        mouth(d, cx, cy + 80 * sc, sc, mood, 55)
    if sign and not s:
        sg = rr(420, 150, 30, (40, 205, 110, 255), outline=INK + (255,), width=8)
        ImageDraw.Draw(sg).text((210, 78), "SIGNAL", font=font(HEAD, 100), fill=(255, 255, 255), anchor="mm")
        put(lay, sg, cx + 250 * sc, cy + 300 * sc + 10 * math.sin(t * 5), sc * 0.8, -8 + 4 * math.sin(t * 4))


# ------------------------------------------------------------------ DAY 5 monkey
def monkey(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    fur = col((140, 85, 45), s); face = (245, 205, 160, 255); o = INK + (255,)
    for sgn in (-1, 1):  # ears
        ex = cx + sgn * 190 * sc
        d.ellipse((ex - 70 * sc, cy - 90 * sc, ex + 70 * sc, cy + 40 * sc), fill=fur, outline=o, width=lw(sc))
        if not s:
            d.ellipse((ex - 38 * sc, cy - 55 * sc, ex + 38 * sc, cy + 10 * sc), fill=(240, 160, 150, 255))
    d.ellipse((cx - 190 * sc, cy - 190 * sc, cx + 190 * sc, cy + 170 * sc), fill=fur, outline=o, width=lw(sc, 10))
    d.polygon(P(cx, cy, sc, [(-40, -190), (0, -250), (30, -185)]), fill=fur, outline=o)
    if not s:
        d.ellipse((cx - 140 * sc, cy - 120 * sc, cx - 5 * sc, cy + 20 * sc), fill=face)
        d.ellipse((cx + 5 * sc, cy - 120 * sc, cx + 140 * sc, cy + 20 * sc), fill=face)
        d.ellipse((cx - 130 * sc, cy - 20 * sc, cx + 130 * sc, cy + 150 * sc), fill=face, outline=o, width=lw(sc, 6))
        d.ellipse((cx - 30 * sc, cy + 20 * sc, cx - 10 * sc, cy + 40 * sc), fill=INK + (255,))
        d.ellipse((cx + 10 * sc, cy + 20 * sc, cx + 30 * sc, cy + 40 * sc), fill=INK + (255,))
    eyes(d, cx, cy, sc, mood, 62, -55, 34, sil=s, glow=(255, 230, 60))
    mouth(d, cx, cy + 85 * sc, sc, mood, 70, s, teeth=True)
    if not s and mood != "sad":  # hand slamming a BUY/SELL button
        hx = cx - 260 * sc; hy = cy + 150 * sc + 30 * sc * abs(math.sin(t * 9))
        b = rr(180, 90, 30, (40, 205, 110, 255) if int(t * 4.5) % 2 else (226, 62, 62, 255), outline=INK + (255,), width=6)
        ImageDraw.Draw(b).text((90, 47), "BUY" if int(t * 4.5) % 2 else "SELL", font=font(HEAD, 58), fill=(255, 255, 255), anchor="mm")
        put(lay, b, hx, cy + 230 * sc, sc)
        d.ellipse((hx - 45 * sc, hy - 45 * sc, hx + 45 * sc, hy + 45 * sc), fill=fur, outline=o, width=lw(sc, 6))


# ------------------------------------------------------------------ DAY 6 crocodile
def croc(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((70, 160, 70), s); dk = col((40, 110, 50), s); o = INK + (255,)
    op = (0.5 + 0.5 * math.sin(t * 4)) if mood != "sad" else 0.1
    if mood == "laugh":
        op = 0.6 + 0.4 * abs(math.sin(t * 10))
    a = 14 + 26 * op  # jaw open degrees
    # lower jaw (rotated down from hinge at right)
    hx, hy = cx + 170 * sc, cy
    def rot(pts, ang):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        return [(hx + (x * sc - 170 * sc) * ca - (y * sc) * sa, hy + (x * sc - 170 * sc) * sa + (y * sc) * ca) for x, y in pts]
    low = rot([(-330, 0), (170, 0), (170, 60), (-310, 60), (-340, 30)], -a * 0.5)
    up = rot([(-340, 10), (-345, -60), (-250, -95), (170, -115), (170, 10)], a * 0.5)
    hd = [(hx - 40 * sc, hy - 150 * sc), (hx + 150 * sc, hy - 120 * sc), (hx + 160 * sc, hy + 70 * sc), (hx - 40 * sc, hy + 70 * sc)]
    if not s:  # mouth inside
        d.polygon([low[0], low[1], up[4], up[0]], fill=(170, 40, 50, 255))
        for k in range(6):  # teeth
            u = k / 6
            x0 = up[0][0] + (up[4][0] - up[0][0]) * u; y0 = up[0][1] + (up[4][1] - up[0][1]) * u
            d.polygon([(x0, y0), (x0 + 34 * sc, y0), (x0 + 17 * sc, y0 + 34 * sc)], fill=WHITE)
            x1 = low[0][0] + (low[1][0] - low[0][0]) * u; y1 = low[0][1] + (low[1][1] - low[0][1]) * u
            d.polygon([(x1, y1), (x1 + 34 * sc, y1), (x1 + 17 * sc, y1 - 30 * sc)], fill=WHITE)
    d.polygon(low, fill=dk, outline=o, width=lw(sc))
    d.polygon(up, fill=g, outline=o, width=lw(sc))
    d.rounded_rectangle((hx - 40 * sc, hy - 150 * sc, hx + 160 * sc, hy + 70 * sc), int(60 * sc), fill=g, outline=o, width=lw(sc))
    ex, ey = hx + 40 * sc, hy - 150 * sc
    d.ellipse((ex - 70 * sc, ey - 70 * sc, ex + 70 * sc, ey + 40 * sc), fill=g, outline=o, width=lw(sc))
    if s:
        d.polygon([(ex - 40 * sc, ey - 20 * sc), (ex + 40 * sc, ey - 30 * sc), (ex, ey + 10 * sc)], fill=(255, 220, 40, 255))
    else:
        eyes(d, ex, ey + 10 * sc, sc, mood, 0, -10, 40, (30, 30, 10))
        for k in range(4):  # back bumps
            bx = up[2][0] + k * 90 * sc + 40 * sc; by = up[2][1] + (up[3][1] - up[2][1]) * k / 4 + 6 * sc
            d.ellipse((bx - 16 * sc, by - 16 * sc, bx + 16 * sc, by + 16 * sc), fill=dk)
        d.ellipse((up[1][0] + 25 * sc, up[1][1] + 5 * sc, up[1][0] + 55 * sc, up[1][1] + 30 * sc), fill=INK + (255,))
    if mood == "sad" and not s:
        tx, ty = ex + 50 * sc, ey + 30 * sc + 40 * sc * fr(t)
        d.ellipse((tx - 12 * sc, ty - 18 * sc, tx + 12 * sc, ty + 18 * sc), fill=(120, 200, 255, 255))


# ------------------------------------------------------------------ DAY 7 shark
def shark(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((110, 130, 160), s); o = INK + (255,)
    sw = 12 * sc * math.sin(t * 3)
    d.polygon(P(cx, cy + sw, sc, [(-40, -150), (60, -330), (120, -150)]), fill=g, outline=o, width=lw(sc))  # fin
    d.polygon(P(cx, cy + sw, sc, [(300, 0), (420, -120), (400, 0), (420, 110)]), fill=g, outline=o, width=lw(sc))  # tail
    d.ellipse((cx - 330 * sc, cy - 170 * sc + sw, cx + 330 * sc, cy + 150 * sc + sw), fill=g, outline=o, width=lw(sc, 10))
    if not s:
        d.chord((cx - 320 * sc, cy - 40 * sc + sw, cx + 300 * sc, cy + 148 * sc + sw), 0, 180, fill=(240, 245, 250, 255))
        for k in range(3):
            gx = cx + (60 + 34 * k) * sc
            d.arc((gx - 30 * sc, cy - 70 * sc + sw, gx + 30 * sc, cy + 10 * sc + sw), 300, 60, fill=INK + (255,), width=lw(sc, 6))
    eyes(d, cx - 160 * sc, cy + sw, sc, mood, 0, -55, 34, sil=s, glow=(255, 60, 60))
    if not s:  # big toothy grin
        mw = 150 if mood != "sad" else 90
        my = cy + 40 * sc + sw
        if mood == "sad":
            d.arc((cx - 260 * sc, my, cx - 60 * sc, my + 60 * sc), 200, 340, fill=INK + (255,), width=lw(sc, 9))
        else:
            d.chord((cx - 300 * sc, my - 40 * sc, cx - 300 * sc + 2 * mw * sc, my + 60 * sc + (30 if mood == "laugh" else 0) * sc), 0, 180,
                    fill=(150, 30, 45, 255), outline=INK + (255,), width=lw(sc, 6))
            for k in range(7):
                x = cx - 290 * sc + k * 40 * sc
                d.polygon([(x, my + 8 * sc), (x + 30 * sc, my + 8 * sc), (x + 15 * sc, my + 40 * sc)], fill=WHITE)


# ------------------------------------------------------------------ DAY 8 storm cloud
def storm(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((70, 75, 95) if mood != "sad" else (170, 180, 200), s); o = INK + (255,)
    if mood != "sad" and not s and int(t * 3) % 3 == 0:
        bolt = P(cx, cy, sc, [(-20, 120), (60, 120), (10, 230), (80, 230), (-60, 430), (-10, 270), (-70, 270)])
        d.polygon(bolt, fill=(255, 220, 40, 255), outline=o, width=lw(sc, 6))
    for x, y, r in ((-200, 20, 140), (-60, -90, 170), (110, -60, 160), (230, 40, 130), (0, 60, 170)):
        d.ellipse((cx + (x - r) * sc, cy + (y - r) * sc, cx + (x + r) * sc, cy + (y + r) * sc), fill=g, outline=o, width=lw(sc, 9))
    for x, y, r in ((-200, 20, 128), (-60, -90, 158), (110, -60, 148), (230, 40, 118), (0, 60, 158)):
        d.ellipse((cx + (x - r) * sc, cy + (y - r) * sc, cx + (x + r) * sc, cy + (y + r) * sc), fill=g)
    eyes(d, cx, cy + 10 * sc, sc, mood, 80, -20, 38, sil=s, glow=(255, 230, 60))
    mouth(d, cx, cy + 80 * sc, sc, mood, 80, s)
    if not s:
        tag = rr(260, 90, 24, (226, 62, 62, 255), outline=INK + (255,), width=6)
        ImageDraw.Draw(tag).text((130, 47), "NEWS", font=font(HEAD, 64), fill=(255, 255, 255), anchor="mm")
        put(lay, tag, cx + 210 * sc, cy - 220 * sc + 6 * math.sin(t * 6), sc, 10)


# ------------------------------------------------------------------ DAY 9 spider
def spider(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((45, 35, 60), s); o = INK + (255,)
    for sgn in (-1, 1):
        for k in range(4):
            a0 = math.radians(-50 + k * 33) ; wig = 0.15 * math.sin(t * 6 + k + (sgn > 0) * 2)
            kx = cx + sgn * 230 * sc * math.cos(a0 + wig); ky = cy + 200 * sc * math.sin(a0 + wig) - 60 * sc
            fx = cx + sgn * 360 * sc * math.cos(a0 * 0.6 + wig); fy = cy + 260 * sc * math.sin(a0 + 0.6) + 40 * sc
            d.line([(cx, cy), (kx, ky), (fx, fy)], fill=(30, 22, 40, 255), width=lw(sc, 22), joint="curve")
    d.ellipse((cx - 170 * sc, cy - 40 * sc, cx + 170 * sc, cy + 260 * sc), fill=g, outline=o, width=lw(sc, 9))
    if not s:
        d.polygon(P(cx, cy, sc, [(0, 60), (-40, 120), (0, 180), (40, 120)]), fill=(226, 40, 50, 255))
    d.ellipse((cx - 130 * sc, cy - 190 * sc, cx + 130 * sc, cy + 50 * sc), fill=g, outline=o, width=lw(sc, 9))
    if s:
        for ex in (-50, -18, 18, 50):
            d.ellipse((cx + (ex - 10) * sc, cy - 90 * sc, cx + (ex + 10) * sc, cy - 70 * sc), fill=(255, 60, 60, 255))
        return
    eyes(d, cx, cy - 15 * sc, sc, mood, 48, -70, 30, iris=(200, 20, 30))
    for ex in (-90, 90):
        d.ellipse((cx + (ex - 10) * sc, cy - 140 * sc, cx + (ex + 10) * sc, cy - 120 * sc), fill=(255, 60, 60, 255))
    mouth(d, cx, cy - 5 * sc, sc, mood, 45)
    for sgn in (-1, 1):  # fangs
        d.polygon(P(cx, cy, sc, [(sgn * 20, 30), (sgn * 45, 30), (sgn * 32, 70)]), fill=WHITE, outline=o)


# ------------------------------------------------------------------ DAY 10 elephant
def elephant(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((150, 155, 175), s); pk = (240, 175, 185, 255); o = INK + (255,)
    flap = 20 * math.sin(t * 5)
    for sgn in (-1, 1):
        ex = cx + sgn * (240 + flap * 0.5) * sc
        d.ellipse((ex - 150 * sc, cy - 200 * sc, ex + 150 * sc, cy + 150 * sc), fill=g, outline=o, width=lw(sc, 9))
        if not s:
            d.ellipse((ex - 95 * sc, cy - 140 * sc, ex + 95 * sc, cy + 90 * sc), fill=pk)
    d.ellipse((cx - 200 * sc, cy - 210 * sc, cx + 200 * sc, cy + 170 * sc), fill=g, outline=o, width=lw(sc, 10))
    if not s:
        for sgn in (-1, 1):  # tusks
            d.polygon(P(cx, cy, sc, [(sgn * 60, 100), (sgn * 150, 210), (sgn * 120, 230), (sgn * 40, 140)]), fill=(255, 250, 235, 255), outline=o, width=lw(sc, 5))
    sw = 0.3 * math.sin(t * 2.5)  # trunk
    pts = []
    for k in range(9):
        u = k / 8
        pts.append((cx + 120 * sc * math.sin(u * 2.2 + sw) * u, cy + (40 + 300 * u) * sc - 80 * sc * u * u))
    d.line(pts, fill=o, width=lw(sc, 76), joint="curve")
    d.line(pts, fill=g, width=lw(sc, 60), joint="curve")
    eyes(d, cx, cy, sc, mood, 80, -60, 32, sil=s, glow=(255, 60, 60))
    if not s:
        tag = rr(300, 100, 26, (255, 210, 40, 255), outline=INK + (255,), width=6)
        ImageDraw.Draw(tag).text((150, 52), "BIG LOT", font=font(HEAD, 62), fill=INK, anchor="mm")
        put(lay, tag, cx, cy - 250 * sc, sc, -4 + 3 * math.sin(t * 3))


# ------------------------------------------------------------------ DAY 11 wolf (scam broker)
def wolf(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((120, 120, 135), s); lt = (220, 220, 230, 255); o = INK + (255,)
    if not s:  # suit + tie
        d.polygon(P(cx, cy, sc, [(-230, 170), (230, 170), (270, 420), (-270, 420)]), fill=(35, 40, 60, 255), outline=o, width=lw(sc))
        d.polygon(P(cx, cy, sc, [(-70, 170), (70, 170), (0, 260)]), fill=WHITE)
        d.polygon(P(cx, cy, sc, [(-22, 180), (22, 180), (35, 330), (0, 370), (-35, 330)]), fill=(226, 40, 50, 255), outline=o, width=lw(sc, 4))
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 60, -150), (sgn * 170, -330), (sgn * 200, -110)]), fill=g, outline=o, width=lw(sc))
    d.polygon(P(cx, cy, sc, [(-210, -150), (210, -150), (190, 60), (0, 210), (-190, 60)]), fill=g, outline=o, width=lw(sc, 10))
    if not s:
        d.polygon(P(cx, cy, sc, [(-100, 20), (100, 20), (0, 200)]), fill=lt)
        d.ellipse((cx - 28 * sc, cy + 140 * sc, cx + 28 * sc, cy + 185 * sc), fill=INK + (255,))
    eyes(d, cx, cy, sc, mood, 82, -55, 32, iris=(200, 160, 20), sil=s, glow=(255, 220, 40))
    mouth(d, cx, cy + 120 * sc, sc, mood, 60, s, teeth=True)
    if not s:
        tag = rr(330, 96, 24, (255, 210, 40, 255), outline=INK + (255,), width=6)
        ImageDraw.Draw(tag).text((165, 50), "BROKER", font=font(HEAD, 60), fill=INK, anchor="mm")
        put(lay, tag, cx, cy + 470 * sc, sc)


# ------------------------------------------------------------------ DAY 12 octopus
def octopus(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((170, 80, 200), s); o = INK + (255,)
    labels = ["RSI", "MACD", "EMA", "BB", "ADX", "CCI", "SMA", "VWAP"]
    for k in range(8):
        base = math.radians(200 - k * 31)
        pts = []
        for j in range(10):
            u = j / 9
            ang = base + 0.5 * math.sin(t * 3 + k + u * 4) * u  # secondary motion: wave travels to the tip
            r = 130 + 260 * u
            pts.append((cx + r * sc * math.cos(ang) * 1.1, cy + 120 * sc + r * sc * -math.sin(ang) * 0.75 + 60 * sc * u))
        d.line(pts, fill=o, width=lw(sc, 52), joint="curve")
        d.line(pts, fill=g, width=lw(sc, 38), joint="curve")
        if not s and mood != "sad":
            tx, ty = pts[-1]
            put(lay, _lbl(labels[k]), tx, ty, sc * 0.75, 0)
    d.ellipse((cx - 210 * sc, cy - 260 * sc, cx + 210 * sc, cy + 170 * sc), fill=g, outline=o, width=lw(sc, 10))
    eyes(d, cx, cy - 20 * sc, sc, mood, 85, -40, 42, sil=s, glow=(255, 230, 60))
    mouth(d, cx, cy + 70 * sc, sc, mood, 55, s)


_LB = {}


def _lbl(t):
    if t not in _LB:
        im = rr(190, 80, 20, (255, 255, 255, 255), outline=INK + (255,), width=5)
        ImageDraw.Draw(im).text((95, 42), t, font=font(HEAD, 50), fill=INK, anchor="mm")
        _LB[t] = im
    return _LB[t]


# ------------------------------------------------------------------ DAY 13 bat
def bat(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    g = col((80, 50, 110), s); wing = col((55, 35, 80), s); o = INK + (255,)
    fl = 60 * math.sin(t * 8) if mood != "sad" else 10 * math.sin(t * 2)
    cy += 15 * sc * math.sin(t * 8)
    for sgn in (-1, 1):
        pts = [(0, -40), (sgn * 200, -160 - fl), (sgn * 420, -120 - fl * 1.3), (sgn * 380, 30), (sgn * 300, 0), (sgn * 250, 70), (sgn * 170, 20), (sgn * 110, 90), (0, 60)]
        d.polygon(P(cx, cy, sc, pts), fill=wing, outline=o, width=lw(sc))
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 40, -140), (sgn * 130, -310), (sgn * 160, -110)]), fill=g, outline=o, width=lw(sc))
    d.ellipse((cx - 170 * sc, cy - 190 * sc, cx + 170 * sc, cy + 150 * sc), fill=g, outline=o, width=lw(sc, 10))
    eyes(d, cx, cy - 10 * sc, sc, mood, 70, -40, 36, iris=(200, 20, 30), sil=s, glow=(255, 60, 60))
    if not s:
        mouth(d, cx, cy + 60 * sc, sc, mood, 55)
        for sgn in (-1, 1):
            d.polygon(P(cx, cy, sc, [(sgn * 18, 70), (sgn * 42, 70), (sgn * 30, 105)]), fill=WHITE, outline=o)


# ------------------------------------------------------------------ DAY 14 teaser: peacock (screenshot show-off)
def peacock(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    d = ImageDraw.Draw(lay); s = sil >= 0.5
    o = INK + (255,)
    for k in range(11):
        a = math.radians(200 + k * 14 + 2 * math.sin(t * 2 + k))
        x, y = cx + 380 * sc * math.cos(a), cy + 40 * sc + 380 * sc * math.sin(a)
        d.line([(cx, cy + 60 * sc), (x, y)], fill=col((30, 140, 120), s), width=lw(sc, 30))
        d.ellipse((x - 55 * sc, y - 70 * sc, x + 55 * sc, y + 70 * sc), fill=col((40, 170, 130), s), outline=o, width=lw(sc, 5))
        if not s:
            d.ellipse((x - 25 * sc, y - 30 * sc, x + 25 * sc, y + 30 * sc), fill=(30, 60, 200, 255))
    d.ellipse((cx - 110 * sc, cy - 60 * sc, cx + 110 * sc, cy + 220 * sc), fill=col((30, 90, 200), s), outline=o, width=lw(sc, 9))
    d.ellipse((cx - 80 * sc, cy - 230 * sc, cx + 80 * sc, cy - 70 * sc), fill=col((30, 90, 200), s), outline=o, width=lw(sc, 8))
    eyes(d, cx, cy - 150 * sc, sc, mood, 32, 0, 20, sil=s, glow=(255, 230, 60))
    if not s:
        d.polygon(P(cx, cy, sc, [(-15, -130), (15, -130), (0, -95)]), fill=(255, 190, 40, 255), outline=o)


VIL = {"fox": fox, "monkey": monkey, "croc": croc, "shark": shark, "storm": storm, "spider": spider, "elephant": elephant,
       "wolf": wolf, "octopus": octopus, "bat": bat, "peacock": peacock}


# ================================================================== batch 2 (DAY 15-24)
def _body(d, cx, cy, sc, box, fill, o, k=9):
    d.ellipse((cx + box[0] * sc, cy + box[1] * sc, cx + box[2] * sc, cy + box[3] * sc), fill=fill, outline=o, width=lw(sc, k))


def goldfish(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 15 'ভুলোমনা মাছ' (no trading journal: forgets every mistake)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((255, 140, 30), s); fin = col((255, 190, 60), s)
    cy += 14 * sc * math.sin(t * 3)
    w = 40 * math.sin(t * 7)
    d.polygon(P(cx, cy, sc, [(150, 0), (330, -150 - w), (290, 0), (330, 150 + w)]), fill=fin, outline=o, width=lw(sc))
    d.polygon(P(cx, cy, sc, [(-40, -150), (60, -260), (110, -130)]), fill=fin, outline=o, width=lw(sc))
    _body(d, cx, cy, sc, (-230, -170, 210, 170), g, o, 10)
    d.polygon(P(cx, cy, sc, [(10, 60), (90, 150 + w * 0.5), (110, 50)]), fill=fin, outline=o, width=lw(sc, 6))
    eyes(d, cx - 60 * sc, cy - 20 * sc, sc, mood, 55, -20, 40, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, cx - 150 * sc, cy + 60 * sc, sc, mood, 40)
        if mood != "sad":  # forgetting "?" bubble
            d.text((cx - 60 * sc, cy - 260 * sc), "?", font=font(HEAD, max(10, int(120 * sc))), fill=(255, 255, 255), anchor="mm",
                   stroke_width=lw(sc, 6), stroke_fill=INK)


def crab(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 16 'Risk-Reward কাঁকড়া' (risks big to win small; walks sideways)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((225, 60, 50), s)
    cx += 30 * sc * math.sin(t * 4)
    for sgn in (-1, 1):
        for k in range(3):
            a = 0.2 * math.sin(t * 9 + k * 1.3)
            x0, y0 = sgn * (140 + k * 40), 60 + k * 30
            d.line(P(cx, cy, sc, [(x0, y0), (x0 + sgn * 90, y0 + 50 + 40 * a), (x0 + sgn * 120, y0 + 140)]), fill=o, width=lw(sc, 22))
            d.line(P(cx, cy, sc, [(x0, y0), (x0 + sgn * 90, y0 + 50 + 40 * a), (x0 + sgn * 120, y0 + 140)]), fill=g, width=lw(sc, 12))
    # one HUGE claw (risk) and one tiny claw (reward)
    snap = 25 * abs(math.sin(t * 5)) if mood != "sad" else 0
    for sgn, big in ((-1, 1.0), (1, 0.38)):
        bx, by = sgn * (250 + 70 * big), -150 - 60 * big
        d.line(P(cx, cy, sc, [(sgn * 150, -20), (bx, by + 120 * big)]), fill=o, width=lw(sc, 30 * big + 8))
        d.line(P(cx, cy, sc, [(sgn * 150, -20), (bx, by + 120 * big)]), fill=g, width=lw(sc, 30 * big))
        r = 130 * big
        d.pieslice((cx + (bx - r) * sc, cy + (by - r) * sc, cx + (bx + r) * sc, cy + (by + r) * sc), 30 + snap, 330 - snap, fill=g, outline=o, width=lw(sc, 8))
    _body(d, cx, cy, sc, (-200, -110, 200, 140), g, o, 10)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 55, -100), (sgn * 70, -190)]), fill=o, width=lw(sc, 12))
    eyes(d, cx, cy - 200 * sc, sc, mood, 70, 0, 34, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, cx, cy + 30 * sc, sc, mood, 60)


def sheep(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 17 'Copy-trade ভেড়া' (follows the crowd)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    wool = col((245, 245, 240), s); face = col((60, 50, 55), s)
    cy += 10 * sc * abs(math.sin(t * 5))
    for sgn in (-1, 1):
        d.rectangle((cx + sgn * 90 * sc - 18 * sc, cy + 100 * sc, cx + sgn * 90 * sc + 18 * sc, cy + 230 * sc), fill=face, outline=o, width=lw(sc, 5))
    for a in range(0, 360, 36):
        x, y = cx + 170 * sc * math.cos(math.radians(a)), cy + 110 * sc * math.sin(math.radians(a))
        d.ellipse((x - 85 * sc, y - 85 * sc, x + 85 * sc, y + 85 * sc), fill=wool, outline=o, width=lw(sc, 7))
    d.ellipse((cx - 190 * sc, cy - 120 * sc, cx + 190 * sc, cy + 120 * sc), fill=wool)
    hx, hy = cx - 170 * sc, cy - 120 * sc
    for sgn in (-1, 1):
        d.ellipse((hx + sgn * 95 * sc - 45 * sc, hy - 40 * sc, hx + sgn * 95 * sc + 45 * sc, hy + 10 * sc), fill=face, outline=o, width=lw(sc, 5))
    d.ellipse((hx - 85 * sc, hy - 100 * sc, hx + 85 * sc, hy + 110 * sc), fill=face, outline=o, width=lw(sc, 9))
    for k in range(3):
        x = hx - 50 * sc + k * 50 * sc
        d.ellipse((x - 40 * sc, hy - 150 * sc, x + 40 * sc, hy - 70 * sc), fill=wool, outline=o, width=lw(sc, 5))
    eyes(d, hx, hy + 10 * sc, sc, mood, 34, -10, 24, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, hx, hy + 70 * sc, sc, mood, 30)


def cat(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 18 'Timeframe লাফানো বিড়াল' (jumps between timeframes)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((150, 150, 165), s); st = col((100, 100, 115), s)
    tw = 50 * math.sin(t * 3)
    d.line(P(cx, cy, sc, [(160, 150), (290, 60), (300 + tw, -100)]), fill=o, width=lw(sc, 44))
    d.line(P(cx, cy, sc, [(160, 150), (290, 60), (300 + tw, -100)]), fill=g, width=lw(sc, 30))
    _body(d, cx, cy, sc, (-170, -20, 190, 260), g, o, 9)
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 60, -230), (sgn * 175, -360), (sgn * 180, -170)]), fill=g, outline=o, width=lw(sc))
        d.polygon(P(cx, cy, sc, [(sgn * 95, -230), (sgn * 160, -310), (sgn * 160, -205)]), fill=col((240, 160, 170), s))
    _body(d, cx, cy, sc, (-190, -330, 190, 20), g, o, 10)
    for k in range(3):
        d.line(P(cx, cy, sc, [(-40 + k * 40, -330), (-30 + k * 40, -270)]), fill=st, width=lw(sc, 10))
    eyes(d, cx, cy - 170 * sc, sc, mood, 75, 0, 40, iris=(40, 160, 60), sil=s, glow=(120, 255, 80))
    if not s:
        d.polygon(P(cx, cy, sc, [(-18, -110), (18, -110), (0, -88)]), fill=(240, 120, 140, 255), outline=o)
        mouth(d, cx, cy - 60 * sc, sc, mood, 45)
        for sgn in (-1, 1):
            for k in (-1, 1):
                d.line(P(cx, cy, sc, [(sgn * 60, -95 + k * 12), (sgn * 200, -110 + k * 35)]), fill=o, width=lw(sc, 4))


def frog(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 19 'Fake breakout ব্যাঙ' (jumps on every breakout)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((90, 200, 80), s); bel = col((200, 235, 150), s)
    for sgn in (-1, 1):
        d.ellipse((cx + sgn * 210 * sc - 90 * sc, cy + 120 * sc, cx + sgn * 210 * sc + 90 * sc, cy + 230 * sc), fill=g, outline=o, width=lw(sc))
    _body(d, cx, cy, sc, (-230, -150, 230, 210), g, o, 10)
    _body(d, cx, cy, sc, (-150, -20, 150, 200), bel, o, 6)
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 110 * sc, cy - 170 * sc
        d.ellipse((ex - 85 * sc, ey - 85 * sc, ex + 85 * sc, ey + 85 * sc), fill=g, outline=o, width=lw(sc))
    eyes(d, cx, cy - 170 * sc, sc, mood, 110, 0, 52, sil=s, glow=(255, 230, 60))
    if not s:
        if mood == "laugh":
            mouth(d, cx, cy - 40 * sc, sc, mood, 140)
        else:
            d.arc((cx - 160 * sc, cy - 110 * sc, cx + 160 * sc, cy - 10 * sc), 15, 165, fill=o, width=lw(sc, 10))


def robot(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 20 'EA রোবট' (fake 'guaranteed' trading bot)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    m = col((170, 180, 195), s); dk = col((90, 100, 115), s)
    cy += 8 * sc * math.sin(t * 6)
    d.line(P(cx, cy, sc, [(0, -300), (0, -380)]), fill=o, width=lw(sc, 10))
    bl = (255, 60, 60, 255) if fr(t * 2) < 0.5 else (255, 200, 60, 255)
    d.ellipse((cx - 28 * sc, cy - 410 * sc, cx + 28 * sc, cy - 354 * sc), fill=col(bl[:3], s), outline=o, width=lw(sc, 5))
    d.rounded_rectangle((cx - 210 * sc, cy - 300 * sc, cx + 210 * sc, cy - 20 * sc), int(40 * sc), fill=m, outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 170 * sc, cy - 260 * sc, cx + 170 * sc, cy - 70 * sc), int(25 * sc), fill=col((30, 40, 60), s), outline=o, width=lw(sc, 6))
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 75 * sc, cy - 180 * sc
        if s or mood == "evil":
            d.rectangle((ex - 45 * sc, ey - 20 * sc, ex + 45 * sc, ey + 20 * sc), fill=(255, 60, 60, 255) if not s else (255, 60, 60, 255))
        elif mood == "laugh":
            d.arc((ex - 45 * sc, ey - 25 * sc, ex + 45 * sc, ey + 35 * sc), 200, 340, fill=(80, 255, 140, 255), width=lw(sc, 12))
        else:
            d.line([(ex - 40 * sc, ey + 20 * sc), (ex + 40 * sc, ey - 10 * sc)], fill=(120, 150, 255, 255), width=lw(sc, 12))
    if not s:
        for k in range(5):
            d.rectangle((cx - 90 * sc + k * 38 * sc, cy - 120 * sc, cx - 66 * sc + k * 38 * sc, cy - 95 * sc), fill=(80, 255, 140, 255))
    d.rounded_rectangle((cx - 170 * sc, cy - 10 * sc, cx + 170 * sc, cy + 230 * sc), int(30 * sc), fill=dk, outline=o, width=lw(sc, 9))
    if not s:
        put_lbl = _lbl("100%")
        lw_, lh = put_lbl.size
        pl = put_lbl.resize((max(1, int(lw_ * sc * 1.2)), max(1, int(lh * sc * 1.2))))
        lay.alpha_composite(pl, (int(cx - pl.size[0] / 2), int(cy + 70 * sc)))


def rat(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 21 'ধার-দেনা ইঁদুর' (trading with borrowed / rent money)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((130, 115, 110), s); pk = col((240, 160, 170), s)
    tw = 40 * math.sin(t * 4)
    d.line(P(cx, cy, sc, [(170, 150), (300, 120 + tw), (380, 10)]), fill=pk, width=lw(sc, 14))
    _body(d, cx, cy, sc, (-170, -60, 200, 230), g, o, 9)
    for sgn in (-1, 1):
        d.ellipse((cx + sgn * 150 * sc - 95 * sc, cy - 380 * sc, cx + sgn * 150 * sc + 95 * sc, cy - 190 * sc), fill=g, outline=o, width=lw(sc))
        d.ellipse((cx + sgn * 150 * sc - 55 * sc, cy - 340 * sc, cx + sgn * 150 * sc + 55 * sc, cy - 230 * sc), fill=pk)
    d.polygon(P(cx, cy, sc, [(-170, -250), (170, -250), (40, 0), (0, 30), (-40, 0)]), fill=g, outline=o, width=lw(sc, 9))
    d.ellipse((cx - 22 * sc, cy + 5 * sc, cx + 22 * sc, cy + 45 * sc), fill=pk, outline=o, width=lw(sc, 4))
    eyes(d, cx, cy - 150 * sc, sc, mood, 60, 0, 30, sil=s, glow=(255, 60, 60))
    if not s:
        for sgn in (-1, 1):
            d.line(P(cx, cy, sc, [(sgn * 25, 10), (sgn * 170, -20)]), fill=o, width=lw(sc, 4))
        d.polygon(P(cx, cy, sc, [(-15, 40), (15, 40), (0, 80)]), fill=WHITE, outline=o)
        # money bag it is stealing
        bx, by = cx - 250 * sc, cy + 110 * sc
        d.ellipse((bx - 90 * sc, by - 70 * sc, bx + 90 * sc, by + 100 * sc), fill=(200, 160, 90, 255), outline=o, width=lw(sc, 7))
        d.text((bx, by + 20 * sc), "$", font=font(HEAD, max(10, int(100 * sc))), fill=INK, anchor="mm")


def owl(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 22 'রাত জাগা পেঁচা' (trading tired, late at night)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((130, 90, 60), s); bel = col((215, 180, 130), s)
    for sgn in (-1, 1):
        fl = 20 * math.sin(t * 3)
        d.polygon(P(cx, cy, sc, [(sgn * 150, -100), (sgn * (260 + fl), 60), (sgn * 160, 220)]), fill=col((100, 65, 45), s), outline=o, width=lw(sc))
    _body(d, cx, cy, sc, (-190, -260, 190, 250), g, o, 10)
    _body(d, cx, cy, sc, (-120, -40, 120, 230), bel, o, 5)
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 70, -240), (sgn * 170, -340), (sgn * 175, -200)]), fill=g, outline=o, width=lw(sc))
        ex, ey = cx + sgn * 80 * sc, cy - 130 * sc
        d.ellipse((ex - 80 * sc, ey - 80 * sc, ex + 80 * sc, ey + 80 * sc), fill=col((250, 235, 200), s), outline=o, width=lw(sc, 7))
    if s:
        eyes(d, cx, cy - 130 * sc, sc, mood, 80, 0, 48, sil=True, glow=(255, 220, 60))
    else:
        for sgn in (-1, 1):  # sleepy half-closed eyes with bags
            ex, ey = cx + sgn * 80 * sc, cy - 130 * sc
            d.ellipse((ex - 38 * sc, ey - 38 * sc, ex + 38 * sc, ey + 38 * sc), fill=(255, 190, 40, 255), outline=o, width=lw(sc, 5))
            d.ellipse((ex - 16 * sc, ey - 16 * sc, ex + 16 * sc, ey + 16 * sc), fill=INK + (255,))
            lid = 0.55 if mood != "laugh" else 0.25
            d.chord((ex - 42 * sc, ey - 42 * sc, ex + 42 * sc, ey + 42 * sc), 180, 360, fill=g, outline=o, width=lw(sc, 5)) if lid > 0.4 else None
            d.arc((ex - 40 * sc, ey + 30 * sc, ex + 40 * sc, ey + 60 * sc), 20, 160, fill=(90, 60, 120, 255), width=lw(sc, 6))
        d.polygon(P(cx, cy, sc, [(-25, -80), (25, -80), (0, -30)]), fill=(255, 170, 30, 255), outline=o)
        if mood == "laugh":
            mouth(d, cx, cy - 10 * sc, sc, mood, 40)
        d.text((cx + 210 * sc, cy - 330 * sc), "Z", font=font(HEAD, max(10, int((70 + 20 * math.sin(t * 3)) * sc))), fill=(255, 255, 255), anchor="mm",
               stroke_width=lw(sc, 5), stroke_fill=INK)


def lion(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 23 'Ego সিংহ' (overconfidence after a win streak; never admits a mistake)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    mane = col((200, 100, 30), s); g = col((245, 185, 70), s)
    for k in range(14):
        a = math.radians(k * 360 / 14 + 4 * math.sin(t * 2))
        x, y = cx + 220 * sc * math.cos(a), cy - 60 * sc + 220 * sc * math.sin(a)
        d.ellipse((x - 95 * sc, y - 95 * sc, x + 95 * sc, y + 95 * sc), fill=mane, outline=o, width=lw(sc, 7))
    d.ellipse((cx - 250 * sc, cy - 300 * sc, cx + 250 * sc, cy + 180 * sc), fill=mane)
    for sgn in (-1, 1):
        d.ellipse((cx + sgn * 150 * sc - 50 * sc, cy - 290 * sc, cx + sgn * 150 * sc + 50 * sc, cy - 190 * sc), fill=g, outline=o, width=lw(sc, 6))
    _body(d, cx, cy, sc, (-190, -250, 190, 130), g, o, 10)
    _body(d, cx, cy, sc, (-100, -40, 100, 110), col((255, 225, 150), s), o, 5)
    eyes(d, cx, cy - 110 * sc, sc, mood, 75, 0, 34, iris=(120, 70, 10), sil=s, glow=(255, 220, 60))
    if not s:
        d.polygon(P(cx, cy, sc, [(-40, -40), (40, -40), (0, 10)]), fill=(110, 60, 40, 255), outline=o)
        mouth(d, cx, cy + 40 * sc, sc, mood, 60, teeth=True)
        # crown of ego
        d.polygon(P(cx, cy, sc, [(-110, -270), (-110, -380), (-55, -320), (0, -400), (55, -320), (110, -380), (110, -270)]),
                  fill=(255, 210, 40, 255), outline=o, width=lw(sc, 7))


def mosquito(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 24 teaser 'Spread মশা' (hidden costs: spread, commission, swap)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((70, 70, 90), s)
    cy += 20 * sc * math.sin(t * 9)
    fl = 30 * math.sin(t * 40)
    for sgn in (-1, 1):
        x0, x1 = sorted((cx + sgn * 40 * sc, cx + sgn * 230 * sc))
        d.ellipse((x0, cy - (260 + fl) * sc, x1, cy - 60 * sc), fill=(200, 230, 255, 150) if not s else g, outline=o, width=lw(sc, 5))
    for sgn in (-1, 1):
        for k in range(3):
            d.line(P(cx, cy, sc, [(sgn * 30, 20 + k * 30), (sgn * (150 + k * 30), 120 + k * 20), (sgn * (180 + k * 40), 280)]), fill=o, width=lw(sc, 7))
    _body(d, cx, cy, sc, (-70, -60, 70, 220), g, o, 8)
    _body(d, cx, cy, sc, (-110, -210, 110, -20), g, o, 9)
    d.line(P(cx, cy, sc, [(0, -80), (-230, -40)]), fill=o, width=lw(sc, 10))
    eyes(d, cx, cy - 130 * sc, sc, mood, 50, 0, 34, iris=(200, 30, 30), sil=s, glow=(255, 60, 60))


VIL.update({"goldfish": goldfish, "crab": crab, "sheep": sheep, "cat": cat, "frog": frog, "robot": robot, "rat": rat,
            "owl": owl, "lion": lion, "mosquito": mosquito})


# ---------------- batch 3 (DAY 25-30 + series-2 teaser)
def bull(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 25 'রাগী ষাঁড়' (revenge trading: angry after a loss, trades to win it back)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((150, 40, 35), s); horn = col((250, 235, 200), s)
    cy += 6 * sc * math.sin(t * 12)
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 120, -200), (sgn * 300, -330), (sgn * 250, -230), (sgn * 170, -150)]), fill=horn, outline=o, width=lw(sc, 7))
        d.ellipse((cx + sgn * 230 * sc - 60 * sc, cy - 170 * sc, cx + sgn * 230 * sc + 60 * sc, cy - 90 * sc), fill=g, outline=o, width=lw(sc, 6))
    _body(d, cx, cy, sc, (-200, -260, 200, 150), g, o, 10)
    _body(d, cx, cy, sc, (-130, 20, 130, 170), col((230, 150, 140), s), o, 7)
    for sgn in (-1, 1):
        d.ellipse((cx + sgn * 55 * sc - 22 * sc, cy + 75 * sc, cx + sgn * 55 * sc + 22 * sc, cy + 115 * sc), fill=(60, 20, 20, 255) if not s else g)
    eyes(d, cx, cy - 120 * sc, sc, mood, 80, 0, 32, iris=(200, 20, 20), sil=s, glow=(255, 60, 30))
    if not s:
        d.ellipse((cx - 30 * sc, cy + 125 * sc, cx + 30 * sc, cy + 185 * sc), outline=(255, 210, 60, 255), width=lw(sc, 9))  # nose ring
        if mood != "sad":  # angry steam puffs
            for sgn in (-1, 1):
                for k in range(3):
                    ph = (t * 1.8 + k / 3) % 1
                    r = (20 + 50 * ph) * sc; x = cx + sgn * (90 + 160 * ph) * sc; y = cy + (100 - 40 * ph) * sc
                    d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 235, 240, int(200 * (1 - ph))))


def rabbit(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 26 'ভীতু খরগোশ' (fear: closes winners too early, skips good setups)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((235, 235, 240), s); pink = col((250, 170, 190), s)
    cx += 7 * sc * math.sin(t * 47)  # tremble
    for sgn in (-1, 1):
        a = sgn * (12 + 6 * math.sin(t * 5))
        ex = cx + sgn * 70 * sc + math.sin(math.radians(a)) * 120 * sc
        d.ellipse((ex - 55 * sc, cy - 470 * sc, ex + 55 * sc, cy - 170 * sc), fill=g, outline=o, width=lw(sc, 7))
        d.ellipse((ex - 25 * sc, cy - 420 * sc, ex + 25 * sc, cy - 220 * sc), fill=pink)
    _body(d, cx, cy, sc, (-190, -220, 190, 140), g, o, 10)
    eyes(d, cx, cy - 80 * sc, sc, mood, 70, 0, 40, iris=(90, 40, 60), sil=s, glow=(255, 120, 160))
    if not s:
        d.polygon(P(cx, cy, sc, [(-22, 10), (22, 10), (0, 35)]), fill=pink, outline=o)
        mouth(d, cx, cy + 70 * sc, sc, mood, 40)
        d.rectangle((cx - 18 * sc, cy + 60 * sc, cx + 18 * sc, cy + 95 * sc), fill=(255, 255, 255, 255), outline=o, width=lw(sc, 4))
        if mood != "sad":  # sweat drops of fear
            for k in range(2):
                ph = (t * 1.3 + k * 0.5) % 1
                x, y = cx + (150 + 40 * k) * sc, cy - (170 - 120 * ph) * sc
                d.ellipse((x - 16 * sc, y - 22 * sc, x + 16 * sc, y + 22 * sc), fill=(120, 200, 255, int(255 * (1 - ph))), outline=o)


def parrot(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 27 'Tips টিয়া' (blindly following free tips and rumours)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((40, 180, 70), s); bk = col((255, 160, 30), s); w = col((230, 50, 50), s)
    cy += 10 * sc * math.sin(t * 6)
    fl = 25 * math.sin(t * 10)
    d.polygon(P(cx, cy, sc, [(-40, 120), (-120, 380), (10, 370), (60, 130)]), fill=w, outline=o, width=lw(sc, 7))
    for sgn in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sgn * 120, -60), (sgn * (300 + fl), -120 - fl), (sgn * 250, 120), (sgn * 120, 120)]), fill=w, outline=o, width=lw(sc, 7))
    _body(d, cx, cy, sc, (-160, -150, 160, 200), g, o, 10)
    _body(d, cx, cy, sc, (-150, -330, 150, -40), g, o, 10)
    eyes(d, cx, cy - 210 * sc, sc, mood, 60, 0, 32, sil=s, glow=(255, 230, 60))
    d.polygon(P(cx, cy, sc, [(-50, -150), (50, -150), (20, -40), (0, -60)]), fill=bk, outline=o, width=lw(sc, 6))
    if not s and mood != "sad":  # 'BUY!' rumour bubble
        ph = (t * 1.2) % 1
        if ph < 0.6:
            f = font(HEAD, max(10, int(70 * sc)))
            d.text((cx + 230 * sc, cy - 360 * sc), "BUY!", font=f, fill=(255, 255, 255), anchor="mm", stroke_width=lw(sc, 6), stroke_fill=INK)


def chameleon(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 28 'Strategy গিরগিটি' (switches strategy every few trades; never tests one)."""
    import colorsys
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    r_, g_, b_ = colorsys.hsv_to_rgb((t * 0.25) % 1, 0.65, 0.85)
    g = col((int(r_ * 255), int(g_ * 255), int(b_ * 255)), s)
    cy += 8 * sc * math.sin(t * 3)
    # curled tail: a thick spiral ring behind the body
    d.ellipse((cx + 150 * sc, cy - 40 * sc, cx + 330 * sc, cy + 140 * sc), outline=o, width=lw(sc, 44))
    d.ellipse((cx + 150 * sc, cy - 40 * sc, cx + 330 * sc, cy + 140 * sc), outline=g, width=lw(sc, 30))
    d.ellipse((cx + 210 * sc, cy + 20 * sc, cx + 270 * sc, cy + 80 * sc), fill=g, outline=o, width=lw(sc, 5))
    _body(d, cx, cy, sc, (-230, -150, 200, 140), g, o, 10)
    d.polygon(P(cx, cy, sc, [(-230, -40), (-330, -180), (-120, -190)]), fill=g, outline=o, width=lw(sc, 8))  # head crest
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 90, 120), (sgn * 120, 230)]), fill=o, width=lw(sc, 16))
    # big turret eye
    d.ellipse((cx - 200 * sc, cy - 150 * sc, cx - 60 * sc, cy - 10 * sc), fill=g, outline=o, width=lw(sc, 7))
    eyes(d, cx - 130 * sc, cy - 80 * sc, sc, mood, 0, 0, 40, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, cx - 220 * sc, cy + 60 * sc, sc, mood, 50)


def turtle(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 29 'আশার কচ্ছপ' (holds a losing trade forever, hoping it comes back)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = col((120, 190, 90), s); sh = col((130, 85, 45), s)
    hx = -260 + 20 * math.sin(t * 1.2)  # slow head bob
    d.ellipse((cx + (hx - 110) * sc, cy - 170 * sc, cx + (hx + 90) * sc, cy + 10 * sc), fill=g, outline=o, width=lw(sc, 8))
    for sgn in (-1, 1):
        d.ellipse((cx + sgn * 170 * sc - 60 * sc, cy + 60 * sc, cx + sgn * 170 * sc + 60 * sc, cy + 170 * sc), fill=g, outline=o, width=lw(sc, 7))
    d.chord((cx - 250 * sc, cy - 260 * sc, cx + 250 * sc, cy + 220 * sc), 180, 360, fill=sh, outline=o, width=lw(sc, 10))
    d.rectangle((cx - 250 * sc, cy - 20 * sc, cx + 250 * sc, cy + 80 * sc), fill=col((230, 210, 140), s), outline=o, width=lw(sc, 8))
    for k in (-1, 0, 1):
        x = cx + k * 140 * sc
        d.polygon(P(x, cy, sc, [(-55, -150), (55, -150), (80, -70), (-80, -70)]), fill=col((165, 115, 60), s), outline=o, width=lw(sc, 5))
    eyes(d, cx + (hx - 10) * sc, cy - 90 * sc, sc, mood, 40, 0, 26, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, cx + (hx - 10) * sc, cy - 30 * sc, sc, mood, 40)
        if mood != "sad":  # 'hope' sign on the shell
            d.text((cx, cy + 30 * sc), "HOPE", font=font(HEAD, max(10, int(60 * sc))), fill=(120, 60, 20), anchor="mm")


def shadow(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """DAY 30 final boss 'নিজের মনের ছায়া' (your own undisciplined mind)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = (90, 40, 140, 255)
    g = (30, 20, 50, 235)
    cy += 10 * sc * math.sin(t * 2)
    w = 20 * math.sin(t * 4)
    d.polygon(P(cx, cy, sc, [(-220, 260), (-160 + w, -40), (160 - w, -40), (220, 260), (120, 200), (60, 270), (0, 200), (-60, 270), (-120, 200)]),
              fill=g, outline=o, width=lw(sc, 8))
    d.ellipse((cx - 160 * sc, cy - 360 * sc, cx + 160 * sc, cy - 20 * sc), fill=g, outline=o, width=lw(sc, 8))
    # messy hair like Rafi's
    d.polygon(P(cx, cy, sc, [(-160, -230), (-120, -380), (-40, -330), (20, -400), (80, -330), (160, -360), (160, -220)]), fill=g, outline=o, width=lw(sc, 6))
    eyes(d, cx, cy - 190 * sc, sc, "evil" if mood != "sad" else "sad", 60, 0, 30, body=(0, 0, 0), sil=True, glow=(255, 40, 80))
    if mood != "sad" and not s:
        mouth(d, cx, cy - 90 * sc, sc, "evil", 70, sil=True)


def detective(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """Series-2 teaser 'Chart গোয়েন্দা' (a friendly detective who reads chart clues)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    coat = col((170, 120, 60), s); skin = col((245, 200, 160), s)
    cy += 8 * sc * math.sin(t * 2.5)
    d.polygon(P(cx, cy, sc, [(-170, 300), (-130, 0), (130, 0), (170, 300)]), fill=coat, outline=o, width=lw(sc, 8))
    _body(d, cx, cy, sc, (-130, -290, 130, -30), skin, o, 9)
    d.rectangle((cx - 190 * sc, cy - 290 * sc, cx + 190 * sc, cy - 250 * sc), fill=coat, outline=o, width=lw(sc, 7))
    d.chord((cx - 120 * sc, cy - 400 * sc, cx + 120 * sc, cy - 180 * sc), 180, 360, fill=coat, outline=o, width=lw(sc, 7))
    eyes(d, cx, cy - 170 * sc, sc, "happy" if mood != "evil" else "evil", 50, 0, 24, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, cx, cy - 100 * sc, sc, "happy", 45)
        # magnifying glass
        mx, my = cx + 200 * sc, cy - 40 * sc
        d.line((mx - 40 * sc, my + 40 * sc, mx - 130 * sc, my + 150 * sc), fill=(90, 50, 20, 255), width=lw(sc, 22))
        d.ellipse((mx - 70 * sc, my - 70 * sc, mx + 70 * sc, my + 70 * sc), fill=(200, 235, 255, 140), outline=o, width=lw(sc, 12))


VIL.update({"bull": bull, "rabbit": rabbit, "parrot": parrot, "chameleon": chameleon, "turtle": turtle, "shadow": shadow, "detective": detective})


# ================================================================== SERIES 2: "Chart গোয়েন্দা" (candle gang)
GRN = (40, 190, 110); RD = (230, 70, 70)


def _face(d, cx, cy, sc, mood, s, glow=(255, 60, 60), w=46, r=26, dx=52):
    eyes(d, cx, cy, sc, mood, dx, 0, r, sil=s, glow=glow)
    if not s:
        mouth(d, cx, cy + 70 * sc, sc, mood, w)


def _limbs(d, cx, cy, sc, t, o, hw, y0, y1, s):
    a = 25 * math.sin(t * 5)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * hw, y0), (sgn * (hw + 90), y0 - 60 - sgn * a)]), fill=o, width=lw(sc, 12))
        d.line(P(cx, cy, sc, [(sgn * 50, y1), (sgn * 70, y1 + 90)]), fill=o, width=lw(sc, 12))
        d.line(P(cx, cy, sc, [(sgn * 70, y1 + 90), (sgn * 110, y1 + 90)]), fill=o, width=lw(sc, 12))


def _candle(lay, cx, cy, sc, t, mood, sil, c, top, bot, bh=300, bw=240):
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    d.line(P(cx, cy, sc, [(0, -bh / 2 - top), (0, bh / 2 + bot)]), fill=o, width=lw(sc, 16))
    _limbs(d, cx, cy, sc, t, o, bw / 2, -bh / 6, bh / 2 + bot - 40 if bot > 60 else bh / 2, s)
    d.rounded_rectangle((cx - bw / 2 * sc, cy - bh / 2 * sc, cx + bw / 2 * sc, cy + bh / 2 * sc), int(26 * sc), fill=col(c, s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - bh * 0.12 * sc, sc, mood, s)
    return d, cy


def wick(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 1 'লম্বা Wick দানব' (long upper wick = sellers pushed price down)."""
    w = 30 * math.sin(t * 2)
    d, cy2 = _candle(lay, cx, cy, sc, t, mood, sil, GRN, 330 + w, 40)
    if sil < 0.5:
        y = cy2 - (150 + 330 + w) * sc
        d.polygon([(cx, y), (cx + 70 * sc, y + 25 * sc), (cx, y + 50 * sc)], fill=(230, 70, 70, 255), outline=INK + (255,))


def doji(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 2 'দ্বিধার Doji' (doji = indecision, wait for confirmation)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    d.line(P(cx, cy, sc, [(0, -330), (0, 330)]), fill=o, width=lw(sc, 16))
    _limbs(d, cx, cy, sc, t, o, 170, -20, 230, s)
    d.rounded_rectangle((cx - 230 * sc, cy - 22 * sc, cx + 230 * sc, cy + 22 * sc), int(12 * sc), fill=col((150, 150, 165), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx - 140 * sc, cy - 300 * sc, cx + 140 * sc, cy - 40 * sc), fill=col((185, 185, 200), s), outline=o, width=lw(sc, 9))
    lk = 1 if fr(t * 0.8) < 0.5 else -1  # eyes look left / right: can't decide
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 50 * sc, cy - 190 * sc
        if s:
            d.ellipse((ex - 18 * sc, ey - 12 * sc, ex + 18 * sc, ey + 12 * sc), fill=(255, 230, 60, 255)); continue
        d.ellipse((ex - 30 * sc, ey - 26 * sc, ex + 30 * sc, ey + 26 * sc), fill=WHITE, outline=o, width=lw(sc, 5))
        d.ellipse((ex + lk * 14 * sc - 12 * sc, ey - 12 * sc, ex + lk * 14 * sc + 12 * sc, ey + 12 * sc), fill=INK + (255,))
    if not s:
        d.line(P(cx, cy, sc, [(-45, -105), (-15, -115), (15, -100), (45, -110)]), fill=o, width=lw(sc, 8))
        d.text((cx + 150 * sc, cy - 330 * sc), "?", font=font(HEAD, max(8, int(120 * sc))), fill=(255, 230, 60, 255), stroke_width=lw(sc, 5), stroke_fill=o)


def engulf(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 3 'গিলে-খাওয়া Candle' (bearish engulfing)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    if not s:  # the small green candle about to be swallowed
        gx = cx - 230 * sc; gy = cy + 60 * sc
        d.line([(gx, gy - 130 * sc), (gx, gy + 130 * sc)], fill=o, width=lw(sc, 10))
        d.rounded_rectangle((gx - 50 * sc, gy - 90 * sc, gx + 50 * sc, gy + 90 * sc), int(14 * sc), fill=GRN + (255,), outline=o, width=lw(sc, 7))
    d.line(P(cx, cy, sc, [(0, -300), (0, 320)]), fill=o, width=lw(sc, 18))
    _limbs(d, cx, cy, sc, t, o, 170, -60, 260, s)
    d.rounded_rectangle((cx - 170 * sc, cy - 250 * sc, cx + 170 * sc, cy + 260 * sc), int(30 * sc), fill=col(RD, s), outline=o, width=lw(sc, 11))
    eyes(d, cx, cy - 150 * sc, sc, mood, 60, 0, 30, sil=s, glow=(255, 220, 60))
    if not s:
        m = 40 + 40 * abs(math.sin(t * 3)) if mood != "sad" else 10
        d.chord((cx - 130 * sc, cy - 40 * sc - m * sc / 2, cx + 130 * sc, cy + 120 * sc + m * sc), 0, 180, fill=(90, 15, 25, 255), outline=o, width=lw(sc, 7))
        for k in range(4):
            x = cx - 100 * sc + k * 60 * sc
            d.polygon([(x, cy + 40 * sc), (x + 40 * sc, cy + 40 * sc), (x + 20 * sc, cy + 80 * sc)], fill=WHITE)


def floor(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 4 'ভাঙা Support' (a broken support floor that turns into resistance)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 240, -20, 90, s)
    for sgn in (-1, 1):  # two halves split by a crack
        g = 14 * sc * (1 + math.sin(t * 4)) / 2
        pts = [(0, -110), (-30, -60), (20, -10), (-25, 40), (10, 100)]
        if sgn < 0:
            poly = [(cx - 260 * sc - g, cy - 110 * sc), *[(cx + x * sc - g, cy + y * sc) for x, y in pts], (cx - 260 * sc - g, cy + 100 * sc)]
        else:
            poly = [(cx + 260 * sc + g, cy - 110 * sc), *[(cx + x * sc + g, cy + y * sc) for x, y in pts], (cx + 260 * sc + g, cy + 100 * sc)]
        d.polygon(poly, fill=col((150, 140, 130), s), outline=o, width=lw(sc, 9))
    _face(d, cx, cy - 30 * sc, sc, mood, s, dx=120)
    if not s:
        d.text((cx, cy + 160 * sc), "SUPPORT", font=font(HEAD, max(8, int(70 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def wall(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 5 'Resistance দেয়াল' (buying right under resistance)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy, sc, t, o, 210, -60, 210, s)
    d.rectangle((cx - 210 * sc, cy - 230 * sc, cx + 210 * sc, cy + 210 * sc), fill=col((190, 80, 60), s), outline=o, width=lw(sc, 10))
    if not s:
        for r in range(1, 6):
            y = cy - 230 * sc + r * 73 * sc
            d.line([(cx - 210 * sc, y), (cx + 210 * sc, y)], fill=(120, 40, 30, 255), width=lw(sc, 5))
        for r in range(6):
            off = 0 if r % 2 else 70
            for k in range(4):
                x = cx - 210 * sc + (off + k * 140) * sc
                if cx - 205 * sc < x < cx + 205 * sc:
                    d.line([(x, cy - 230 * sc + r * 73 * sc), (x, cy - 230 * sc + (r + 1) * 73 * sc)], fill=(120, 40, 30, 255), width=lw(sc, 5))
        d.rectangle((cx - 150 * sc, cy - 150 * sc, cx + 150 * sc, cy + 40 * sc), fill=(205, 100, 80, 255))
    _face(d, cx, cy - 90 * sc, sc, mood, s, glow=(255, 200, 60))
    if not s:
        d.text((cx, cy - 290 * sc), "RESISTANCE", font=font(HEAD, max(8, int(64 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def balloon(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 6 'ফাঁপা ফানুস' (a price rise with no volume)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 18 * sc * math.sin(t * 2)
    d.line([(cx, cy + 160 * sc), (cx + 30 * sc * math.sin(t * 3), cy + 330 * sc)], fill=o, width=lw(sc, 6))
    d.ellipse((cx - 190 * sc, cy - 260 * sc, cx + 190 * sc, cy + 160 * sc), fill=col(GRN, s), outline=o, width=lw(sc, 10))
    d.polygon([(cx - 25 * sc, cy + 175 * sc), (cx + 25 * sc, cy + 175 * sc), (cx, cy + 150 * sc)], fill=col(GRN, s), outline=o)
    if not s:
        d.ellipse((cx - 130 * sc, cy - 210 * sc, cx - 60 * sc, cy - 120 * sc), fill=(190, 255, 220, 200))
        for k, h in enumerate((30, 18, 10, 6)):  # tiny volume bars
            x = cx - 110 * sc + k * 70 * sc
            d.rectangle((x, cy + 400 * sc - h * sc, x + 45 * sc, cy + 400 * sc), fill=(120, 140, 170, 255), outline=o, width=lw(sc, 3))
    _face(d, cx, cy - 70 * sc, sc, mood, s)


def ruler(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 7 'বাঁকা Trendline' (forcing a trendline that the chart does not respect)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    b = 40 * math.sin(t * 2.2)
    _limbs(d, cx, cy, sc, t, o, 90, -40, 260, s)
    pts = [(-90, -300), (90, -300 + b * 0.3), (90 + b, 260), (-90 + b, 260)]
    d.polygon(P(cx, cy, sc, pts), fill=col((250, 210, 60), s), outline=o, width=lw(sc, 9))
    if not s:
        for k in range(9):
            y = -270 + k * 60
            x0 = 90 + b * (y + 300) / 560
            d.line(P(cx, cy, sc, [(x0 - (40 if k % 2 else 22), y), (x0, y)]), fill=o, width=lw(sc, 5))
    _face(d, cx - 10 * sc, cy - 150 * sc, sc, mood, s, w=34, r=22, dx=36)


def thermo(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 8 'RSI থার্মোমিটার' (overbought is not a sell signal by itself)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 110, -40, 260, s)
    d.rounded_rectangle((cx - 110 * sc, cy - 330 * sc, cx + 110 * sc, cy + 200 * sc), int(100 * sc), fill=col((240, 240, 250), s), outline=o, width=lw(sc, 10))
    d.ellipse((cx - 150 * sc, cy + 120 * sc, cx + 150 * sc, cy + 400 * sc), fill=col(RD, s), outline=o, width=lw(sc, 10))
    lv = 0.82 + 0.06 * math.sin(t * 3)
    top = cy + 200 * sc - lv * 500 * sc
    d.rounded_rectangle((cx - 45 * sc, top, cx + 45 * sc, cy + 220 * sc), int(40 * sc), fill=col(RD, s))
    if not s:
        d.text((cx + 120 * sc, cy - 260 * sc), "80", font=font(HEAD, max(8, int(80 * sc))), fill=(255, 230, 60, 255), stroke_width=lw(sc, 5), stroke_fill=o)
        d.text((cx, cy + 260 * sc), "RSI", font=font(HEAD, max(8, int(70 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy - 210 * sc, sc, mood, s, w=34, r=22, dx=40)


def gap(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 9 'Gap ভূত' (chasing a price gap that later fills)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 14 * sc * math.sin(t * 2)
    w = 20 * math.sin(t * 4)
    body = col((235, 235, 250), s)
    g = 50 * sc * (0.6 + 0.4 * math.sin(t * 3))  # the gap between the two halves
    d.chord((cx - 190 * sc, cy - 330 * sc - g, cx + 190 * sc, cy + 50 * sc - g), 180, 360, fill=body, outline=o, width=lw(sc, 9))
    d.rectangle((cx - 190 * sc, cy - 140 * sc - g, cx + 190 * sc, cy - 60 * sc - g), fill=body)
    d.line([(cx - 190 * sc, cy - 140 * sc - g), (cx - 190 * sc, cy - 60 * sc - g)], fill=o, width=lw(sc, 9))
    d.line([(cx + 190 * sc, cy - 140 * sc - g), (cx + 190 * sc, cy - 60 * sc - g)], fill=o, width=lw(sc, 9))
    d.line([(cx - 190 * sc, cy - 60 * sc - g), (cx + 190 * sc, cy - 60 * sc - g)], fill=o, width=lw(sc, 7))
    d.polygon(P(cx, cy, sc, [(-190, -10), (190, -10), (190 - w, 220), (100, 170), (0, 230), (-100, 170), (-190 + w, 220)]), fill=body, outline=o, width=lw(sc, 9))
    _face(d, cx, cy - 210 * sc - g, sc, mood, s, glow=(120, 200, 255))
    if not s:
        d.text((cx, cy - 35 * sc - g / 2), "GAP", font=font(HEAD, max(8, int(54 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=WHITE)


def newsbomb(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 10 'News বোমা Candle' (trading the first spike after news)."""
    d, cy2 = _candle(lay, cx, cy, sc, t, mood, sil, (250, 170, 40), 120, 120, 320, 250)
    s = sil >= 0.5; o = INK + (255,)
    if not s:  # newspaper hat
        hy = cy2 - 160 * sc
        d.polygon([(cx - 150 * sc, hy), (cx + 150 * sc, hy), (cx, hy - 150 * sc)], fill=(245, 245, 240, 255), outline=o, width=lw(sc, 6))
        for k in range(3):
            d.line([(cx - (100 - k * 25) * sc, hy - (25 + k * 35) * sc), (cx + (100 - k * 25) * sc, hy - (25 + k * 35) * sc)], fill=(120, 120, 120, 255), width=lw(sc, 4))
        if fr(t * 1.5) < 0.5:
            bx, by = cx + 190 * sc, cy2 - 260 * sc
            d.polygon([(bx, by), (bx + 60 * sc, by + 90 * sc), (bx + 25 * sc, by + 95 * sc), (bx + 70 * sc, by + 190 * sc), (bx - 10 * sc, by + 80 * sc), (bx + 25 * sc, by + 75 * sc)],
                      fill=(255, 230, 60, 255), outline=o)


VIL.update({"wick": wick, "doji": doji, "engulf": engulf, "floor": floor, "wall": wall, "balloon": balloon, "ruler": ruler,
            "thermo": thermo, "gap": gap, "newsbomb": newsbomb})


# ================================================================== SERIES 2 CASE 11-20
def hunter(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 11 'Stop শিকারি' (stop hunt just past obvious levels)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 150, -40, 220, s)
    d.ellipse((cx - 160 * sc, cy - 300 * sc, cx + 160 * sc, cy + 230 * sc), fill=col((70, 90, 70), s), outline=o, width=lw(sc, 10))
    d.rectangle((cx - 200 * sc, cy - 300 * sc, cx + 200 * sc, cy - 250 * sc), fill=col((50, 60, 45), s), outline=o, width=lw(sc, 6))
    d.chord((cx - 130 * sc, cy - 420 * sc, cx + 130 * sc, cy - 200 * sc), 180, 360, fill=col((50, 60, 45), s), outline=o, width=lw(sc, 6))
    _face(d, cx, cy - 160 * sc, sc, mood, s)
    if not s:  # fishing hook on a line
        hx, hy = cx + 260 * sc, cy - 150 * sc + 30 * sc * math.sin(t * 3)
        d.line([(cx + 120 * sc, cy - 380 * sc), (cx + 260 * sc, cy - 420 * sc), (hx, hy)], fill=o, width=lw(sc, 5))
        d.arc((hx - 50 * sc, hy, hx + 30 * sc, hy + 90 * sc), 0, 200, fill=(200, 200, 210, 255), width=lw(sc, 12))
        d.text((hx, hy + 120 * sc), "STOP", font=font(HEAD, max(8, int(50 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)


def masnake(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 12 'ধীর MA সাপ' (moving averages lag the price)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    c = col((90, 160, 230), s)
    pts = [(cx + (-300 + k * 30) * sc, cy + (150 + 60 * math.sin(k * 0.6 + t * 2)) * sc) for k in range(18)]
    d.line(pts, fill=o, width=lw(sc, 70)); d.line(pts, fill=c, width=lw(sc, 52))
    hx, hy = pts[-1][0] + 20 * sc, pts[-1][1] - 140 * sc
    d.line([pts[-1], (hx, hy + 60 * sc)], fill=o, width=lw(sc, 70)); d.line([pts[-1], (hx, hy + 60 * sc)], fill=c, width=lw(sc, 52))
    d.ellipse((hx - 120 * sc, hy - 110 * sc, hx + 120 * sc, hy + 90 * sc), fill=c, outline=o, width=lw(sc, 9))
    _face(d, hx, hy - 20 * sc, sc, mood, s, w=40, r=24, dx=45)
    if not s:
        d.text((cx - 120 * sc, cy + 20 * sc), "MA", font=font(HEAD, max(8, int(70 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)
        d.text((hx + 130 * sc, hy - 160 * sc), "z", font=font(HEAD, max(8, int(70 * sc))), fill=WHITE, stroke_width=lw(sc, 4), stroke_fill=o)


def cage(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 13 'Range খাঁচা' (sideways range, trading in the middle)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 210, -40, 220, s)
    d.rounded_rectangle((cx - 210 * sc, cy - 280 * sc, cx + 210 * sc, cy + 220 * sc), int(30 * sc), fill=col((200, 170, 90), s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - 60 * sc, sc, mood, s)
    if not s:
        for k in range(-2, 3):
            d.line([(cx + k * 85 * sc, cy - 280 * sc), (cx + k * 85 * sc, cy + 220 * sc)], fill=(90, 70, 30, 255), width=lw(sc, 9))
        for y in (-280, 220):
            d.line([(cx - 250 * sc, cy + y * sc), (cx + 250 * sc, cy + y * sc)], fill=(230, 70, 70, 255), width=lw(sc, 12))


def rock(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 14 'ভারী Lot পাথর' (lot size not matched to the stop distance)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 4 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 230, -20, 180, s)
    d.polygon(P(cx, cy, sc, [(-240, 180), (-260, -60), (-150, -250), (60, -290), (230, -170), (260, 60), (200, 200)]), fill=col((130, 130, 140), s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - 80 * sc, sc, mood, s)
    if not s:
        d.text((cx, cy + 110 * sc), "10 LOT", font=font(HEAD, max(8, int(64 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def moon(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 15 'ঘুমন্ত Session চাঁদ' (quiet session, breakouts fail)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 12 * sc * math.sin(t * 1.5)
    c = col((245, 225, 130), s)
    tmp = Image.new("RGBA", lay.size, (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
    td.ellipse((cx - 220 * sc, cy - 280 * sc, cx + 220 * sc, cy + 160 * sc), fill=c, outline=o, width=lw(sc, 10))
    td.ellipse((cx + 30 * sc, cy - 310 * sc, cx + 330 * sc, cy - 10 * sc), fill=o)
    td.ellipse((cx + 30 * sc + lw(sc, 10), cy - 310 * sc + lw(sc, 10), cx + 330 * sc - lw(sc, 10), cy - 10 * sc - lw(sc, 10)), fill=(0, 0, 0, 0))
    m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse((cx - 220 * sc, cy - 280 * sc, cx + 220 * sc, cy + 160 * sc), fill=255)
    tmp.putalpha(Image.composite(tmp.getchannel("A"), Image.new("L", lay.size, 0), m))
    lay.alpha_composite(tmp)
    _face(d, cx - 80 * sc, cy - 50 * sc, sc, "sad" if mood == "evil" else mood, s, w=34, r=24, dx=45)
    if not s:
        for k in range(3):
            z = fr(t * 0.5 + k / 3)
            d.text((cx + 120 * sc + z * 120 * sc, cy - 220 * sc - z * 160 * sc), "z", font=font(HEAD, max(8, int((50 + 30 * k) * sc))), fill=WHITE, stroke_width=lw(sc, 4), stroke_fill=o)


def thief(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 16 'Retest চোর' (entering a breakout without waiting for the retest)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 4)
    _limbs(d, cx, cy, sc, t, o, 150, -40, 220, s)
    d.ellipse((cx - 160 * sc, cy - 300 * sc, cx + 160 * sc, cy + 230 * sc), fill=col((60, 60, 75), s), outline=o, width=lw(sc, 10))
    if not s:
        for k in range(4):
            y = cy + (-20 + k * 60) * sc
            d.line([(cx - 150 * sc, y), (cx + 150 * sc, y)], fill=WHITE, width=lw(sc, 14))
    d.rectangle((cx - 165 * sc, cy - 210 * sc, cx + 165 * sc, cy - 130 * sc), fill=(20, 20, 25, 255), outline=o, width=lw(sc, 5))
    eyes(d, cx, cy - 170 * sc, sc, mood, 60, 0, 24, sil=s, glow=(255, 230, 60))
    if not s:
        mouth(d, cx, cy - 90 * sc, sc, mood, 40)
        bx, by = cx + 220 * sc, cy + 40 * sc
        d.ellipse((bx - 70 * sc, by - 60 * sc, bx + 70 * sc, by + 80 * sc), fill=(200, 170, 110, 255), outline=o, width=lw(sc, 6))
        d.text((bx, by + 10 * sc), "$", font=font(HEAD, max(8, int(70 * sc))), fill=INK, anchor="mm")


def wizard(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 17 'Fibonacci জাদুকর' (treating Fib levels as magic)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.5)
    robe = col((110, 60, 170), s)
    d.polygon(P(cx, cy, sc, [(-190, 280), (-110, -60), (110, -60), (190, 280)]), fill=robe, outline=o, width=lw(sc, 9))
    _body(d, cx, cy, sc, (-110, -260, 110, -40), col((245, 205, 170), s), o, 8)
    d.polygon(P(cx, cy, sc, [(-160, -230), (160, -230), (30, -520)]), fill=robe, outline=o, width=lw(sc, 8))
    _face(d, cx, cy - 170 * sc, sc, mood, s, w=34, r=22, dx=40)
    if not s:
        d.polygon(P(cx, cy, sc, [(-80, -60), (80, -60), (0, 120)]), fill=(240, 240, 245, 255), outline=o, width=lw(sc, 5))
        wx, wy = cx + 230 * sc, cy - 120 * sc
        d.line([(cx + 120 * sc, cy + 40 * sc), (wx, wy)], fill=(90, 50, 20, 255), width=lw(sc, 12))
        a = t * 3
        for k in range(30):  # golden spiral sparkle
            r = (6 + k * 3.2) * sc; ang = a + k * 0.5
            d.ellipse((wx + r * math.cos(ang) - 5 * sc, wy + r * math.sin(ang) - 5 * sc, wx + r * math.cos(ang) + 5 * sc, wy + r * math.sin(ang) + 5 * sc), fill=(255, 220, 60, 255))
        d.text((cx, cy + 200 * sc), "0.618", font=font(HEAD, max(8, int(56 * sc))), fill=(255, 220, 60, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)


def jungle(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 18 'Indicator জঙ্গল' (too many indicators on one chart)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2)
    d.rectangle((cx - 40 * sc, cy, cx + 40 * sc, cy + 280 * sc), fill=col((120, 80, 40), s), outline=o, width=lw(sc, 8))
    for (dx, dy, r) in ((-150, -100, 150), (150, -100, 150), (0, -250, 170), (0, -40, 160)):
        d.ellipse((cx + (dx - r) * sc, cy + (dy - r) * sc, cx + (dx + r) * sc, cy + (dy + r) * sc), fill=col((60, 150, 70), s), outline=o, width=lw(sc, 8))
    _face(d, cx, cy - 140 * sc, sc, mood, s)
    if not s:
        cols = [(230, 70, 70), (255, 220, 60), (90, 160, 230), (240, 120, 220), (255, 255, 255)]
        for k, c in enumerate(cols):
            pts = [(cx + (-300 + j * 40) * sc, cy + (-330 + k * 30 + 40 * math.sin(j * 0.7 + k + t * 2)) * sc) for j in range(16)]
            d.line(pts, fill=c + (255,), width=lw(sc, 7))


def twins(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 19 'Correlation জমজ' (two pairs that move together = double risk)."""
    for sgn, name in ((-1, "EUR"), (1, "GBP")):
        d, cy2 = _candle(lay, cx + sgn * 140 * sc, cy, sc * 0.8, t + (0 if sgn < 0 else 0.05), mood, sil, GRN, 90, 60, 300, 210)
        if sil < 0.5:
            d.text((cx + sgn * 140 * sc, cy2 + 110 * sc), name, font=font(HEAD, max(8, int(50 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 4), stroke_fill=INK + (255,))
    if sil < 0.5:
        d = ImageDraw.Draw(lay)
        d.line([(cx - 60 * sc, cy - 20 * sc), (cx + 60 * sc, cy - 20 * sc)], fill=(240, 160, 170, 255), width=lw(sc, 14))


def shield(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 20 'তাড়াহুড়া Breakeven ঢাল' (moving the stop to breakeven too early)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 180, -60, 200, s)
    d.polygon(P(cx, cy, sc, [(-200, -280), (200, -280), (200, 0), (0, 260), (-200, 0)]), fill=col((90, 170, 230), s), outline=o, width=lw(sc, 10))
    if not s:
        d.polygon(P(cx, cy, sc, [(-150, -230), (150, -230), (150, -10), (0, 190), (-150, -10)]), fill=(140, 200, 245, 255))
    _face(d, cx, cy - 130 * sc, sc, mood, s)
    if not s:
        d.text((cx, cy + 70 * sc), "BE", font=font(HEAD, max(8, int(70 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


VIL.update({"hunter": hunter, "masnake": masnake, "cage": cage, "rock": rock, "moon": moon, "thief": thief, "wizard": wizard,
            "jungle": jungle, "twins": twins, "shield": shield})


# ---------------- CASE 21-30
def leech(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 21 'Swap জোঁক' (holding trades for weeks, swap fees bleed the account)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    q = math.sin(t * 3)
    cy += 10 * sc * q
    pts = [(-230, 120), (-260, -40), (-170, -230), (0, -300 - 20 * q), (170, -230), (260, -40), (230, 120), (120, 220), (-120, 220)]
    d.polygon(P(cx, cy, sc, pts), fill=col((110, 70, 120), s), outline=o, width=lw(sc, 10))
    if not s:
        for k in (-120, -20, 80):
            d.arc((cx - 240 * sc, cy + (k - 40) * sc, cx + 240 * sc, cy + (k + 40) * sc), 200, 340, fill=(80, 45, 90, 255), width=lw(sc, 6))
    _face(d, cx, cy - 110 * sc, sc, mood, s)
    if not s:  # sucker mouth + "SWAP"
        d.ellipse((cx - 60 * sc, cy + 150 * sc, cx + 60 * sc, cy + 250 * sc), fill=(200, 60, 80, 255), outline=o, width=lw(sc, 6))
        d.text((cx, cy + 40 * sc), "SWAP", font=font(HEAD, max(8, int(56 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def clock(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 22 'অধৈর্য ঘড়ি' (entering before the candle closes)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 6)
    _limbs(d, cx, cy, sc, t * 2, o, 200, -20, 200, s)
    for sgn in (-1, 1):  # bells
        d.ellipse((cx + sgn * 190 * sc - 70 * sc, cy - 330 * sc, cx + sgn * 190 * sc + 70 * sc, cy - 210 * sc), fill=col((230, 190, 60), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx - 250 * sc, cy - 260 * sc, cx + 250 * sc, cy + 240 * sc), fill=col((230, 190, 60), s), outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - 200 * sc, cy - 210 * sc, cx + 200 * sc, cy + 190 * sc), fill=(250, 245, 230, 255), outline=o, width=lw(sc, 6))
        for k in range(12):
            a = k * math.pi / 6
            d.line([(cx + 175 * sc * math.cos(a), cy - 10 * sc + 175 * sc * math.sin(a)), (cx + 195 * sc * math.cos(a), cy - 10 * sc + 195 * sc * math.sin(a))], fill=o, width=lw(sc, 6))
        for L_, sp in ((150, 9.0), (110, 2.2)):  # fast spinning hands
            a = t * sp
            d.line([(cx, cy - 10 * sc), (cx + L_ * sc * math.sin(a), cy - 10 * sc - L_ * sc * math.cos(a))], fill=(230, 70, 70, 255), width=lw(sc, 9))
    _face(d, cx, cy - 40 * sc, sc, mood, s, w=40, r=22, dx=60)
    if not s:
        d.text((cx, cy + 300 * sc), "59 SEC", font=font(HEAD, max(8, int(54 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def fire(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 23 'রাগের আগুন' (revenge trading after a loss)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    f = [math.sin(t * 9 + k) * 30 for k in range(7)]
    outer = [(-220, 220), (-260, 20), (-200 + f[0], -150), (-120, -60), (-80 + f[1], -300), (0, -150), (60 + f[2], -400), (130, -120),
             (210 + f[3], -230), (260, 20), (220, 220)]
    d.polygon(P(cx, cy, sc, outer), fill=col((240, 110, 40), s), outline=o, width=lw(sc, 10))
    if not s:
        inner = [(-150, 200), (-170, 40), (-100 + f[4], -60), (0, -10), (60 + f[5], -200), (120, -20), (170, 40), (150, 200)]
        d.polygon(P(cx, cy, sc, inner), fill=(255, 210, 70, 255))
    _face(d, cx, cy + 40 * sc, sc, mood, s)


def rocket(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 24 'Climax রকেট' (buying an over-extended run)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 14 * sc * math.sin(t * 7)
    if not s:  # exhaust flame
        fl = 60 + 30 * math.sin(t * 20)
        d.polygon(P(cx, cy, sc, [(-90, 230), (0, 230 + 120 + fl), (90, 230)]), fill=(255, 150, 40, 255), outline=o, width=lw(sc, 6))
        d.polygon(P(cx, cy, sc, [(-45, 230), (0, 230 + 60 + fl / 2), (45, 230)]), fill=(255, 235, 120, 255))
    for sgn in (-1, 1):  # fins
        d.polygon(P(cx, cy, sc, [(sgn * 140, 60), (sgn * 250, 240), (sgn * 140, 220)]), fill=col((230, 70, 70), s), outline=o, width=lw(sc, 8))
    d.polygon(P(cx, cy, sc, [(-150, 230), (-150, -150), (0, -400), (150, -150), (150, 230)]), fill=col((235, 235, 245), s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - 120 * sc, sc, mood, s, w=40, r=24, dx=50)
    if not s:
        d.text((cx, cy + 110 * sc), "FOMO", font=font(HEAD, max(8, int(66 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def shovel(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 25 'গর্ত-খোঁড়া কোদাল' (moving the stop further away)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    dig = 20 * math.sin(t * 4)
    cy += dig * sc
    d.line(P(cx, cy, sc, [(0, -150), (0, -470)]), fill=o, width=lw(sc, 40)); d.line(P(cx, cy, sc, [(0, -150), (0, -460)]), fill=col((160, 110, 60), s), width=lw(sc, 26))
    d.line(P(cx, cy, sc, [(-80, -470), (80, -470)]), fill=o, width=lw(sc, 30))
    _limbs(d, cx, cy, sc, t, o, 180, -40, 200, s)
    d.polygon(P(cx, cy, sc, [(-200, -170), (200, -170), (200, 80), (0, 260), (-200, 80)]), fill=col((150, 155, 165), s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - 50 * sc, sc, mood, s)
    if not s:  # dirt pile + "-$"
        d.chord((cx + 150 * sc, cy + 230 * sc, cx + 420 * sc, cy + 380 * sc), 180, 360, fill=(120, 85, 50, 255), outline=o, width=lw(sc, 6))
        d.text((cx + 285 * sc, cy + 270 * sc), "-$", font=font(HEAD, max(8, int(54 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)


def eraser(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 26 'ভুলো Eraser' (no daily loss limit)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 200, -20, 200, s)
    d.rounded_rectangle((cx - 200 * sc, cy - 260 * sc, cx + 200 * sc, cy - 40 * sc), int(30 * sc), fill=col((240, 130, 160), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 200 * sc, cy - 60 * sc, cx + 200 * sc, cy + 220 * sc), int(30 * sc), fill=col((90, 140, 220), s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - 160 * sc, sc, mood, s, w=40, r=24)
    if not s:  # crumbs + "?" (forgot)
        for k in range(5):
            x = cx + (-150 + 75 * k) * sc; y = cy + (260 + 20 * math.sin(t * 5 + k)) * sc
            d.ellipse((x - 14 * sc, y - 10 * sc, x + 14 * sc, y + 10 * sc), fill=(240, 160, 180, 255), outline=o, width=lw(sc, 3))
        d.text((cx, cy + 90 * sc), "LIMIT?", font=font(HEAD, max(8, int(70 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def magnifier(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 27 'Pattern আতশ কাঁচ' (seeing patterns everywhere)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    d.line(P(cx, cy, sc, [(120, 150), (260, 380)]), fill=o, width=lw(sc, 70)); d.line(P(cx, cy, sc, [(125, 160), (255, 370)]), fill=col((140, 90, 50), s), width=lw(sc, 50))
    d.ellipse((cx - 230 * sc, cy - 300 * sc, cx + 230 * sc, cy + 160 * sc), fill=col((60, 60, 70), s), outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - 190 * sc, cy - 260 * sc, cx + 190 * sc, cy + 120 * sc), fill=(190, 225, 245, 255))
        d.arc((cx - 160 * sc, cy - 230 * sc, cx + 40 * sc, cy - 30 * sc), 190, 260, fill=WHITE, width=lw(sc, 10))
    _face(d, cx, cy - 90 * sc, sc, mood, s, w=40, r=26)
    if not s:
        d.rounded_rectangle((cx - 270 * sc, cy + 170 * sc, cx - 90 * sc, cy + 270 * sc), int(20 * sc), fill=(230, 70, 70, 255), outline=o, width=lw(sc, 6))
        d.text((cx - 180 * sc, cy + 220 * sc), "H&S?", font=font(HEAD, max(8, int(60 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)


def scissors(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 28 'দুই-মুখো কাঁচি' (hedging buy and sell on the same pair)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 3)
    a = 0.35 + 0.25 * math.sin(t * 6)
    for sgn in (-1, 1):
        ang = sgn * a
        tip = (cx + math.sin(ang) * -420 * sc, cy - math.cos(ang) * 420 * sc)
        base = (cx + math.sin(ang) * 40 * sc, cy + math.cos(ang) * 40 * sc)
        pw = (cx + math.cos(ang) * 50 * sc * sgn, cy + math.sin(ang) * 50 * sc * sgn)
        d.line([tip, (cx, cy)], fill=o, width=lw(sc, 62)); d.line([tip, (cx, cy)], fill=col((200, 205, 215), s), width=lw(sc, 44))
        hx, hy = cx - sgn * 130 * sc, cy + 230 * sc
        d.line([(cx, cy), (hx, hy - 60 * sc)], fill=o, width=lw(sc, 18))
        d.ellipse((hx - 90 * sc, hy - 80 * sc, hx + 90 * sc, hy + 80 * sc), fill=None, outline=o, width=lw(sc, 30))
        d.ellipse((hx - 90 * sc, hy - 80 * sc, hx + 90 * sc, hy + 80 * sc), fill=None, outline=col((230, 70, 70), s), width=lw(sc, 18))
    d.ellipse((cx - 110 * sc, cy - 110 * sc, cx + 110 * sc, cy + 110 * sc), fill=col((230, 70, 70), s), outline=o, width=lw(sc, 8))
    _face(d, cx, cy - 20 * sc, sc, mood, s, w=30, r=18, dx=40)


def seesaw(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 29 'Pullback ঢেঁকি' (mistaking a pullback for a reversal)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    tilt = 0.32 + 0.05 * math.sin(t * 3)
    d.polygon(P(cx, cy, sc, [(-90, 260), (90, 260), (0, 90)]), fill=col((150, 110, 70), s), outline=o, width=lw(sc, 8))
    ex, ey = math.cos(tilt) * 330, math.sin(tilt) * 330
    L0 = (cx - ex * sc, cy + (90 + ey) * sc); R0 = (cx + ex * sc, cy + (90 - ey) * sc)
    d.line([L0, R0], fill=o, width=lw(sc, 46)); d.line([L0, R0], fill=col((200, 150, 90), s), width=lw(sc, 30))
    # big RISK block on the low side, tiny REWARD on the high side
    d.rounded_rectangle((L0[0] - 10 * sc, L0[1] - 300 * sc, L0[0] + 240 * sc, L0[1] - 30 * sc), int(24 * sc), fill=col((230, 70, 70), s), outline=o, width=lw(sc, 9))
    _face(d, L0[0] + 115 * sc, L0[1] - 200 * sc, sc, mood, s, w=36, r=22, dx=46)
    if not s:
        d.text((L0[0] + 115 * sc, L0[1] - 70 * sc), "SELL!", font=font(HEAD, max(8, int(50 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
        d.rounded_rectangle((R0[0] - 120 * sc, R0[1] - 110 * sc, R0[0] - 20 * sc, R0[1] - 30 * sc), int(14 * sc), fill=(40, 190, 110, 255), outline=o, width=lw(sc, 6))
        d.text((R0[0] - 70 * sc, R0[1] - 150 * sc), "trend", font=font(HEAD, max(8, int(34 * sc))), fill=WHITE, anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)


def mic(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 30 'মতামতের মাইক' (too many opinions, analysis paralysis)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 4)
    d.line(P(cx, cy, sc, [(0, 120), (0, 330)]), fill=o, width=lw(sc, 40)); d.line(P(cx, cy, sc, [(0, 120), (0, 325)]), fill=col((90, 90, 100), s), width=lw(sc, 24))
    d.line(P(cx, cy, sc, [(-110, 340), (110, 340)]), fill=o, width=lw(sc, 30))
    d.rounded_rectangle((cx - 170 * sc, cy - 330 * sc, cx + 170 * sc, cy + 150 * sc), int(170 * sc), fill=col((120, 120, 135), s), outline=o, width=lw(sc, 10))
    if not s:
        for y in range(-260, -60, 45):
            d.line([(cx - 120 * sc, cy + y * sc), (cx + 120 * sc, cy + y * sc)], fill=(80, 80, 95, 255), width=lw(sc, 6))
    _face(d, cx, cy + 10 * sc, sc, mood, s, w=40, r=24, dx=55)
    if not s:  # sound waves + "TIP!"
        for k in range(3):
            r = (230 + 70 * k + 30 * ((t * 2) % 1)) * sc
            d.arc((cx - r, cy - 90 * sc - r, cx + r, cy - 90 * sc + r), -40, 40, fill=(255, 230, 60, 255), width=lw(sc, 9))
            d.arc((cx - r, cy - 90 * sc - r, cx + r, cy - 90 * sc + r), 140, 220, fill=(255, 230, 60, 255), width=lw(sc, 9))
        d.text((cx, cy - 400 * sc), "10 OPINIONS", font=font(HEAD, max(8, int(54 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


VIL.update({"leech": leech, "clock": clock, "fire": fire, "rocket": rocket, "shovel": shovel, "eraser": eraser,
            "magnifier": magnifier, "scissors": scissors, "seesaw": seesaw, "mic": mic})


# ---------------- CASE 31-40
def banana(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 31 'পিচ্ছিল কলা' (slippage: market orders in fast moves fill at a worse price)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 4)
    _limbs(d, cx, cy, sc, t, o, 150, -20, 200, s)
    outer = [(-60, -330), (40, -320), (150, -200), (200, -20), (170, 160), (60, 260), (-80, 280), (-40, 180), (40, 60), (40, -120), (-20, -260)]
    d.polygon(P(cx, cy, sc, outer), fill=col((250, 215, 60), s), outline=o, width=lw(sc, 10))
    if not s:
        d.polygon(P(cx, cy, sc, [(-60, -330), (-20, -260), (-90, -380)]), fill=(120, 90, 40, 255), outline=o, width=lw(sc, 6))
        for k in (-1, 1):  # peel flaps
            d.polygon(P(cx, cy, sc, [(k * 20 + 20, 200), (k * 170 + 20, 330), (k * 60 + 20, 260)]), fill=(250, 225, 110, 255), outline=o, width=lw(sc, 6))
    _face(d, cx + 90 * sc, cy - 40 * sc, sc, mood, s, w=36, r=22, dx=44)
    if not s:
        d.text((cx + 40 * sc, cy + 200 * sc), "SLIP", font=font(HEAD, max(8, int(54 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def butterfly(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 32 'ছটফটে প্রজাপতি' (closing winning trades far too early)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    fl = 0.65 + 0.35 * abs(math.sin(t * 8)); cy += 16 * sc * math.sin(t * 3)
    for sgn in (-1, 1):
        up = [(0, -60), (sgn * 280 * fl, -330), (sgn * 330 * fl, -120), (sgn * 60, 0)]
        lo = [(0, 20), (sgn * 250 * fl, 80), (sgn * 200 * fl, 260), (sgn * 40, 120)]
        d.polygon(P(cx, cy, sc, up), fill=col((240, 120, 200), s), outline=o, width=lw(sc, 9))
        d.polygon(P(cx, cy, sc, lo), fill=col((150, 110, 230), s), outline=o, width=lw(sc, 9))
        if not s:
            d.ellipse((cx + sgn * 170 * fl * sc - 40 * sc, cy - 220 * sc, cx + sgn * 170 * fl * sc + 40 * sc, cy - 140 * sc), fill=(255, 240, 120, 255), outline=o, width=lw(sc, 5))
        d.line(P(cx, cy, sc, [(sgn * 20, -170), (sgn * 90, -300)]), fill=o, width=lw(sc, 7))
    d.ellipse((cx - 70 * sc, cy - 190 * sc, cx + 70 * sc, cy + 220 * sc), fill=col((70, 60, 80), s), outline=o, width=lw(sc, 9))
    _face(d, cx, cy - 90 * sc, sc, mood, s, w=26, r=16, dx=28)
    if not s:
        d.text((cx, cy + 300 * sc), "+$5 EXIT", font=font(HEAD, max(8, int(50 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def paperboat(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 33 'কাগজের নৌকা' (trading a strategy that was never backtested)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    rk = 0.12 * math.sin(t * 3); cy += 10 * sc * math.sin(t * 3)
    def R(pts):
        return [(x * math.cos(rk) - y * math.sin(rk), x * math.sin(rk) + y * math.cos(rk)) for x, y in pts]
    d.polygon(P(cx, cy, sc, R([(-300, 40), (300, 40), (200, 220), (-200, 220)])), fill=col((240, 240, 235), s), outline=o, width=lw(sc, 10))
    d.polygon(P(cx, cy, sc, R([(-170, 40), (0, -330), (170, 40)])), fill=col((225, 225, 220), s), outline=o, width=lw(sc, 10))
    if not s:
        d.line(P(cx, cy, sc, R([(0, -330), (0, 40)])), fill=(180, 180, 175, 255), width=lw(sc, 5))
        d.text((cx, cy + 150 * sc), "NO TEST", font=font(HEAD, max(8, int(48 * sc))), fill=(230, 70, 70, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)
    _face(d, cx, cy - 90 * sc, sc, mood, s, w=34, r=22, dx=46)


def bell(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 34 'Opening ঘণ্টা' (jumping in during the wild first minutes of the session open)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sw = 0.18 * math.sin(t * 7)
    def R(pts):
        return [(x * math.cos(sw) - (y + 300) * math.sin(sw), x * math.sin(sw) + (y + 300) * math.cos(sw) - 300) for x, y in pts]
    d.line(P(cx, cy, sc, [(0, -400), (0, -300)]), fill=o, width=lw(sc, 14))
    body = [(-70, -300), (70, -300), (150, -150), (190, 100), (260, 180), (-260, 180), (-190, 100), (-150, -150)]
    d.polygon(P(cx, cy, sc, R(body)), fill=col((240, 190, 50), s), outline=o, width=lw(sc, 10))
    cl = R([(0, 230)])[0]
    d.ellipse((cx + (cl[0] - 45) * sc, cy + (cl[1] - 45) * sc, cx + (cl[0] + 45) * sc, cy + (cl[1] + 45) * sc), fill=col((200, 140, 40), s), outline=o, width=lw(sc, 8))
    if not s:
        for k in (1, 2):  # ring waves
            a = (t * 2 + k * 0.5) % 1
            d.arc((cx - (300 + 120 * a) * sc, cy - (250 + 120 * a) * sc, cx + (300 + 120 * a) * sc, cy + (250 + 120 * a) * sc), 300, 360, fill=(255, 230, 60, int(255 * (1 - a))), width=lw(sc, 8))
    fc = R([(0, -30)])[0]
    _face(d, cx + fc[0] * sc, cy + fc[1] * sc, sc, mood, s, w=36, r=22, dx=48)
    if not s:
        d.text((cx, cy + 340 * sc), "OPEN!", font=font(HEAD, max(8, int(56 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def star(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 35 'দূরের তারা' (a take-profit target so far away price never reaches it)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 12 * sc * math.sin(t * 2.5)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; r = 280 if k % 2 == 0 else 120
        pts.append((r * math.cos(a), r * math.sin(a)))
    d.polygon(P(cx, cy, sc, pts), fill=col((255, 220, 70), s), outline=o, width=lw(sc, 10))
    _face(d, cx, cy - 10 * sc, sc, mood, s, w=34, r=22, dx=46)
    if not s:
        d.text((cx, cy + 300 * sc), "TP 500 PIPS", font=font(HEAD, max(8, int(46 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def crown(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 36 'জয়ের মুকুট' (overconfidence after a winning streak)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 230, 0, 180, s)
    pts = [(-250, 180), (-280, -200), (-140, -40), (0, -300), (140, -40), (280, -200), (250, 180)]
    d.polygon(P(cx, cy, sc, pts), fill=col((245, 200, 60), s), outline=o, width=lw(sc, 10))
    if not s:
        for x, y, c in ((-280, -200, (230, 70, 70)), (0, -300, (70, 160, 240)), (280, -200, (90, 200, 110))):
            d.ellipse((cx + (x - 34) * sc, cy + (y - 34) * sc, cx + (x + 34) * sc, cy + (y + 34) * sc), fill=c + (255,), outline=o, width=lw(sc, 6))
        d.rectangle((cx - 250 * sc, cy + 120 * sc, cx + 250 * sc, cy + 180 * sc), fill=(220, 170, 40, 255), outline=o, width=lw(sc, 6))
        d.text((cx, cy + 150 * sc), "3 WINS", font=font(HEAD, max(8, int(40 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy - 10 * sc, sc, mood, s, w=36, r=22, dx=50)


def telescope(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 37 'একচোখা দূরবীন' (confirmation bias: only looking for reasons to buy)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    for sgn in (-1, 1):  # tripod
        d.line(P(cx, cy, sc, [(0, 60), (sgn * 170, 300)]), fill=o, width=lw(sc, 14))
    d.line(P(cx, cy, sc, [(0, 60), (0, 300)]), fill=o, width=lw(sc, 14))
    tube = [(-260, -40), (180, -220), (230, -110), (-210, 70)]
    d.polygon(P(cx, cy, sc, tube), fill=col((120, 90, 200), s), outline=o, width=lw(sc, 10))
    d.ellipse((cx + 170 * sc, cy - 250 * sc, cx + 290 * sc, cy - 80 * sc), fill=col((170, 220, 250), s), outline=o, width=lw(sc, 9))
    _face(d, cx - 40 * sc, cy - 60 * sc, sc, mood, s, w=30, r=20, dx=40)
    if not s:  # one eye covered by a patch, label
        d.ellipse((cx - 112 * sc, cy - 90 * sc, cx - 52 * sc, cy - 30 * sc), fill=INK + (255,))
        d.text((cx, cy + 360 * sc), "BUY ONLY", font=font(HEAD, max(8, int(50 * sc))), fill=(90, 220, 120, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def snail(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 38 'দ্বিধার শামুক' (analysis paralysis: waiting so long you enter late at the worst price)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cx += 6 * sc * math.sin(t * 1.5)
    d.polygon(P(cx, cy, sc, [(-300, 230), (-250, 120), (260, 120), (330, 230)]), fill=col((150, 200, 120), s), outline=o, width=lw(sc, 10))
    d.ellipse((cx - 240 * sc, cy - 220 * sc, cx + 160 * sc, cy + 180 * sc), fill=col((200, 140, 80), s), outline=o, width=lw(sc, 10))
    if not s:
        for r in (150, 100, 50):
            d.arc((cx - 40 * sc - r * sc, cy - 20 * sc - r * sc, cx - 40 * sc + r * sc, cy - 20 * sc + r * sc), 0, 300, fill=(140, 90, 50, 255), width=lw(sc, 7))
    d.ellipse((cx + 160 * sc, cy - 60 * sc, cx + 330 * sc, cy + 150 * sc), fill=col((150, 200, 120), s), outline=o, width=lw(sc, 9))
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(240 + sgn * 30, -40), (240 + sgn * 70, -170)]), fill=o, width=lw(sc, 8))
    _face(d, cx + 245 * sc, cy + 30 * sc, sc, mood, s, w=26, r=16, dx=34)
    if not s:
        d.text((cx - 40 * sc, cy + 320 * sc), "WAIT...", font=font(HEAD, max(8, int(54 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def wheel(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 39 'ভাগ্যের চাকা' (gambler's fallacy: 'five red candles, so the next must be green')."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    d.polygon(P(cx, cy, sc, [(-60, 200), (60, 200), (120, 330), (-120, 330)]), fill=col((140, 100, 70), s), outline=o, width=lw(sc, 9))
    R_ = 260; sp = t * 2.0
    d.ellipse((cx - R_ * sc, cy - (R_ + 40) * sc, cx + R_ * sc, cy + (R_ - 40) * sc), fill=col((240, 240, 240), s), outline=o, width=lw(sc, 10))
    if not s:
        for k in range(8):
            a0 = math.degrees(sp) + k * 45
            c = (230, 70, 70, 255) if k % 2 == 0 else (60, 170, 90, 255)
            d.pieslice((cx - (R_ - 14) * sc, cy - (R_ + 26) * sc, cx + (R_ - 14) * sc, cy + (R_ - 54) * sc), a0, a0 + 45, fill=c)
        d.ellipse((cx - 120 * sc, cy - 160 * sc, cx + 120 * sc, cy + 80 * sc), fill=(250, 245, 230, 255), outline=o, width=lw(sc, 7))
        d.polygon(P(cx, cy, sc, [(-30, -330), (30, -330), (0, -270)]), fill=(255, 230, 60, 255), outline=o, width=lw(sc, 5))
    _face(d, cx, cy - 50 * sc, sc, mood, s, w=30, r=18, dx=40)
    if not s:
        d.text((cx, cy + 390 * sc), "NOW GREEN?", font=font(HEAD, max(8, int(46 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def whip(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 40 'Target চাবুক' (forcing a fixed daily profit target)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 4)
    _limbs(d, cx, cy, sc, t, o, 110, -60, 220, s)
    d.rounded_rectangle((cx - 110 * sc, cy - 320 * sc, cx + 110 * sc, cy + 220 * sc), radius=int(50 * sc), fill=col((130, 80, 50), s), outline=o, width=lw(sc, 10))
    if not s:
        a = math.sin(t * 6)
        pts = [(cx + 110 * sc, cy - 260 * sc)]
        for k in range(1, 7):
            pts.append((cx + (110 + 32 * k) * sc, cy + (-260 - 50 * math.sin(k * 0.7 + t * 6) * (k / 6) - 18 * k * a) * sc))
        d.line(pts, fill=o, width=lw(sc, 12)); d.line(pts, fill=(90, 60, 40, 255), width=lw(sc, 6))
        for y in (-200, -100, 0, 100):
            d.line((cx - 110 * sc, cy + y * sc, cx + 110 * sc, cy + (y + 40) * sc), fill=(100, 60, 35, 255), width=lw(sc, 6))
    _face(d, cx, cy - 170 * sc, sc, mood, s, w=34, r=20, dx=44)
    if not s:
        d.text((cx, cy + 330 * sc), "$100/DAY", font=font(HEAD, max(8, int(52 * sc))), fill=(255, 230, 60, 255), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


VIL.update({"banana": banana, "butterfly": butterfly, "paperboat": paperboat, "bell": bell, "star": star, "crown": crown,
            "telescope": telescope, "snail": snail, "wheel": wheel, "whip": whip})


# ---------------- CASE 41-50
def _lab(d, cx, y, sc, txt, o, c=(255, 230, 60), size=52):
    d.text((cx, y), txt, font=font(HEAD, max(8, int(size * sc))), fill=c + (255,), anchor="mm", stroke_width=lw(sc, 5), stroke_fill=o)


def teeth(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 41 'Spread দাঁত' (wide spread at night / thin market eats the trade)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 4); g = 40 + 30 * (0.5 + 0.5 * math.sin(t * 5))
    _limbs(d, cx, cy, sc, t, o, 170, -40, 230, s)
    d.rounded_rectangle((cx - 190 * sc, cy - 300 * sc, cx + 190 * sc, cy - g * sc), int(60 * sc), fill=col((235, 235, 240), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 190 * sc, cy + g * sc, cx + 190 * sc, cy + 220 * sc), int(60 * sc), fill=col((235, 235, 240), s), outline=o, width=lw(sc, 10))
    if not s:
        for k in range(5):
            x = -150 + 75 * k
            d.polygon(P(cx, cy, sc, [(x, -g), (x + 60, -g), (x + 30, -g + 55)]), fill=WHITE, outline=o, width=lw(sc, 5))
            d.polygon(P(cx, cy, sc, [(x, g), (x + 60, g), (x + 30, g - 55)]), fill=WHITE, outline=o, width=lw(sc, 5))
    _face(d, cx, cy - 190 * sc, sc, mood, s, w=34, r=20, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "SPREAD 30", o)


def anchor(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 42 'ডুবন্ত নোঙর' (averaging down: adding to a losing trade)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,); m = col((110, 120, 140), s)
    cy += 10 * sc * math.sin(t * 2.5)
    d.ellipse((cx - 60 * sc, cy - 330 * sc, cx + 60 * sc, cy - 210 * sc), outline=o, width=lw(sc, 22))
    d.ellipse((cx - 60 * sc, cy - 330 * sc, cx + 60 * sc, cy - 210 * sc), outline=m, width=lw(sc, 10))
    d.rounded_rectangle((cx - 45 * sc, cy - 220 * sc, cx + 45 * sc, cy + 200 * sc), int(20 * sc), fill=m, outline=o, width=lw(sc, 9))
    d.rounded_rectangle((cx - 170 * sc, cy - 140 * sc, cx + 170 * sc, cy - 80 * sc), int(20 * sc), fill=m, outline=o, width=lw(sc, 9))
    d.arc((cx - 230 * sc, cy - 40 * sc, cx + 230 * sc, cy + 260 * sc), 20, 160, fill=o, width=lw(sc, 40))
    d.arc((cx - 230 * sc, cy - 40 * sc, cx + 230 * sc, cy + 260 * sc), 22, 158, fill=m, width=lw(sc, 24))
    for sx in (-1, 1):
        d.polygon(P(cx, cy, sc, [(sx * 215, 150), (sx * 270, 90), (sx * 180, 100)]), fill=m, outline=o, width=lw(sc, 7))
    _face(d, cx, cy + 20 * sc, sc, mood, s, w=26, r=16, dx=36)
    if not s:
        for k in range(3):  # bubbles
            a = (t * 0.7 + k / 3) % 1
            r = (12 + 8 * k) * sc; bx = cx + (120 + 40 * k) * sc; by = cy - (100 + 380 * a) * sc
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=(190, 230, 255, int(255 * (1 - a))), width=lw(sc, 5))
        _lab(d, cx, cy + 340 * sc, sc, "ADD MORE", o)


def bee(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 43 'ব্যস্ত মৌমাছি' (overtrading: too many trades)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cx += 25 * sc * math.sin(t * 3); cy += 20 * sc * math.sin(t * 5)
    if not s:
        f = 0.5 + 0.5 * math.sin(t * 40)
        for sx in (-1, 1):
            d.ellipse((cx + sx * (40 + 140) * sc - 110 * sc, cy - (300 + 60 * f) * sc, cx + sx * (40 + 140) * sc + 110 * sc, cy - 90 * sc), fill=(220, 240, 255, 170), outline=o, width=lw(sc, 6))
    d.ellipse((cx - 200 * sc, cy - 170 * sc, cx + 200 * sc, cy + 200 * sc), fill=col((250, 200, 40), s), outline=o, width=lw(sc, 10))
    if not s:
        for x in (-80, 40):
            d.chord((cx - 200 * sc, cy - 170 * sc, cx + 200 * sc, cy + 200 * sc), 0, 360, outline=None)
            d.rectangle((cx + x * sc, cy - 160 * sc, cx + (x + 50) * sc, cy + 190 * sc), fill=(40, 30, 30, 255))
        d.ellipse((cx - 200 * sc, cy - 170 * sc, cx + 200 * sc, cy + 200 * sc), outline=o, width=lw(sc, 10))
        d.polygon(P(cx, cy, sc, [(195, 0), (260, 15), (195, 40)]), fill=o)
        for sx in (-1, 1):
            d.line(P(cx, cy, sc, [(sx * 60, -160), (sx * 100, -250)]), fill=o, width=lw(sc, 7))
    _face(d, cx - 100 * sc, cy, sc, mood, s, w=26, r=16, dx=34)
    if not s:
        _lab(d, cx, cy + 320 * sc, sc, "50 TRADES", o)


def sieve(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 44 'ফুটো ঝাঁঝরি' (no trading journal: mistakes leak away and repeat)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    d.line(P(cx, cy, sc, [(180, -60), (360, -160)]), fill=o, width=lw(sc, 30)); d.line(P(cx, cy, sc, [(185, -63), (355, -157)]), fill=col((160, 110, 60), s), width=lw(sc, 16))
    d.chord((cx - 230 * sc, cy - 260 * sc, cx + 230 * sc, cy + 200 * sc), 0, 180, fill=col((180, 185, 195), s), outline=o, width=lw(sc, 10))
    d.line((cx - 230 * sc, cy - 30 * sc, cx + 230 * sc, cy - 30 * sc), fill=o, width=lw(sc, 10))
    if not s:
        for r in range(2):
            for c in range(-3, 4):
                hx = cx + (c * 50 + (r % 2) * 25) * sc; hy = cy + (115 + r * 40) * sc
                if abs(hx - cx) < (170 - r * 50) * sc:
                    d.ellipse((hx - 9 * sc, hy - 9 * sc, hx + 9 * sc, hy + 9 * sc), fill=(40, 40, 50, 255))
        for k in range(4):  # notes falling through
            a = (t * 0.8 + k / 4) % 1
            nx = cx + (-120 + 80 * k) * sc; ny = cy + (200 + 110 * a) * sc
            d.rectangle((nx - 22 * sc, ny - 16 * sc, nx + 22 * sc, ny + 16 * sc), fill=(255, 255, 255, int(255 * (1 - a))), outline=(40, 40, 50, int(255 * (1 - a))), width=lw(sc, 3))
    _face(d, cx, cy + 35 * sc, sc, mood, s, w=30, r=18, dx=50)
    if not s:
        _lab(d, cx, cy + 370 * sc, sc, "NO NOTES", o)


def copier(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 45 'নকল মেশিন' (blindly copying other people's trades)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 4)
    _limbs(d, cx, cy, sc, t, o, 200, 0, 230, s)
    d.rounded_rectangle((cx - 210 * sc, cy - 250 * sc, cx + 210 * sc, cy + 210 * sc), int(30 * sc), fill=col((210, 215, 225), s), outline=o, width=lw(sc, 10))
    d.rectangle((cx - 170 * sc, cy - 290 * sc, cx + 170 * sc, cy - 250 * sc), fill=col((90, 95, 110), s), outline=o, width=lw(sc, 8))
    if not s:
        for k in range(3):  # paper copies sliding out
            a = (t * 0.9 + k / 3) % 1
            px = cx + (220 + 160 * a) * sc; py = cy + (60 + 25 * k) * sc
            d.rectangle((px - 60 * sc, py - 40 * sc, px + 60 * sc, py + 40 * sc), fill=(255, 255, 255, int(255 * (1 - a))), outline=(40, 40, 50, int(255 * (1 - a))), width=lw(sc, 3))
        d.rounded_rectangle((cx - 90 * sc, cy + 120 * sc, cx + 90 * sc, cy + 170 * sc), int(10 * sc), fill=(60, 200, 110, 255), outline=o, width=lw(sc, 5))
    _face(d, cx, cy - 80 * sc, sc, mood, s, w=34, r=20, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "COPY!", o)


def ant(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 46 'ছোট্ট পিঁপড়া' (only watching the 1-minute chart, ignoring the big picture)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,); b = col((190, 60, 40), s)
    cy += 6 * sc * abs(math.sin(t * 6))
    for k, x in enumerate((-150, 0, 150)):
        lg = 30 * math.sin(t * 8 + k)
        for sx in (-1, 1):
            d.line(P(cx, cy, sc, [(x, 80), (x + sx * 70 + lg, 170), (x + sx * 90 + lg, 230)]), fill=o, width=lw(sc, 10))
    d.ellipse((cx - 250 * sc, cy - 40 * sc, cx - 70 * sc, cy + 130 * sc), fill=b, outline=o, width=lw(sc, 9))
    d.ellipse((cx - 90 * sc, cy - 10 * sc, cx + 60 * sc, cy + 110 * sc), fill=b, outline=o, width=lw(sc, 9))
    d.ellipse((cx + 40 * sc, cy - 220 * sc, cx + 250 * sc, cy + 0 * sc), fill=b, outline=o, width=lw(sc, 9))
    for sx in (-1, 1):
        d.line(P(cx, cy, sc, [(145 + sx * 40, -210), (145 + sx * 90, -320)]), fill=o, width=lw(sc, 8))
    _face(d, cx + 145 * sc, cy - 110 * sc, sc, mood, s, w=26, r=16, dx=36)
    if not s:  # tiny magnifier on a tiny candle
        d.rectangle((cx - 260 * sc, cy - 170 * sc, cx - 240 * sc, cy - 110 * sc), fill=(60, 200, 110, 255), outline=o, width=lw(sc, 3))
        _lab(d, cx, cy + 320 * sc, sc, "1 MIN", o)


def pillow(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 47 'ঘুমের বালিশ' (trading tired, late at night)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 1.5)
    _limbs(d, cx, cy, sc, t, o, 230, 0, 220, s)
    d.rounded_rectangle((cx - 250 * sc, cy - 200 * sc, cx + 250 * sc, cy + 170 * sc), int(120 * sc), fill=col((200, 210, 245), s), outline=o, width=lw(sc, 10))
    if not s:
        for sx in (-1, 1):
            for sy in (-1, 1):
                d.line(P(cx, cy, sc, [(sx * 235, sy * 170 - 15), (sx * 275, sy * 205 - 15)]), fill=o, width=lw(sc, 8))
        for k in range(3):  # zzz
            a = (t * 0.6 + k / 3) % 1
            _lab(d, cx + (200 + 60 * k) * sc, cy - (260 + 160 * a) * sc, sc, "Z", o, (230, 235, 255), 40 + 14 * k)
    _face(d, cx, cy - 30 * sc, sc, mood, s, w=38, r=22, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "3 AM", o)


def scale(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 48 'উল্টো দাঁড়িপাল্লা' (bad risk:reward, risking 5 to win 1)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,); m = col((200, 160, 60), s)
    tilt = 0.32 + 0.04 * math.sin(t * 3)
    d.line(P(cx, cy, sc, [(0, -260), (0, 220)]), fill=o, width=lw(sc, 30)); d.line(P(cx, cy, sc, [(0, -255), (0, 215)]), fill=m, width=lw(sc, 16))
    d.polygon(P(cx, cy, sc, [(-120, 230), (120, 230), (0, 180)]), fill=m, outline=o, width=lw(sc, 8))
    L = (-230 * math.cos(tilt), -260 + 230 * math.sin(tilt)); R = (230 * math.cos(tilt), -260 - 230 * math.sin(tilt))
    d.line(P(cx, cy, sc, [L, R]), fill=o, width=lw(sc, 22)); d.line(P(cx, cy, sc, [L, R]), fill=m, width=lw(sc, 10))
    for (px, py), lab, c in ((L, "RISK 5", (230, 70, 70)), (R, "WIN 1", (60, 200, 110))):
        d.line(P(cx, cy, sc, [(px, py), (px, py + 110)]), fill=o, width=lw(sc, 6))
        d.chord((cx + (px - 95) * sc, cy + (py + 60) * sc, cx + (px + 95) * sc, cy + (py + 170) * sc), 0, 180, fill=col(c, s), outline=o, width=lw(sc, 7))
        if not s:
            _lab(d, cx + px * sc, cy + (py + 190) * sc, sc, lab, o, c, 40)
    _face(d, cx, cy - 60 * sc, sc, mood, s, w=30, r=18, dx=44)


def wax(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 49 'আশার মোমবাতি' (holding a loser and just hoping it comes back)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 120, 0, 220, s)
    d.rounded_rectangle((cx - 120 * sc, cy - 230 * sc, cx + 120 * sc, cy + 220 * sc), int(25 * sc), fill=col((245, 235, 215), s), outline=o, width=lw(sc, 10))
    if not s:
        d.polygon(P(cx, cy, sc, [(-120, -200), (-80, -200), (-90, -60), (-110, -90)]), fill=(250, 245, 230, 255), outline=o, width=lw(sc, 5))
        fl = 1 + 0.15 * math.sin(t * 13) + 0.08 * math.sin(t * 29)
        d.line(P(cx, cy, sc, [(0, -230), (0, -270)]), fill=o, width=lw(sc, 8))
        d.ellipse((cx - 45 * sc, cy - (270 + 130 * fl) * sc, cx + 45 * sc, cy - 260 * sc), fill=(255, 170, 40, 255), outline=o, width=lw(sc, 6))
        d.ellipse((cx - 22 * sc, cy - (270 + 80 * fl) * sc, cx + 22 * sc, cy - 270 * sc), fill=(255, 240, 150, 255))
    _face(d, cx, cy - 80 * sc, sc, mood, s, w=30, r=18, dx=46)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "HOPE...", o)


def sponge(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 50 'শোষক স্পঞ্জ' (using all the margin, nothing left free)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sq = 1 + 0.05 * math.sin(t * 5); cy += 6 * sc * math.sin(t * 5)
    _limbs(d, cx, cy, sc, t, o, 200, 0, 220, s)
    d.rounded_rectangle((cx - 210 * sq * sc, cy - 230 / sq * sc, cx + 210 * sq * sc, cy + 210 / sq * sc), int(40 * sc), fill=col((250, 220, 60), s), outline=o, width=lw(sc, 10))
    if not s:
        for (x, y, r) in ((-140, -150, 22), (120, -170, 18), (-150, 120, 20), (140, 110, 26), (0, 160, 14), (-40, -190, 12)):
            d.ellipse((cx + (x - r) * sc, cy + (y - r) * sc, cx + (x + r) * sc, cy + (y + r) * sc), fill=(210, 170, 30, 255))
        for k in range(3):  # dollars being soaked in
            a = (t * 0.8 + k / 3) % 1
            dx = cx + (-300 + 120 * a) * sc; dy = cy + (-120 + 100 * k) * sc
            _lab(d, dx, dy, sc, "$", o, (60, 200, 110), 46)
    _face(d, cx, cy - 30 * sc, sc, mood, s, w=34, r=20, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "100% MARGIN", o)


VIL.update({"teeth": teeth, "anchor": anchor, "bee": bee, "sieve": sieve, "copier": copier, "ant": ant,
            "pillow": pillow, "scale": scale, "wax": wax, "sponge": sponge})


# ---------------- CASE 51-60
def juggler(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 51 'জাগলার' (too many pairs at once)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    _limbs(d, cx, cy, sc, t, o, 130, 20, 230, s)
    d.ellipse((cx - 130 * sc, cy - 150 * sc, cx + 130 * sc, cy + 180 * sc), fill=col((150, 90, 200), s), outline=o, width=lw(sc, 10))
    d.polygon(P(cx, cy, sc, [(-90, -140), (0, -330), (90, -140)]), fill=col((240, 80, 90), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx - 22 * sc, cy - 360 * sc, cx + 22 * sc, cy - 316 * sc), fill=col((255, 220, 60), s), outline=o, width=lw(sc, 5))
    if not s:
        cols = [(230, 70, 70), (60, 200, 110), (80, 150, 240), (250, 200, 40), (240, 120, 200), (90, 220, 220)]
        for k in range(6):
            a = t * 3.2 + k * math.tau / 6
            bx = cx + 230 * sc * math.cos(a); by = cy - 210 * sc + 110 * sc * math.sin(a)
            r = 30 * sc
            d.ellipse((bx - r, by - r, bx + r, by + r), fill=cols[k] + (255,), outline=o, width=lw(sc, 5))
    _face(d, cx, cy, sc, mood, s, w=30, r=18, dx=48)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "8 PAIRS", o)


def calculator(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 52 'ভুল ক্যালকুলেটর' (not knowing pip value / lot math)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 4)
    _limbs(d, cx, cy, sc, t, o, 170, 0, 230, s)
    d.rounded_rectangle((cx - 170 * sc, cy - 260 * sc, cx + 170 * sc, cy + 220 * sc), int(30 * sc), fill=col((70, 75, 90), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 135 * sc, cy - 225 * sc, cx + 135 * sc, cy - 110 * sc), int(12 * sc), fill=col((170, 210, 150), s), outline=o, width=lw(sc, 6))
    if not s:
        d.text((cx + 115 * sc, cy - 168 * sc), "?.??" if int(t * 2) % 2 else "8.88", font=font(HEAD, int(64 * sc)), fill=(40, 60, 40, 255), anchor="rm")
        for r in range(3):
            for c in range(3):
                bx = cx + (-100 + 100 * c) * sc; by = cy + (40 + 60 * r) * sc
                d.rounded_rectangle((bx - 36 * sc, by - 22 * sc, bx + 36 * sc, by + 22 * sc), int(8 * sc), fill=(220, 220, 230, 255) if (r + c) % 4 else (240, 140, 60, 255), outline=o, width=lw(sc, 4))
    _face(d, cx, cy - 50 * sc, sc, mood, s, w=26, r=16, dx=50)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "PIP = ?", o)


def vane(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 53 'ঘোরা হাওয়া-মোরগ' (changing strategy every week)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,); m = col((90, 95, 110), s)
    d.line(P(cx, cy, sc, [(0, -60), (0, 240)]), fill=o, width=lw(sc, 24)); d.line(P(cx, cy, sc, [(0, -55), (0, 235)]), fill=m, width=lw(sc, 12))
    d.polygon(P(cx, cy, sc, [(-90, 240), (90, 240), (0, 200)]), fill=m, outline=o, width=lw(sc, 6))
    for (lx, lab) in ((-1, "W"), (1, "E")):
        d.line(P(cx, cy, sc, [(0, 110), (lx * 120, 110)]), fill=o, width=lw(sc, 6))
        if not s:
            _lab(d, cx + lx * 150 * sc, cy + 110 * sc, sc, lab, o, (240, 240, 240), 40)
    sw = math.sin(t * 2.6); wd = 1 if sw >= 0 else -1; ww = 0.65 + 0.35 * abs(sw)
    X = lambda x: x * ww * wd
    body = [(X(-230), -60), (X(150), -60), (X(230), -150), (X(160), -250), (X(-40), -230), (X(-230), -330), (X(-160), -170)]
    d.polygon(P(cx, cy, sc, body), fill=col((240, 160, 50), s), outline=o, width=lw(sc, 9))
    d.polygon(P(cx, cy, sc, [(X(160), -250), (X(200), -320), (X(120), -300), (X(110), -240)]), fill=col((230, 60, 60), s), outline=o, width=lw(sc, 5))
    d.polygon(P(cx, cy, sc, [(X(225), -165), (X(275), -150), (X(225), -135)]), fill=col((250, 210, 60), s), outline=o, width=lw(sc, 4))
    _face(d, cx + X(90) * sc, cy - 160 * sc, sc, mood, s, w=26, r=16, dx=40)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "NEW SYSTEM!", o)


def knife(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 54 'পড়ন্ত ছুরি' (buying because it fell a lot and looks 'cheap')."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 14 * sc * math.sin(t * 3)
    d.polygon(P(cx, cy, sc, [(-70, -320), (70, -320), (70, 120), (0, 230), (-70, 120)]), fill=col((210, 215, 225), s), outline=o, width=lw(sc, 10))
    if not s:
        d.line(P(cx, cy, sc, [(40, -300), (40, 110)]), fill=(255, 255, 255, 200), width=lw(sc, 8))
    d.rounded_rectangle((cx - 110 * sc, cy - 360 * sc, cx + 110 * sc, cy - 320 * sc), int(12 * sc), fill=col((120, 80, 50), s), outline=o, width=lw(sc, 7))
    d.rounded_rectangle((cx - 45 * sc, cy - 520 * sc, cx + 45 * sc, cy - 360 * sc), int(16 * sc), fill=col((140, 90, 55), s), outline=o, width=lw(sc, 8))
    _face(d, cx, cy - 140 * sc, sc, mood, s, w=26, r=16, dx=32)
    if not s:
        for k in range(3):
            yy = cy + (-420 + 60 * k) * sc
            d.line((cx - 170 * sc, yy, cx - 120 * sc, yy + 40 * sc), fill=(255, 255, 255, 200), width=lw(sc, 5))
            d.line((cx + 170 * sc, yy, cx + 120 * sc, yy + 40 * sc), fill=(255, 255, 255, 200), width=lw(sc, 5))
        _lab(d, cx, cy + 330 * sc, sc, "CHEAP!", o)


def oar(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 55 'উল্টো বৈঠা' (selling against a strong uptrend)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    a = -math.pi / 2 + 0.3 * math.sin(t * 3)
    ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    A = lambda u, v: (ux * u + px * v, uy * u + py * v + 60)
    if not s:  # green up-arrow current behind it
        for k in range(3):
            q = (t * 0.8 + k / 3) % 1
            ax = cx + (-200 + 200 * k) * sc; ay = cy + (250 - 500 * q) * sc
            d.polygon([(ax, ay - 40 * sc), (ax - 30 * sc, ay), (ax + 30 * sc, ay)], fill=(60, 200, 110, int(200 * (1 - q))))
    d.line(P(cx, cy, sc, [A(-200, 0), A(90, 0)]), fill=o, width=lw(sc, 30)); d.line(P(cx, cy, sc, [A(-200, 0), A(90, 0)]), fill=col((190, 130, 70), s), width=lw(sc, 16))
    d.polygon(P(cx, cy, sc, [A(80, -80), A(300, -75), A(340, 0), A(300, 75), A(80, 80)]), fill=col((200, 140, 80), s), outline=o, width=lw(sc, 8))
    fx, fy = A(210, 0)
    _face(d, cx + fx * sc, cy + fy * sc, sc, mood, s, w=26, r=16, dx=36)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "SELL TOP?", o)


def tire(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 56 'ফুটো টায়ার' (no max drawdown rule: account slowly leaks)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sq = 0.85 + 0.05 * math.sin(t * 2)
    d.ellipse((cx - 220 * sc, cy - 220 * sq * sc + 40 * sc, cx + 220 * sc, cy + 220 * sq * sc + 40 * sc), fill=col((50, 50, 60), s), outline=o, width=lw(sc, 10))
    d.ellipse((cx - 110 * sc, cy - 110 * sq * sc + 40 * sc, cx + 110 * sc, cy + 110 * sq * sc + 40 * sc), fill=col((170, 175, 190), s), outline=o, width=lw(sc, 8))
    if not s:
        for k in range(12):
            a = k * math.tau / 12
            d.line((cx + 165 * sc * math.cos(a), cy + 40 * sc + 165 * sq * sc * math.sin(a), cx + 210 * sc * math.cos(a), cy + 40 * sc + 210 * sq * sc * math.sin(a)), fill=(30, 30, 35, 255), width=lw(sc, 8))
        for k in range(3):  # air leaking
            q = (t * 1.2 + k / 3) % 1
            lx = cx + (220 + 140 * q) * sc; ly = cy - (40 + 60 * k) * sc
            d.arc((lx - 30 * sc, ly - 30 * sc, lx + 30 * sc, ly + 30 * sc), -60, 60, fill=(220, 230, 255, int(255 * (1 - q))), width=lw(sc, 5))
    _face(d, cx, cy + 40 * sc, sc, mood, s, w=26, r=16, dx=40)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "-20%", o, (240, 80, 80))


def wallet(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 57 'ভাড়ার টাকার মানিব্যাগ' (trading with money needed for bills)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 200, 20, 220, s)
    d.rounded_rectangle((cx - 210 * sc, cy - 180 * sc, cx + 210 * sc, cy + 180 * sc), int(40 * sc), fill=col((140, 80, 50), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx + 80 * sc, cy - 60 * sc, cx + 230 * sc, cy + 60 * sc), int(25 * sc), fill=col((170, 100, 60), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx + 160 * sc, cy - 20 * sc, cx + 200 * sc, cy + 20 * sc), fill=col((240, 200, 60), s), outline=o, width=lw(sc, 5))
    if not s:
        for k in range(3):
            q = (t * 0.7 + k / 3) % 1
            nx = cx + (-120 + 60 * k) * sc; ny = cy - (200 + 180 * q) * sc
            d.rectangle((nx - 45 * sc, ny - 22 * sc, nx + 45 * sc, ny + 22 * sc), fill=(120, 200, 120, int(255 * (1 - q))), outline=(30, 60, 30, int(255 * (1 - q))), width=lw(sc, 3))
    _face(d, cx - 50 * sc, cy, sc, mood, s, w=30, r=18, dx=50)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "RENT MONEY", o)


def icecream(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 58 'গলন্ত আইসক্রিম' (letting a winner melt into a loser)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    d.polygon(P(cx, cy, sc, [(-120, 0), (120, 0), (0, 300)]), fill=col((220, 170, 100), s), outline=o, width=lw(sc, 9))
    if not s:
        for k in range(-2, 3):
            d.line(P(cx, cy, sc, [(k * 45 - 60, 10), (k * 45 + 40, 180)]), fill=(170, 120, 60, 255), width=lw(sc, 4))
    d.ellipse((cx - 160 * sc, cy - 260 * sc, cx + 160 * sc, cy + 40 * sc), fill=col((250, 190, 210), s), outline=o, width=lw(sc, 10))
    if not s:
        for k, x in enumerate((-110, -30, 60, 120)):
            ln = 40 + 40 * ((math.sin(t * 2 + k) + 1) / 2) + 20 * k
            d.rounded_rectangle((cx + (x - 14) * sc, cy + 10 * sc, cx + (x + 14) * sc, cy + (10 + ln) * sc), int(14 * sc), fill=(250, 190, 210, 255), outline=o, width=lw(sc, 4))
    _face(d, cx, cy - 120 * sc, sc, mood, s, w=30, r=18, dx=50)
    if not s:
        _lab(d, cx, cy + 360 * sc, sc, "+$80 > -$20", o)


def needle(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 59 'সরু সুঁই' (stop loss far too tight)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,); m = col((200, 205, 215), s)
    a = 0.15 * math.sin(t * 3)
    def R(x, y):
        return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
    d.polygon(P(cx, cy, sc, [R(-40, -300), R(40, -300), R(40, 150), R(0, 300), R(-40, 150)]), fill=m, outline=o, width=lw(sc, 9))
    d.ellipse(P(cx, cy, sc, [R(-18, -270), R(18, -200)]) if False else (cx + R(-18, -270)[0] * sc, cy + R(0, -270)[1] * sc, cx + R(18, -200)[0] * sc, cy + R(0, -200)[1] * sc), fill=col((40, 40, 50), s))
    if not s:
        pts = [R(0, -235)]
        for k in range(8):
            pts.append((pts[-1][0] + 40 + 10 * math.sin(t * 3 + k), pts[-1][1] + 30 * math.sin(t * 4 + k)))
        d.line(P(cx, cy, sc, pts), fill=(230, 60, 60, 255), width=lw(sc, 6))
    _face(d, cx + R(0, -20)[0] * sc, cy + R(0, -20)[1] * sc, sc, mood, s, w=20, r=13, dx=22)
    if not s:
        _lab(d, cx, cy + 360 * sc, sc, "STOP 2 PIPS", o)


def button(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 60 'ভুল বোতাম' (clicking the wrong button / not checking the order)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    pr = 0.5 + 0.5 * math.sin(t * 5)
    _limbs(d, cx, cy, sc, t, o, 200, 40, 230, s)
    d.ellipse((cx - 220 * sc, cy + 40 * sc, cx + 220 * sc, cy + 200 * sc), fill=col((60, 60, 70), s), outline=o, width=lw(sc, 10))
    top = cy + (-120 + 40 * pr) * sc
    d.rectangle((cx - 180 * sc, top + 60 * sc, cx + 180 * sc, cy + 120 * sc), fill=col((200, 40, 40), s))
    d.ellipse((cx - 180 * sc, cy + 60 * sc, cx + 180 * sc, cy + 180 * sc), fill=col((170, 30, 30), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx - 180 * sc, top, cx + 180 * sc, top + 120 * sc), fill=col((240, 70, 70), s), outline=o, width=lw(sc, 9))
    d.line((cx - 180 * sc, top + 60 * sc, cx - 180 * sc, cy + 120 * sc), fill=o, width=lw(sc, 9)); d.line((cx + 180 * sc, top + 60 * sc, cx + 180 * sc, cy + 120 * sc), fill=o, width=lw(sc, 9))
    if not s:
        d.text((cx, top + 60 * sc), "SELL", font=font(HEAD, int(56 * sc)), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy + 120 * sc, sc, mood, s, w=26, r=16, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "BUY?!", o)


VIL.update({"juggler": juggler, "calculator": calculator, "vane": vane, "knife": knife, "oar": oar, "tire": tire,
            "wallet": wallet, "icecream": icecream, "needle": needle, "button": button})


# ---------------- CASE 61-70
def kite(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 61 'উড়ন্ত ঘুড়ি' (FOMO chasing a runaway price)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cx += 30 * sc * math.sin(t * 1.7); cy += 25 * sc * math.sin(t * 2.3)
    tl = [(0, 240)] + [(40 * math.sin(t * 4 + k * 0.9), 240 + 45 * k) for k in range(1, 6)]
    d.line(P(cx, cy, sc, tl), fill=o, width=lw(sc, 7))
    for k in (2, 4):
        bx, by = tl[k]; d.polygon(P(cx, cy, sc, [(bx - 30, by - 14), (bx + 30, by + 14), (bx + 30, by - 14), (bx - 30, by + 14)]), fill=col((250, 210, 50), s), outline=o, width=lw(sc, 4))
    pts = [(0, -280), (200, -20), (0, 240), (-200, -20)]
    d.polygon(P(cx, cy, sc, pts), fill=col((60, 200, 120), s), outline=o, width=lw(sc, 10))
    d.polygon(P(cx, cy, sc, [(0, -280), (200, -20), (0, -20)]), fill=col((240, 80, 80), s))
    d.polygon(P(cx, cy, sc, [(0, -20), (-200, -20), (0, 240)]), fill=col((240, 80, 80), s))
    d.polygon(P(cx, cy, sc, pts), outline=o, width=lw(sc, 10))
    d.line(P(cx, cy, sc, [(0, -280), (0, 240)]), fill=o, width=lw(sc, 6)); d.line(P(cx, cy, sc, [(-200, -20), (200, -20)]), fill=o, width=lw(sc, 6))
    if not s:
        for k in range(3):
            y = -120 + 60 * k; x0 = -260 - 40 * k - 30 * fr(t * 2 + k * 0.3)
            d.line((cx + x0 * sc, cy + y * sc, cx + (x0 - 90) * sc, cy + y * sc), fill=(255, 255, 255, 200), width=lw(sc, 6))
    _face(d, cx, cy - 60 * sc, sc, mood, s, w=26, r=17, dx=52)
    if not s:
        _lab(d, cx - 150 * sc, cy + 330 * sc, sc, "CATCH ME!", o)


def donut(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 62 'গোল ডোনাট' (round-number levels)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * abs(math.sin(t * 3))
    _limbs(d, cx, cy, sc, t, o, 220, 20, 200, s)
    R, r = 230 * sc, 80 * sc
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=col((225, 165, 95), s), outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - R * 0.92, cy - R * 0.95, cx + R * 0.92, cy + R * 0.7), fill=(240, 120, 180, 255))
        for k in range(14):
            a = k * 2.3 + 0.5; rr = (130 + 60 * (k % 3)) * sc
            x, y = cx + rr * math.cos(a), cy - 20 * sc + rr * 0.8 * math.sin(a)
            c = [(255, 240, 80), (90, 200, 250), (255, 255, 255), (120, 230, 120)][k % 4]
            d.line((x - 12 * sc, y - 6 * sc, x + 12 * sc, y + 6 * sc), fill=c + (255,), width=lw(sc, 7))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(30, 25, 40, 0) if not s else col((18, 12, 18), s), outline=o, width=lw(sc, 9))
    if not s:
        d.ellipse((cx - r + lw(sc, 9), cy - r + lw(sc, 9), cx + r - lw(sc, 9), cy + r - lw(sc, 9)), fill=(0, 0, 0, 0))
    _face(d, cx, cy - 150 * sc, sc, mood, s, w=24, r=16, dx=55)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "1.1000", o)


def tollgate(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 63 'টোল গেট' (commission / fees eat many small trades)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    d.rounded_rectangle((cx - 150 * sc, cy - 230 * sc, cx + 150 * sc, cy + 240 * sc), int(24 * sc), fill=col((230, 200, 70), s), outline=o, width=lw(sc, 10))
    d.rectangle((cx - 175 * sc, cy - 270 * sc, cx + 175 * sc, cy - 220 * sc), fill=col((200, 50, 50), s), outline=o, width=lw(sc, 8))
    d.rounded_rectangle((cx - 110 * sc, cy - 190 * sc, cx + 110 * sc, cy - 40 * sc), int(14 * sc), fill=col((170, 220, 240), s), outline=o, width=lw(sc, 7))
    a = -0.5 + 0.5 * (0.5 + 0.5 * math.sin(t * 2.2))
    bx, by = cx + 150 * sc, cy + 60 * sc; L = 380 * sc
    ex, ey = bx + L * math.cos(a), by + L * math.sin(a)
    d.line((bx, by, ex, ey), fill=o, width=lw(sc, 30))
    for k in range(5):
        x0 = bx + (L * k / 5) * math.cos(a); y0 = by + (L * k / 5) * math.sin(a)
        x1 = bx + (L * (k + 1) / 5) * math.cos(a); y1 = by + (L * (k + 1) / 5) * math.sin(a)
        d.line((x0, y0, x1, y1), fill=col((240, 60, 60) if k % 2 else (250, 250, 250), s), width=lw(sc, 20))
    _face(d, cx, cy - 115 * sc, sc, mood, s, w=24, r=16, dx=48)
    if not s:
        for k in range(3):
            f = fr(t * 0.8 + k / 3); y = cy + (40 + 220 * f) * sc
            d.ellipse((cx - 160 * sc - 120 * sc * f - 26 * sc, y - 26 * sc, cx - 160 * sc - 120 * sc * f + 26 * sc, y + 26 * sc), fill=(250, 200, 40, int(255 * (1 - f))), outline=o, width=lw(sc, 4))
        _lab(d, cx, cy + 330 * sc, sc, "FEE $7", o)


def kettle(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 64 'ফুটন্ত কেতলি' (trading angry / in a bad mood)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cx += 5 * sc * math.sin(t * 30)
    _limbs(d, cx, cy, sc, t, o, 200, 40, 200, s)
    d.polygon(P(cx, cy, sc, [(200, -20), (330, -150), (360, -130), (240, 60)]), fill=col((90, 95, 110), s), outline=o, width=lw(sc, 8))
    d.arc((cx - 320 * sc, cy - 120 * sc, cx - 120 * sc, cy + 130 * sc), 90, 270, fill=o, width=lw(sc, 22))
    d.ellipse((cx - 230 * sc, cy - 180 * sc, cx + 230 * sc, cy + 230 * sc), fill=col((70, 75, 90), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 90 * sc, cy - 230 * sc, cx + 90 * sc, cy - 170 * sc), int(18 * sc), fill=col((60, 60, 70), s), outline=o, width=lw(sc, 7))
    d.ellipse((cx - 22 * sc, cy - 265 * sc, cx + 22 * sc, cy - 225 * sc), fill=col((60, 60, 70), s), outline=o, width=lw(sc, 6))
    if not s:
        d.ellipse((cx - 200 * sc, cy - 150 * sc, cx + 200 * sc, cy + 200 * sc), fill=(220, 60, 50, 140))
        for k in range(5):
            f = fr(t * 0.9 + k / 5); x = cx + (360 + 60 * f) * sc + 25 * sc * math.sin(t * 3 + k); y = cy - (150 + 230 * f) * sc
            r = (22 + 40 * f) * sc
            d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 240, 245, int(200 * (1 - f))))
    _face(d, cx, cy - 10 * sc, sc, "evil" if mood == "evil" else mood, s, w=30, r=20, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "ANGRY!", o, (255, 120, 80))


def spring(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 65 'লাফানো স্প্রিং' (volatility: same stop / lot on a wild day)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    h = 0.5 + 0.5 * abs(math.sin(t * 3.2)); top = cy - (60 + 170 * h) * sc
    base = cy + 230 * sc
    n = 7; pts = []
    for k in range(n * 2 + 1):
        y = base - (base - top - 90 * sc) * k / (n * 2); x = cx + (150 if k % 2 else -150) * sc
        pts.append((x, y))
    d.line(pts, fill=o, width=lw(sc, 30)); d.line(pts, fill=col((150, 160, 180), s), width=lw(sc, 16))
    d.rounded_rectangle((cx - 200 * sc, base, cx + 200 * sc, base + 50 * sc), int(14 * sc), fill=col((90, 90, 100), s), outline=o, width=lw(sc, 8))
    hy = top - 40 * sc
    d.ellipse((cx - 170 * sc, hy - 140 * sc, cx + 170 * sc, hy + 130 * sc), fill=col((250, 170, 60), s), outline=o, width=lw(sc, 10))
    _face(d, cx, hy - 20 * sc, sc, mood, s, w=26, r=17, dx=52)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "BOING x3", o)


def phone(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 66 'চোখ-আটকা ফোন' (checking the chart every minute)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cx += (6 * sc * math.sin(t * 40)) if int(t * 1.5) % 2 == 0 else 0
    _limbs(d, cx, cy, sc, t, o, 150, 20, 250, s)
    d.rounded_rectangle((cx - 150 * sc, cy - 290 * sc, cx + 150 * sc, cy + 270 * sc), int(40 * sc), fill=col((40, 42, 55), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 122 * sc, cy - 250 * sc, cx + 122 * sc, cy + 220 * sc), int(18 * sc), fill=col((25, 35, 60), s), outline=o, width=lw(sc, 4))
    if not s:
        pts = []
        for k in range(12):
            x = cx + (-105 + 19 * k) * sc; y = cy + (150 - 35 * math.sin(k * 1.3 + t * 2) - 6 * k) * sc
            pts.append((x, y))
        d.line(pts, fill=(80, 230, 140, 255), width=lw(sc, 6))
        b = 0.5 + 0.5 * math.sin(t * 8)
        d.ellipse((cx + 70 * sc, cy - 320 * sc, cx + 150 * sc, cy - 240 * sc), fill=(240, 50, 50, 255), outline=o, width=lw(sc, 5))
        d.text((cx + 110 * sc, cy - 280 * sc), "99", font=font(HEAD, int(38 * sc)), fill=(255, 255, 255, 255), anchor="mm")
        for sgn in (-1, 1):
            d.arc((cx + sgn * 190 * sc - 40 * sc, cy - 330 * sc, cx + sgn * 190 * sc + 40 * sc, cy - 250 * sc), 200 if sgn < 0 else -60, 320 if sgn < 0 else 60, fill=(255, 230, 60, int(255 * b)), width=lw(sc, 6))
    _face(d, cx, cy - 110 * sc, sc, mood, s, w=26, r=24, dx=55)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "CHECK NOW!", o)


def revdoor(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 67 'ঘোরানো দরজা' (instant re-entry after a stop-out)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    d.rectangle((cx - 230 * sc, cy - 300 * sc, cx + 230 * sc, cy - 250 * sc), fill=col((120, 90, 60), s), outline=o, width=lw(sc, 8))
    d.rectangle((cx - 230 * sc, cy + 220 * sc, cx + 230 * sc, cy + 260 * sc), fill=col((120, 90, 60), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx - 250 * sc, cy + 190 * sc, cx + 250 * sc, cy + 250 * sc), fill=col((90, 70, 50), s), outline=o, width=lw(sc, 6))
    for k in range(4):
        a = t * 2.4 + k * math.pi / 2; c = math.cos(a); sn = math.sin(a)
        if sn < -0.05:
            continue
        x = cx + 220 * sc * c
        w = 30 * sc
        d.polygon([(cx, cy - 250 * sc), (x, cy - 250 * sc + 30 * sc * sn), (x, cy + 220 * sc - 30 * sc * sn), (cx, cy + 220 * sc)],
                  fill=col((150, 200, 230), s) if not s else col((0, 0, 0), s), outline=o, width=lw(sc, 7))
    d.line((cx, cy - 250 * sc, cx, cy + 220 * sc), fill=o, width=lw(sc, 14))
    _face(d, cx, cy - 60 * sc, sc, mood, s, w=26, r=17, dx=55)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "IN-OUT-IN", o)


def snowman(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 68 'বরফ মানব' (thin holiday market)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cx += 6 * sc * math.sin(t * 2)
    a = 25 * math.sin(t * 4)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 120, 0), (sgn * 250, -80 - sgn * a), (sgn * 290, -130 - sgn * a)]), fill=col((110, 70, 40), s), width=lw(sc, 12))
    d.ellipse((cx - 190 * sc, cy - 60 * sc, cx + 190 * sc, cy + 260 * sc), fill=col((245, 248, 255), s), outline=o, width=lw(sc, 10))
    d.ellipse((cx - 140 * sc, cy - 300 * sc, cx + 140 * sc, cy - 30 * sc), fill=col((245, 248, 255), s), outline=o, width=lw(sc, 10))
    d.rectangle((cx - 150 * sc, cy - 70 * sc, cx + 150 * sc, cy - 30 * sc), fill=col((220, 50, 60), s), outline=o, width=lw(sc, 6))
    d.polygon(P(cx, cy, sc, [(60, -50), (110, 40), (150, 30), (110, -50)]), fill=col((220, 50, 60), s), outline=o, width=lw(sc, 5))
    d.rectangle((cx - 110 * sc, cy - 330 * sc, cx + 110 * sc, cy - 290 * sc), fill=col((30, 30, 40), s), outline=o, width=lw(sc, 6))
    d.rectangle((cx - 70 * sc, cy - 430 * sc, cx + 70 * sc, cy - 320 * sc), fill=col((30, 30, 40), s), outline=o, width=lw(sc, 6))
    if not s:
        d.polygon(P(cx, cy, sc, [(0, -150), (90, -135), (0, -120)]), fill=(250, 140, 40, 255), outline=o)
        for k in range(3):
            d.ellipse((cx - 14 * sc, cy + (40 + 60 * k) * sc, cx + 14 * sc, cy + (68 + 60 * k) * sc), fill=(30, 30, 40, 255))
    _face(d, cx, cy - 210 * sc, sc, mood, s, w=22, r=15, dx=50)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "CALM MARKET", o, (180, 230, 255))


def rulebook(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 69 'ছেঁড়া নিয়মের খাতা' ("just this once" rule breaking)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy, sc, t, o, 210, 0, 230, s)
    d.rounded_rectangle((cx - 210 * sc, cy - 270 * sc, cx + 210 * sc, cy + 230 * sc), int(18 * sc), fill=col((60, 90, 170), s), outline=o, width=lw(sc, 10))
    d.polygon([(cx - 180 * sc, cy - 250 * sc), (cx + 180 * sc, cy - 250 * sc), (cx + 180 * sc, cy + 90 * sc), (cx + 120 * sc, cy + 120 * sc),
               (cx + 60 * sc, cy + 80 * sc), (cx, cy + 130 * sc), (cx - 60 * sc, cy + 85 * sc), (cx - 120 * sc, cy + 125 * sc), (cx - 180 * sc, cy + 90 * sc)],
              fill=col((250, 248, 235), s), outline=o)
    if not s:
        d.text((cx, cy - 215 * sc), "RULES", font=font(HEAD, int(44 * sc)), fill=(60, 90, 170, 255), anchor="mm")
        for k in range(3):
            y = cy + (-170 + 32 * k) * sc
            d.line((cx - 150 * sc, y, cx + 150 * sc, y), fill=(150, 160, 190, 255), width=lw(sc, 4))
        f = fr(t * 0.7); px = cx + (120 + 160 * f) * sc; py = cy + (150 + 120 * f) * sc
        d.polygon([(px, py), (px + 80 * sc, py + 20 * sc), (px + 60 * sc, py + 90 * sc), (px - 10 * sc, py + 70 * sc)], fill=(250, 248, 235, int(255 * (1 - f))), outline=o)
    _face(d, cx, cy - 40 * sc, sc, mood, s, w=26, r=17, dx=58)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "JUST ONCE!", o)


def glasses(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 70 'উল্টো চশমা' (base/quote confusion: wrong direction)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    tilt = 0.25 * math.sin(t * 1.8)
    _limbs(d, cx, cy, sc, t, o, 260, 60, 150, s)
    def R(x, y):
        return (cx + (x * math.cos(tilt) - y * math.sin(tilt)) * sc, cy + (x * math.sin(tilt) + y * math.cos(tilt)) * sc)
    d.line([R(-260, -40), R(-330, -90)], fill=o, width=lw(sc, 14)); d.line([R(260, -40), R(330, -90)], fill=o, width=lw(sc, 14))
    for sgn, lbl, c in ((-1, "EUR", (90, 150, 240)), (1, "USD", (80, 200, 120))):
        ccx, ccy = R(sgn * 140, 0); rr = 120 * sc
        d.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), fill=col(c, s), outline=o, width=lw(sc, 12))
        if not s:
            d.text((ccx, ccy + 70 * sc), lbl, font=font(HEAD, int(40 * sc)), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)
        eyes(d, ccx, ccy - 20 * sc, sc, mood, 0, 0, 30, sil=s)
    d.arc((R(-30, -40)[0], R(-30, -40)[1], R(30, 20)[0], R(30, 20)[1]), 180, 360, fill=o, width=lw(sc, 12))
    if not s:
        mouth(d, cx, cy + 105 * sc, sc, mood, 30)
        _lab(d, cx, cy + 330 * sc, sc, "USD UP = BUY?", o)


VIL.update({"kite": kite, "donut": donut, "tollgate": tollgate, "kettle": kettle, "spring": spring, "phone": phone,
            "revdoor": revdoor, "snowman": snowman, "rulebook": rulebook, "glasses": glasses})


# ---------------- CASE 71-80
def pumpballoon(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 71 'ফোলানো বেলুন' (fake breakout: pokes above the level, then deflates)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    p = 0.5 + 0.5 * math.sin(t * 2.0); R = (170 + 45 * p) * sc
    by = cy - 60 * sc - 20 * sc * p
    d.line((cx, by + R * 1.05, cx + 25 * sc * math.sin(t * 3), cy + 300 * sc), fill=o, width=lw(sc, 6))
    if not s:
        d.line((cx - 260 * sc, cy - 150 * sc, cx + 260 * sc, cy - 150 * sc), fill=(255, 255, 255, 230), width=lw(sc, 8))
    d.ellipse((cx - R * 0.9, by - R, cx + R * 0.9, by + R), fill=col((240, 70, 90), s), outline=o, width=lw(sc, 10))
    d.polygon([(cx - 22 * sc, by + R + 18 * sc), (cx + 22 * sc, by + R + 18 * sc), (cx, by + R - 6 * sc)], fill=col((200, 50, 70), s), outline=o)
    if not s:
        d.ellipse((cx - R * 0.55, by - R * 0.75, cx - R * 0.25, by - R * 0.35), fill=(255, 255, 255, 170))
        for k in range(3):
            a = t * 6 + k * 2.1; x = cx + (R + 30 * sc) * math.cos(a); y = by + (R + 30 * sc) * math.sin(a)
            d.text((x, y), "~", font=font(HEAD, max(8, int(46 * sc))), fill=(255, 255, 255, 200), anchor="mm")
    _face(d, cx, by - 20 * sc, sc, mood, s, w=26, r=17, dx=55)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "BREAKOUT?", o)


def blankmap(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 72 'ফাঁকা ম্যাপ' (trading with no plan)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 210, 0, 230, s)
    w, h = 230 * sc, 250 * sc; f = 12 * sc * math.sin(t * 4)
    xs = [cx - w, cx - w / 3, cx + w / 3, cx + w]
    for i in range(3):
        dy = f if i % 2 else -f
        d.polygon([(xs[i], cy - h + dy), (xs[i + 1], cy - h - dy), (xs[i + 1], cy + h - dy), (xs[i], cy + h + dy)],
                  fill=col((245, 230, 190) if i % 2 == 0 else (230, 210, 165), s), outline=o)
    d.rectangle((cx - w, cy - h - abs(f), cx + w, cy + h + abs(f)), outline=o, width=lw(sc, 10))
    if not s:
        for k in range(5):
            x0 = cx - w * 0.8 + k * w * 0.38; y0 = cy + 130 * sc + 20 * sc * math.sin(k * 1.7)
            d.line((x0, y0, x0 + 40 * sc, y0 - 10 * sc), fill=(150, 120, 90, 200), width=lw(sc, 6))
        d.text((cx + w * 0.55, cy + 150 * sc), "?", font=font(HEAD, max(8, int(110 * sc))), fill=(220, 60, 60, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy - 90 * sc, sc, mood, s, w=26, r=17, dx=55)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "NO PLAN", o)


def yawnclock(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 73 'হাই তোলা ঘড়ি' (boredom trading)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 1.5); R = 220 * sc
    _limbs(d, cx, cy, sc, t * 0.5, o, 200, 40, 210, s)
    for sgn in (-1, 1):
        bx = cx + sgn * 150 * sc; d.ellipse((bx - 70 * sc, cy - R - 80 * sc, bx + 70 * sc, cy - R + 40 * sc), fill=col((240, 200, 60), s), outline=o, width=lw(sc, 8))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=col((250, 245, 230), s), outline=o, width=lw(sc, 12))
    if not s:
        for k in range(12):
            a = k * math.pi / 6; r0, r1 = R * 0.82, R * 0.92
            d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a)), fill=o, width=lw(sc, 6))
        a1 = t * 0.3; a2 = t * 1.6
        d.line((cx, cy, cx + R * 0.45 * math.sin(a1), cy - R * 0.45 * math.cos(a1)), fill=o, width=lw(sc, 10))
        d.line((cx, cy, cx + R * 0.7 * math.sin(a2), cy - R * 0.7 * math.cos(a2)), fill=(220, 60, 60, 255), width=lw(sc, 6))
        for k in range(3):
            q = fr(t * 0.4 + k / 3); zx = cx + (150 + 80 * q) * sc; zy = cy - (200 + 160 * q) * sc
            d.text((zx, zy), "Z", font=font(HEAD, max(8, int((40 + 30 * q) * sc))), fill=(150, 200, 255, int(255 * (1 - q))), anchor="mm")
    yw = 0.5 + 0.5 * math.sin(t * 1.3)
    eyes(d, cx, cy - 60 * sc, sc, "sad" if mood == "evil" else mood, 55, 0, 17, sil=s)
    if not s:
        d.ellipse((cx - 35 * sc, cy + 30 * sc, cx + 35 * sc, cy + (50 + 60 * yw) * sc), fill=(90, 30, 40, 255), outline=o, width=lw(sc, 5))
        _lab(d, cx, cy + 330 * sc, sc, "SO BORED...", o)


def camera(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 74 'ঝলকানো ক্যামেরা' (show-off trading for screenshots)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 230, 0, 170, s)
    d.rounded_rectangle((cx - 250 * sc, cy - 170 * sc, cx + 250 * sc, cy + 170 * sc), int(30 * sc), fill=col((60, 60, 75), s), outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 130 * sc, cy - 230 * sc, cx + 20 * sc, cy - 160 * sc), int(12 * sc), fill=col((60, 60, 75), s), outline=o, width=lw(sc, 8))
    fl = max(0.0, math.sin(t * 2.5)) ** 8
    d.rectangle((cx + 120 * sc, cy - 150 * sc, cx + 210 * sc, cy - 100 * sc), fill=col((255, 255, int(200 + 55 * fl)), s), outline=o, width=lw(sc, 5))
    d.ellipse((cx - 115 * sc, cy - 115 * sc, cx + 115 * sc, cy + 115 * sc), fill=col((40, 40, 55), s), outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - 80 * sc, cy - 80 * sc, cx + 80 * sc, cy + 80 * sc), fill=(70, 120, 200, 255), outline=o, width=lw(sc, 6))
        if fl > 0.2:
            for k in range(8):
                a = k * math.pi / 4; r0, r1 = 70 * sc, (70 + 160 * fl) * sc
                d.line((cx + 165 * sc + r0 * math.cos(a), cy - 125 * sc + r0 * math.sin(a), cx + 165 * sc + r1 * math.cos(a), cy - 125 * sc + r1 * math.sin(a)), fill=(255, 250, 180, int(255 * fl)), width=lw(sc, 7))
    eyes(d, cx, cy - 5 * sc, sc, mood, 38, 0, 15, sil=s)
    if not s:
        mouth(d, cx, cy + 205 * sc, sc, mood, 26)
        _lab(d, cx, cy + 330 * sc, sc, "SCREENSHOT!", o)


def signpost(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 75 'দুই-মুখো সাইনবোর্ড' (divergence: price up, RSI down)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sw = 6 * math.sin(t * 2)
    d.rectangle((cx - 18 * sc, cy - 260 * sc, cx + 18 * sc, cy + 300 * sc), fill=col((150, 105, 60), s), outline=o, width=lw(sc, 6))
    up = [(-20, -230), (240, -230), (300, -180), (240, -130), (-20, -130)]
    dn = [(20, -60), (-240, -60), (-300, -10), (-240, 40), (20, 40)]
    d.polygon(P(cx, cy + sw * sc, sc, up), fill=col((60, 190, 110), s), outline=o, width=lw(sc, 8))
    d.polygon(P(cx, cy - sw * sc, sc, dn), fill=col((230, 80, 80), s), outline=o, width=lw(sc, 8))
    if not s:
        d.text((cx + 120 * sc, cy - 180 * sc + sw * sc), "PRICE", font=font(HEAD, max(8, int(46 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)
        d.text((cx - 130 * sc, cy - 10 * sc - sw * sc), "RSI", font=font(HEAD, max(8, int(46 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)
    d.ellipse((cx - 120 * sc, cy + 60 * sc, cx + 120 * sc, cy + 280 * sc), fill=col((250, 220, 120), s), outline=o, width=lw(sc, 9))
    _face(d, cx, cy + 140 * sc, sc, mood, s, w=24, r=16, dx=48)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "UP OR DOWN?", o)


def octopair(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 76 'অনেক হাতের অক্টোপাস' (too many pairs open at once)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 2.5)
    labs = ["EUR", "GBP", "AUD", "NZD", "CAD", "JPY"]
    for k in range(6):
        a = math.pi * (0.12 + 0.76 * k / 5)
        pts = []
        for j in range(7):
            r = (120 + 45 * j) * sc; w = 0.25 * math.sin(t * 3 + k + j * 0.6)
            pts.append((cx - r * math.cos(a + w * j / 6), cy + 40 * sc + r * math.sin(a + w * j / 6) * 0.75))
        d.line(pts, fill=col((170, 90, 200), s), width=lw(sc, 34)); d.line(pts, fill=o, width=lw(sc, 4))
        if not s:
            ex, ey = pts[-1]
            d.rounded_rectangle((ex - 42 * sc, ey - 22 * sc, ex + 42 * sc, ey + 22 * sc), int(8 * sc), fill=(255, 255, 255, 255), outline=o, width=lw(sc, 4))
            d.text((ex, ey), labs[k], font=font(HEAD, max(8, int(28 * sc))), fill=INK + (255,), anchor="mm")
    d.ellipse((cx - 190 * sc, cy - 260 * sc, cx + 190 * sc, cy + 110 * sc), fill=col((185, 100, 215), s), outline=o, width=lw(sc, 10))
    if not s:
        for k in range(4):
            d.ellipse((cx + (-110 + 70 * k) * sc, cy - 200 * sc, cx + (-80 + 70 * k) * sc, cy - 170 * sc), fill=(220, 160, 240, 255))
    _face(d, cx, cy - 110 * sc, sc, mood, s, w=26, r=17, dx=58)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "ALL USD!", o)


def mask(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 77 'দুই মুখোশ' (demo calm vs real-money emotions)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.2); r = 4 * math.sin(t * 1.6)
    d.line((cx, cy + 180 * sc, cx, cy + 300 * sc), fill=o, width=lw(sc, 12))
    for sgn, c, lab in ((-1, (90, 170, 240), "DEMO"), (1, (240, 90, 90), "REAL")):
        mx = cx + sgn * 120 * sc; my = cy + sgn * r * sc
        d.ellipse((mx - 140 * sc, my - 190 * sc, mx + 140 * sc, my + 170 * sc), fill=col(c, s), outline=o, width=lw(sc, 10))
        if not s:
            d.text((mx, my + 120 * sc), lab, font=font(HEAD, max(8, int(36 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)
    if not s:
        # demo: calm smile ; real: scared
        eyes(d, cx - 120 * sc, cy - 60 * sc - r * sc, sc, "laugh", 45, 0, 14, sil=s)
        mouth(d, cx - 120 * sc, cy + 30 * sc - r * sc, sc, "laugh", 22)
        eyes(d, cx + 120 * sc, cy - 60 * sc + r * sc, sc, mood, 45, 0, 14, sil=s)
        mouth(d, cx + 120 * sc, cy + 30 * sc + r * sc, sc, "sad" if mood == "evil" else mood, 22)
        _lab(d, cx, cy + 340 * sc, sc, "SAME TRADER?", o)


def pingpong(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 78 'লাফানো পিং-পং বল' (flip-flopping buy/sell after every loss)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    ph = math.sin(t * 3.2); bx = cx + 170 * sc * ph; by = cy - 40 * sc - 140 * sc * abs(math.cos(t * 3.2))
    for sgn, c, lab in ((-1, (230, 70, 70), "SELL"), (1, (60, 180, 100), "BUY")):
        px = cx + sgn * 300 * sc
        d.line((px, cy + 60 * sc, px, cy + 230 * sc), fill=col((150, 105, 60), s), width=lw(sc, 22))
        d.ellipse((px - 75 * sc, cy - 110 * sc, px + 75 * sc, cy + 80 * sc), fill=col(c, s), outline=o, width=lw(sc, 8))
        if not s:
            d.text((px, cy - 15 * sc), lab, font=font(HEAD, max(8, int(36 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)
    if not s:
        for k in range(1, 4):
            q = ph - 0.12 * k * (1 if math.cos(t * 3.2) > 0 else -1)
            gx = cx + 170 * sc * q
            d.ellipse((gx - 30 * sc, by - 30 * sc, gx + 30 * sc, by + 30 * sc), fill=(255, 255, 255, 60 // k))
    R = 140 * sc
    d.ellipse((bx - R, by - R, bx + R, by + R), fill=col((250, 160, 60), s), outline=o, width=lw(sc, 10))
    _face(d, bx, by - 30 * sc, sc, mood, s, w=22, r=15, dx=45)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "FLIP IT!", o)


def dice(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 79 'গড়ানো পাশা' (random lot size every trade)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    a = 0.25 * math.sin(t * 2.4); cy += 15 * sc * abs(math.sin(t * 2.4))
    _limbs(d, cx, cy, sc, t, o, 200, 20, 200, s)
    S = 210 * sc
    cs = [(-S, -S), (S, -S), (S, S), (-S, S)]
    pts = [(cx + x * math.cos(a) - y * math.sin(a), cy - 40 * sc + x * math.sin(a) + y * math.cos(a)) for x, y in cs]
    d.polygon(pts, fill=col((250, 250, 245), s), outline=o)
    d.line(pts + [pts[0]], fill=o, width=lw(sc, 10))
    if not s:
        n = int(fr(t * 0.7) * 6) + 1
        spots = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
                 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]
        for x, y in spots:
            x, y = x * 95 * sc, y * 50 * sc + 120 * sc
            px = cx + x * math.cos(a) - y * math.sin(a); py = cy - 40 * sc + x * math.sin(a) + y * math.cos(a)
            d.ellipse((px - 18 * sc, py - 18 * sc, px + 18 * sc, py + 18 * sc), fill=(220, 50, 50, 255))
    _face(d, cx, cy - 130 * sc, sc, mood, s, w=24, r=16, dx=55)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "LOT x3?!", o)


def goldlock(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 80 'সোনার তালা' (the 'sure thing' trade)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.6)
    _limbs(d, cx, cy, sc, t, o, 210, 60, 230, s)
    d.arc((cx - 140 * sc, cy - 330 * sc, cx + 140 * sc, cy - 50 * sc), 180, 360, fill=col((170, 170, 180), s), width=lw(sc, 44))
    d.arc((cx - 140 * sc, cy - 330 * sc, cx + 140 * sc, cy - 50 * sc), 180, 360, fill=o, width=lw(sc, 6))
    d.line((cx - 140 * sc, cy - 190 * sc, cx - 140 * sc, cy - 110 * sc), fill=col((170, 170, 180), s), width=lw(sc, 44))
    d.line((cx + 140 * sc, cy - 190 * sc, cx + 140 * sc, cy - 110 * sc), fill=col((170, 170, 180), s), width=lw(sc, 44))
    d.rounded_rectangle((cx - 220 * sc, cy - 130 * sc, cx + 220 * sc, cy + 230 * sc), int(40 * sc), fill=col((240, 190, 40), s), outline=o, width=lw(sc, 10))
    if not s:
        q = fr(t * 0.5); x0 = cx - 260 * sc + 520 * sc * q
        d.polygon([(x0, cy - 130 * sc), (x0 + 60 * sc, cy - 130 * sc), (x0 - 40 * sc, cy + 230 * sc), (x0 - 100 * sc, cy + 230 * sc)], fill=(255, 250, 200, 55))
        d.ellipse((cx - 30 * sc, cy + 120 * sc, cx + 30 * sc, cy + 180 * sc), fill=INK + (255,))
        d.rectangle((cx - 12 * sc, cy + 150 * sc, cx + 12 * sc, cy + 210 * sc), fill=INK + (255,))
        for k in range(4):
            a = t * 2 + k * 1.57; sx = cx + 270 * sc * math.cos(a); sy = cy + 40 * sc + 200 * sc * math.sin(a)
            d.text((sx, sy), "*", font=font(HEAD, max(8, int(50 * sc))), fill=(255, 240, 120, 255), anchor="mm")
    _face(d, cx, cy - 40 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "100% SURE!", o)


VIL.update({"pumpballoon": pumpballoon, "blankmap": blankmap, "yawnclock": yawnclock, "camera": camera, "signpost": signpost,
            "octopair": octopair, "mask": mask, "pingpong": pingpong, "dice": dice, "goldlock": goldlock})


# ---------------- CASE 81-90
def hourglass(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 81 'বালুঘড়ি' (holding over the weekend)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 150, 0, 240, s)
    w, h = 190 * sc, 250 * sc
    d.rounded_rectangle((cx - w - 20 * sc, cy - h - 40 * sc, cx + w + 20 * sc, cy - h), int(12 * sc), fill=col((150, 95, 50), s), outline=o, width=lw(sc, 8))
    d.rounded_rectangle((cx - w - 20 * sc, cy + h, cx + w + 20 * sc, cy + h + 40 * sc), int(12 * sc), fill=col((150, 95, 50), s), outline=o, width=lw(sc, 8))
    gl = [(cx - w, cy - h), (cx + w, cy - h), (cx + 25 * sc, cy), (cx + w, cy + h), (cx - w, cy + h), (cx - 25 * sc, cy)]
    d.polygon(gl, fill=col((200, 230, 250), s), outline=o)
    if not s:
        q = fr(t * 0.15); top = 0.85 * (1 - q); bot = 0.15 + 0.7 * q
        yt = cy - h * top
        d.polygon([(cx - w * top, yt), (cx + w * top, yt), (cx + 22 * sc, cy - 6 * sc), (cx - 22 * sc, cy - 6 * sc)], fill=(235, 190, 90, 255))
        yb = cy + h * (1 - bot)
        d.polygon([(cx - w, cy + h), (cx + w, cy + h), (cx, yb)], fill=(235, 190, 90, 255))
        d.line((cx, cy, cx, yb), fill=(235, 190, 90, 255), width=lw(sc, 6))
    d.line(gl + [gl[0]], fill=o, width=lw(sc, 10))
    _face(d, cx, cy - 150 * sc, sc, mood, s, w=24, r=16, dx=50)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "HOLD IT!", o)


def chilli(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 82 'ঝাল মরিচ' (exotic pairs)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 6)
    _limbs(d, cx, cy, sc, t, o, 120, 20, 230, s)
    pts = []
    for k in range(21):
        u = k / 20.0; x = cx + (-80 + 60 * math.sin(u * 3.0)) * sc; y = cy + (-200 + 440 * u) * sc
        pts.append((x, y, (110 - 80 * u ** 1.5) * sc))
    left = [(x - r, y) for x, y, r in pts]; right = [(x + r, y) for x, y, r in pts[::-1]]
    d.polygon(left + right, fill=col((225, 45, 40), s), outline=o)
    d.line(left + right + [left[0]], fill=o, width=lw(sc, 10))
    d.polygon(P(cx, cy, sc, [(-150, -210), (-10, -210), (-40, -260), (-120, -260)]), fill=col((70, 160, 60), s), outline=o)
    d.line(P(cx, cy, sc, [(-80, -260), (-60, -330), (0, -350)]), fill=col((70, 160, 60), s), width=lw(sc, 14))
    if not s:
        d.ellipse((cx - 150 * sc, cy - 170 * sc, cx - 110 * sc, cy - 80 * sc), fill=(255, 255, 255, 140))
        for k in range(4):
            q = fr(t * 0.9 + k / 4); fx = cx + (90 + 40 * math.sin(k * 2 + t)) * sc; fy = cy - (220 + 160 * q) * sc
            d.ellipse((fx - 18 * sc * (1 - q), fy - 26 * sc * (1 - q), fx + 18 * sc * (1 - q), fy + 26 * sc * (1 - q)), fill=(255, 150, 40, int(255 * (1 - q))))
    _face(d, cx - 55 * sc, cy - 60 * sc, sc, mood, s, w=24, r=16, dx=45)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "BIG MOVES!", o)


def memo(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 83 'ভুলে যাওয়া চিরকুট' (forgotten pending order)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.5); tilt = 6 * math.sin(t * 1.5)
    _limbs(d, cx, cy, sc, t, o, 210, 30, 230, s)
    w, h = 210 * sc, 230 * sc; a = math.radians(tilt)
    def R(x, y):
        return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    d.polygon([R(-w, -h), R(w - 60 * sc, -h), R(w, -h + 60 * sc), R(w, h), R(-w, h)], fill=col((255, 235, 110), s), outline=o)
    d.line([R(-w, -h), R(w - 60 * sc, -h), R(w, -h + 60 * sc), R(w, h), R(-w, h), R(-w, -h)], fill=o, width=lw(sc, 10))
    d.polygon([R(w - 60 * sc, -h), R(w - 60 * sc, -h + 60 * sc), R(w, -h + 60 * sc)], fill=col((220, 195, 70), s), outline=o)
    if not s:
        d.ellipse([*R(-20 * sc, -h - 25 * sc), *R(20 * sc, -h + 15 * sc)], fill=(220, 50, 50, 255), outline=o, width=lw(sc, 4))
        d.text(R(0, 90 * sc), "BUY", font=font(HEAD, max(8, int(70 * sc))), fill=(60, 60, 200, 255), anchor="mm")
        d.text(R(0, 165 * sc), "@1.0850", font=font(HEAD, max(8, int(46 * sc))), fill=(60, 60, 200, 200), anchor="mm")
        for k in range(3):
            q = fr(t * 0.3 + k / 3)
            d.text((cx + (180 + 60 * q) * sc, cy - (260 + 120 * q) * sc), "z", font=font(HEAD, max(8, int((30 + 25 * q) * sc))), fill=(150, 200, 255, int(255 * (1 - q))), anchor="mm")
    _face(d, cx, cy - 80 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "LATER!", o)


def wifi(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 84 'ভাঙা wifi' (mental stop, connection drops)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 200, 80, 200, s)
    d.rounded_rectangle((cx - 230 * sc, cy + 20 * sc, cx + 230 * sc, cy + 190 * sc), int(30 * sc), fill=col((70, 75, 95), s), outline=o, width=lw(sc, 10))
    for sgn in (-1, 1):
        d.line((cx + sgn * 150 * sc, cy + 20 * sc, cx + sgn * 190 * sc, cy - 120 * sc), fill=o, width=lw(sc, 12))
    on = int(t * 2.2) % 3
    for k in range(3):
        r = (90 + 70 * k) * sc; c = (90, 200, 255) if (k <= on and not s) else (110, 110, 130)
        d.arc((cx - r, cy - 60 * sc - r, cx + r, cy - 60 * sc + r), 220, 320, fill=col(c, s), width=lw(sc, 22))
    d.ellipse((cx - 22 * sc, cy - 82 * sc, cx + 22 * sc, cy - 38 * sc), fill=col((90, 200, 255), s), outline=o)
    if not s:
        d.line((cx + 70 * sc, cy - 300 * sc, cx + 20 * sc, cy - 220 * sc, cx + 60 * sc, cy - 200 * sc, cx + 10 * sc, cy - 120 * sc), fill=(255, 70, 70, 255), width=lw(sc, 8))
        for k in range(4):
            on2 = (int(t * 4) + k) % 2
            d.ellipse((cx - 150 * sc + k * 40 * sc, cy + 150 * sc, cx - 130 * sc + k * 40 * sc, cy + 170 * sc), fill=(80, 255, 120, 255) if on2 else (60, 60, 60, 255))
    _face(d, cx + 40 * sc, cy + 95 * sc, sc, mood, s, w=24, r=16, dx=60)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "NO NEED!", o)


def trophy(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 85 'নকল ট্রফি' (fake 99% win rate)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy, sc, t, o, 180, -60, 250, s)
    g = col((240, 195, 50), s)
    for sgn in (-1, 1):
        d.arc((cx + sgn * 200 * sc - 80 * sc, cy - 220 * sc, cx + sgn * 200 * sc + 80 * sc, cy - 40 * sc), 0, 360, fill=o, width=lw(sc, 26))
        d.arc((cx + sgn * 200 * sc - 80 * sc, cy - 220 * sc, cx + sgn * 200 * sc + 80 * sc, cy - 40 * sc), 0, 360, fill=g, width=lw(sc, 14))
    d.chord((cx - 210 * sc, cy - 330 * sc, cx + 210 * sc, cy + 90 * sc), 0, 180, fill=g, outline=o, width=lw(sc, 10))
    d.rectangle((cx - 210 * sc, cy - 270 * sc, cx + 210 * sc, cy - 120 * sc), fill=g)
    d.line((cx - 210 * sc, cy - 270 * sc, cx - 210 * sc, cy - 120 * sc), fill=o, width=lw(sc, 10)); d.line((cx + 210 * sc, cy - 270 * sc, cx + 210 * sc, cy - 120 * sc), fill=o, width=lw(sc, 10))
    d.line((cx - 210 * sc, cy - 270 * sc, cx + 210 * sc, cy - 270 * sc), fill=o, width=lw(sc, 10))
    d.rectangle((cx - 40 * sc, cy + 90 * sc, cx + 40 * sc, cy + 160 * sc), fill=g, outline=o, width=lw(sc, 8))
    d.rounded_rectangle((cx - 130 * sc, cy + 160 * sc, cx + 130 * sc, cy + 230 * sc), int(10 * sc), fill=col((110, 70, 40), s), outline=o, width=lw(sc, 8))
    if not s:
        d.text((cx, cy + 195 * sc), "99%", font=font(HEAD, max(8, int(48 * sc))), fill=(255, 230, 120, 255), anchor="mm")
        d.line((cx + 60 * sc, cy - 260 * sc, cx + 120 * sc, cy - 60 * sc, cx + 70 * sc, cy + 40 * sc), fill=(90, 60, 20, 255), width=lw(sc, 5))
        sh = fr(t * 0.5); x = cx - 200 * sc + 400 * sc * sh
        d.line((x, cy - 260 * sc, x - 60 * sc, cy - 60 * sc), fill=(255, 255, 255, 140), width=lw(sc, 18))
    _face(d, cx, cy - 160 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 300 * sc, sc, "99% WIN!", o)


def yarn(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 86 'জট পাকানো সুতা' (chart clutter)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy, sc, t, o, 200, 0, 220, s)
    R = 220 * sc
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=col((90, 170, 230), s), outline=o, width=lw(sc, 10))
    if not s:
        for k in range(9):
            a = k * 0.7 + t * 0.2; r0 = R * 0.95
            x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a); x1, y1 = cx + r0 * math.cos(a + 2.4), cy + r0 * math.sin(a + 2.4)
            mx, my = (x0 + x1) / 2 + 60 * sc * math.cos(a * 3), (y0 + y1) / 2 + 60 * sc * math.sin(a * 2)
            d.line((x0, y0, mx, my, x1, y1), fill=(50, 110, 180, 255), width=lw(sc, 6), joint="curve")
        tx = [cx + R * 0.7, cy + R * 0.7]
        pts = [(tx[0] + (60 + 40 * k) * sc, tx[1] + 40 * sc * math.sin(t * 3 + k)) for k in range(6)]
        d.line([tuple(tx)] + pts, fill=(90, 170, 230, 255), width=lw(sc, 8), joint="curve")
        for k in range(4):
            y = cy - 260 * sc - k * 26 * sc
            d.line((cx - 260 * sc, y, cx + 260 * sc, y + 30 * sc * math.sin(k + t)), fill=(255, 255, 255, 120), width=lw(sc, 4))
    _face(d, cx, cy - 30 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "MORE LINES!", o)


def giftbox(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 87 'চকচকে উপহার বাক্স' (broker bonus trap)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 230, 40, 220, s)
    lid = 30 * sc * max(0, math.sin(t * 2))
    d.rectangle((cx - 220 * sc, cy - 120 * sc, cx + 220 * sc, cy + 220 * sc), fill=col((220, 60, 110), s), outline=o, width=lw(sc, 10))
    d.rectangle((cx - 250 * sc, cy - 200 * sc - lid, cx + 250 * sc, cy - 120 * sc - lid), fill=col((240, 80, 130), s), outline=o, width=lw(sc, 10))
    rb = col((255, 210, 60), s)
    d.rectangle((cx - 30 * sc, cy - 120 * sc, cx + 30 * sc, cy + 220 * sc), fill=rb, outline=o, width=lw(sc, 5))
    d.rectangle((cx - 30 * sc, cy - 200 * sc - lid, cx + 30 * sc, cy - 120 * sc - lid), fill=rb, outline=o, width=lw(sc, 5))
    for sgn in (-1, 1):
        xa, xb = sorted((cx + sgn * 10 * sc, cx + sgn * 120 * sc))
        d.ellipse((xa, cy - 280 * sc - lid, xb, cy - 200 * sc - lid), fill=rb, outline=o, width=lw(sc, 6))
    if not s:
        d.text((cx + 130 * sc, cy + 160 * sc), "$", font=font(HEAD, max(8, int(70 * sc))), fill=(255, 255, 255, 230), anchor="mm")
        for k in range(5):
            a = t * 2 + k * 1.26; r = 300 * sc
            x, y = cx + r * math.cos(a), cy - 60 * sc + r * 0.8 * math.sin(a)
            g = int(200 + 55 * math.sin(t * 6 + k))
            d.polygon([(x, y - 18 * sc), (x + 6 * sc, y), (x, y + 18 * sc), (x - 6 * sc, y)], fill=(255, 255, g, 230))
    _face(d, cx - 100 * sc, cy + 40 * sc, sc, mood, s, w=24, r=16, dx=48)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "FREE MONEY!", o)


def tape(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 88 'মাপার ফিতা' (pip vs point)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 3)
    _limbs(d, cx - 40 * sc, cy, sc, t, o, 190, 30, 200, s)
    R = 200 * sc; bx = cx - 40 * sc
    d.rounded_rectangle((bx - R, cy - R, bx + R, cy + R), int(60 * sc), fill=col((250, 200, 40), s), outline=o, width=lw(sc, 10))
    d.ellipse((bx - 55 * sc, cy + 10 * sc, bx + 55 * sc, cy + 120 * sc), outline=col((60, 60, 70), s), width=lw(sc, 9))
    ext = (170 + 90 * (0.5 + 0.5 * math.sin(t * 1.8))) * sc
    x0 = bx + R - 10 * sc; y0 = cy + R - 90 * sc
    d.rectangle((x0, y0, x0 + ext, y0 + 60 * sc), fill=col((255, 240, 170), s), outline=o, width=lw(sc, 6))
    d.rectangle((x0 + ext, y0 - 15 * sc, x0 + ext + 20 * sc, y0 + 75 * sc), fill=col((150, 150, 160), s), outline=o, width=lw(sc, 5))
    if not s:
        n = int(ext / (18 * sc))
        for k in range(1, n):
            x = x0 + k * 18 * sc; hh = 30 if k % 5 == 0 else 15
            d.line((x, y0, x, y0 + hh * sc), fill=o, width=lw(sc, 3))
        d.text((bx, cy + 160 * sc), "PIP=POINT?", font=font(HEAD, max(8, int(34 * sc))), fill=(60, 40, 10, 255), anchor="mm")
    _face(d, bx, cy - 100 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "SAME THING!", o)


def lamp(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 89 'জাদুর প্রদীপ' (paid 'magic' indicator)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.2)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 60, 160), (sgn * 80, 250)]), fill=o, width=lw(sc, 12))
    g = col((235, 180, 50), s)
    d.chord((cx - 220 * sc, cy - 80 * sc, cx + 220 * sc, cy + 200 * sc), 0, 180, fill=g, outline=o, width=lw(sc, 10))
    d.rectangle((cx - 220 * sc, cy + 50 * sc, cx + 220 * sc, cy + 60 * sc), fill=g)
    d.polygon(P(cx, cy, sc, [(180, 60), (340, -40), (360, -20), (230, 120)]), fill=g, outline=o)
    d.arc((cx - 330 * sc, cy - 40 * sc, cx - 170 * sc, cy + 140 * sc), 90, 270, fill=o, width=lw(sc, 14))
    d.ellipse((cx - 160 * sc, cy - 20 * sc, cx + 160 * sc, cy + 110 * sc), fill=g, outline=o, width=lw(sc, 8))
    d.ellipse((cx - 50 * sc, cy - 90 * sc, cx + 50 * sc, cy - 10 * sc), fill=g, outline=o, width=lw(sc, 8))
    if not s:
        for k in range(5):
            q = fr(t * 0.35 + k / 5); x = cx + (350 + 40 * math.sin(q * 6 + k)) * sc; y = cy - (40 + 380 * q) * sc; r = (25 + 55 * q) * sc
            d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 170, 255, int(170 * (1 - q))))
        ar = int(t * 1.2) % 2
        ax, ay = cx + 380 * sc, cy - 330 * sc
        if ar:
            d.polygon([(ax, ay - 50 * sc), (ax + 40 * sc, ay), (ax + 15 * sc, ay), (ax + 15 * sc, ay + 50 * sc), (ax - 15 * sc, ay + 50 * sc), (ax - 15 * sc, ay), (ax - 40 * sc, ay)], fill=(80, 220, 100, 255), outline=o)
        else:
            d.polygon([(ax, ay + 50 * sc), (ax + 40 * sc, ay), (ax + 15 * sc, ay), (ax + 15 * sc, ay - 50 * sc), (ax - 15 * sc, ay - 50 * sc), (ax - 15 * sc, ay), (ax - 40 * sc, ay)], fill=(240, 70, 70, 255), outline=o)
    _face(d, cx, cy + 45 * sc, sc, mood, s, w=24, r=16, dx=55)
    if not s:
        _lab(d, cx, cy + 320 * sc, sc, "MAGIC ARROW!", o)


def egomirror(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 90 'অহংকারী আয়না' (ego: refusing to admit a wrong trade)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 190, 20, 250, s)
    fr_ = col((200, 150, 60), s)
    d.ellipse((cx - 210 * sc, cy - 270 * sc, cx + 210 * sc, cy + 230 * sc), fill=fr_, outline=o, width=lw(sc, 10))
    d.ellipse((cx - 165 * sc, cy - 225 * sc, cx + 165 * sc, cy + 185 * sc), fill=col((190, 225, 245), s), outline=o, width=lw(sc, 6))
    if not s:
        sh = fr(t * 0.4); x = cx - 160 * sc + 320 * sc * sh
        d.line((x, cy - 200 * sc, x - 80 * sc, cy + 160 * sc), fill=(255, 255, 255, 150), width=lw(sc, 20))
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.35
            px, py = cx + 250 * sc * math.cos(a), cy - 20 * sc + 290 * sc * math.sin(a)
            d.polygon([(px, py - 40 * sc), (px + 22 * sc, py + 10 * sc), (px - 22 * sc, py + 10 * sc)], fill=(255, 210, 60, 255), outline=o)
    d.rectangle((cx - 30 * sc, cy + 230 * sc, cx + 30 * sc, cy + 260 * sc), fill=fr_, outline=o, width=lw(sc, 6))
    _face(d, cx, cy - 40 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "I'M RIGHT!", o)


VIL.update({"hourglass": hourglass, "chilli": chilli, "memo": memo, "wifi": wifi, "trophy": trophy,
            "yarn": yarn, "giftbox": giftbox, "tape": tape, "lamp": lamp, "egomirror": egomirror})


# ---------------- CASE 91-100
def blocktower(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 91 'নড়বড়ে টাওয়ার' (bad pyramiding: bigger lots on top)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sway = 0.06 * math.sin(t * 2.2)
    _limbs(d, cx, cy + 60 * sc, sc, t, o, 120, 60, 180, s)
    ws = [120, 160, 200, 250]; hs = 85; y = cy + 250 * sc
    cols = [(90, 170, 230), (120, 200, 120), (240, 190, 60), (230, 90, 80)]
    for i, w in enumerate(ws):
        off = math.sin(sway) * (i * hs) * sc * 1.4
        x0, x1 = cx - w * sc + off, cx + w * sc + off; y0 = y - hs * sc
        d.rounded_rectangle((x0, y0, x1, y), int(10 * sc), fill=col(cols[i], s), outline=o, width=lw(sc, 8))
        if not s:
            d.text(((x0 + x1) / 2, (y0 + y) / 2), f"{[0.1, 0.3, 0.6, 1.0][i]} lot", font=font(HEAD, max(8, int(34 * sc))), fill=(255, 255, 255, 230), anchor="mm")
        y = y0
    _face(d, cx + math.sin(sway) * 2 * hs * sc * 1.4, cy + 250 * sc - 2.5 * hs * sc, sc, mood, s, w=24, r=16, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "ADD MORE!", o)


def curtain(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 92 'ঢাকা পর্দা' (hiding equity behind balance)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 4 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 230, 40, 230, s)
    d.rectangle((cx - 260 * sc, cy - 280 * sc, cx + 260 * sc, cy - 250 * sc), fill=col((140, 90, 40), s), outline=o, width=lw(sc, 6))
    if not s:
        d.rounded_rectangle((cx - 120 * sc, cy - 130 * sc, cx + 120 * sc, cy + 40 * sc), int(14 * sc), fill=(250, 250, 250, 255), outline=o, width=lw(sc, 5))
        d.text((cx, cy - 90 * sc), "EQUITY", font=font(HEAD, max(8, int(36 * sc))), fill=(90, 90, 90, 255), anchor="mm")
        d.text((cx, cy - 30 * sc), "-$300", font=font(HEAD, max(8, int(56 * sc))), fill=(220, 50, 50, 255), anchor="mm")
    op = 0.35 + 0.1 * math.sin(t * 1.5)
    for sgn in (-1, 1):
        pts = [(cx + sgn * 250 * sc, cy - 250 * sc), (cx + sgn * 250 * sc * (1 - op) * 0.2, cy - 250 * sc)]
        for k in range(9):
            u = k / 8.0; x = cx + sgn * (250 * (1 - op) * 0.2 + 30 * math.sin(u * 9 + t * 2) * 0.3) * sc + sgn * 60 * u * sc
            pts.append((x, cy - 250 * sc + 500 * u * sc))
        pts.append((cx + sgn * 250 * sc, cy + 250 * sc))
        d.polygon(pts, fill=col((170, 40, 60), s), outline=o)
        if not s:
            for k in range(4):
                xx = cx + sgn * (90 + 45 * k) * sc
                d.line((xx, cy - 240 * sc, xx + sgn * 10 * sc, cy + 240 * sc), fill=(130, 25, 45, 255), width=lw(sc, 5))
    _face(d, cx - 160 * sc, cy - 60 * sc, sc, mood, s, w=22, r=15, dx=40)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "ALL GOOD!", o)


def oldpaper(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 93 'বাসি খবরের কাগজ' (stale analysis)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 2.4); fl = 14 * sc * math.sin(t * 3)
    _limbs(d, cx, cy, sc, t, o, 220, 40, 230, s)
    d.polygon([(cx - 230 * sc, cy - 250 * sc + fl), (cx + 230 * sc, cy - 250 * sc - fl), (cx + 230 * sc, cy + 230 * sc), (cx - 230 * sc, cy + 230 * sc)], fill=col((225, 215, 180), s), outline=o)
    d.line([(cx - 230 * sc, cy - 250 * sc + fl), (cx + 230 * sc, cy - 250 * sc - fl), (cx + 230 * sc, cy + 230 * sc), (cx - 230 * sc, cy + 230 * sc), (cx - 230 * sc, cy - 250 * sc + fl)], fill=o, width=lw(sc, 10))
    if not s:
        d.text((cx, cy - 200 * sc), "NEWS", font=font(HEAD, max(8, int(60 * sc))), fill=(60, 50, 40, 255), anchor="mm")
        d.line((cx - 200 * sc, cy - 160 * sc, cx + 200 * sc, cy - 160 * sc), fill=(60, 50, 40, 255), width=lw(sc, 5))
        for k in range(5):
            y = cy + (90 + 26 * k) * sc
            d.line((cx - 190 * sc, y, cx + (190 - 50 * (k % 2)) * sc, y), fill=(140, 125, 100, 255), width=lw(sc, 6))
        d.rounded_rectangle((cx + 60 * sc, cy - 150 * sc, cx + 215 * sc, cy - 105 * sc), int(8 * sc), fill=(220, 60, 60, 255))
        d.text((cx + 137 * sc, cy - 128 * sc), "3 DAYS OLD", font=font(HEAD, max(8, int(26 * sc))), fill=(255, 255, 255, 255), anchor="mm")
        for k in range(3):
            x = cx - 200 * sc + k * 160 * sc
            d.ellipse((x, cy + 180 * sc, x + 40 * sc, cy + 210 * sc), fill=(190, 160, 100, 160))
    _face(d, cx, cy - 30 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "STILL TRUE!", o)


def disguise(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 94 'ছদ্মবেশী টুপি' (turning an intraday loser into 'long-term')."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy + 40 * sc, sc, t, o, 160, 40, 220, s)
    hue = int(t * 0.8) % 3
    hc = [(90, 70, 150), (60, 130, 90), (170, 80, 50)][hue]
    d.ellipse((cx - 260 * sc, cy - 40 * sc, cx + 260 * sc, cy + 60 * sc), fill=col(hc, s), outline=o, width=lw(sc, 10))
    d.polygon([(cx - 150 * sc, cy), (cx + 150 * sc, cy), (cx + 120 * sc, cy - 260 * sc), (cx - 120 * sc, cy - 260 * sc)], fill=col(hc, s), outline=o)
    d.line([(cx - 150 * sc, cy), (cx - 120 * sc, cy - 260 * sc), (cx + 120 * sc, cy - 260 * sc), (cx + 150 * sc, cy)], fill=o, width=lw(sc, 10))
    d.rectangle((cx - 145 * sc, cy - 70 * sc, cx + 145 * sc, cy - 20 * sc), fill=col((240, 200, 60), s), outline=o, width=lw(sc, 6))
    if not s:
        d.text((cx, cy - 45 * sc), ["LONG-TERM", "INVEST", "HOLD"][hue], font=font(HEAD, max(8, int(32 * sc))), fill=(60, 40, 10, 255), anchor="mm")
        d.ellipse((cx - 120 * sc, cy + 90 * sc, cx - 20 * sc, cy + 150 * sc), outline=o, width=lw(sc, 7))
        d.ellipse((cx + 20 * sc, cy + 90 * sc, cx + 120 * sc, cy + 150 * sc), outline=o, width=lw(sc, 7))
        d.line((cx - 20 * sc, cy + 115 * sc, cx + 20 * sc, cy + 115 * sc), fill=o, width=lw(sc, 6))
        d.arc((cx - 110 * sc, cy + 150 * sc, cx + 110 * sc, cy + 240 * sc), 200, 340, fill=(40, 30, 30, 255), width=lw(sc, 14))
    _face(d, cx, cy - 160 * sc, sc, mood, s, w=24, r=16, dx=55)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "LONG-TERM!", o)


def rumorbubble(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 95 'গুজবের বুদবুদ' (trading on rumors)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    p = 0.5 + 0.5 * math.sin(t * 2.2); R = (190 + 25 * p) * sc
    cy += 8 * sc * math.sin(t * 1.7)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 60, 190), (sgn * 70, 280)]), fill=o, width=lw(sc, 12))
    d.ellipse((cx - R * 1.15, cy - R, cx + R * 1.15, cy + R * 0.85), fill=col((245, 245, 255), s), outline=o, width=lw(sc, 10))
    d.polygon([(cx - 60 * sc, cy + R * 0.7), (cx + 10 * sc, cy + R * 0.75), (cx - 110 * sc, cy + R * 1.15)], fill=col((245, 245, 255), s), outline=o)
    if not s:
        for k in range(3):
            q = fr(t * 0.6 + k / 3); x = cx - 220 * sc - 60 * q * sc; y = cy + 160 * sc - 200 * q * sc; r = (18 + 14 * k) * sc
            d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, int(255 * (1 - q))), width=lw(sc, 5))
        d.text((cx, cy + 90 * sc), "SHHH...", font=font(HEAD, max(8, int(40 * sc))), fill=(150, 90, 200, 255), anchor="mm")
        for k in range(3):
            x = cx + (230 + 40 * k) * sc; y = cy - (150 + 40 * k) * sc + 12 * sc * math.sin(t * 4 + k)
            d.text((x, y), "?", font=font(HEAD, max(8, int(50 * sc))), fill=(255, 255, 255, 220), anchor="mm")
    _face(d, cx, cy - 40 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "INSIDE NEWS!", o)


def rope(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 96 'ক্ষয়ে যাওয়া দড়ি' (a level touched too many times)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 240, -300), (sgn * 240, 80)]), fill=col((120, 80, 40), s), width=lw(sc, 30))
    sag = (30 + 15 * math.sin(t * 3)) * sc
    pts = [(cx - 240 * sc + 480 * sc * u / 20, cy - 60 * sc + sag * math.sin(math.pi * u / 20)) for u in range(21)]
    d.line(pts, fill=o, width=lw(sc, 44), joint="curve")
    d.line(pts, fill=col((215, 175, 110), s), width=lw(sc, 30), joint="curve")
    if not s:
        for i in range(0, 20, 2):
            x0, y0 = pts[i]; x1, y1 = pts[i + 1]
            d.line((x0, y0 - 12 * sc, x1, y1 + 12 * sc), fill=(170, 130, 70, 255), width=lw(sc, 5))
        mx, my = pts[10]
        d.rectangle((mx - 18 * sc, my - 16 * sc, mx + 18 * sc, my + 16 * sc), fill=(250, 220, 160, 255))
        for k in range(4):
            d.line((mx - 12 * sc + k * 8 * sc, my - 16 * sc, mx - 16 * sc + k * 9 * sc, my + 16 * sc), fill=(150, 110, 60, 255), width=lw(sc, 3))
        for k in range(5):
            x = cx - 160 * sc + k * 80 * sc
            d.text((x, cy + 40 * sc), "x", font=font(HEAD, max(8, int(40 * sc))), fill=(255, 230, 120, 255), anchor="mm")
    _face(d, cx, cy - 170 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        d.ellipse((cx - 140 * sc, cy - 290 * sc, cx + 140 * sc, cy - 50 * sc), outline=(0, 0, 0, 0))
        _lab(d, cx, cy + 330 * sc, sc, "STRONG LEVEL!", o)


def spook(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 97 'ভয়ের ভূত' (panic closing before the stop)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 18 * sc * math.sin(t * 2); wv = t * 4
    pts = [(cx - 200 * sc, cy)]
    for k in range(0, 181, 12):
        a = math.radians(180 + k); pts.append((cx + 200 * sc * math.cos(a), cy - 60 * sc + 230 * sc * math.sin(a)))
    pts.append((cx + 200 * sc, cy))
    for k in range(9):
        x = cx + 200 * sc - k * 50 * sc; y = cy + 230 * sc + (30 if k % 2 else -10) * sc * (1 + 0.3 * math.sin(wv + k))
        pts.append((x, y))
    d.polygon(pts, fill=col((240, 240, 250, ), s)[:3] + ((255 if s else 225),), outline=o)
    d.line(pts + [pts[0]], fill=o, width=lw(sc, 10))
    for sgn in (-1, 1):
        a = 25 * math.sin(t * 6)
        d.line(P(cx, cy, sc, [(sgn * 190, 40), (sgn * 290, -40 - sgn * a)]), fill=o, width=lw(sc, 12))
    if not s:
        d.ellipse((cx - 40 * sc, cy + 60 * sc, cx + 40 * sc, cy + 150 * sc), fill=(40, 30, 50, 255))
        for k in range(3):
            q = fr(t * 0.8 + k / 3)
            d.text((cx + (240 + 30 * q) * sc, cy - (140 + 90 * q) * sc), "!", font=font(HEAD, max(8, int((50 + 30 * q) * sc))), fill=(255, 80, 80, int(255 * (1 - q))), anchor="mm")
    _face(d, cx, cy - 60 * sc, sc, mood, s, w=28, r=19, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "CLOSE NOW!", o)


def tailor(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 98 'মাপমতো দর্জি' (curve fitting: perfect fit to the past)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy, sc, t, o, 180, 40, 230, s)
    d.ellipse((cx - 190 * sc, cy - 120 * sc, cx + 190 * sc, cy + 230 * sc), fill=col((200, 70, 90), s), outline=o, width=lw(sc, 10))
    d.ellipse((cx - 50 * sc, cy - 260 * sc, cx + 50 * sc, cy - 120 * sc), fill=col((170, 110, 70), s), outline=o, width=lw(sc, 8))
    if not s:
        for k in range(10):
            y = cy - 100 * sc + k * 32 * sc; xw = 150 * math.sqrt(max(0.05, 1 - ((y - cy - 55 * sc) / (175 * sc)) ** 2)) * sc
            d.line((cx - xw, y, cx + xw, y), fill=(240, 220, 120, 200), width=lw(sc, 3))
            for j in range(-3, 4):
                d.line((cx + j * 40 * sc, y - 6 * sc, cx + j * 40 * sc, y + 6 * sc), fill=(240, 220, 120, 200), width=lw(sc, 3))
        a = 0.35 * math.sin(t * 6)
        sx, sy = cx + 270 * sc, cy - 120 * sc
        for sgn in (-1, 1):
            ex, ey = sx + 120 * sc * math.cos(a * sgn + 0.4 * sgn), sy - 120 * sc * math.sin(a * sgn + 0.4 * sgn)
            d.line((sx, sy, ex, ey), fill=(190, 190, 200, 255), width=lw(sc, 12))
        d.ellipse((sx - 30 * sc, sy - 10 * sc, sx + 10 * sc, sy + 50 * sc), outline=(230, 70, 70, 255), width=lw(sc, 8))
        d.ellipse((sx - 10 * sc, sy + 10 * sc, sx + 30 * sc, sy + 70 * sc), outline=(230, 70, 70, 255), width=lw(sc, 8))
    _face(d, cx, cy + 40 * sc, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "PERFECT FIT!", o)


def briefcase(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 99 'চকচকে ব্রিফকেস' (fake account manager asking for the password)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.5)
    _limbs(d, cx, cy, sc, t, o, 250, 40, 180, s)
    d.rounded_rectangle((cx - 90 * sc, cy - 220 * sc, cx + 90 * sc, cy - 150 * sc), int(20 * sc), outline=col((60, 40, 20), s), width=lw(sc, 18))
    d.rounded_rectangle((cx - 260 * sc, cy - 160 * sc, cx + 260 * sc, cy + 180 * sc), int(30 * sc), fill=col((60, 45, 35), s), outline=o, width=lw(sc, 10))
    d.line((cx - 260 * sc, cy - 40 * sc, cx + 260 * sc, cy - 40 * sc), fill=col((40, 30, 25), s), width=lw(sc, 8))
    for sgn in (-1, 1):
        d.rectangle((cx + sgn * 170 * sc - 25 * sc, cy - 60 * sc, cx + sgn * 170 * sc + 25 * sc, cy - 20 * sc), fill=col((230, 190, 60), s), outline=o, width=lw(sc, 5))
    if not s:
        sh = fr(t * 0.5); x = cx - 240 * sc + 480 * sc * sh
        d.line((x, cy - 150 * sc, x - 60 * sc, cy + 170 * sc), fill=(255, 255, 255, 90), width=lw(sc, 22))
        d.rounded_rectangle((cx - 120 * sc, cy + 60 * sc, cx + 120 * sc, cy + 130 * sc), int(10 * sc), fill=(245, 245, 245, 255), outline=o, width=lw(sc, 4))
        d.text((cx, cy + 95 * sc), "PASSWORD?", font=font(HEAD, max(8, int(34 * sc))), fill=(200, 40, 40, 255), anchor="mm")
        for k in range(4):
            a = t * 2 + k * 1.57; r = 310 * sc
            x2, y2 = cx + r * math.cos(a), cy + r * 0.7 * math.sin(a)
            d.text((x2, y2), "$", font=font(HEAD, max(8, int(44 * sc))), fill=(120, 220, 120, 200), anchor="mm")
    _face(d, cx, cy - 110 * sc, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "TRUST ME!", o)


def bosscap(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 100 'চোরদের সর্দার' (the boss of all the thieves)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 220, 40, 230, s)
    d.ellipse((cx - 230 * sc, cy - 180 * sc, cx + 230 * sc, cy + 230 * sc), fill=col((45, 45, 60), s), outline=o, width=lw(sc, 10))
    d.rectangle((cx - 230 * sc, cy - 40 * sc, cx + 230 * sc, cy + 20 * sc), fill=col((20, 20, 30), s))
    d.ellipse((cx - 280 * sc, cy - 200 * sc, cx + 280 * sc, cy - 130 * sc), fill=col((30, 30, 40), s), outline=o, width=lw(sc, 8))
    d.polygon([(cx - 170 * sc, cy - 170 * sc), (cx + 170 * sc, cy - 170 * sc), (cx + 140 * sc, cy - 330 * sc), (cx, cy - 300 * sc), (cx - 140 * sc, cy - 330 * sc)], fill=col((30, 30, 40), s), outline=o)
    d.rectangle((cx - 165 * sc, cy - 200 * sc, cx + 165 * sc, cy - 170 * sc), fill=col((200, 40, 50), s))
    if not s:
        d.text((cx, cy - 250 * sc), "BOSS", font=font(HEAD, max(8, int(44 * sc))), fill=(255, 210, 60, 255), anchor="mm")
        for k in range(6):
            a = t * 1.5 + k * 1.047; r = 320 * sc
            x, y = cx + r * math.cos(a), cy + 20 * sc + r * 0.75 * math.sin(a)
            d.ellipse((x - 16 * sc, y - 16 * sc, x + 16 * sc, y + 16 * sc), fill=(20, 15, 25, 230))
            d.ellipse((x - 9 * sc, y - 5 * sc, x - 3 * sc, y + 1 * sc), fill=(255, 60, 60, 255)); d.ellipse((x + 3 * sc, y - 5 * sc, x + 9 * sc, y + 1 * sc), fill=(255, 60, 60, 255))
        d.text((cx, cy + 140 * sc), "100", font=font(HEAD, max(8, int(60 * sc))), fill=(255, 210, 60, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy - 10 * sc, sc, mood, s, w=28, r=18, dx=75)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "NO RULES!", o)


VIL.update({"blocktower": blocktower, "curtain": curtain, "oldpaper": oldpaper, "disguise": disguise, "rumorbubble": rumorbubble,
            "rope": rope, "spook": spook, "tailor": tailor, "briefcase": briefcase, "bosscap": bosscap})


# ---------------- CASE 101-110
def slingshot(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 101 'রাবারের গুলতি' (too much leverage)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    pull = 0.5 + 0.5 * math.sin(t * 2.5)
    wood = col((150, 95, 50), s)
    d.line(P(cx, cy, sc, [(0, 260), (0, 60)]), fill=o, width=lw(sc, 46)); d.line(P(cx, cy, sc, [(0, 255), (0, 65)]), fill=wood, width=lw(sc, 32))
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(0, 70), (sgn * 150, -200)]), fill=o, width=lw(sc, 44)); d.line(P(cx, cy, sc, [(0, 70), (sgn * 150, -200)]), fill=wood, width=lw(sc, 30))
    px, py = cx, cy + (-120 + 210 * pull) * sc
    band = col((230, 70, 70), s)
    for sgn in (-1, 1):
        d.line((cx + sgn * 150 * sc, cy - 200 * sc, px + sgn * 30 * sc, py), fill=band, width=lw(sc, 12))
    d.rounded_rectangle((px - 50 * sc, py - 22 * sc, px + 50 * sc, py + 22 * sc), int(10 * sc), fill=col((90, 60, 40), s), outline=o, width=lw(sc, 6))
    if not s:
        d.text((px, py), "x100", font=font(HEAD, max(8, int(30 * sc))), fill=(255, 220, 80, 255), anchor="mm")
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 60, 170), (sgn * 170, 120 - 30 * math.sin(t * 4))]), fill=o, width=lw(sc, 10))
    d.ellipse((cx - 95 * sc, cy + 90 * sc, cx + 95 * sc, cy + 270 * sc), fill=col((175, 115, 65), s), outline=o, width=lw(sc, 8))
    _face(d, cx, cy + 175 * sc, sc, mood, s, w=24, r=16, dx=50)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "MORE POWER!", o)


def brakebike(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 102 'ব্রেক-ছাড়া সাইকেল' (no stop loss)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 6 * sc * math.sin(t * 6)
    R = 110 * sc; spin = t * 6
    for wx in (-180, 180):
        x = cx + wx * sc; y = cy + 150 * sc
        d.ellipse((x - R, y - R, x + R, y + R), outline=o, width=lw(sc, 14))
        if not s:
            for k in range(6):
                a = spin + k * math.pi / 3
                d.line((x, y, x + R * 0.9 * math.cos(a), y + R * 0.9 * math.sin(a)), fill=(120, 120, 130, 255), width=lw(sc, 4))
    fr_ = col((40, 150, 220), s)
    pts = [(-180, 150), (-40, -10), (120, -10), (180, 150)]
    d.line(P(cx, cy, sc, pts), fill=o, width=lw(sc, 24)); d.line(P(cx, cy, sc, pts), fill=fr_, width=lw(sc, 14))
    d.line(P(cx, cy, sc, [(-40, -10), (20, 150), (120, -10)]), fill=o, width=lw(sc, 14))
    d.line(P(cx, cy, sc, [(120, -10), (150, -90), (210, -100)]), fill=o, width=lw(sc, 12))
    d.rounded_rectangle((cx - 90 * sc, cy - 50 * sc, cx + 10 * sc, cy - 20 * sc), int(10 * sc), fill=col((50, 40, 40), s))
    if not s:
        d.line((cx + 215 * sc, cy - 120 * sc, cx + 250 * sc, cy - 80 * sc), fill=(230, 60, 60, 255), width=lw(sc, 8))
        d.line((cx + 250 * sc, cy - 120 * sc, cx + 215 * sc, cy - 80 * sc), fill=(230, 60, 60, 255), width=lw(sc, 8))
        for k in range(3):
            y = cy + (40 + 50 * k) * sc
            d.line((cx - 330 * sc - 30 * k * sc, y, cx - 270 * sc, y), fill=(255, 255, 255, 160), width=lw(sc, 5))
    d.ellipse((cx - 60 * sc, cy - 250 * sc, cx + 140 * sc, cy - 50 * sc), fill=col((255, 200, 90), s), outline=o, width=lw(sc, 8))
    _face(d, cx + 40 * sc, cy - 150 * sc, sc, mood, s, w=26, r=17, dx=55)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "NO BRAKES!", o)


def well(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 103 'অতল কূপ' (re-depositing to recover losses)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    stone = col((140, 140, 150), s)
    d.rectangle((cx - 220 * sc, cy - 40 * sc, cx + 220 * sc, cy + 230 * sc), fill=stone, outline=o, width=lw(sc, 10))
    if not s:
        for r in range(4):
            y = cy - 40 * sc + r * 67 * sc
            d.line((cx - 220 * sc, y, cx + 220 * sc, y), fill=(100, 100, 110, 255), width=lw(sc, 4))
            for k in range(5):
                x = cx - 220 * sc + (k * 100 + (50 if r % 2 else 0)) * sc
                d.line((x, y, x, y + 67 * sc), fill=(100, 100, 110, 255), width=lw(sc, 4))
    d.ellipse((cx - 220 * sc, cy - 90 * sc, cx + 220 * sc, cy + 10 * sc), fill=col((15, 10, 20), s), outline=o, width=lw(sc, 10))
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 200, -40), (sgn * 200, -280)]), fill=o, width=lw(sc, 18))
    d.polygon([(cx - 260 * sc, cy - 270 * sc), (cx + 260 * sc, cy - 270 * sc), (cx, cy - 360 * sc)], fill=col((170, 60, 50), s), outline=o)
    if not s:
        for k in range(3):
            q = fr(t * 0.7 + k / 3)
            x = cx + (-60 + 60 * k) * sc; y = cy - 200 * sc + 160 * q * sc
            d.text((x, y), "$", font=font(HEAD, max(8, int((50 - 25 * q) * sc))), fill=(120, 220, 120, int(255 * (1 - q))), anchor="mm")
    _face(d, cx, cy + 120 * sc, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "DEPOSIT MORE!", o)


def quicksand(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 104 'চোরাবালি' (sunk cost: can't let go)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sand = col((215, 175, 95), s)
    d.ellipse((cx - 300 * sc, cy - 40 * sc, cx + 300 * sc, cy + 240 * sc), fill=sand, outline=o, width=lw(sc, 10))
    if not s:
        for k in range(3):
            r = (fr(t * 0.5 + k / 3)) * 260 * sc
            d.ellipse((cx - r, cy + 100 * sc - r * 0.42, cx + r, cy + 100 * sc + r * 0.42), outline=(170, 130, 60, 255), width=lw(sc, 5))
        for k in range(4):
            a = k * 1.6 + t * 0.3
            x = cx + 200 * sc * math.cos(a); y = cy + 100 * sc + 80 * sc * math.sin(a)
            d.ellipse((x - 8 * sc, y - 8 * sc, x + 8 * sc, y + 8 * sc), fill=(180, 140, 70, 255))
    sink = 30 * sc * math.sin(t * 1.2)
    d.ellipse((cx - 150 * sc, cy - 160 * sc + sink, cx + 150 * sc, cy + 110 * sc + sink), fill=sand, outline=o, width=lw(sc, 10))
    for sgn in (-1, 1):
        a = 30 * math.sin(t * 3 + sgn)
        d.line(P(cx, cy, sc, [(sgn * 140, -30), (sgn * 240, -150 - a)]), fill=o, width=lw(sc, 12))
    _face(d, cx, cy - 40 * sc + sink, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "STAY LONGER!", o)


def raincloud(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 105 'মন খারাপের মেঘ' (trading in a bad mood)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 10 * sc * math.sin(t * 1.8)
    c = col((90, 95, 120), s)
    for (x, y, r) in ((-150, 20, 110), (0, -40, 150), (150, 20, 110), (-60, 60, 110), (80, 60, 110)):
        d.ellipse((cx + (x - r) * sc, cy + (y - r) * sc, cx + (x + r) * sc, cy + (y + r) * sc), fill=o)
    for (x, y, r) in ((-150, 20, 100), (0, -40, 140), (150, 20, 100), (-60, 60, 100), (80, 60, 100)):
        d.ellipse((cx + (x - r) * sc, cy + (y - r) * sc, cx + (x + r) * sc, cy + (y + r) * sc), fill=c)
    if not s:
        for k in range(9):
            q = fr(t * 1.4 + k * 0.37); x = cx + (-200 + 50 * k) * sc; y = cy + (170 + 120 * q) * sc
            d.line((x, y, x - 8 * sc, y + 30 * sc), fill=(120, 170, 240, int(255 * (1 - q))), width=lw(sc, 6))
        if fr(t * 0.4) < 0.06:
            d.polygon([(cx + 40 * sc, cy + 120 * sc), (cx - 10 * sc, cy + 220 * sc), (cx + 30 * sc, cy + 220 * sc), (cx - 20 * sc, cy + 320 * sc), (cx + 80 * sc, cy + 190 * sc), (cx + 40 * sc, cy + 190 * sc)], fill=(255, 230, 90, 255))
    _face(d, cx, cy + 10 * sc, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "TRADE IT AWAY!", o)


def ladder(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 106 'স্বপ্নের সিঁড়ি' (unrealistic expectations)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sway = 6 * sc * math.sin(t * 2)
    rail = col((200, 150, 255), s)
    for sgn in (-1, 1):
        d.line((cx + sgn * 120 * sc - sway, cy + 260 * sc, cx + sgn * 80 * sc + sway, cy - 330 * sc), fill=o, width=lw(sc, 28))
        d.line((cx + sgn * 120 * sc - sway, cy + 260 * sc, cx + sgn * 80 * sc + sway, cy - 330 * sc), fill=rail, width=lw(sc, 16))
    for k in range(7):
        u = k / 6.0; y = cy + 230 * sc - 540 * sc * u; w = (120 - 40 * u) * sc
        d.line((cx - w, y, cx + w, y), fill=o, width=lw(sc, 20)); d.line((cx - w, y, cx + w, y), fill=col((255, 220, 120), s), width=lw(sc, 10))
        if not s and k > 0:
            d.text((cx + w + 40 * sc, y), f"+{10 * k}%", font=font(HEAD, max(8, int(26 * sc))), fill=(255, 255, 255, 200), anchor="mm")
    if not s:
        for k in range(5):
            a = t * 2 + k * 1.25
            x = cx + 30 * sc * math.cos(a); y = cy - 360 * sc + 18 * sc * math.sin(a)
            d.text((x + (k - 2) * 30 * sc, y), "*", font=font(HEAD, max(8, int(40 * sc))), fill=(255, 240, 150, 220), anchor="mm")
    d.ellipse((cx - 85 * sc, cy - 120 * sc, cx + 85 * sc, cy + 40 * sc), fill=col((230, 210, 255), s), outline=o, width=lw(sc, 8))
    _face(d, cx, cy - 40 * sc, sc, mood, s, w=20, r=14, dx=40)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "10% A DAY!", o)


def window(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 107 'পাশের জানালা' (comparing with others)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 5 * sc * math.sin(t * 2)
    _limbs(d, cx, cy, sc, t, o, 230, 40, 230, s)
    d.rectangle((cx - 210 * sc, cy - 260 * sc, cx + 210 * sc, cy + 220 * sc), fill=col((170, 110, 60), s), outline=o, width=lw(sc, 12))
    d.rectangle((cx - 180 * sc, cy - 230 * sc, cx + 180 * sc, cy + 190 * sc), fill=col((255, 225, 140), s), outline=o, width=lw(sc, 6))
    if not s:
        pts = [(cx - 160 * sc + k * 40 * sc, cy + 120 * sc - (k * 30 + 25 * math.sin(k + t)) * sc) for k in range(9)]
        d.line(pts, fill=(40, 170, 80, 255), width=lw(sc, 10), joint="curve")
        d.text((cx + 100 * sc, cy - 190 * sc), "+$$$", font=font(HEAD, max(8, int(44 * sc))), fill=(40, 150, 70, 255), anchor="mm")
    d.line((cx, cy - 230 * sc, cx, cy + 190 * sc), fill=o, width=lw(sc, 10))
    d.line((cx - 180 * sc, cy - 20 * sc, cx + 180 * sc, cy - 20 * sc), fill=o, width=lw(sc, 10))
    op = 0.5 + 0.5 * math.sin(t * 1.5)
    for sgn in (-1, 1):
        x0 = cx + sgn * 210 * sc; x1 = cx + sgn * (210 + 80 * op) * sc
        d.polygon([(x0, cy - 260 * sc), (x1, cy - 240 * sc), (x1, cy + 200 * sc), (x0, cy + 220 * sc)], fill=col((60, 140, 200), s), outline=o)
    _face(d, cx, cy + 60 * sc, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "LOOK AT HIM!", o)


def pricetag(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 108 'সস্তা দামের ট্যাগ' (low price = cheap myth)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sw = 0.12 * math.sin(t * 2.4)
    def rot(x, y):
        return cx + x * math.cos(sw) - y * math.sin(sw), cy + x * math.sin(sw) + y * math.cos(sw)
    pts = [rot(x * sc, y * sc) for (x, y) in ((-160, -230), (160, -230), (220, -140), (220, 230), (-220, 230), (-220, -140))]
    d.polygon(pts, fill=col((240, 70, 70), s), outline=o)
    d.line(pts + [pts[0]], fill=o, width=lw(sc, 10))
    hx, hy = rot(0, -160 * sc)
    d.ellipse((hx - 22 * sc, hy - 22 * sc, hx + 22 * sc, hy + 22 * sc), fill=(0, 0, 0, 0) if s else (250, 240, 230, 255), outline=o, width=lw(sc, 6))
    d.line((hx, hy - 22 * sc, cx, cy - 340 * sc), fill=o, width=lw(sc, 6))
    if not s:
        tx, ty = rot(0, 150 * sc)
        d.text((tx, ty), "$1", font=font(HEAD, max(8, int(80 * sc))), fill=(255, 255, 255, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
        sx, sy = rot(120 * sc, -100 * sc)
        d.text((sx, sy), "SALE", font=font(HEAD, max(8, int(30 * sc))), fill=(255, 230, 90, 255), anchor="mm")
    fx, fy = rot(0, 20 * sc)
    _face(d, fx, fy, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "SO CHEAP!", o)


def spoon(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 109 'ছোট্ট চামচ' (small sample size)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.6)
    metal = col((200, 205, 215), s)
    d.line(P(cx, cy, sc, [(0, 60), (0, 290)]), fill=o, width=lw(sc, 44)); d.line(P(cx, cy, sc, [(0, 65), (0, 285)]), fill=metal, width=lw(sc, 28))
    d.ellipse((cx - 150 * sc, cy - 230 * sc, cx + 150 * sc, cy + 90 * sc), fill=metal, outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - 110 * sc, cy - 200 * sc, cx - 40 * sc, cy - 120 * sc), fill=(250, 250, 255, 200))
        for k in range(3):
            x = cx + (-60 + 60 * k) * sc
            d.text((x, cy + 40 * sc), "W", font=font(HEAD, max(8, int(38 * sc))), fill=(40, 170, 80, 255), anchor="mm")
        for k in range(3):
            q = fr(t * 0.6 + k / 3)
            d.line((cx + (-40 + 40 * k) * sc, cy - 250 * sc - 60 * q * sc, cx + (-30 + 40 * k) * sc, cy - 290 * sc - 60 * q * sc), fill=(255, 255, 255, int(200 * (1 - q))), width=lw(sc, 6))
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 140, -60), (sgn * 250, -120 - 25 * math.sin(t * 4 + sgn))]), fill=o, width=lw(sc, 12))
    _face(d, cx, cy - 80 * sc, sc, mood, s, w=26, r=17, dx=65)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "3 WINS = PERFECT!", o)


def moneybag(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 110 'লাভের টাকার থলে' (house money effect)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    cy += 8 * sc * math.sin(t * 2.2); jig = 0.1 * math.sin(t * 5)
    _limbs(d, cx, cy + 40 * sc, sc, t, o, 210, 60, 210, s)
    bag = col((200, 160, 80), s)
    d.ellipse((cx - 220 * sc, cy - 120 * sc, cx + 220 * sc, cy + 240 * sc), fill=bag, outline=o, width=lw(sc, 10))
    d.polygon([(cx - 80 * sc, cy - 110 * sc), (cx + 80 * sc, cy - 110 * sc), (cx + 130 * sc, cy - 230 * sc), (cx - 130 * sc, cy - 230 * sc)], fill=bag, outline=o)
    d.line((cx - 90 * sc, cy - 115 * sc, cx + 90 * sc, cy - 115 * sc), fill=col((150, 60, 40), s), width=lw(sc, 16))
    if not s:
        d.text((cx, cy + 195 * sc), "FREE $", font=font(HEAD, max(8, int(46 * sc))), fill=(60, 120, 40, 255), anchor="mm")
        for k in range(4):
            q = fr(t * 0.8 + k / 4); a = -1.2 + k * 0.8 + jig
            x = cx + (120 + 160 * q) * sc * math.cos(a); y = cy - 200 * sc - 120 * q * sc
            d.ellipse((x - 18 * sc, y - 18 * sc, x + 18 * sc, y + 18 * sc), fill=(250, 210, 60, int(255 * (1 - q))), outline=(150, 110, 20, int(255 * (1 - q))), width=lw(sc, 3))
    _face(d, cx, cy + 20 * sc, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "FREE MONEY!", o)


VIL.update({"slingshot": slingshot, "brakebike": brakebike, "well": well, "quicksand": quicksand, "raincloud": raincloud,
            "ladder": ladder, "window": window, "pricetag": pricetag, "spoon": spoon, "moneybag": moneybag})


# ---------------- CASE 111-118
def trafficlight(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 111 'আটকে থাকা ট্রাফিক বাতি' (analysis paralysis)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    d.rectangle((cx - 18 * sc, cy + 150 * sc, cx + 18 * sc, cy + 300 * sc), fill=col((70, 70, 80), s), outline=o, width=lw(sc, 6))
    d.rounded_rectangle((cx - 120 * sc, cy - 300 * sc, cx + 120 * sc, cy + 160 * sc), int(40 * sc), fill=col((45, 45, 55), s), outline=o, width=lw(sc, 10))
    on = int(t * 1.2) % 2
    for k, (c, lit) in enumerate((((240, 60, 60), True), ((250, 200, 50), on == 1), ((60, 200, 90), False))):
        y = cy + (-215 + 140 * k) * sc
        cc = c if lit else tuple(v // 3 for v in c)
        d.ellipse((cx - 55 * sc, y - 55 * sc, cx + 55 * sc, y + 55 * sc), fill=col(cc, s), outline=o, width=lw(sc, 6))
        if lit and not s:
            d.ellipse((cx - 75 * sc, y - 75 * sc, cx + 75 * sc, y + 75 * sc), outline=c + (90,), width=lw(sc, 10))
    _face(d, cx, cy - 215 * sc, sc, mood, s, w=20, r=13, dx=28)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 120, -60), (sgn * 220, -140 + 20 * math.sin(t * 3 + sgn))]), fill=o, width=lw(sc, 12))
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "WAIT MORE!", o)


def ballchain(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 112 'শিকল-বাঁধা বল' (anchoring to entry price)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    sw = 12 * sc * math.sin(t * 1.6)
    for k in range(7):
        x = cx - 340 * sc + k * 40 * sc + sw * k / 7; y = cy + 210 * sc - k * 6 * sc
        if k % 2:
            d.ellipse((x - 22 * sc, y - 12 * sc, x + 22 * sc, y + 12 * sc), outline=col((150, 150, 160), s), width=lw(sc, 8))
        else:
            d.ellipse((x - 12 * sc, y - 22 * sc, x + 12 * sc, y + 22 * sc), outline=col((150, 150, 160), s), width=lw(sc, 8))
    d.ellipse((cx - 190 * sc + sw, cy - 40 * sc, cx + 170 * sc + sw, cy + 320 * sc), fill=col((60, 60, 75), s), outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - 120 * sc + sw, cy + 10 * sc, cx - 40 * sc + sw, cy + 80 * sc), fill=(130, 130, 150, 255))
        d.text((cx - 10 * sc + sw, cy + 262 * sc), "ENTRY", font=font(HEAD, max(8, int(40 * sc))), fill=(255, 220, 90, 255), anchor="mm")
    _face(d, cx - 10 * sc + sw, cy + 105 * sc, sc, mood, s, w=26, r=17, dx=70)
    if not s:
        _lab(d, cx, cy + 360 * sc, sc, "HOLD IT!", o)


def mushroom(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 113 'দ্বিগুণ ব্যাঙের ছাতা' (martingale doubling)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    g = 1 + 0.08 * math.sin(t * 2.2)
    d.rounded_rectangle((cx - 80 * sc, cy - 20 * sc, cx + 80 * sc, cy + 280 * sc), int(40 * sc), fill=col((245, 235, 215), s), outline=o, width=lw(sc, 10))
    R = 260 * sc * g
    d.pieslice((cx - R, cy - 0.95 * R - 10 * sc, cx + R, cy + 0.95 * R - 10 * sc), 180, 360, fill=col((220, 60, 60), s), outline=o, width=lw(sc, 10))
    if not s:
        for (x, y, r) in ((-140, -90, 34), (0, -170, 40), (140, -90, 34), (-60, -60, 24), (75, -50, 22)):
            d.ellipse((cx + x * sc * g - r * sc, cy + y * sc * g - r * sc, cx + x * sc * g + r * sc, cy + y * sc * g + r * sc), fill=(255, 245, 235, 255))
        d.text((cx, cy - 230 * sc * g), "x2", font=font(HEAD, max(8, int(52 * sc))), fill=(255, 230, 90, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy + 110 * sc, sc, mood, s, w=24, r=16, dx=42)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 78, 140), (sgn * 180, 90 - 30 * math.sin(t * 4 + sgn))]), fill=o, width=lw(sc, 12))
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "DOUBLE IT!", o)


def hamsterwheel(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 114 'দৌড়ানো চাকা' (1-minute scalping treadmill)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    R = 230 * sc; spin = t * 5
    d.line((cx, cy, cx - 160 * sc, cy + 290 * sc), fill=o, width=lw(sc, 16)); d.line((cx, cy, cx + 160 * sc, cy + 290 * sc), fill=o, width=lw(sc, 16))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=o, width=lw(sc, 20))
    d.ellipse((cx - R + 8 * sc, cy - R + 8 * sc, cx + R - 8 * sc, cy + R - 8 * sc), outline=col((240, 170, 60), s), width=lw(sc, 10))
    for k in range(16):
        a = spin + k * math.pi / 8
        d.line((cx + (R - 30 * sc) * math.cos(a), cy + (R - 30 * sc) * math.sin(a), cx + R * math.cos(a), cy + R * math.sin(a)), fill=col((120, 90, 50), s), width=lw(sc, 8))
    d.ellipse((cx - 22 * sc, cy - 22 * sc, cx + 22 * sc, cy + 22 * sc), fill=o)
    bob = 10 * sc * abs(math.sin(t * 10))
    d.ellipse((cx - 110 * sc, cy + 30 * sc - bob, cx + 110 * sc, cy + 200 * sc - bob), fill=col((235, 200, 160), s), outline=o, width=lw(sc, 8))
    for sgn in (-1, 1):
        ph = math.sin(t * 10 + (0 if sgn > 0 else math.pi))
        d.line((cx + sgn * 40 * sc, cy + 185 * sc - bob, cx + sgn * 40 * sc + 40 * ph * sc, cy + 215 * sc), fill=o, width=lw(sc, 10))
    if not s:
        d.text((cx, cy - 150 * sc), "1m", font=font(HEAD, max(8, int(60 * sc))), fill=(255, 230, 90, 255), anchor="mm", stroke_width=lw(sc, 4), stroke_fill=o)
    _face(d, cx, cy + 110 * sc - bob, sc, mood, s, w=24, r=16, dx=50)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "RUN FASTER!", o)


def slide(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 115 'পিছলা স্লাইড' (lower highs, lower lows)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    for x in (-230, -150):
        d.line(P(cx, cy, sc, [(x, -260), (x, 280)]), fill=o, width=lw(sc, 14))
    for k in range(5):
        y = -230 + 110 * k
        d.line(P(cx, cy, sc, [(-230, y), (-150, y)]), fill=o, width=lw(sc, 10))
    pts = [(-150, -250)]
    for k in range(1, 9):
        x = -150 + 50 * k; y = -250 + 60 * k + (30 if k % 2 else -10)
        pts.append((x, y))
    pts.append((270, 280))
    top = P(cx, cy, sc, pts); bot = P(cx, cy, sc, [(x, y + 130) for x, y in pts])
    d.polygon(top + bot[::-1], fill=col((60, 180, 230), s), outline=o)
    d.line(top, fill=o, width=lw(sc, 10), joint="curve")
    if not s:
        d.line(P(cx, cy, sc, [(x, y + 20) for x, y in pts]), fill=(200, 240, 255, 200), width=lw(sc, 6), joint="curve")
        q = fr(t * 0.5); i = min(len(pts) - 2, int(q * (len(pts) - 1)))
        x = cx + pts[i][0] * sc; y = cy + pts[i][1] * sc - 30 * sc
        d.text((x, y), "LH", font=font(HEAD, max(8, int(32 * sc))), fill=(255, 80, 80, 255), anchor="mm", stroke_width=lw(sc, 3), stroke_fill=o)
    _face(d, cx + 50 * sc, cy + 75 * sc, sc, mood, s, w=22, r=15, dx=40)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "BUY THE BOUNCE!", o)


def remote(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 116 'রিওয়াইন্ড রিমোট' (hindsight bias)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    tilt = 8 * sc * math.sin(t * 2)
    d.rounded_rectangle((cx - 120 * sc + tilt, cy - 300 * sc, cx + 120 * sc + tilt, cy + 280 * sc), int(50 * sc), fill=col((50, 55, 70), s), outline=o, width=lw(sc, 10))
    if not s:
        d.ellipse((cx - 30 * sc + tilt, cy - 270 * sc, cx + 30 * sc + tilt, cy - 210 * sc), fill=(230, 60, 60, 255))
        bx, by = cx + tilt, cy + 150 * sc
        pr = 1 if fr(t * 0.8) < 0.5 else 0
        d.rounded_rectangle((bx - 80 * sc, by - 45 * sc + pr * 6 * sc, bx + 80 * sc, by + 45 * sc + pr * 6 * sc), int(18 * sc), fill=(255, 200, 70, 255), outline=o, width=lw(sc, 5))
        for k in (0, 1):
            x0 = bx + (-10 - 40 * k) * sc
            d.polygon([(x0 + 30 * sc, by - 25 * sc), (x0 + 30 * sc, by + 25 * sc), (x0, by)], fill=o)
        for k in range(3):
            y = cy + 250 * sc
            d.ellipse((cx + (-70 + 70 * k) * sc + tilt - 14 * sc, y - 14 * sc, cx + (-70 + 70 * k) * sc + tilt + 14 * sc, y + 14 * sc), fill=(120, 130, 150, 255))
        for k in range(3):
            q = fr(t * 1.2 + k / 3)
            ax = cx - 170 * sc - 120 * q * sc
            d.arc((ax - 40 * sc, cy - 120 * sc, ax + 40 * sc, cy - 40 * sc), 100, 260, fill=(255, 255, 255, int(220 * (1 - q))), width=lw(sc, 6))
    _face(d, cx + tilt, cy - 70 * sc, sc, mood, s, w=26, r=17, dx=55)
    for sgn in (-1, 1):
        d.line(P(cx, cy, sc, [(sgn * 120, -20), (sgn * 220, -110 - 20 * math.sin(t * 3 + sgn))]), fill=o, width=lw(sc, 12))
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "YOU KNEW IT!", o)


def domino(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 117 'ডমিনোর সারি' (risk of ruin)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    fall = fr(t * 0.35)
    for k in range(4, 0, -1):
        x = cx + (-60 + 95 * k) * sc; base = cy + 260 * sc
        a = max(0.0, min(1.0, fall * 5 - (4 - k))) * 1.1 if k > 0 else 0
        w, h = 34 * sc, 200 * sc
        pts = [(-w, 0), (w, 0), (w, -h), (-w, -h)]
        rp = [(x + px * math.cos(a) - py * math.sin(a), base + px * math.sin(a) + py * math.cos(a)) for px, py in pts]
        d.polygon(rp, fill=col((250, 250, 245), s), outline=o)
        d.line(rp + [rp[0]], fill=o, width=lw(sc, 6))
    sway = 0.08 * math.sin(t * 2)
    w, h = 110 * sc, 470 * sc; x = cx - 120 * sc; base = cy + 270 * sc
    rp = [(x + px * math.cos(sway) - py * math.sin(sway), base + px * math.sin(sway) + py * math.cos(sway)) for px, py in ((-w, 0), (w, 0), (w, -h), (-w, -h))]
    d.polygon(rp, fill=col((250, 250, 245), s), outline=o); d.line(rp + [rp[0]], fill=o, width=lw(sc, 10))
    mx, my = x - (-235 * sc) * math.sin(sway) * 0, base - 235 * sc
    d.line((mx - w + 10 * sc, my, mx + w - 10 * sc, my), fill=o, width=lw(sc, 8))
    if not s:
        for (dx_, dy_) in ((-50, -120), (50, -120), (0, 110), (-50, 160), (50, 160), (-50, 60), (50, 60)):
            d.ellipse((mx + dx_ * sc - 16 * sc, my + dy_ * sc - 16 * sc, mx + dx_ * sc + 16 * sc, my + dy_ * sc + 16 * sc), fill=o)
    _face(d, mx, my - 120 * sc, sc, mood, s, w=22, r=15, dx=0)
    if not s:
        _lab(d, cx, cy + 330 * sc, sc, "RISK MORE!", o)


def bigshoes(lay, cx, cy, sc, t, mood="evil", sil=0.0):
    """CASE 118 'বড় লোকের জুতো' (copying a big account's lot size)."""
    d = ImageDraw.Draw(lay); s = sil >= 0.5; o = INK + (255,)
    stomp = max(0.0, math.sin(t * 3)) * 22 * sc
    leather = col((120, 70, 40), s)
    d.rounded_rectangle((cx - 280 * sc, cy + 120 * sc - stomp, cx + 300 * sc, cy + 250 * sc - stomp), int(60 * sc), fill=leather, outline=o, width=lw(sc, 10))
    d.rounded_rectangle((cx - 280 * sc, cy - 120 * sc - stomp, cx + 20 * sc, cy + 200 * sc - stomp), int(80 * sc), fill=leather, outline=o, width=lw(sc, 10))
    d.rectangle((cx - 290 * sc, cy + 230 * sc - stomp, cx + 310 * sc, cy + 270 * sc - stomp), fill=col((40, 30, 25), s), outline=o, width=lw(sc, 6))
    if not s:
        for k in range(4):
            y = cy + (-60 + 40 * k) * sc - stomp
            d.line((cx - 60 * sc, y, cx + 20 * sc, y + 20 * sc), fill=(240, 230, 210, 255), width=lw(sc, 6))
        d.text((cx + 160 * sc, cy + 180 * sc - stomp), "1.0 LOT", font=font(HEAD, max(8, int(36 * sc))), fill=(255, 220, 90, 255), anchor="mm")
        if stomp < 3 * sc:
            for k in (-1, 1):
                d.line((cx + k * 330 * sc, cy + 260 * sc, cx + k * 390 * sc, cy + 230 * sc), fill=(255, 255, 255, 200), width=lw(sc, 6))
    _face(d, cx - 130 * sc, cy + 30 * sc - stomp, sc, mood, s, w=26, r=17, dx=60)
    if not s:
        _lab(d, cx, cy + 340 * sc, sc, "SAME LOT!", o)


VIL.update({"trafficlight": trafficlight, "ballchain": ballchain, "mushroom": mushroom, "hamsterwheel": hamsterwheel, "slide": slide,
            "remote": remote, "domino": domino, "bigshoes": bigshoes})
