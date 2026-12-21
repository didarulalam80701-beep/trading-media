"""Video 6 scenes (Hindi, dark look): Revenge Trading. Run with REEL_LOOK=dark."""
import math
import sys

sys.path.insert(0, "/root/.claude/skills/trading-reel-video/scripts")
import light_render as L  # noqa: E402
import fx  # noqa: E402
from light_render import (FEB, FER, FNUM, W, Image, ImageDraw, badge, card, clamp, ease_out, ease_out_back,  # noqa: E402
                          font, pill, put, shadowed, tsprite)

CX, CY = W / 2, 820
AVX, AVY = 870, 1235


def ctext(d, cx, y, txt, f, col):
    d.text((cx - f.getlength(txt) / 2, y), txt, font=f, fill=col)


def candle(d, x, y_open, y_close, wick=30, w=56, col=None):
    up = y_close < y_open
    c = col or (L.GREEN if up else L.RED)
    top, bot = min(y_open, y_close), max(y_open, y_close)
    d.line((x, top - wick, x, bot + wick), fill=c + (255,), width=6)
    d.rounded_rectangle((x - w / 2, top, x + w / 2, max(bot, top + 6)), 8, fill=c + (255,))


class Scene6(L.Scene):
    def __init__(self, spec):
        super().__init__(spec)
        self.pl = {"hook": pill("!", "End tak dekho"), "promise": pill("1", "1 Rule = account safe"),
                   "name": pill("2", "Iska naam"), "signs": pill("3", "3 Signs"),
                   "s1": pill("1", "Sign 1/3"), "s2": pill("2", "Sign 2/3"), "twist": pill("?", "Sab kehte hain..."),
                   "s3": pill("3", "Sign 3/3"), "rule": pill("!", "The Rule"), "loop": pill("!", "Yaad rakho")}
        self.st_loss = shadowed(badge("LOSS  -$50", L.RED, size=60, r=26), 16, 10, 0.3)
        self.st_mis = shadowed(badge("BIGGEST MISTAKE", L.ACC, (24, 18, 14), size=50, r=22), 14, 8, 0.3)
        self.rev = tsprite("REVENGE", FNUM, 190, L.RED, pad=20)
        self.trd = tsprite("TRADING", FNUM, 150, L.INK, pad=20)
        self.st_now = shadowed(badge("0 SEC LATER", L.RED, size=46, r=22), 14, 8, 0.3)
        self.st_x2 = shadowed(badge("x2 RISK", L.RED, size=56, r=24), 16, 10, 0.3)
        self.quote = tsprite("\u201cRecover fast!\u201d", L.FSERI, 120, L.INK, pad=20)
        self.par = tsprite("PAR ASAL MEIN...", FNUM, 110, (16, 16, 16), pad=20)
        self.par2 = tsprite("yahi jaldbaazi", L.FSERI, 120, (16, 16, 16), pad=20)
        self.st_zero = shadowed(badge("ACCOUNT  $0", L.RED, size=60, r=26), 16, 10, 0.3)
        self.st_nosl = shadowed(badge("NO STOP LOSS", L.RED, size=56, r=24), 16, 10, 0.3)
        self.loop_big = tsprite("1 LOSS", FNUM, 170, L.INK, pad=20)
        self.loop_sub = tsprite("= REVENGE?", FNUM, 120, L.RED, pad=20)
        self.st_stop = shadowed(badge("STOP. BREAK.", L.GREEN, (16, 16, 16), size=56, r=24), 16, 10, 0.3)

    # 0-3.9 s  R5 no intro, R1 promise starts
    def hook(self, fr, t, v):
        B = self.B
        put(fr, self.pl["hook"], W / 2, 300, p=v)
        c = card(820, 760, 34)
        d = ImageDraw.Draw(c)
        d.text((40, 32), "BALANCE", font=font(FEB, 32), fill=L.GREY)
        bal = fx.count_text(t, B["loss"], B["loss"] + 0.8, 1000, 950, "${:,d}")
        ctext(d, 410, 90, bal, font(FNUM, 150), (L.RED if t >= B["loss"] else L.INK) + (255,))
        # small red candles falling
        for i in range(6):
            ti = 0.15 + i * 0.12
            if t >= ti:
                yo = 400 + i * 30
                candle(d, 110 + i * 120, yo, yo + 70 + 10 * i)
        put(fr, shadowed(c), CX, CY, p=v)
        q, s = fx.slam(t, B["loss"], 0.28)
        if q > 0:
            put(fr, self.st_loss, CX + 150, CY - 330, p=min(v, q), scale=s, rot=6)
        q, s = fx.slam(t, B["galti"], 0.28)
        if q > 0:
            fx.rays(fr, t, CX, CY + 300, B["galti"], L.ACC, r=420, v=v)
            put(fr, self.st_mis, CX - 60, CY + 300, p=min(v, q), scale=s, rot=-5)
        self.bull_at(fr, t, AVX, AVY, "worried" if t < B["galti"] else "shock", v, small=True)

    # 3.9-7.6 s  R1: the rule at the end, locked (open loop)
    def promise(self, fr, t, v):
        put(fr, self.pl["promise"], W / 2, 300, p=v)
        fx.lock_box(fr, t, CX, CY - 20, 1e9, "?", "", v=v, w=460, h=340)
        q1 = clamp((t - self.B["rule1"]) / 0.3)
        if q1 > 0:
            put(fr, tsprite("1 RULE = ?", FNUM, 84, L.INK, pad=20), CX, CY + 250, p=min(v, q1),
                scale=1 + 0.04 * math.sin(t * 8))
        if t >= self.B["acct"]:
            q, s = fx.slam(t, self.B["acct"], 0.3)
            put(fr, shadowed(badge("SAVES YOUR ACCOUNT", L.GREEN, (16, 16, 16), size=46, r=22), 14, 8, 0.3),
                CX - 160, CY + 360, p=min(v, q), scale=s, rot=-3)
        if t >= self.B["end"]:
            q = clamp((t - self.B["end"]) / 0.3)
            put(fr, tsprite("AT THE END", FEB, 46, L.BLUE), CX, CY - 330, p=min(v, q))
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    # 7.6-9.6 s  name
    def name(self, fr, t, v):
        put(fr, self.pl["name"], W / 2, 300, p=v)
        q, s = fx.slam(t, self.B["rev"], 0.3)
        if q > 0:
            fx.rays(fr, t, CX, CY - 60, self.B["rev"], L.RED, r=560, v=v)
            put(fr, self.rev, CX, CY - 100, p=min(v, q), scale=s, rot=-3 + 1.5 * math.sin(t * 20) * (1 - q))
        q, s = fx.slam(t, self.B["trd"], 0.3)
        if q > 0:
            put(fr, self.trd, CX, CY + 100, p=min(v, q), scale=s)
        self.bull_at(fr, t, AVX, AVY, "shock" if t >= self.B["rev"] else "normal", v, small=True)

    # 9.6-13.4 s  R2 + R3: three slots, the third one locked and announced
    def signs(self, fr, t, v):
        B = self.B
        put(fr, self.pl["signs"], W / 2, 300, p=v)
        c = card(820, 760, 34)
        d = ImageDraw.Draw(c)
        d.text((40, 32), "REVENGE TRADING", font=font(FEB, 32), fill=L.BLUE)
        d.text((780, 28), "0 / 3", font=font(FNUM, 44), fill=L.GREY, anchor="ra")
        for i in range(3):
            ti = B["teen"] + i * 0.18
            q = clamp((t - ti) / 0.3)
            if q <= 0:
                continue
            y = 120 + i * 200 + int(20 * (1 - ease_out(q)))
            a = int(255 * q)
            hot = i == 2 and t >= B["teesra"]
            d.rounded_rectangle((30, y, 790, y + 160), 24, fill=L.ROW + (a,),
                                outline=(L.ACC + (a,)) if hot else None, width=4)
            d.text((110, y + 80), str(i + 1), font=font(FNUM, 80), fill=(L.ACC if hot else L.GREY) + (a,), anchor="mm")
            d.text((190, y + 80), "? ? ?", font=font(FEB, 54), fill=L.GREY + (a,), anchor="lm")
            if hot:
                d.text((770, y + 80), "MOST DO IT", font=font(FEB, 34), fill=L.ACC + (a,), anchor="rm")
        put(fr, shadowed(c), CX, CY, p=v)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    # 13.4-16.4 s  sign 1: new trade right after a loss
    def s1(self, fr, t, v):
        B = self.B
        put(fr, self.pl["s1"], W / 2, 300, p=v)
        c = card(820, 760, 34)
        d = ImageDraw.Draw(c)
        d.text((40, 32), "SIGN 1 / 3", font=font(FEB, 32), fill=L.BLUE)
        candle(d, 230, 230, 470, wick=40, w=90)
        d.text((230, 560), "LOSS", font=font(FEB, 40), fill=L.RED, anchor="mm")
        if t >= B["turant"]:
            k = ease_out(clamp((t - B["turant"]) / 0.4))
            d.line((300, 350, 300 + 230 * k, 350), fill=L.INK + (255,), width=8)
            if k > 0.95:
                d.polygon([(530, 330), (560, 350), (530, 370)], fill=L.INK + (255,))
        if t >= B["naya"]:
            q = ease_out_back(clamp((t - B["naya"]) / 0.35))
            rr = 110 * q
            d.rounded_rectangle((640 - rr, 350 - rr * 0.6, 640 + rr, 350 + rr * 0.6), 20, fill=L.BLUE + (255,))
            if q > 0.7:
                d.text((640, 350), "NEW", font=font(FNUM, 56), fill=(24, 18, 14), anchor="mm")
                d.text((640, 560), "TRADE", font=font(FEB, 40), fill=L.BLUE, anchor="mm")
        put(fr, shadowed(c), CX, CY, p=v)
        q, s = fx.slam(t, B["turant"], 0.28)
        if q > 0:
            put(fr, self.st_now, CX + 120, CY - 330, p=min(v, q), scale=s, rot=5)
        self.bull_at(fr, t, AVX, AVY, "worried", v, small=True)

    # 16.4-18.9 s  sign 2: Lot size doubled (strike_swap, worse value in red)
    def s2(self, fr, t, v):
        B = self.B
        put(fr, self.pl["s2"], W / 2, 300, p=v)
        c = card(820, 760, 34)
        d = ImageDraw.Draw(c)
        d.text((40, 32), "SIGN 2 / 3", font=font(FEB, 32), fill=L.BLUE)
        d.text((40, 90), "LOT SIZE", font=font(FEB, 44), fill=L.GREY)
        put(fr, shadowed(c), CX, CY, p=v)
        if t >= B["lot"] - 0.2:
            fx.strike_swap(fr, t, CX, CY + 40, "0.01", "0.02", B["lot"] + 0.3, B["double"], size=170, v=v,
                           new_col=L.RED)
        q, s = fx.slam(t, B["double"] + 0.15, 0.28)
        if q > 0:
            put(fr, self.st_x2, CX + 190, CY + 300, p=min(v, q), scale=s, rot=-6)
        self.bull_at(fr, t, AVX, AVY, "shock" if t >= B["double"] else "normal", v, small=True)

    # 18.9-24.7 s  R6 twist: "Sab kehte hain..." -> lime flip "par asal mein" -> account $0
    def twist(self, fr, t, v):
        B = self.B
        a, b = self.spec["flips"][0]
        if t < a:
            put(fr, self.pl["twist"], W / 2, 300, p=v)
            c = card(820, 600, 34)
            d = ImageDraw.Draw(c)
            d.text((40, 32), "EVERYONE SAYS", font=font(FEB, 32), fill=L.GREY)
            for i in range(3):
                d.ellipse((60 + i * 70, 470, 110 + i * 70, 520), fill=(L.GREY if i else L.BLUE) + (255,))
            put(fr, shadowed(c), CX, CY - 60, p=v)
            q = clamp((t - B["says"] - 0.2) / 0.4)
            put(fr, self.quote, CX, CY - 80, p=min(v, q), scale=1 + 0.03 * math.sin(t * 6))
            if t >= B["recover"]:
                q2, s2 = fx.slam(t, B["recover"], 0.3)
                put(fr, shadowed(badge("RECOVER", L.GREEN, (16, 16, 16), size=50, r=22), 14, 8, 0.3),
                    CX - 150, CY + 140, p=min(v, q2), scale=s2, rot=-5)
            self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)
        elif t < b:
            # lime flip: black type on lime, glitch offset in the first frames
            g = max(0.0, 1 - (t - a) / 0.25)
            off = 18 * g * math.sin(t * 90)
            q, s = fx.slam(t, a + 0.02, 0.3)
            put(fr, self.par, CX + off, CY - 160, p=q, scale=s)
            q2 = clamp((t - B["jald"]) / 0.3)
            if q2 > 0:
                put(fr, self.par2, CX, CY + 40, p=q2, scale=1 + 0.25 * (1 - ease_out(q2)))
            self.bull_at(fr, t, AVX, AVY, "shock", 1.0, small=True)
        else:
            c = card(820, 760, 34)
            d = ImageDraw.Draw(c)
            d.text((40, 32), "ACCOUNT", font=font(FEB, 32), fill=L.GREY)
            bal = fx.count_text(t, b, B["khatam"] + 0.15, 950, 0, "${:,d}")
            ctext(d, 410, 230, bal, font(FNUM, 190), L.RED + (255,))
            put(fr, shadowed(c), CX, CY, p=v)
            q, s = fx.slam(t, B["khatam"], 0.28)
            if q > 0:
                put(fr, self.st_zero, CX - 40, CY + 290, p=min(v, q), scale=s, rot=-6)
            self.bull_at(fr, t, AVX, AVY, "shock", v, small=True)

    # 24.7-27.0 s  sign 3 (the best, announced early): Stop Loss removed
    def s3(self, fr, t, v):
        B = self.B
        put(fr, self.pl["s3"], W / 2, 300, p=v)
        c = card(820, 760, 34)
        d = ImageDraw.Draw(c)
        d.text((40, 32), "SIGN 3 / 3", font=font(FEB, 32), fill=L.ACC)
        pts = [(40 + i * 25, 250 + 40 * math.sin(i * 0.5) + (i * 9 if i > 14 else 0)) for i in range(30)]
        d.line(pts, fill=L.INK + (255,), width=7)
        sl_a = 255 if t < B["hata"] else int(255 * (1 - clamp((t - B["hata"]) / 0.4)))
        for x in range(40, 790, 40):
            d.line((x, 480, x + 22, 480), fill=L.RED + (sl_a,), width=6)
        d.text((40, 500), "STOP LOSS", font=font(FEB, 36), fill=L.RED + (sl_a,))
        if t >= B["hata"]:
            k = ease_out(clamp((t - B["hata"]) / 0.3))
            d.line((40, 640, 40 + 740 * k, 640), fill=L.RED + (255,), width=10)
        put(fr, shadowed(c), CX, CY, p=v)
        q, s = fx.slam(t, B["hata"] + 0.1, 0.28)
        if q > 0:
            put(fr, self.st_nosl, CX - 80, CY + 330, p=min(v, q), scale=s, rot=5)
        self.bull_at(fr, t, AVX, AVY, "shock" if t >= B["hata"] else "worried", v, small=True)

    # 27.0-31.5 s  the rule: the lock box opens, then the checklist grows
    def rule(self, fr, t, v):
        B = self.B
        put(fr, self.pl["rule"], W / 2, 300, p=v)
        if t < B["chart"] - 0.35:
            fx.lock_box(fr, t, CX, CY - 20, B["rule"], "?", "1 RULE", v=v, w=460, h=340)
        else:
            q0 = clamp((t - B["chart"] + 0.35) / 0.3)
            c = card(820, 760, 34)
            d = ImageDraw.Draw(c)
            d.text((40, 32), "AFTER 1 LOSS", font=font(FEB, 32), fill=L.BLUE)
            n = fx.checklist(d, t, 30, 110, [(B["chart"], "CLOSE THE CHART"), (B["das"], "10 MIN BREAK"),
                                             (B["brk"] + 0.3, "THEN THINK")], w=760, row_h=150, gap=40, size=48)
            d.text((780, 28), "%d / 3" % n, font=font(FNUM, 44), fill=L.BLUE, anchor="ra")
            put(fr, shadowed(c), CX, CY, p=min(v, q0))
            fx.confetti(fr, t, CX, CY - 100, B["brk"], v=v)
        self.bull_at(fr, t, AVX, AVY, "happy" if t >= B["rule"] else "normal", v, small=True)

    # 31.5-35.0 s  R7 loop: echoes the first line
    def loop(self, fr, t, v):
        B = self.B
        put(fr, self.pl["loop"], W / 2, 300, p=v)
        q, s = fx.slam(t, B["yahi"], 0.3)
        if q > 0:
            put(fr, self.loop_big, CX, CY - 180, p=min(v, q), scale=s)
        q, s = fx.slam(t, B["yahi"] + 0.6, 0.3)
        if q > 0:
            put(fr, self.loop_sub, CX, CY, p=min(v, q), scale=s)
        q, s = fx.slam(t, B["galti2"], 0.28)
        if q > 0:
            put(fr, self.st_mis, CX, CY + 220, p=min(v, q), scale=s, rot=-4)
        self.bull_at(fr, t, AVX, AVY, "normal", v, small=True)

    def frame(self, t):
        fr = self.background(t)
        flip = any(a <= t < b for a, b in self.spec.get("flips", []))
        if not flip:
            for (spr, x, y, ph, sp) in self.floaters:
                put(fr, spr, x + 10 * math.sin(t * sp + ph), y + 16 * math.sin(t * sp * 1.3 + ph), p=1.0,
                    alpha=clamp(t / 0.6) * 0.6)
        for name in ("hook", "promise", "name", "signs", "s1", "s2", "twist", "s3", "rule", "loop", "cta"):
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


L.Scene = Scene6
if __name__ == "__main__":
    L.main()
