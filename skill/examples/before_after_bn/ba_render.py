"""Video 19 scenes (Bangla, light look): before/after, Rafi's messy chart -> pro chart, one change at a time with a glow wipe."""
import math, sys
sys.path.insert(0, "/root/.claude/skills/trading-reel-video/scripts")
sys.path.insert(0, "/root/.claude/skills/trading-reel-video/characters")
import light_render as L  # noqa: E402
import fx  # noqa: E402
import chars  # noqa: E402
from light_render import (FEB, FNUM, W, Image, ImageDraw, badge, card, clamp, ease_out, ease_out_back,  # noqa: E402
                          font, pill, put, shadowed, tsprite)
from PIL import ImageFilter  # noqa: E402

CX, CY = W / 2, 820
AVX, AVY = 905, 1120
RX, RY = 170, 1150
NAMES = ("hook", "promise", "one", "two", "rehook", "save", "twist", "three", "compare", "cta", "join")
CW, CH = 820, 640
# price path: falls to support 100, bounces 3 times, then Rafi buys and it breaks down
P = [130, 127, 124, 120, 116, 112, 106, 101, 103, 109, 114, 111, 106, 101.5, 104, 110, 115, 113, 108, 103, 100.5, 105, 111, 117, 119, 114, 108, 101, 95, 89]
TOUCH = [7, 13, 20]
ENTRY = 24
SUP, SL = 100, 97


def label(d, x, y, txt, col, size=34, anchor="mm"):
    d.text((x, y), txt, font=font(FEB, size), fill=col + (255,), anchor=anchor)


def slam_badge(fr, t, t0, txt, col, x, y, v, size=44, rot=-4):
    q, s = fx.slam(t, t0, 0.28)
    if q > 0:
        put(fr, shadowed(badge(txt, col, size=size, r=22), 14, 8, 0.2), x, y, p=min(v, q), scale=s, rot=rot)


def wipe(a, b, k, from_right=False):
    """b revealed over a; the glow line sits at the edge."""
    w, h = a.size
    out = a.copy()
    x = int(w * clamp(k))
    if from_right:
        x = w - x
        if x < w:
            out.paste(b.crop((x, 0, w, h)), (x, 0))
    elif x > 0:
        out.paste(b.crop((0, 0, x, h)), (0, 0))
    if 0 < k < 1.0 or (from_right and k > 0):
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.rectangle((x - 14, 0, x + 14, h), fill=(170, 255, 60, 150))
        g = g.filter(ImageFilter.GaussianBlur(12))
        ImageDraw.Draw(g).rectangle((x - 3, 0, x + 3, h), fill=(235, 255, 200, 255))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=255)
        g.putalpha(Image.fromarray(L.np.minimum(L.np.asarray(g.split()[3]), L.np.asarray(mask))))
        out.alpha_composite(g)
    return out


