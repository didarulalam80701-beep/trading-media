"""Video 21: FOMO ghost v2 ('10/10' pass, owner asked 2026-12-28). Same story, shorter, with:
animated characters (arm poses tween, blink, sway, ghost tail wave, ghost laughs), parallax street layers,
a moving camera with close-ups, a stronger hook (the ghost snatches Rafi's phone in the first second),
bigger text, custom sound design, and a next-episode teaser (Leverage snake).
World (background layers + characters) goes through the camera; headlines/cards stay sharp on top.
Usage: python3 fomo2.py spec.json out_dir [workers]  |  ONLY_FRAMES=.. python3 fomo2.py spec.json prev/"""
import hashlib, json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/root/.claude/skills/trading-reel-video/characters")
import fomo as F  # noqa: E402  (helpers: headline, put, pop, chart_img, cards, ...)
from fomo import W, H, FPS, INK, clamp, ease_out, pop, put, headline, rr, shadowed, mtext, font, HEAD, BNF  # noqa

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "rafi_cache")
K = 0.6  # chars canvas (1200x2000 at S=2) -> 720x1200 sprite; 1 chars unit = 1.2 px; feet at y 1128
ARMS = {"stand": [((185, 590), (190, 690)), ((415, 590), (410, 690))],
        "head": [((150, 380), (225, 300)), ((450, 380), (375, 300))],
        "point": [((185, 590), (190, 690)), ((470, 400), (540, 300))],
        "cheer": [((140, 380), (120, 270)), ((460, 380), (480, 270))],
        "phone": [((200, 600), (280, 560)), ((400, 600), (320, 560))],
        "shrug": [((140, 560), (110, 470)), ((460, 560), (490, 470))],
        "reach": [((185, 590), (190, 690)), ((480, 500), (575, 455))],
        "think": [((185, 590), (190, 690)), ((450, 600), (345, 440))]}


def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def rafi_key(st):
    return hashlib.md5(json.dumps(st, sort_keys=True).encode()).hexdigest()[:16]


def rafi_draw(st):
    import chars
    pa, pb, kq, face, blink, swq, phone = st
    k = kq / 5.0
    arms = []
    for j in range(2):
        (ma, ba), (mb, bb) = ARMS[pa][j], ARMS[pb][j]
        m = (ma[0] + (mb[0] - ma[0]) * k, ma[1] + (mb[1] - ma[1]) * k)
        b = (ba[0] + (bb[0] - ba[0]) * k, ba[1] + (bb[1] - ba[1]) * k)
        sw = 7 * math.sin(swq * math.pi / 2 + j * 1.3)
        arms.append(((m[0], m[1] + sw * 0.5), (b[0], b[1] + sw)))
    im = chars.draw(chars.CAST["main"], "stand", face, S=2, blink=bool(blink), full=True, rim=((255, 170, 90), "left"),
                    arm_ovr=arms, phone=(300, 525) if phone else None)
    return im.resize((int(im.width * K), int(im.height * K)), Image.LANCZOS)


def _render_key(st):
    p = os.path.join(CACHE, rafi_key(st) + ".png")
    if not os.path.exists(p):
        rafi_draw(st).save(p)
    return p


