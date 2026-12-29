"""Batch episode engine (DAY 4+). One generic 13-line story, driven by <episode>/ep.json + words.json:
 hook (loss number) / name (villain reveal) / offer (villain bubble 1) / trade1 (loss 1) / quad (villain escalates, bubble 2,
 motion smear lunge) / loss2 (loss 2, villain laughs) / save / truth (lime flip twist) / rule (rule card) / calm (3 fix chips,
 villain defeated) / cta (comment) / next (next villain teaser) / join (Telegram).
Each villain brings its own theme effect (an any-idea graphics word), see FX below.
Usage: python3 ep_engine.py spec <ep_dir>           -> writes spec.json
       python3 ep_engine.py render <ep_dir> [workers] -> out/silent.mp4   (ONLY_FRAMES=.. for previews into prev/)
       python3 ep_engine.py cover <ep_dir>          -> cover.png, thumb_yt.jpg"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ENG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENG)
import fomo4 as M
import fomo3 as P
from fomo3 import V, F, W, H, FPS, INK, clamp, ease_out, pop, put, headline, rr, shadowed, mtext, font, HEAD, GREEN, RED, BLUE, YEL, card
import villains as VL

VSC = {"fox": 1.0, "monkey": 0.95, "croc": 0.8, "shark": 0.72, "storm": 0.85, "spider": 0.8, "elephant": 0.8, "wolf": 0.9,
       "octopus": 0.78, "bat": 0.72, "peacock": 0.8}
FXWORD = {"fox": "chromatic aberration (RGB split glitch)", "monkey": "squash and stretch", "croc": "water ripples",
          "shark": "sparkle glints", "storm": "rain particles + lightning flash", "spider": "line draw-on (web)",
          "elephant": "dust puffs + ground shake", "wolf": "spotlight cone", "octopus": "secondary motion + rising bubbles",
          "bat": "light rays (god rays)"}


def fr(x):
    return x - math.floor(x)


# ============================================================ theme effects (any-idea words)
def chroma(lay, k):
    if k <= 0:
        return lay
    r, g, b, a = lay.split()
    o = int(18 * k)
    out = Image.merge("RGBA", (r.transform(r.size, Image.AFFINE, (1, 0, o, 0, 1, 0)), g, b.transform(b.size, Image.AFFINE, (1, 0, -o, 0, 1, 0)), a))
    return out


def ripples(lay, t, cx, cy, w, n=4):
    d = ImageDraw.Draw(lay)
    d.rectangle((0, cy, W, H), fill=(40, 120, 170, 90))
    for k in range(n):
        q = fr(t * 0.5 + k / n)
        rx, ry = w * (0.3 + q), 40 + 60 * q
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(220, 245, 255, int(200 * (1 - q))), width=8)


def sparkles(lay, t, cx, cy, w, h, n=10):
    d = ImageDraw.Draw(lay)
    for i in range(n):
        ph = fr(t * 1.3 + i * 0.37)
        k = math.sin(ph * math.pi)
        x = cx + (fr(i * 0.618) - 0.5) * w; y = cy + (fr(i * 0.414) - 0.5) * h
        r = 34 * k + 4
        d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r), (x - r * 0.22, y + r * 0.22),
                   (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=(255, 250, 200, int(255 * k)))


def rain(lay, t, k=1.0):
    d = ImageDraw.Draw(lay)
    for i in range(70):
        x = fr(i * 0.618 + t * 0.07) * W * 1.2 - 100
        y = fr(i * 0.377 + t * 1.6) * (H + 200) - 100
        d.line([(x, y), (x - 18, y + 70)], fill=(200, 220, 255, int(150 * k)), width=5)


def web(lay, t, cx, cy, prog):
    d = ImageDraw.Draw(lay)
    prog = clamp(prog)
    for k in range(10):
        a = k * math.pi / 5
        L = 620 * clamp(prog * 1.6 - k * 0.04)
        d.line([(cx, cy), (cx + L * math.cos(a), cy + L * math.sin(a))], fill=(240, 240, 255, 180), width=5)
    for ring in range(1, 6):
        if prog * 6 < ring:
            break
        r = ring * 110
        pts = [(cx + r * math.cos(k * math.pi / 5), cy + r * math.sin(k * math.pi / 5)) for k in range(11)]
        d.line(pts, fill=(240, 240, 255, 150), width=4)


def dust(lay, t, t0, cx, cy):
    q = t - t0
    if not (0 <= q < 0.9):
        return
    d = ImageDraw.Draw(lay)
    for i in range(10):
        sgn = -1 if i % 2 else 1
        x = cx + sgn * (60 + 260 * q * (0.6 + fr(i * 0.37))); y = cy - 120 * q * fr(i * 0.71) - 10
        r = 30 + 90 * q
        d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(210, 190, 160, int(200 * (1 - q / 0.9))))


def spotlight(lay, cx, cy, k=1.0):
    g = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * k))); d = ImageDraw.Draw(g)
    d.polygon([(cx - 60, -50), (cx + 60, -50), (cx + 420, cy + 330), (cx - 420, cy + 330)], fill=(255, 245, 200, int(70 * k)))
    d.ellipse((cx - 420, cy + 250, cx + 420, cy + 410), fill=(255, 245, 200, int(90 * k)))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))


def bubbles(lay, t, cx, cy, w, n=14):
    d = ImageDraw.Draw(lay)
    for i in range(n):
        q = fr(t * 0.45 + i * 0.29)
        x = cx + (fr(i * 0.61) - 0.5) * w + 20 * math.sin(t * 3 + i)
        y = cy - q * 900
        r = 10 + 22 * fr(i * 0.43)
        d.ellipse((x - r, y - r, x + r, y + r), outline=(230, 250, 255, int(220 * (1 - q))), width=5)
        d.ellipse((x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2), fill=(255, 255, 255, int(220 * (1 - q))))


def rays(lay, t, cx, cy, k=1.0):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for i in range(12):
        a = i * math.pi / 6 + t * 0.25
        d.polygon([(cx, cy), (cx + 1400 * math.cos(a - 0.09), cy + 1400 * math.sin(a - 0.09)), (cx + 1400 * math.cos(a + 0.09), cy + 1400 * math.sin(a + 0.09))],
                  fill=(255, 240, 170, int(80 * k)))
    d.ellipse((cx - 160, cy - 160, cx + 160, cy + 160), fill=(255, 250, 220, int(200 * k)))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))


# ============================================================ props
def fit_text(d, xy, text, size, fill, maxw):
    s = size
    while s > 30:
        f = font(HEAD, s)
        if f.getlength(text) <= maxw:
            break
        s -= 6
    d.text(xy, text, font=font(HEAD, s), fill=fill, anchor="mm")


def bubble(txt, color):
    im = Image.new("RGBA", (680, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 670, 230), 50, fill=(255, 255, 255, 255), outline=INK + (255,), width=9)
    d.polygon([(460, 222), (560, 222), (600, 292)], fill=(255, 255, 255, 255), outline=INK + (255,))
    d.rectangle((464, 214, 556, 228), fill=(255, 255, 255, 255))
    fit_text(d, (340, 122), txt, 140, color, 600)
    return shadowed(im, 12, 10, 0.4)


def rule_card(title, big, bottom, on):
    im = card(900, 560); d = ImageDraw.Draw(im)
    mtext(d, (450, 80), title, 70, INK)
    if on:
        d.rounded_rectangle((170, 150, 730, 360), 40, fill=(226, 40, 50, 255) if big in ("NO", "NO ADD", "STOP") else (40, 175, 95, 255),
                            outline=INK + (255,), width=8)
        fit_text(d, (450, 258), big, 170, (255, 255, 255), 520)
    else:
        d.rounded_rectangle((170, 150, 730, 360), 40, outline=(200, 200, 210, 255), width=8)
        d.text((450, 258), "?", font=font(HEAD, 150), fill=(200, 200, 210), anchor="mm")
    mtext(d, (450, 450), bottom, 56, (40, 120, 70) if on else (150, 150, 160))
    return shadowed(im, 16, 14, 0.4)


def chip(txt, i):
    cols = [(40, 205, 110), (60, 140, 240), (255, 170, 30)]
    im = rr(620, 130, 65, cols[i % 3] + (255,), outline=INK + (255,), width=8); d = ImageDraw.Draw(im)
    d.ellipse((22, 22, 108, 108), fill=(255, 255, 255, 255), outline=INK + (255,), width=5)
    d.line([(42, 66), (60, 86), (92, 44)], fill=(40, 160, 80, 255), width=12)
    mtext(d, (365, 66), txt, 68, (255, 255, 255))
    return shadowed(im, 10, 8, 0.4)


def dayN(n):
    im = rr(200, 190, 30, (255, 255, 255, 255), outline=INK + (255,), width=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 199, 62), 30, fill=(226, 62, 62, 255)); d.rectangle((0, 34, 199, 62), fill=(226, 62, 62, 255))
    d.text((100, 33), "DAY", font=font(HEAD, 40), fill=(255, 255, 255), anchor="mm")
    d.text((100, 124), f"{n}/30", font=font(HEAD, 82 if n < 10 else 70), fill=INK, anchor="mm")
    return shadowed(im, 8, 6, 0.35)


# ============================================================ video
class V5(M.V4):
    def __init__(self, spec):
        M.V4.__init__(self, spec)
        E = spec["ep"]; self.E = E
        self.vn = E["villain"]; self.vf = VL.VIL[self.vn]; self.vs = VSC[self.vn]
        self.day = dayN(E["day"])
        self.loss = {v: M.loss_card(v) for v in E["loss"]}
        self.b1 = bubble(E["offer1"], RED); self.b2 = bubble(E["offer2"], RED)
        rl = E["rule"]
        self.rc = {on: rule_card(rl[0], rl[1], rl[2], on) for on in (False, True)}
        self.chips = [chip(c, i) for i, c in enumerate(E["chips"])]

    # ---------------- villain with its theme deformation
    def vil(self, A, x, y, sc, t, mood="evil", sil=0.0):
        sc = sc * self.vs
        if self.vn == "monkey" and sil < 0.5 and mood != "sad":  # squash and stretch hop
            ph = fr(t * 1.6)
            hop = math.sin(ph * math.pi)
            sq = 1 + (0.22 * (1 - ph / 0.12) if ph < 0.12 else -0.1 * hop)
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            self.vf(g, x, y - 150 * hop * sc, sc, t, mood, sil)
            bb = g.getbbox()
            if bb:
                crop = g.crop(bb); cw, chh = crop.size
                nw, nh = int(cw * sq), int(chh / sq)
                crop = crop.resize((max(1, nw), max(1, nh)), Image.BILINEAR)
                A.alpha_composite(crop, (int((bb[0] + bb[2]) / 2 - nw / 2), int(bb[3] - nh)))
            return
        self.vf(A, x, y, sc, t, mood, sil)

    def vil_lunge(self, A, t, x, y, sc, vx, mood="evil"):
        """motion smear: ghost copies behind the moving villain (as DAY 3)."""
        if abs(vx) > 200:
            for k, a in ((3, 0.18), (2, 0.28), (1, 0.42)):
                g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                self.vil(g, x - vx * 0.03 * k, y, sc, t, mood)
                g.putalpha(g.split()[3].point(lambda v: int(v * a)))
                A.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
        self.vil(A, x, y, sc, t, mood)

    def theme(self, A, U, t, where, x=700, y=1350):
        n = self.vn; B = self.B
        if n == "croc" and where in ("offer", "quad", "loss2"):
            ripples(A, t, x, y + 120, 380)
        elif n == "shark" and where in ("hook", "truth", "calm"):
            sparkles(U, t, 540, 900, 900, 700)
        elif n == "storm" and where in ("name", "offer", "quad", "loss2", "hook"):
            rain(U, t, 0.9)
        elif n == "spider" and where in ("name", "offer", "quad", "loss2"):
            web(A, t, x, y - 80, (t - self.S[where][0]) / 1.2 + 0.2)
        elif n == "octopus" and where in ("name", "offer", "quad", "loss2"):
            bubbles(A, t, x, y + 300, 600)
        elif n == "bat" and where == "calm" and t >= B["defeat"] - 0.3:
            rays(A, t, 820, 1200, clamp((t - B["defeat"] + 0.3) / 0.4))

    def frame(self, t):
        out = M.V4.frame(self, t)
        n = self.vn; B = self.B
        if n == "storm":  # lightning flash on beats
            for bt in (B["rev"], B["loss1"], B["loss2"]):
                if 0 <= t - bt < 0.12:
                    out = np.clip(out.astype(np.float32) * 0.6 + 255 * 0.4, 0, 255).astype(np.uint8)
        if n == "fox":  # RGB-split glitch on the reveal and the twist
            for bt in (B["rev"], B["flip"]):
                if 0 <= t - bt < 0.35:
                    k = 1 - (t - bt) / 0.35
                    o = int(22 * k); a = out.copy()
                    a[:, o:, 0] = out[:, :W - o, 0] if o else a[:, :, 0]
                    a[:, :W - o, 2] = out[:, o:, 2] if o else a[:, :, 2]
                    out = a
        return out

    # ---------------- scenes
    def v2_hook(self, A, U, t, lt, B, flip):
        self.draw_rafi(A, t)
        b0, b1, b2 = self.E["bal"]
        v = self.lerp_bal(t, 0.2, 0.7, b0, b0 - 0) if t < B["drop"] else self.lerp_bal(t, B["drop"], B["drop"] + 0.5, b0, b2)
        bump = 0.1 if B["drop"] <= t < B["drop"] + 0.2 else 0
        put(U, self.balv(v), 540, 760, 1.0 + bump, 0, 1, key=("bal", v, bump))
        self.dollars(A, t, 60, 1020, 400, 1900, red=True, fall=True, alpha=0.6 if t >= B["drop"] else 0.35)
        P.speed_lines(U, t, 0.15, 0.6, 560, 1080)
        if self.vn == "elephant":
            dust(A, t, B["drop"], 540, 1880)
        self.theme(A, U, t, "hook")

    def v2_name(self, A, U, t, lt, B, flip):
        A.alpha_composite(Image.new("RGBA", (W, H), (10, 5, 20, int(110 * clamp(lt / 0.6)))))
        rev = t >= B["rev"]
        s = pop(t, B["rev"] - 0.05, 0.3)[0] if rev else 1.0
        if self.vn == "wolf" and rev:
            spotlight(A, 680, 1000, clamp((t - B["rev"]) / 0.3))
        self.theme(A, U, t, "name", 680, 1100)
        self.vil(A, 640, 1150, 0.92 * s, t, "evil", sil=0.0 if rev else 1.0)
        if self.vn == "elephant":
            dust(A, t, B["rev"], 680, 1450)

    def v2_offer(self, A, U, t, lt, B, flip):
        self.theme(A, U, t, "offer", 780, 1400)
        self.vil(A, 780, 1400, 0.62, t, "evil")
        if t >= B["offer"] - 0.1:
            s, al = pop(t, B["offer"] - 0.1, 0.25)
            put(U, self.b1, 580, 820, s * (1 + 0.03 * math.sin(t * 9)), -4, al, key="b1")
        put(U, self.balv(self.E["bal"][0]), 540, 1760, 0.8, 0, 1, key=("balS", self.E["bal"][0]))

    def v2_trade1(self, A, U, t, lt, B, flip):
        self.vil(A, 800, 1480, 0.5, t, "evil")
        b0, b1, b2 = self.E["bal"]
        v = self.lerp_bal(t, B["loss1"], B["loss1"] + 0.5, b0, b1)
        put(U, self.balv(v), 540, 760, 1.0, 0, 1, key=("bal", v, 0))
        if t >= B["loss1"]:
            s, al = pop(t, B["loss1"], 0.2)
            put(U, self.loss[self.E["loss"][0]], 760, 1000, (1.4 - 0.4 * ease_out(clamp((t - B["loss1"]) / 0.2))) * 0.85, -6, al, key="l1")

    def v2_quad(self, A, U, t, lt, B, flip):
        x0 = 800
        if t < B["esc"] - 0.5:
            x, vx = x0, 0
        else:
            q = clamp((t - (B["esc"] - 0.5)) / 0.5)
            x = x0 - 240 * ease_out(q); vx = -240 / 0.5 * (1 - q) * 2 if q < 1 else 0
        self.theme(A, U, t, "quad", x, 1350)
        self.vil_lunge(A, t, x, 1350, 0.72 + 0.05 * clamp(lt / 1.5), vx)
        if self.vn == "elephant":
            dust(A, t, B["esc"], x, 1650)
        if t >= B["esc"]:
            s, al = pop(t, B["esc"], 0.22)
            put(U, self.b2, 560, 800, s * (1 + 0.04 * math.sin(t * 10)), 5, al, key="b2")
        put(U, self.balv(self.E["bal"][1]), 540, 1760, 0.8, 0, 1, key=("balS", self.E["bal"][1]))

    def v2_loss2(self, A, U, t, lt, B, flip):
        self.theme(A, U, t, "loss2", 800, 1500)
        self.vil(A, 800, 1500, 0.5, t, "laugh" if t >= B["loss2"] + 0.3 else "evil")
        b0, b1, b2 = self.E["bal"]
        v = self.lerp_bal(t, B["loss2"], B["loss2"] + 0.5, b1, b2)
        put(U, self.balv(v), 540, 760, 1.0 + (0.1 if B["loss2"] <= t < B["loss2"] + 0.2 else 0), 0, 1, key=("bal", v, t < B["loss2"] + 0.2))
        if t >= B["loss2"]:
            s, al = pop(t, B["loss2"], 0.18)
            put(U, self.loss[self.E["loss"][1]], 740, 1040, (1.5 - 0.5 * ease_out(clamp((t - B["loss2"]) / 0.18))) * 0.85, 6, al, key="l2")
            self.dollars(A, t, 60, 1020, 300, 1900, red=True, fall=True, alpha=0.7)

    def v2_truth(self, A, U, t, lt, B, flip):
        if flip:
            q = ease_out(clamp((t - B["flip"]) / 0.45))
            put(U, self.coin, 540 + 300 * (1 - q), 1380, 0.4 + 0.6 * q, 360 * (1 - q), 1, key=("coin", int(q * 30)))
            return
        if t < B["flip"]:
            self.vil(A, 760, 1480, 0.5, t, "evil")
        else:
            q = clamp((t - B["flip_end"]) / 0.8)
            self.vil(A, 760 + 80 * q, 1480, 0.5 * (1 - 0.3 * q), t, "sad" if q > 0.4 else "evil")
            put(U, self.coin, 760, 950, 0.55 + 0.02 * math.sin(t * 4), 8 * math.sin(t * 2), 1, key=("coinS", 0))
        self.theme(A, U, t, "truth")

    def v2_rule(self, A, U, t, lt, B, flip):
        on = t >= B["big"] - 0.1
        s, al = pop(t, self.S["rule"][0] + 0.1, 0.28)
        bump = 0.07 if (B["big"] - 0.1 <= t < B["big"] + 0.1) else 0
        put(U, self.rc[on], 560, 980, s * (1 + bump + 0.012 * math.sin(t * 4)), 0, al, key=("rule", on, bump > 0))

    def v2_calm(self, A, U, t, lt, B, flip):
        for i, k in enumerate(("c1", "c2", "c3")):
            if t >= B[k] - 0.1:
                s, al = pop(t, B[k] - 0.1, 0.25)
                put(U, self.chips[i], 560, 760 + i * 190, s * 0.95, (-3, 2, -2)[i], al, key=("chip", i))
        self.theme(A, U, t, "calm")
        if t >= B["defeat"] - 0.1:
            s, al = pop(t, B["defeat"] - 0.1, 0.35)
            self.vil(A, 820, 1560, 0.5 * s, t, "sad")

    def v2_next(self, A, U, t, lt, B, flip):
        rev = t >= B["nextv"]
        s = pop(t, B["nextv"] - 0.05, 0.3)[0] if rev else 1.0
        nf = VL.VIL[self.E["next"]]
        nf(A, 560, 1150, 1.0 * VSC.get(self.E["next"], 0.85) * s, t, "evil", 0.0 if rev else 1.0)
        if not rev:
            ImageDraw.Draw(U).text((540, 1700), "?", font=font(HEAD, 260), fill=(255, 255, 255, 200), anchor="mm")


# ============================================================ spec builder
def build_spec(ep_dir):
    E = json.load(open(os.path.join(ep_dir, "ep.json")))
    d = json.load(open(os.path.join(ep_dir, "words.json"))); D = 0.12
    w = d["words"]; segs = [s[0] for s in d["segs"]] + [len(w)]
    assert len(segs) - 1 == 13, "need 13 lines"
    T = lambda i: round(w[i][1] + D, 3)

    def A(li, sub, nth=1):
        lo, hi = segs[li], segs[li + 1]
        if isinstance(sub, int):
            return lo + sub
        k = 0
        for i in range(lo, hi):
            if sub in w[i][0]:
                k += 1
                if k == nth:
                    return i
        raise KeyError(f"anchor '{sub}' not in line {li + 1}: {[x[0] for x in w[lo:hi]]}")

    def TA(a):
        return T(A(*a))
    dur = round(w[-1][2] + D + 1.0, 2)
    names = ["hook", "name", "offer", "trade1", "quad", "loss2", "save", "truth", "rule", "calm", "cta", "next", "join"]
    cuts = [0] + [T(segs[i]) - 0.06 for i in range(1, 13)] + [dur]
    S = {n: [cuts[i], cuts[i + 1]] for i, n in enumerate(names)}
    an = E["anch"]
    B = {k: TA(v) for k, v in an.items()}
    B["flip"] = B["flip"] - 0.05
    B["flip_end"] = B["flip_end"] + 0.45
    B["save"] = T(segs[6]); B["comment"] = TA([10, "কমেন্টে"]); B["typed"] = TA([10, "হ্যাঁ"]) - 0.1; B["typed_end"] = B["typed"] + 0.45
    B["j_now"] = TA([12, "এখনই"]); B["j_link"] = TA([12, "Link"])
    st = lambda n: S[n][0]
    R = lambda t, pose, face, x, by, sc, **k: dict(t=round(t, 3), pose=pose, face=face, x=x, by=by, sc=sc, **k)
    rafi = [R(0, "phone", "worried", 330, 1880, 1.0), R(B["drop"] - 0.3, "reach", "worried", 330, 1880, 1.0, nophone=True),
            R(B["drop"], "head", "shock", 330, 1880, 1.0, shake=True),
            R(st("name"), "head", "worried", 250, 1890, 0.85, tween=False),
            R(st("offer"), "phone", "happy", 230, 1900, 0.68, tween=False),
            R(st("trade1"), "phone", "happy", 260, 1900, 0.8, tween=False), R(B["loss1"], "head", "shock", 260, 1900, 0.8, shake=True),
            R(st("quad"), "reach", "worried", 230, 1900, 0.65, tween=False, nophone=True),
            R(st("loss2"), "head", "shock", 240, 1900, 0.8, tween=False, shake=True), R(B["loss2"] + 0.4, "stand", "sad", 240, 1900, 0.8),
            R(st("save"), "point", "happy", 230, 1890, 0.85, tween=False),
            R(st("truth"), "think", "worried", 230, 1880, 0.8, tween=False), R(B["flip_end"], "cheer", "happy", 230, 1880, 0.8),
            R(st("rule"), "point", "happy", 230, 1905, 0.68, tween=False),
            R(st("calm"), "stand", "happy", 220, 1900, 0.62, tween=False), R(B["defeat"], "cheer", "happy", 220, 1900, 0.62),
            R(st("cta"), "point", "happy", 250, 1890, 0.8, tween=False),
            dict(t=st("next"), hide=True),
            R(st("join"), "point", "happy", 880, 1905, 0.5, tween=False, flip=True)]
    cam = {"hook": [[0, 1.4, 560, 1060], [0.9, 1.12, 540, 980], [4.5, 1.2, 540, 960]],
           "name": [[0, 1.08, 560, 960], [1.4, 1.22, 620, 1000], [2.8, 1.26, 620, 1000]],
           "offer": [[0, 1.1, 540, 980], [4, 1.18, 600, 1000]],
           "trade1": [[0, 1.05, 540, 1000], [0.8, 1.1, 500, 1050], [3.5, 1.12, 500, 1050]],
           "quad": [[0, 1.08, 580, 1000], [3.5, 1.2, 580, 1080]],
           "loss2": [[0, 1.05, 540, 1000], [0.6, 1.1, 500, 1050], [3.5, 1.14, 500, 1050]],
           "save": [[0, 1.1, 480, 960], [6, 1.2, 600, 960]],
           "truth": [[0, 1.2, 420, 1100], [8, 1.1, 540, 1000]],
           "rule": [[0, 1.1, 540, 960], [8, 1.15, 540, 980]],
           "calm": [[0, 1.08, 540, 1000], [10, 1.14, 560, 1040]],
           "cta": [[0, 1.1, 540, 960], [9, 1.15, 560, 960]],
           "next": [[0, 1.1, 560, 1050], [5, 1.3, 540, 1050]],
           "join": [[0, 1.1, 540, 960], [8, 1.12, 540, 960]]}
    bg = {"hook": "street", "name": "dark", "offer": "street", "trade1": "dark", "quad": "street", "loss2": "dark", "save": "street",
          "truth": "street", "rule": "street", "calm": "dark" if E["villain"] == "bat" else "street", "cta": "street", "next": "dark", "join": "street"}
    Y1, Y2 = 370, 545

    def Hd(t, text, color="yellow", size=170, slot="main", y=None):
        return {"t": round(t, 3), "text": text, "color": color, "size": size, "slot": slot, "y": y or (Y1 if slot == "main" else Y2)}
    heads = [Hd(0.0, E["cover"][0], "red", 270)]
    for h in E["heads"]:
        li, sub, text, color = h[:4]
        size = h[4] if len(h) > 4 else 170
        slot = h[5] if len(h) > 5 else "main"
        t0 = 0.0 if (li == 0 and sub == 0) else (T(segs[li]) if sub == 0 else TA([li, sub]))
        heads.append(Hd(max(t0, 0.25 if li == 0 else t0), text, color, size, slot))
    heads += [Hd(B["rev"], E["vname"] + "!", "red", 170),
              Hd(B["save"], "SAVE করুন!", "yellow", 190),
              Hd(B["flip"], E["twist"], "ink", 135, y=900), Hd(B["flip_end"], E["twist"], "green", 130),
              Hd(T(segs[10]), E["cta_head"], "yellow", 120), Hd(B["comment"], "কমেন্টে লিখুন!", "yellow", 160),
              Hd(B["comment"] + 0.6, "হ্যাঁ অথবা না", "white", 110, "sub"),
              Hd(T(segs[11]), "পরের পর্বে...", "white", 160), Hd(B["nextv"], E["next_name"] + "!", "red", 170),
              Hd(B["nextv"] + 0.3, f"DAY {E['day'] + 1}", "white", 110, "sub"),
              Hd(T(segs[12]), "আমার সাথে শিখুন", "white", 140), Hd(B["j_now"], "JOIN করুন!", "yellow", 190)]
    heads.sort(key=lambda h: h["t"])
    vs = E.get("vsfx", "laugh")
    spec = {"ep": E, "duration": dur, "voice": "voice.mp3", "voice_delay": D, "scenes": S, "beats": B, "heads": heads, "rafi": rafi,
            "cam": cam, "bg": bg, "rafi_front": ["hook"], "flips": [[B["flip"], B["flip_end"]]],
            "red_flashes": [B["drop"], B["loss1"], B["loss2"]],
            "punches": [0.3, B["drop"], B["rev"], B["offer"], B["loss1"], B["esc"], B["loss2"], B["big"], B["defeat"], B["nextv"], B["j_now"]],
            "shakes": [B["drop"], B["loss1"], B["esc"], B["loss2"]],
            "flashes": cuts[1:-1],
            "sfx": [[0.0, "swoosh_up", -10], [0.3, "impact", -10], [B["drop"], "impact", -11], [B["drop"] + 0.1, "drop", -12],
                    [st("name"), "heartbeat", -12], [B["rev"], "glitch", -12], [B["offer"], "pop", -12], [B["offer"] - 0.3, "riser", -16],
                    [B["loss1"], "drop", -11], [B["loss1"], "impact", -12], [B["esc"] - 0.4, "riser", -15], [B["esc"], "impact", -10],
                    [st("loss2"), "heartbeat", -10], [B["loss2"], "impact", -9], [B["save"], "ding_hi", -13],
                    [st("truth"), "chime", -15], [B["flip"], "glitch", -12], [B["flip"], "impact", -13], [B["big"], "impact", -12],
                    [B["c1"], "pop", -13], [B["c2"], "click", -11], [B["c3"], "ding", -13], [B["defeat"], "chime", -13],
                    [B["comment"], "pop", -13], [B["typed"], "click", -12], [B["typed_end"] + 0.2, "pop", -12],
                    [st("next"), "heartbeat", -12], [B["nextv"], "impact", -12], [st("join"), "swoosh_up", -14],
                    [B["j_now"], "ding_hi", -13], [B["j_now"], "impact", -14], [B["j_link"], "pop", -12]],
            "sfx2": [[B["drop"], "coins", -13], [B["rev"], vs, -11], [B["loss1"] + 0.2, "alarm", -15], [B["esc"] - 0.2, vs, -11],
                     [B["loss2"], "alarm", -13], [B["loss2"] + 0.4, "laugh", -15], [B["nextv"], "laugh", -16]] + E.get("sfx2", [])}
    json.dump(spec, open(os.path.join(ep_dir, "spec.json"), "w"), ensure_ascii=False, indent=1)
    for k, v in S.items():
        print(k, [round(x, 2) for x in v])
    print("dur", dur)


# ============================================================ render
def prepass(spec):
    v = V5.__new__(V5); v.R = spec["rafi"]
    keys = {}
    for f in range(int(round(spec["duration"] * FPS))):
        st, cur = v.rafi_state(f / FPS)
        if st is not None:
            keys[V.rafi_key(st)] = st
    os.makedirs(V.CACHE, exist_ok=True)
    todo = [st for k, st in keys.items() if not os.path.exists(os.path.join(V.CACHE, k + ".png"))]
    print("rafi states", len(keys), "to draw", len(todo), flush=True)
    if todo:
        with Pool(4) as pl:
            pl.map(V._render_key, todo)


def render_part(args):
    spec_path, out, f0, f1 = args
    v = V5(json.load(open(spec_path)))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(v.frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out


def render(ep_dir, workers=4):
    sp = os.path.join(ep_dir, "spec.json"); spec = json.load(open(sp))
    os.chdir(ep_dir); prepass(spec)
    only = os.environ.get("ONLY_FRAMES")
    if only:
        os.makedirs("prev", exist_ok=True)
        v = V5(spec)
        for f in [int(x) for x in only.split(",")]:
            Image.fromarray(v.frame(f / FPS)).save(f"prev/p_{f:04d}.png")
        return
    os.makedirs("out", exist_ok=True)
    total = int(round(spec["duration"] * FPS))
    bounds = np.linspace(0, total, workers + 1).astype(int)
    jobs = [(sp, os.path.abspath(f"out/part{i}.mp4"), bounds[i], bounds[i + 1]) for i in range(workers)]
    with Pool(workers) as pool:
        parts = pool.map(render_part, jobs)
    with open("out/parts.txt", "w") as fh:
        for pth in parts:
            fh.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "out/parts.txt", "-c", "copy", "out/silent.mp4"], check=True)


def cover(ep_dir):
    os.chdir(ep_dir)
    spec = json.load(open("spec.json")); E = spec["ep"]
    v = V5(spec)
    frm = v.layer_view(v.far, 1.15, 540, 980, 0.35, 0.5)
    frm.alpha_composite(v.layer_view(v.mid, 1.15, 540, 980, 0.7, 0.8)); frm.alpha_composite(v.layer_view(v.near, 1.15, 540, 980, 1, 1))
    frm.alpha_composite(Image.new("RGBA", (W, H), (30, 0, 5, 110)))
    A = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    spr = v.rafi_sprite(["head", "head", 5, "shock", 0, 0, 0], False)
    F._paste_clip(A, spr, int(270 - spr.width / 2), int(1990 - 1128))
    v.vil(A, 790, 1330, 0.85, 0.3, "laugh")
    frm.alpha_composite(A); frm.alpha_composite(v.vig1)
    put(frm, headline(E["cover"][0], "red", 280), 540, 330)
    put(frm, headline(E["cover"][1], "white", 150), 540, 560)
    put(frm, headline(E["cover"][2], "yellow", 190), 540, 760)
    put(frm, dayN(E["day"]), 140, 140)
    pill = rr(700, 110, 55, (255, 210, 40, 255), outline=INK + (255,), width=6)
    mtext(ImageDraw.Draw(pill), (350, 56), E["vname"], 64, INK)
    put(frm, pill, 540, 1810)
    frm.convert("RGB").save("cover.png")
    c = frm.convert("RGB"); yt = Image.new("RGB", (1280, 720))
    yt.paste(c.resize((1280, 2276)).crop((0, 600, 1280, 1320)).filter(ImageFilter.GaussianBlur(18))); yt.paste(c.resize((405, 720)), (437, 0))
    yt.save("thumb_yt.jpg", quality=92); print("cover ok")


if __name__ == "__main__":
    cmd, ep = sys.argv[1], os.path.abspath(sys.argv[2])
    if cmd == "spec":
        build_spec(ep)
    elif cmd == "render":
        render(ep, int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    elif cmd == "cover":
        cover(ep)