class Scene19(L.Scene):
    def __init__(self, spec):
        super().__init__(spec)
        self.pl = {"one": pill("1", "Indicator মুছে দিন"), "two": pill("2", "Support line"), "rehook": pill("3", "আসল জিনিস"),
                   "three": pill("3", "Stop loss")}
        self.asal = tsprite("BUT ACTUALLY?", FNUM, 120, (16, 16, 16), pad=20)
        self._ch = {}
        self._rafi = {}

    # ---------- drawing helpers ----------
    def chart(self, ind=False, sup=0.0, touches=0, sl=0.0, entry=False, crash=False, title="RAFI'S CHART", tcol=None, n=None):
        key = (ind, round(sup, 2), touches, round(sl, 2), entry, crash, title, n)
        if key in self._ch:
            return self._ch[key]
        c = card(CW, CH, 34)
        d = ImageDraw.Draw(c)
        label(d, 40, 50, title, tcol or L.GREY, 32, "lm")
        x0, x1, y0, y1 = 50, 770, 100, 600 if not ind else 470
        lo, hi = 84, 134
        ys = lambda p: y1 - (p - lo) / (hi - lo) * (y1 - y0)
        npts = len(P) if crash else ENTRY + 1
        if n is not None:
            npts = n
        step = (x1 - x0) / len(P)
        if ind:  # sub panels
            for k, (nm, col) in enumerate((("RSI", (150, 90, 200)), ("MACD", (230, 140, 40)))):
                py = 490 + k * 60
                d.rounded_rectangle((x0, py, x1, py + 50), 10, fill=L.ROW + (255,))
                label(d, x0 + 14, py + 25, nm, col, 20, "lm")
                pts = [(x0 + 80 + i * 13, py + 25 + 18 * math.sin(i * 0.7 + k * 2)) for i in range(50)]
                d.line(pts, fill=col + (255,), width=3)
        for i in range(npts):
            o = P[i - 1] if i else P[0] + 2
            cl = P[i]
            x = x0 + step * (i + 0.5)
            col = L.GREEN if cl >= o else L.RED
            top, bot = ys(max(o, cl)), ys(min(o, cl))
            d.line((x, ys(max(o, cl) + 1.6), x, ys(min(o, cl) - 1.6)), fill=col + (255,), width=3)
            d.rectangle((x - step * 0.32, top, x + step * 0.32, max(bot, top + 4)), fill=col + (255,))
        if ind:
            cols = [(255, 0, 140), (0, 170, 255), (255, 200, 0), (120, 60, 200), (0, 200, 120), (255, 90, 0),
                    (90, 90, 90), (200, 0, 0), (0, 120, 120), (180, 120, 0)]
            for k, col in enumerate(cols):
                pts = [(x0 + j * 12, ys(P[min(len(P) - 1, int(j * 12 / step))] + 6 * math.sin(j * 0.3 + k) + (k - 5) * 2.2))
                       for j in range(int((x1 - x0) / 12))]
                d.line(pts, fill=col + (230,), width=4)
            chipn = ["RSI", "MACD", "BB", "EMA", "SMA", "VWAP", "ATR", "ICHI", "STOCH", "ADX"]
            for k, nm in enumerate(chipn):
                cx = 375 + (k % 5) * 88
                cy = 30 + (k // 5) * 40
                d.rounded_rectangle((cx - 40, cy - 16, cx + 40, cy + 16), 14, fill=(255, 236, 236, 255))
                label(d, cx, cy, nm, L.RED, 18)
        if sup > 0:
            yy = ys(SUP)
            xe = x0 + (x1 - x0) * clamp(sup)
            d.line((x0, yy, xe, yy), fill=L.BLUE + (255,), width=6)
            if sup >= 1:
                d.rounded_rectangle((x1 - 190, yy - 54, x1, yy - 10), 16, fill=L.BLUE + (255,))
                label(d, x1 - 95, yy - 32, "SUPPORT", (255, 255, 255), 24)
        for k in range(min(touches, 3)):
            i = TOUCH[k]
            x, y = x0 + step * (i + 0.5), ys(P[i] - 1.6)
            d.ellipse((x - 26, y - 26, x + 26, y + 26), outline=L.ACC + (255,), width=6)
        if entry:
            x, y = x0 + step * (ENTRY + 0.5), ys(P[ENTRY])
            d.polygon([(x, y - 14), (x - 20, y - 48), (x + 20, y - 48)], fill=L.INK + (255,))
            label(d, x, y - 72, "BUY", L.INK, 26)
        if sl > 0:
            yy = ys(SL)
            xe = x0 + (x1 - x0) * clamp(sl)
            for xx in range(int(x0), int(xe), 34):
                d.line((xx, yy, min(xx + 20, xe), yy), fill=L.RED + (255,), width=6)
            if sl >= 1:
                d.rounded_rectangle((x0, yy + 10, x0 + 220, yy + 54), 16, fill=L.RED + (255,))
                label(d, x0 + 110, yy + 32, "STOP LOSS", (255, 255, 255), 24)
        self._ch[key] = c
        if len(self._ch) > 60:
            self._ch.clear()
        return c

    def rafi(self, pose, face):
        k = (pose, face)
        if k not in self._rafi:
            im = chars.draw(chars.CAST["main"], pose, face, S=1)
            self._rafi[k] = im.resize((228, 380), Image.LANCZOS)
        return self._rafi[k]

    def put_rafi(self, fr, t, pose, face, v, x=RX, y=RY):
        put(fr, self.rafi(pose, face), x, y + 6 * math.sin(t * 3.0), p=v)

    def money(self, d, x, y, txt, col, q, size=110):
        d.text((x, y), txt, font=font(FNUM, int(size * min(1, q)) + 1), fill=col + (255,), anchor="mm")

    # ---------- scenes ----------
    def hook(self, fr, t, v):
        B = self.B
        crash = t >= B["trade"] + 0.4
        c = self.chart(ind=True, entry=t >= B["trade"] - 0.1, crash=crash).copy()
        if t >= B["loss500"] - 0.1:
            d = ImageDraw.Draw(c)
            q = ease_out_back(clamp((t - B["loss500"] + 0.1) / 0.35))
            d.rounded_rectangle((470, 200, 780, 330), 30, fill=L.RED + (255,))
            self.money(d, 625, 265, "-$500", (255, 255, 255), q, 86)
        put(fr, shadowed(c), CX, CY, p=v)
        self.put_rafi(fr, t, "phone", "shock" if t >= B["loss500"] - 0.1 else "worried", v)
        self.bull_at(fr, t, AVX, AVY, "shock" if t >= B["loss500"] else "normal", v, small=True)

    def promise(self, fr, t, v):
        B = self.B
        th = self.chart(ind=True, crash=True).resize((390, 304), Image.LANCZOS)
        put(fr, tsprite("BEFORE", FNUM, 58, L.RED, pad=14), CX - 210, CY - 250, p=v)
        put(fr, shadowed(th), CX - 210, CY - 20, p=v)
        q = clamp((t - B["ekta"] + 0.1) / 0.4)
        put(fr, tsprite("AFTER", FNUM, 58, L.GREEN, pad=14), CX + 210, CY - 250, p=min(v, q))
        fx.lock_box(fr, t, CX + 210, CY - 20, 1e9, "?", "", v=min(v, q), w=380, h=300)
        ar = Image.new("RGBA", (90, 70), (0, 0, 0, 0))
        ImageDraw.Draw(ar).polygon([(0, 20), (50, 20), (50, 0), (90, 35), (50, 70), (50, 50), (0, 50)], fill=L.ACC + (255,))
        put(fr, ar, CX, CY - 20 + 8 * math.sin(t * 6), p=min(v, q))
        slam_badge(fr, t, B["pro"], "THE PRO CHART", L.BLUE, CX, CY + 250, v, 46)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    def one(self, fr, t, v):
        B = self.B
        put(fr, self.pl["one"], W / 2, 300, p=v)
        a = self.chart(ind=True)
        b = self.chart(ind=False, title="CLEAN CHART", tcol=L.GREEN)
        k = ease_out(clamp((t - B["mucho"] + 0.1) / 0.9))
        put(fr, shadowed(wipe(a, b, k)), CX, CY, p=v)
        if t < B["mucho"]:
            slam_badge(fr, t, B["das"], "10 INDICATORS!", L.RED, CX + 200, CY - 330, v, 44)
        if t >= B["clear"] - 0.1:
            slam_badge(fr, t, B["clear"] - 0.1, "CLEAR PRICE", L.GREEN, CX + 200, CY - 330, v, 44, 3)
        self.bull_at(fr, t, AVX, AVY, "happy" if t >= B["clear"] else "normal", v, small=True)

    def two(self, fr, t, v):
        B = self.B
        put(fr, self.pl["two"], W / 2, 300, p=v)
        sup = ease_out(clamp((t - B["support"] + 0.1) / 0.8))
        touches = sum(1 for k in range(3) if t >= B["bar"] + 0.3 * k)
        put(fr, shadowed(self.chart(sup=sup, touches=touches, title="CLEAN CHART", tcol=L.GREEN)), CX, CY, p=v)
        if touches >= 3:
            slam_badge(fr, t, B["bar"] + 0.6, "STOPPED 3 TIMES", L.ACC, CX + 170, CY - 330, v, 42)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    def rehook(self, fr, t, v):
        B = self.B
        put(fr, self.pl["rehook"], W / 2, 300, p=v)
        fx.lock_box(fr, t, CX, CY - 40, 1e9, "3", "", v=v, w=480, h=340)
        fx.eyes(fr, t, CX - 90, CY + 300, [(B["baki"] - 0.6, 6)], v=v, n_max=6, s=62, look_at=(CX, CY - 40))
        slam_badge(fr, t, B["baki"], "THE REAL THING", L.RED, CX, CY - 300, v, 46, -3)
        if t >= B["shesh"] - 0.1:
            slam_badge(fr, t, B["shesh"] - 0.1, "WITHOUT IT: ALL GONE", L.INK, CX, CY + 160, v, 40, 3)
        self.bull_at(fr, t, AVX, AVY, "worried", v, small=True)

    def save(self, fr, t, v):
        B = self.B
        q, s = fx.slam(t, B["save"] - 0.1, 0.3)
        bm = Image.new("RGBA", (300, 380), (0, 0, 0, 0))
        ImageDraw.Draw(bm).polygon([(0, 0), (300, 0), (300, 380), (150, 270), (0, 380)], fill=L.BLUE + (255,))
        put(fr, shadowed(bm), CX, CY - 60, p=min(v, max(q, 0.01)), scale=s)
        put(fr, tsprite("SAVE THIS", FNUM, 110, L.INK, pad=20), CX, CY + 250, p=min(v, q))
        self.bull_at(fr, t, AVX, AVY, "happy", v, small=True)

    def twist(self, fr, t, v):
        B = self.B
        a, b = self.spec["flips"][0]
        if t < a:
            c = card(CW, 420, 34)
            d = ImageDraw.Draw(c)
            label(d, 410, 70, "RAFI THOUGHT...", L.GREY, 34)
            if t >= B["entry"] - 0.1:
                label(d, 410, 200, "GOOD ENTRY", L.INK, 84)
                label(d, 410, 320, "= EVERYTHING ?", L.BLUE, 64)
            put(fr, shadowed(c), CX, CY - 60, p=v)
            self.put_rafi(fr, t, "head", "normal", v)
            self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)
        elif t < b:
            g = max(0.0, 1 - (t - a) / 0.25)
            q, s = fx.slam(t, a + 0.02, 0.3)
            put(fr, self.asal, CX + 20 * g * math.sin(t * 90), CY - 60, p=q, scale=s)
            self.bull_at(fr, t, AVX, AVY, "shock", 1.0, small=True)
        else:
            fx.rays(fr, t, CX, CY - 40, b, L.GREEN, r=520, v=v * 0.6)
            sh = Image.new("RGBA", (300, 340), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            sd.polygon([(150, 0), (300, 50), (290, 200), (150, 340), (10, 200), (0, 50)], fill=L.GREEN + (255,))
            sd.line([(85, 170), (135, 225), (225, 110)], fill=(255, 255, 255, 255), width=26)
            q, s = fx.slam(t, b, 0.3)
            put(fr, shadowed(sh), CX, CY - 80, p=min(v, q), scale=s)
            put(fr, tsprite("STOP LOSS SAVES YOU", FNUM, 60, L.INK, pad=16), CX, CY + 170, p=min(v, q))
            self.put_rafi(fr, t, "shrug", "shock", v)
            self.bull_at(fr, t, AVX, AVY, "happy", v, small=True)

    def three(self, fr, t, v):
        B = self.B
        put(fr, self.pl["three"], W / 2, 300, p=v)
        sl = ease_out(clamp((t - B["sl3"] + 0.2) / 0.7))
        put(fr, shadowed(self.chart(sup=1, touches=3, entry=True, sl=sl, title="PRO CHART", tcol=L.BLUE)), CX, CY, p=v)
        if t >= B["niche"] - 0.1:
            slam_badge(fr, t, B["niche"] - 0.1, "JUST BELOW SUPPORT", L.RED, CX + 150, CY - 330, v, 40)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    def compare(self, fr, t, v):
        B = self.B
        a = self.chart(ind=True, entry=True, crash=True, title="BEFORE", tcol=L.RED).copy()
        da = ImageDraw.Draw(a)
        if t >= B["b500"] - 0.1:
            da.rounded_rectangle((60, 200, 330, 320), 30, fill=L.RED + (255,))
        self.money(da, 195, 260, "-$500", (255, 255, 255), ease_out_back(clamp((t - B["b500"] + 0.1) / 0.35)), 76)
        b = self.chart(sup=1, touches=3, entry=True, sl=1, crash=True, title="", n=ENTRY + 4).copy()
        db = ImageDraw.Draw(b)
        label(db, 770, 50, "AFTER", L.GREEN, 32, "rm")
        if t >= B["r20"] - 0.1:
            db.rounded_rectangle((470, 200, 760, 320), 30, fill=L.GREEN + (255,))
            self.money(db, 615, 260, "RISK $20", (255, 255, 255), ease_out_back(clamp((t - B["r20"] + 0.1) / 0.35)), 56)
        k = ease_out(clamp((t - B["after"] + 0.1) / 0.8)) * 0.5
        put(fr, shadowed(wipe(a, b, k, from_right=True)), CX, CY, p=v)
        put(fr, tsprite("BEFORE vs AFTER", FNUM, 64, L.INK, pad=14), W / 2, 300, p=v)
        if t >= B["after"]:
            self.put_rafi(fr, t, "cheer", "happy", v)
        else:
            self.put_rafi(fr, t, "phone", "sad", v)
        self.bull_at(fr, t, AVX, AVY, "happy" if t >= B["r20"] else "worried", v, small=True)

    def cta(self, fr, t, v):
        super().cta(fr, t, v)
        slam_badge(fr, t, self.B["echo"], "YOUR CHART: BEFORE OR AFTER?", L.ACC, W / 2, 300, v, 38, 0)

    def join(self, fr, t, v):
        B = self.B
        put(fr, shadowed(badge("LEARN TRADING WITH ME", L.BLUE, size=40, r=20), 14, 8, 0.2), W / 2, 300, p=v)
        c = card(820, 640, 34)
        d = ImageDraw.Draw(c)
        label(d, 410, 80, "MY COMMUNITY", L.GREY, 34)
        d.text((410, 210), "TELEGRAM", font=font(FNUM, 120), fill=L.BLUE + (255,), anchor="mm")
        if t >= B["j_now"] - 0.1:
            q = ease_out_back(clamp((t - B["j_now"] + 0.1) / 0.35))
            pulse = 1 + 0.04 * math.sin(t * 8)
            bw, bh = 520 * q * pulse, 140 * q * pulse
            d.rounded_rectangle((410 - bw / 2, 400 - bh / 2, 410 + bw / 2, 400 + bh / 2), 70, fill=L.GREEN + (255,))
            if q > 0.7:
                d.text((410, 400), "JOIN NOW", font=font(FNUM, 80), fill=(255, 255, 255, 255), anchor="mm")
        if t >= B["j_link"]:
            label(d, 410, 560, "LINK IN BIO", L.ACC, 50)
        put(fr, shadowed(c), CX, CY - 20, p=v)
        if t >= B["j_link"]:
            k = clamp((t - B["j_link"]) / 0.4)
            ar = Image.new("RGBA", (120, 140), (0, 0, 0, 0))
            ImageDraw.Draw(ar).polygon([(60, 0), (120, 70), (80, 70), (80, 140), (40, 140), (40, 70), (0, 70)], fill=L.ACC + (255,))
            put(fr, ar, CX + 330, CY - 380 - 30 * abs(math.sin(t * 5)), p=min(v, k))
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)
        a = self.S["join"][0]
        put(fr, self.nfa, W / 2, 1680, p=min(v, clamp((t - a - 0.3) / 0.4)))
        put(fr, self.nfa_bn, W / 2, 1750, p=min(v, clamp((t - a - 0.5) / 0.4)))

    def frame(self, t):
        fr = self.background(t)
        flip = any(a <= t < b for a, b in self.spec.get("flips", []))
        if not flip:
            for (spr, x, y, ph, sp) in self.floaters:
                put(fr, spr, x + 10 * math.sin(t * sp + ph), y + 16 * math.sin(t * sp * 1.3 + ph), p=1.0, alpha=clamp(t / 0.6) * 0.95)
        for name in NAMES:
            a, b = self.S[name]
            vv = L.vis(t, a, b)
            if vv > 0:
                getattr(self, name)(fr, t, vv)
        self.caps.draw(fr, t)
        fr = self.camera(fr, t)
        self.progress(fr, t)
        out = L.np.asarray(fr.convert("RGB")).astype(L.np.float32)
        out = out * clamp(t / 0.25) + L.FADE * (1 - clamp(t / 0.25))
        if t > self.dur - 0.4:
            out *= clamp((self.dur - t) / 0.4) * 0.15 + 0.85
        return L.np.clip(out, 0, 255).astype(L.np.uint8)


L.Scene = Scene19
if __name__ == "__main__":
    L.main()
