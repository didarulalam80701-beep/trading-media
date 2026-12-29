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