def draw_snake(lay, t, cx, cy, sc, sil=0.0):
    d = ImageDraw.Draw(lay)
    n = 46
    pts = []
    for i in range(n):
        u = i / (n - 1)
        x = cx + (-420 + 760 * u) * sc
        y = cy + (130 * math.sin(u * 7.5 - t * 4) * (0.4 + 0.6 * u)) * sc
        pts.append((x, y))
    for i in range(n - 1, -1, -1):
        u = i / (n - 1)
        r = (78 - 52 * u) * sc
        x, y = pts[i]
        c = (150, 70, 200) if (i // 3) % 2 == 0 else (255, 200, 40)
        if sil > 0:
            c = tuple(int(v * (1 - sil) + 15 * sil) for v in c)
        d.ellipse((x - r - 6 * sc, y - r - 6 * sc, x + r + 6 * sc, y + r + 6 * sc), fill=INK + (255,))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (255,))
    hx, hy = pts[0]
    hx -= 40 * sc
    d.ellipse((hx - 120 * sc, hy - 95 * sc, hx + 110 * sc, hy + 95 * sc), fill=INK + (255,))
    hc = (150, 70, 200) if sil <= 0 else (25, 18, 30)
    d.ellipse((hx - 110 * sc, hy - 85 * sc, hx + 100 * sc, hy + 85 * sc), fill=hc + (255,))
    if sil < 0.5:
        for ex in (-50, 30):
            d.ellipse((hx + (ex - 26) * sc, hy - 60 * sc, hx + (ex + 26) * sc, hy - 8 * sc), fill=(255, 230, 60, 255), outline=INK + (255,), width=int(5 * sc))
            d.ellipse((hx + (ex - 6) * sc, hy - 54 * sc, hx + (ex + 6) * sc, hy - 14 * sc), fill=INK + (255,))
        fl = (math.sin(t * 9) > 0)
        if fl:
            d.line([(hx - 100 * sc, hy + 40 * sc), (hx - 190 * sc, hy + 50 * sc)], fill=(230, 40, 60, 255), width=int(10 * sc))
            d.line([(hx - 190 * sc, hy + 50 * sc), (hx - 220 * sc, hy + 30 * sc)], fill=(230, 40, 60, 255), width=int(8 * sc))
            d.line([(hx - 190 * sc, hy + 50 * sc), (hx - 220 * sc, hy + 74 * sc)], fill=(230, 40, 60, 255), width=int(8 * sc))
    else:
        for ex in (-50, 30):
            d.ellipse((hx + (ex - 16) * sc, hy - 46 * sc, hx + (ex + 16) * sc, hy - 18 * sc), fill=(255, 60, 60, 255))


