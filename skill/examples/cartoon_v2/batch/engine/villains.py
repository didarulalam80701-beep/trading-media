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
