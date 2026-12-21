"""Retention effects learned from the reference reels (2026-12-21), all drawn by code.
Import after light_render (it sets the look and colours):

    import light_render as L
    import fx

Every function draws onto the frame `fr` at time `t`; none of them holds state.
Use each where the script needs it (see references/style_guide.md "Toolbox"), not all in one video.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import light_render as L
from light_render import FEB, FNUM, W, clamp, ease_out, ease_out_back, font, put, shadowed, tsprite


def slam(t, t0, dur=0.3):
    """(progress, scale) for a stamp that slams in: big -> 1 with a little overshoot."""
    if t < t0:
        return 0.0, 1.0
    q = clamp((t - t0) / dur)
    return q, 1 + 0.9 * (1 - ease_out(q)) ** 2


def lock_box(fr, t, cx, cy, t_open, label="?", answer="", v=1.0, w=420, h=300):
    """Open loop (ref B, 10/10): a closed box with "?" and a lock that wobbles until t_open,
    then the lock drops, the lid lifts and the answer pops out with rays."""
    dark = (18, 18, 18)
    col = L.LIME if L.LOOK == "dark" else L.BLUE
    q = clamp((t - t_open) / 0.45) if t >= t_open else 0.0
    if q > 0.3 and answer:
        rays(fr, t, cx, cy - 40, t_open + 0.15, col, r=520, v=v)
    box = Image.new("RGBA", (w, h + 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    lift = int(110 * ease_out(q))
    d.rounded_rectangle((0, 120, w - 1, h + 119), 30, fill=dark + (255,))
    d.rounded_rectangle((-10 + 0, 120 - 34 - lift, w + 9, 120 + 26 - lift), 18, fill=(36, 36, 36, 255))
    d.rectangle((w / 2 - 24, 120 - lift - 34, w / 2 + 24, h + 119), fill=col + (255,))
    if q < 1:
        f = font(FNUM, 150)
        d.text((w / 2, 120 + h / 2), label, font=f, fill=(255, 255, 255, int(255 * (1 - q))), anchor="mm")
    wob = 0 if t >= t_open else 6 * math.sin(t * 9)
    put(fr, shadowed(box, 30, 18, 0.35), cx, cy, p=v, rot=wob * 0.4)
    if q < 1:  # the lock, falling away when it opens
        lk = Image.new("RGBA", (120, 140), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lk)
        ld.arc((24, 0, 96, 76), 180, 360, fill=(250, 200, 60, 255), width=14)
        ld.rounded_rectangle((10, 50, 110, 134), 18, fill=(250, 200, 60, 255))
        ld.ellipse((50, 78, 70, 98), fill=(60, 40, 0, 255))
        put(fr, lk, cx, cy + 40 + 260 * q ** 2, p=v * (1 - q), rot=wob + 40 * q)
    if answer and q > 0.3:
        qa, s = slam(t, t_open + 0.15, 0.3)
        put(fr, shadowed(L.badge(answer, col, (18, 18, 18), FEB, 54, 24), 16, 10, 0.25), cx, cy - 150,
            p=min(v, qa), scale=s, rot=-4)


def strike_swap(fr, t, cx, cy, old, new, t_strike, t_new, size=170, v=1.0, new_col=None):
    """Number swap (ref C, 9/10): old value, a red strike-through draws across it, then the new
    value slams in under it (green, or new_col: red when the new value is worse) and the old one fades to grey."""
    f_old = tsprite(old, FNUM, size, L.RED if t < t_new else (150, 140, 130), pad=20)
    put(fr, f_old, cx, cy - (size * 0.55 if t >= t_new else 0), p=v, scale=0.62 if t >= t_new else 1.0)
    if t >= t_strike:
        k = ease_out(clamp((t - t_strike) / 0.3))
        w = (f_old.width - 40) * (0.62 if t >= t_new else 1.0)
        y = cy - (size * 0.55 if t >= t_new else 0)
        ln = Image.new("RGBA", (int(w) + 20, 30), (0, 0, 0, 0))
        ImageDraw.Draw(ln).line((10, 15, 10 + w * k, 15), fill=L.RED + (255,), width=12)
        put(fr, ln, cx, y, p=v, rot=-6)
    q, s = slam(t, t_new, 0.3)
    if q > 0:
        put(fr, tsprite(new, FNUM, int(size * 1.15), new_col or L.GREEN, pad=20), cx, cy + size * 0.35, p=min(v, q), scale=s)


def rays(fr, t, cx, cy, t0, col, r=600, n=13, v=1.0):
    """Light rays fanning out behind a reveal or stamp (ref B)."""
    q = ease_out(clamp((t - t0) / 0.5))
    if q <= 0:
        return
    im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rot = t * 0.25
    for k in range(n):
        a = rot + k * 2 * math.pi / n
        rr = r * q
        d.polygon([(r, r), (r + rr * math.cos(a - 0.05), r + rr * math.sin(a - 0.05)),
                   (r + rr * math.cos(a + 0.05), r + rr * math.sin(a + 0.05))], fill=col + (70,))
    put(fr, im, cx, cy, p=v, blur_max=0)


def confetti(fr, t, cx, cy, t0, n=40, v=1.0, seed=3):
    """A short confetti burst for a win or a "FREE"-type reveal (ref C). Lasts 1.2 s."""
    dt = t - t0
    if not (0 <= dt < 1.2):
        return
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(fr)
    cols = [L.GREEN, L.BLUE, L.ACC, (250, 200, 60)]
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        sp = rng.uniform(300, 700)
        x = cx + math.cos(a) * sp * dt
        y = cy + math.sin(a) * sp * dt + 600 * dt * dt
        s = rng.uniform(6, 12)
        al = int(255 * v * (1 - dt / 1.2))
        d.rectangle((x - s, y - s / 2, x + s, y + s / 2), fill=cols[i % 4] + (al,))


def count_text(t, t0, t1, a, b, fmt="{:+d}%"):
    """Text of a number counting from a to b between t0 and t1 (ref D: -17% ... -99%)."""
    k = ease_out(clamp((t - t0) / max(0.01, t1 - t0)))
    return fmt.format(int(round(a + (b - a) * k)))


def checklist(d, t, x, y, rows, w=760, row_h=150, gap=40, size=48):
    """Checklist that grows one row at a time with a tick (ref C), and a 'k / n' counter.
    rows = [(t_appear, "Low Leverage"), ...]. Draws on a card's ImageDraw `d`; returns the count shown."""
    shown = 0
    for i, (tr, txt) in enumerate(rows):
        q = clamp((t - tr) / 0.3)
        if q <= 0:
            continue
        shown += 1
        yy = y + i * (row_h + gap) + int(20 * (1 - ease_out(q)))
        a = int(255 * q)
        d.rounded_rectangle((x, yy, x + w, yy + row_h), 24, fill=L.ROW + (a,))
        r = row_h * 0.3 * ease_out_back(q)
        cx, cy = x + 80, yy + row_h / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=L.GREEN + (a,))
        if q > 0.6:
            k = row_h * 0.3
            d.line([(cx - k * 0.45, cy), (cx - k * 0.1, cy + k * 0.38), (cx + k * 0.5, cy - k * 0.35)],
                   fill=(255, 255, 255, 255), width=max(3, int(k * 0.24)))
        d.text((x + 160, cy), txt, font=font(FEB, size), fill=L.INK + (a,), anchor="lm")
    return shown