class V2(F.Video):
    def __init__(self, spec):
        F.Video.__init__(self, spec)
        L = lambda k: Image.open(os.path.join(BASE, f"L_{k}.png")).convert("RGBA")
        self.far, self.mid, self.near, self.vig = L("far"), L("mid"), L("near"), L("vig")
        comp = self.far.copy(); comp.alpha_composite(self.mid); comp.alpha_composite(self.near)
        dk = comp.filter(ImageFilter.GaussianBlur(26))
        self.dark15 = Image.blend(dk.convert("RGB"), Image.new("RGB", dk.size, (12, 8, 20)), 0.62).convert("RGBA")
        self.station15 = self.station.resize((1620, 2880), Image.BILINEAR)
        self.vig1 = self.vig.resize((W, H), Image.BILINEAR)
        self.gh = {(m, p): Image.open(os.path.join(BASE, f"ghost/{m}_{p}.png")).convert("RGBA") for m in ("evil", "laugh", "scared") for p in range(8)}
        self.R = spec["rafi"]; self.CAM = spec["cam"]
        self._rc = {}
        self.order = list(self.S.keys())
        self.mini_phone = rr(70, 120, 14, (30, 30, 40, 255)); ImageDraw.Draw(self.mini_phone).rounded_rectangle((7, 8, 63, 112), 10, fill=(60, 140, 240, 255))
        self.bubbles = [F.bubble("আজ ডাবল হবে!", "Rocket Bhai", w=620), F.bubble("100x coin!!", "Crypto King", w=620),
                        F.bubble("এখনই কিনুন!", "Moon Boy", w=620), F.bubble("আমি কিনে ফেলেছি", "Sabbir", True, w=620)]
        self.phone = F.make_phone(700, 1180)

    # -------------------------------------------------- rafi timeline
    def rafi_state(self, t):
        kfs = [k for k in self.R if k["t"] <= t]
        if not kfs:
            return None, None
        cur = kfs[-1]
        if cur.get("hide"):
            return None, None
        prev = kfs[-2] if len(kfs) > 1 and not kfs[-2].get("hide") else cur
        k = smooth((t - cur["t"]) / 0.28)
        kq = int(round(k * 5))
        pa = prev["pose"] if cur.get("tween", True) else cur["pose"]
        blink = 1 if (t % 2.9) < 0.12 else 0
        swq = int((t * 2.0) % 4)
        phone = 1 if (cur["pose"] == "phone" and kq == 5) or (pa == "phone" and cur["pose"] == "phone") else 0
        if cur.get("nophone"):
            phone = 0
        st = [pa, cur["pose"], kq if pa != cur["pose"] else 5, cur["face"], blink, swq, phone]
        return st, cur

    def rafi_sprite(self, st, flip):
        key = rafi_key(st) + ("f" if flip else "")
        if key not in self._rc:
            if len(self._rc) > 80:
                self._rc.clear()
            p = os.path.join(CACHE, rafi_key(st) + ".png")
            im = Image.open(p).convert("RGBA") if os.path.exists(p) else rafi_draw(st)
            if flip:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            self._rc[key] = im
        return self._rc[key]

    def draw_rafi(self, lay, t):
        st, cur = self.rafi_state(t)
        if st is None:
            return
        spr = self.rafi_sprite(st, cur.get("flip", False))
        sc = cur["sc"]
        q = clamp((t - cur["t"]) / 0.3)
        sq = 1 + 0.06 * (1 - ease_out(q)) * math.cos(q * 10)
        breathe = 1 + 0.008 * math.sin(t * 2.6)
        sx, sy = sc * (2 - sq) * breathe, sc * sq * breathe
        x = cur["x"]
        if "x2" in cur:
            x = cur["x"] + (cur["x2"] - cur["x"]) * smooth((t - cur["t"]) / cur.get("dur", 1.0))
        sh = 0
        if cur.get("shake"):
            sh = 9 * math.sin(t * 50) * math.exp(-(t - cur["t"]) * 3)
        w2, h2 = int(spr.width * sx), int(spr.height * sy)
        s2 = spr.resize((w2, h2), Image.BILINEAR)
        fx = x - w2 / 2 + sh
        fy = cur["by"] - 1128 * sy + 4 * math.sin(t * 2.4)
        F._paste_clip(lay, s2, int(fx), int(fy))
        self._rafi_anchor = (x, cur["by"], sc)

    def rafi_pt(self, u, v):
        x, by, sc = getattr(self, "_rafi_anchor", (540, 1880, 1))
        return x + (u - 300) * 1.2 * sc, by - (940 - v) * 1.2 * sc

    def gst(self, lay, t, cx, cy, sc=1.0, rot=0.0, alpha=1.0, mood="evil", phone=False):
        ph = int(t * 8) % 8
        g = self.gh[(mood, ph)]
        cy += 16 * math.sin(t * 2.0); rot += 3 * math.sin(t * 1.3)
        if mood == "laugh":
            cy += 10 * abs(math.sin(t * 14)); rot += 2 * math.sin(t * 14)
        s = sc * (1 + 0.03 * math.sin(t * 3.1))
        put(lay, g, cx, cy, round(s, 2), rot, alpha, key=("g", mood, ph))
        if phone:
            hx, hy = cx + 238 * s, cy - 10 * s
            put(lay, self.mini_phone, hx, hy, round(s * 1.1, 2), -15, alpha, key="mp")
        return (cx, cy - 60 * s)  # mouth-ish

    # -------------------------------------------------- camera
    def cam(self, t):
        name, lt, a, b = self.scene_at(t)
        keys = self.CAM[name]
        if lt <= keys[0][0]:
            return keys[0][1:]
        for (t0, *v0), (t1, *v1) in zip(keys, keys[1:]):
            if t0 <= lt <= t1:
                k = smooth((lt - t0) / max(1e-3, t1 - t0))
                return [x + (y - x) * k for x, y in zip(v0, v1)]
        return keys[-1][1:]

    def layer_view(self, img, z, fx, fy, p, zp):
        lw, lh = img.size
        sc = lw / W
        zl = 1 + (z - 1) * zp
        cw, chh = lw / zl, lh / zl
        cx = lw / 2 + (fx - W / 2) * sc * p
        cy = lh / 2 + (fy - H / 2) * sc * p
        cx = min(max(cx, cw / 2), lw - cw / 2); cy = min(max(cy, chh / 2), lh - chh / 2)
        return img.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BILINEAR)

    def frame(self, t):
        B = self.B
        name, lt, a, b = self.scene_at(t)
        flip = any(fa <= t < fb for fa, fb in self.spec["flips"])
        z, fx, fy = self.cam(t)
        bgk = self.spec["bg"][name]
        if flip:
            fr = self.lime.copy()
        elif bgk == "street":
            fr = self.layer_view(self.far, z, fx, fy, 0.35, 0.5)
            fr.alpha_composite(self.layer_view(self.mid, z, fx, fy, 0.7, 0.8))
            fr.alpha_composite(self.layer_view(self.near, z, fx, fy, 1.0, 1.0))
        elif bgk == "station":
            fr = self.layer_view(self.station15, z, fx, fy, 0.6, 0.7)
        else:
            fr = self.layer_view(self.dark15, z, fx, fy, 0.5, 0.6)
        actor = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        getattr(self, "v2_" + name)(actor, ui, t, lt, B, flip)
        if not flip:
            self.draw_rafi_layer(actor, t, name)
            cw, chh = W / z, H / z
            box = (int(fx - cw / 2), int(fy - chh / 2), int(fx + cw / 2), int(fy + chh / 2))
            fr.alpha_composite(actor.crop(box).resize((W, H), Image.BILINEAR))
            if bgk == "street":
                fr.alpha_composite(self.vig1)
        fr.alpha_composite(ui)
        self.heads_at(fr, t)
        put(fr, self.day, 140, 140)
        d = ImageDraw.Draw(fr)
        n = len(self.order)
        for i, k in enumerate(self.order):
            x0 = 20 + i * (W - 40) / n; x1 = x0 + (W - 40) / n - 6
            sa, sb = self.S[k]
            d.rounded_rectangle((x0, 8, x1, 16), 4, fill=(255, 255, 255, 80))
            q = clamp((t - sa) / (sb - sa))
            if q > 0:
                d.rounded_rectangle((x0, 8, x0 + (x1 - x0) * q, 16), 4, fill=(255, 210, 40, 255))
        fr = self.camera(fr, t)
        out = np.asarray(fr.convert("RGB")).astype(np.float32)
        for rt in self.spec["red_flashes"]:
            if 0 <= t - rt < 0.35:
                k = (1 - (t - rt) / 0.35) * 0.35
                out = out * (1 - k) + np.array([255, 30, 40]) * k
        for ft in [self.S[k][0] for k in self.order[1:]]:
            if 0 <= t - ft < 0.08:
                k = (1 - (t - ft) / 0.08) * 0.4
                out = out * (1 - k) + 255 * k
        if t > self.dur - 0.4:
            out *= clamp((self.dur - t) / 0.4) * 0.3 + 0.7
        return np.clip(out, 0, 255).astype(np.uint8)

    def draw_rafi_layer(self, actor, t, name):
        if name in self.spec.get("rafi_front", []):
            return
        self.draw_rafi(actor, t)

    # -------------------------------------------------- scenes
    def v2_hook(self, A, U, t, lt, B, flip):
        g_x = 1300 - 520 * ease_out(clamp(t / 0.45))
        mood = "evil" if t < 0.7 else "laugh"
        self.draw_rafi(A, t)
        mouth = self.gst(A, t, g_x, 1000, 0.95, -8 * (1 - clamp(t / 0.45)), 1, mood, phone=t >= 0.65)
        if 0.45 <= t < 0.65:  # phone flies from Rafi's chest to the ghost's hand
            q = ease_out((t - 0.45) / 0.2)
            px, py = self.rafi_pt(300, 525)
            put(A, self.mini_phone, px + (g_x + 238 - px) * q, py + (990 - py) * q - 120 * math.sin(q * math.pi), 1.1, 360 * q)
        if t >= B["tin"]:  # money stream: phone -> ghost mouth
            for i in range(14):
                u = ((t - B["tin"]) * 1.6 + i / 14) % 1
                sx, sy = g_x + 238, 990
                mx, my = mouth
                x = sx + (mx - sx) * u + 30 * math.sin(u * 9 + i)
                y = sy + (my - sy) * u - 90 * math.sin(u * math.pi)
                put(A, self.dollar, x, y, round(0.5 * (1 - 0.5 * u), 2), 20 * math.sin(i), 1 - u * 0.5, key="dg")
        self.dollars(A, t, 60, 1020, 400, 1900, red=True, fall=True, alpha=0.5)

    def v2_name(self, A, U, t, lt, B, flip):
        dk = Image.new("RGBA", (W, H), (10, 5, 20, int(120 * clamp(lt / 0.6)))); A.alpha_composite(dk)
        self.dollars(A, t, 500, 1060, 500, 1500, alpha=0.8)
        self.gst(A, t, 720, 900, 1.15, 0, 1, "laugh" if t < B["fomo"] else "evil", phone=True)

    def v2_group(self, A, U, t, lt, B, flip):
        ph = self.phone.copy(); d = ImageDraw.Draw(ph)
        d.rounded_rectangle((18, 18, ph.width - 19, 180), 56, fill=(30, 110, 90, 255)); d.rectangle((18, 110, ph.width - 19, 180), fill=(30, 110, 90, 255))
        mtext(d, (ph.width / 2, 82), "Crypto Profit Group", 52, (255, 255, 255))
        mtext(d, (ph.width / 2, 142), "1,248 members", 34, (200, 240, 230))
        ys = [330, 560, 790, 1020]
        for i, bt in enumerate(B["bubbles"]):
            if t >= bt:
                s, al = pop(t, bt, 0.25)
                bb = self.bubbles[i]
                bx = 24 if i != 3 else ph.width - bb.width - 24
                bs = F.scaled(("bb2", i), bb, round(s, 2))
                ph.alpha_composite(bs, (int(bx + (bb.width - bs.width) / 2), int(ys[i] - bs.height / 2)))
        put(U, shadowed(ph, 20, 16, 0.5), 540, 1210 + 10 * math.sin(t * 1.6), 0.95, -2)
        if t >= B["dabol"]:
            for i in range(8):
                bt = B["dabol"] + i * 0.1
                if t >= bt:
                    s, al = pop(t, bt, 0.2)
                    put(U, self.buy, [170, 910, 150, 930, 200, 880, 140, 940][i], 760 + i * 140, 0.42 * s, [-12, 10, 8, -9, -5, 12, 6, -10][i], al, key="buy")
        self.gst(A, t, 940, 1660, 0.5, -10, 1, "laugh")

    def v2_whisper(self, A, U, t, lt, B, flip):
        self.dollars(A, t, 560, 1060, 700, 1600, alpha=0.6)
        lean = ease_out(lt / 0.6)
        self.gst(A, t, 850 - 150 * lean, 1000, 1.0, 12 * lean, 1, "evil")
        if t >= B["kane"]:
            d = ImageDraw.Draw(A)
            for k in range(3):
                q = ((t - B["kane"]) * 1.6 + k / 3) % 1
                r = 40 + 120 * q
                d.arc((560 - r, 1000 - r, 560 + r, 1000 + r), 150, 230, fill=(150, 255, 180, int(255 * (1 - q))), width=8)
        if t >= B["ekhoni"]:
            sec = max(0, 5 - int((t - B["ekhoni"]) / 0.4))
            s, al = pop(t, B["ekhoni"], 0.2)
            put(U, self.cd[sec], 330, 650, s * (1 + 0.05 * math.sin(t * 14)), 0, al, key=("cd", sec))

    def v2_peak(self, A, U, t, lt, B, flip):
        n = 10 + 12 * clamp(lt / 1.2)
        ch = F.chart_img(940, 1000, n, buy_i=21, t_buy=B["chura"], t=t)
        put(U, shadowed(ch, 18, 14, 0.5), 540, 1020)

    def v2_crash(self, A, U, t, lt, B, flip):
        close = t >= B["close"]
        if not close:
            n = 22 if t < B["dam"] else 22 + 12 * clamp((t - B["dam"]) / (B["aro"] + 0.4 - B["dam"]))
            ch = F.chart_img(940, 1000, n, buy_i=21, t_buy=-1, t=t)
            put(U, shadowed(ch, 18, 14, 0.5), 540, 1020)
            if t < B["dam"]:
                k = 0.5 + 0.5 * math.sin(lt * 12)
                U.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(70 * k))))
        if t >= B["dam"]:
            loss = int(300 * clamp((t - B["dam"]) / (B["aro"] + 0.4 - B["dam"])))
            put(U, headline(f"-${loss}", "red", 170), 540, 1660 if not close else 600, 1.0, 0, 1.0, key=("loss", loss, close))
            self.dollars(A, t, 60, 1020, 300, 1900, red=True, fall=True, alpha=0.6)

    def v2_save(self, A, U, t, lt, B, flip):
        s, al = pop(t, B["save"] - 0.1, 0.3)
        put(U, self.save, 650, 1100, s * (1 + 0.03 * math.sin(t * 4)), 6 * math.sin(t * 2), al, key="save")
        if t >= B["save"] + 0.4:
            q = clamp((t - B["save"] - 0.4) / 0.6)
            rp = Image.new("RGBA", (400, 400), (0, 0, 0, 0)); r = 40 + 150 * ease_out(q)
            ImageDraw.Draw(rp).ellipse((200 - r, 200 - r, 200 + r, 200 + r), outline=(255, 255, 255, int(230 * (1 - q))), width=10)
            put(U, rp, 650, 1100)

    def v2_train(self, A, U, t, lt, B, flip):
        if flip:
            q = ease_out(clamp((t - B["porer"]) / 0.5))
            put(U, self.train2, 540 + 900 * (1 - q) + 260, 1350, 0.62, 0, 1, key="t2s")
            return
        if t < B["porer"]:
            x = 540 - 1900 * ease_out(clamp((t - B["tren"] - 0.1) / 1.8)) ** 1.5
            put(A, self.train1, x + 300, 1130)
        else:
            q = ease_out(clamp((t - B["flip_end"]) / 0.9))
            put(A, self.train2, 540 + 1900 * (1 - q) + 300, 1130)

    def v2_question(self, A, U, t, lt, B, flip):
        if t >= B["stop"] - 0.1:
            s, al = pop(t, B["stop"] - 0.1, 0.3)
            put(U, self.qc, 540, 980, s * (1 + 0.02 * math.sin(t * 4)), 0, al, key="qc")

    def v2_noanswer(self, A, U, t, lt, B, flip):
        if t < B["bhut"]:
            put(U, self.buy, 540, 980, 1.25)
            if t >= B["kinben"]:
                s, al = pop(t, B["kinben"], 0.18)
                put(U, self.xs, 540, 980, 1.6 - 0.6 * ease_out((t - B["kinben"]) / 0.18), 0, al, key="xs")
            self.gst(A, t, 860, 1350, 0.55, 0, 1, "evil" if t < B["kinben"] else "scared")
        else:
            q = clamp((t - B["bhut"]) / 1.1)
            self.gst(A, t, 860 + 300 * ease_out(q), 1350 - 1150 * ease_out(q), 0.75 - 0.5 * q, 50 * q, 1 - q * 0.7, "scared")

    def v2_cta(self, A, U, t, lt, B, flip):
        if t >= B["comment"] - 0.1:
            n = len(self.typed) if t >= B["typed_end"] else (int(clamp((t - B["typed"]) / (B["typed_end"] - B["typed"])) * len(self.typed)) if t >= B["typed"] else 0)
            c, cx = F.comment_card(n, self.typed)
            if int(t * 3) % 2 == 0 and n < len(self.typed):
                ImageDraw.Draw(c).rectangle((cx + 6, 126, cx + 12, 182), fill=INK + (255,))
            s, al = pop(t, B["comment"] - 0.1, 0.25)
            put(U, shadowed(c, 14, 12, 0.4), 540, 960, s, 0, al)

    def v2_next(self, A, U, t, lt, B, flip):
        rev = t >= B["lev"]
        s, al = pop(t, B["lev"] - 0.05, 0.3) if rev else (1.0, 1.0)
        draw_snake(A, t, 700, 1150, 0.95 * (s if rev else 1), sil=0.0 if rev else 1.0)
        if rev:
            tag = rr(330, 120, 30, (226, 62, 62, 255), outline=INK + (255,), width=6)
            ImageDraw.Draw(tag).text((165, 62), "100x", font=font(HEAD, 92), fill=(255, 255, 255), anchor="mm")
            put(U, tag, 760, 1480, s, -8, al, key="tag")
        else:
            d = ImageDraw.Draw(U)
            d.text((540, 1150), "?", font=font(HEAD, 300), fill=(255, 255, 255, 200), anchor="mm")

    def v2_join(self, A, U, t, lt, B, flip):
        a = self.S["join"][0]
        s, al = pop(t, a, 0.3)
        put(U, self.tg, 540, 880, s * (1 + 0.015 * math.sin(t * 3)), 0, al, key="tg")
        if t >= B["j_now"]:
            s2, al2 = pop(t, B["j_now"], 0.25)
            put(U, self.jb, 540, 1290, s2 * (1 + 0.06 * max(0, math.sin(t * 7))), 0, al2, key="jb")
        if t >= B["j_link"]:
            d = ImageDraw.Draw(U)
            yy = 1460 + 14 * math.sin(t * 8)
            d.polygon([(540, yy - 60), (500, yy), (580, yy)], fill=(255, 210, 40, 255))
        put(U, self.nfa, 390, 1730, 1.25, 0, clamp((t - a - 0.5) / 0.4))


def prepass(spec):
    v = V2.__new__(V2); v.R = spec["rafi"]
    keys = {}
    for f in range(int(round(spec["duration"] * FPS))):
        st, cur = v.rafi_state(f / FPS)
        if st is not None:
            keys[rafi_key(st)] = st
    os.makedirs(CACHE, exist_ok=True)
    todo = [st for k, st in keys.items() if not os.path.exists(os.path.join(CACHE, k + ".png"))]
    print("rafi states", len(keys), "to draw", len(todo), flush=True)
    with Pool(4) as pl:
        pl.map(_render_key, todo)


def render_part(args):
    spec_path, out, f0, f1 = args
    spec = json.load(open(spec_path)); v = V2(spec)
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
    spec = json.load(open(spec_path))
    prepass(spec)
    only = os.environ.get("ONLY_FRAMES")
    if only:
        v = V2(spec)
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
