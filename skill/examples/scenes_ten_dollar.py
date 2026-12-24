"""Video 10 scenes (Bangla, light look): $10 diye trading -> mase koto ay?"""
import math, sys
sys.path.insert(0, "/root/.claude/skills/trading-reel-video/scripts")
import light_render as L  # noqa: E402
import fx  # noqa: E402
from light_render import (FB, FEB, FNUM, W, Image, ImageDraw, badge, card, clamp, ease_out, ease_out_back,  # noqa: E402
                          font, pill, put, shadowed, tsprite)

CX, CY = W / 2, 820
AVX, AVY = 905, 1120


def label(d, x, y, txt, col, size=34, anchor="mm"):
    d.text((x, y), txt, font=font(FEB, size), fill=col + (255,), anchor=anchor)


class Scene10(L.Scene):
    def __init__(self, spec):
        super().__init__(spec)
        self.pl = {"promise": pill("!", "Telegram-এর promise"), "math": pill("1", "হিসাব"), "month": pill("2", "এক মাস"),
                   "truth": pill("3", "শেষের কথা")}
        self.st_lost = shadowed(badge("$10 LOST?", L.RED, size=54, r=24), 16, 10, 0.2)
        self.st_good = shadowed(badge("TOO GOOD TO BE TRUE?", L.ACC, size=40, r=20), 14, 8, 0.2)
        self.st_gamble = shadowed(badge("HUGE LOT = GAMBLING", L.RED, size=46, r=22), 16, 10, 0.2)
        self.how = tsprite("তাহলে $1000 কীভাবে?", FB, 104, (16, 16, 16), pad=20)

    def hook(self, fr, t, v):
        B = self.B
        if t < B["shesh"] - 0.1:
            c = card(820, 700, 34)
            d = ImageDraw.Draw(c)
            label(d, 40, 52, "START WITH", L.GREY, 32, "lm")
            q = ease_out_back(clamp((t - B["ten"] + 0.1) / 0.4))
            if q > 0:
                d.text((410, 230), "$10", font=font(FNUM, int(200 * min(1, q) + 1)), fill=L.GREEN + (255,), anchor="mm")
            if t >= B["month_q"]:
                qa = ease_out(clamp((t - B["month_q"]) / 0.4))
                d.line((410, 360, 410, 360 + 90 * qa), fill=L.GREY + (255,), width=8)
                label(d, 410, 330 + 150, "PER MONTH", L.GREY, 34)
            if t >= B["ay"]:
                wob = 1 + 0.06 * math.sin(t * 10)
                d.text((410, 590), "$ ?", font=font(FNUM, int(150 * wob)), fill=L.BLUE + (255,), anchor="mm")
            put(fr, shadowed(c), CX, CY, p=v)
            self.bull_at(fr, t, AVX, AVY, "shock" if t >= B["chomke"] else "normal", v, small=True)
        else:
            fx.lock_box(fr, t, CX, CY - 40, 1e9, "?", "", v=v, w=520, h=360)
            put(fr, tsprite("LAST POINT", FNUM, 70, L.ACC, pad=16), CX, CY - 290, p=v)
            q, s = fx.slam(t, B["harabe"], 0.28)
            if q > 0:
                put(fr, self.st_lost, CX, CY + 260, p=min(v, q), scale=s, rot=-5)
            self.bull_at(fr, t, AVX, AVY, "worried", v, small=True)

    def promise(self, fr, t, v):
        B = self.B
        put(fr, self.pl["promise"], W / 2, 300, p=v)
        c = card(820, 560, 34)
        d = ImageDraw.Draw(c)
        d.ellipse((36, 36, 106, 106), fill=L.BLUE + (255,))
        label(d, 71, 71, "VIP", (255, 255, 255), 24)
        label(d, 130, 71, "SIGNAL GROUP", L.INK, 32, "lm")
        d.rounded_rectangle((40, 150, 780, 500), 30, fill=(236, 244, 255, 255))
        if t >= B["tg10"] - 0.1:
            d.text((140, 325), "$10", font=font(FNUM, 120), fill=(20, 20, 20, 255), anchor="mm")
        if t >= B["tg10"] + 0.3:
            k = ease_out(clamp((t - B["tg10"] - 0.3) / 0.4))
            d.line((250, 325, 250 + 150 * k, 325), fill=L.GREEN + (255,), width=12)
            if k > 0.9:
                d.polygon([(400, 300), (440, 325), (400, 350)], fill=L.GREEN + (255,))
        q = ease_out_back(clamp((t - B["tg1000"]) / 0.35))
        if q > 0:
            d.text((600, 325), "$1000", font=font(FNUM, int(110 * q) + 1), fill=L.GREEN + (255,), anchor="mm")
        put(fr, shadowed(c), CX, CY, p=v)
        q2, s2 = fx.slam(t, B["kintu"] - 0.5, 0.3)
        if q2 > 0:
            put(fr, self.st_good, CX - 90, CY + 330, p=min(v, q2), scale=s2, rot=-3)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    def math(self, fr, t, v):
        B = self.B
        put(fr, self.pl["math"], W / 2, 300, p=v)
        c = card(820, 700, 34)
        d = ImageDraw.Draw(c)
        label(d, 40, 52, "THE REAL MATH", L.BLUE, 32, "lm")
        rows = [(B["hisab"], "ACCOUNT", "$10", (20, 20, 20)), (B["risk"], "RISK / TRADE", "1%", L.BLUE)]
        for i, (tb, k, val, col) in enumerate(rows):
            qa = clamp((t - tb) / 0.3)
            if qa <= 0:
                continue
            y = 150 + i * 150
            a = int(255 * qa)
            d.rounded_rectangle((30, y - 55, 790, y + 55), 22, fill=(245, 245, 248, a))
            d.text((60, y), k, font=font(FEB, 38), fill=L.GREY + (a,), anchor="lm")
            d.text((760, y), val, font=font(FNUM, 70), fill=col + (a,), anchor="rm")
        if t >= B["cent0"]:
            d.line((60, 400, 760, 400), fill=L.GREY + (255,), width=3)
            label(d, 410, 450, "= RISK PER TRADE", L.GREY, 32)
            txt = "$0.10" if t >= B["cent"] else fx.count_text(t, B["cent0"], B["cent"], 1000, 10, "${:d}")
            if t < B["cent"]:
                txt = "$" + "%.2f" % (int(txt[1:]) / 100)
            d.text((410, 570), txt, font=font(FNUM, 150), fill=L.RED + (255,), anchor="mm")
        put(fr, shadowed(c), CX, CY, p=v)
        q, s = fx.slam(t, B["cent"], 0.28)
        if q > 0:
            put(fr, shadowed(badge("ONLY 10 CENTS", L.RED, size=44, r=22), 14, 8, 0.2), CX - 120, CY + 420, p=min(v, q), scale=s, rot=-4)
        self.bull_at(fr, t, AVX, AVY, "shock" if t >= B["cent"] else "normal", v, small=True)

    def month(self, fr, t, v):
        B = self.B
        put(fr, self.pl["month"], W / 2, 300, p=v)
        c = card(820, 700, 34)
        d = ImageDraw.Draw(c)
        label(d, 40, 52, "A GREAT MONTH", L.GREEN, 32, "lm")
        # target bar $1 vs reached
        x0, x1 = 80, 740
        d.rounded_rectangle((x0, 300, x1, 380), 40, fill=(235, 235, 240, 255))
        k = ease_out(clamp((t - B["labh"]) / 1.0)) * 0.6
        if k > 0:
            d.rounded_rectangle((x0, 300, x0 + (x1 - x0) * k, 380), 40, fill=L.GREEN + (255,))
        label(d, x1, 260, "$1", (20, 20, 20), 50, "rm")
        label(d, x0, 260, "$0", L.GREY, 40, "lm")
        if t >= B["one"]:
            txt = "$" + "%.2f" % (0.6 * clamp((t - B["labh"]) / 1.0))
            d.text((410, 520), txt, font=font(FNUM, 140), fill=L.GREEN + (255,), anchor="mm")
        put(fr, shadowed(c), CX, CY, p=v)
        q, s = fx.slam(t, B["na"], 0.28)
        if q > 0:
            put(fr, shadowed(badge("NOT EVEN $1", L.RED, size=52, r=24), 16, 10, 0.2), CX - 120, CY + 420, p=min(v, q), scale=s, rot=-5)
        self.bull_at(fr, t, AVX, AVY, "worried" if t >= B["na"] else "normal", v, small=True)

    def twist(self, fr, t, v):
        B = self.B
        a, b = self.spec["flips"][0]
        if t < b:
            g = max(0.0, 1 - (t - a) / 0.25)
            q, s = fx.slam(t, a + 0.02, 0.3)
            put(fr, self.how, CX + 20 * g * math.sin(t * 90), CY - 60, p=q, scale=s)
            self.bull_at(fr, t, AVX, AVY, "shock", 1.0, small=True)
            return
        q, s = fx.slam(t, B["lot"], 0.28)
        if q > 0:
            put(fr, self.st_gamble, CX, 330, p=min(v, q), scale=s, rot=-4)
        c = card(820, 560, 34)
        d = ImageDraw.Draw(c)
        label(d, 40, 52, "ACCOUNT", L.GREY, 32, "lm")
        put(fr, shadowed(c), CX, CY + 40, p=v)
        if t >= B["acct"] - 0.2:
            fx.strike_swap(fr, t, CX, CY + 90, "$10", "$0", B["acct"] + 0.1, B["zero"], size=170, v=v, new_col=L.RED)
        else:
            put(fr, tsprite("$10", FNUM, 170, L.GREEN, pad=20), CX, CY + 90, p=v)
        self.bull_at(fr, t, AVX, AVY, "shock" if t >= B["zero"] else "worried", v, small=True)

    def truth(self, fr, t, v):
        B = self.B
        put(fr, self.pl["truth"], W / 2, 300, p=v)
        if t < B["dosh"] - 0.1:
            fx.lock_box(fr, t, CX, CY - 40, B["dosh"] - 0.15, "?", "", v=v, w=520, h=360)
            self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)
            return
        c = card(820, 720, 34)
        d = ImageDraw.Draw(c)
        label(d, 40, 52, "YOUR $10 IS", L.BLUE, 32, "lm")
        if t >= B["ayer"]:
            d.text((410, 170), "INCOME MONEY", font=font(FNUM, 72), fill=(160, 150, 140, 255), anchor="mm")
            if t >= B["ayer"] + 0.4:
                k = ease_out(clamp((t - B["ayer"] - 0.4) / 0.3))
                d.line((120, 175, 120 + 580 * k, 165), fill=L.RED + (255,), width=10)
        q = ease_out_back(clamp((t - B["shekhar"]) / 0.35))
        if q > 0:
            d.text((410, 320), "LEARNING MONEY", font=font(FNUM, int(78 * q) + 1), fill=L.GREEN + (255,), anchor="mm")
        if t >= B["lokkho"]:
            rows = [(B["bachiye"], "KEEP ACCOUNT ALIVE")]
            d.text((410, 450), "GOAL #1", font=font(FEB, 38), fill=L.GREY + (255,), anchor="mm")
            fx.checklist(d, t, 30, 500, rows, w=760, row_h=150, gap=30, size=48)
        if t >= B["shekhar"]:
            fx.rays(fr, t, CX, CY - 90, B["shekhar"], L.ACC, r=520, v=v * 0.8)
        put(fr, shadowed(c), CX, CY, p=v)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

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
            y = CY - 380 - 30 * abs(math.sin(t * 5))
            ar = Image.new("RGBA", (120, 140), (0, 0, 0, 0))
            ImageDraw.Draw(ar).polygon([(60, 0), (120, 70), (80, 70), (80, 140), (40, 140), (40, 70), (0, 70)], fill=L.ACC + (255,))
            put(fr, ar, CX + 330, y, p=min(v, k))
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
        for name in ("hook", "promise", "math", "month", "twist", "truth", "cta", "join"):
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


L.Scene = Scene10
if __name__ == "__main__":
    L.main()
