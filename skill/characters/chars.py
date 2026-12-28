"""Code-drawn flat cartoon characters for the channel. draw(spec, pose, face) -> RGBA image (600 x 1000 at scale 1)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MAIN = {"name": "Rafi", "skin": (241, 196, 150), "hair": (40, 30, 28), "hair_style": "spiky", "top": (38, 98, 214),
        "top2": (28, 74, 170), "pants": (44, 48, 64), "shoes": (245, 245, 245), "glasses": False, "beard": False}
CAST = {
    "main": MAIN,
    "friend": {"name": "Sumon", "skin": (214, 160, 116), "hair": (24, 20, 20), "hair_style": "side", "top": (240, 150, 40),
               "top2": (210, 120, 24), "pants": (60, 80, 120), "shoes": (40, 40, 48), "glasses": True, "beard": False},
    "landlord": {"name": "Bariwala", "skin": (226, 176, 132), "hair": (196, 196, 196), "hair_style": "bald", "top": (240, 240, 232),
                 "top2": (214, 214, 204), "pants": (120, 100, 80), "shoes": (90, 60, 40), "glasses": True, "beard": True},
    "shop": {"name": "Dokandar", "skin": (200, 146, 104), "hair": (30, 26, 24), "hair_style": "cap", "top": (60, 160, 110),
             "top2": (40, 130, 86), "pants": (70, 60, 50), "shoes": (40, 40, 48), "glasses": False, "beard": True},
}
INK = (40, 30, 36)


def _limb(d, a, b, w, col):
    d.line((a, b), fill=col, width=int(w))
    for p in (a, b):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)


def draw(c, pose="stand", face="normal", S=2, blink=False, talk=0.0, full=False, rim=None, arm_ovr=None, phone=None, look=0.0, legs=None):
    W, H = 600 * S, 1000 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda *v: tuple(x * S for x in v)
    cx = 300
    # legs + shoes
    if pose == "sit":
        _limb(d, s(255, 700), s(170, 720), 70 * S, c["pants"]); _limb(d, s(345, 700), s(430, 720), 70 * S, c["pants"])
        _limb(d, s(170, 720), s(170, 880), 64 * S, c["pants"]); _limb(d, s(430, 720), s(430, 880), 64 * S, c["pants"])
        for x in (170, 430): d.rounded_rectangle(s(x - 50, 870, x + 46, 912), 20 * S, fill=c["shoes"])
    else:
        for j, x in enumerate((262, 338)):
            fx = x + (legs[j] if legs else 0)
            _limb(d, s(x, 690), s(fx, 905), 70 * S, c["pants"])
            d.rounded_rectangle(s(fx - 52, 892, fx + 48, 940), 22 * S, fill=c["shoes"])
    # arms behind body for some poses are drawn after torso; define arm paths
    sh_l, sh_r = (205, 470), (395, 470)
    arms = {"stand": [(sh_l, (185, 590), (190, 690)), (sh_r, (415, 590), (410, 690))],
            "head": [(sh_l, (150, 380), (225, 300)), (sh_r, (450, 380), (375, 300))],
            "point": [(sh_l, (185, 590), (190, 690)), (sh_r, (470, 400), (540, 300))],
            "cheer": [(sh_l, (140, 380), (120, 270)), (sh_r, (460, 380), (480, 270))],
            "phone": [(sh_l, (200, 600), (280, 560)), (sh_r, (400, 600), (320, 560))],
            "sit": [(sh_l, (185, 580), (240, 650)), (sh_r, (415, 580), (360, 650))],
            "shrug": [(sh_l, (140, 560), (110, 470)), (sh_r, (460, 560), (490, 470))]}[pose]
    if arm_ovr is not None:
        arms = [(sh_l, arm_ovr[0][0], arm_ovr[0][1]), (sh_r, arm_ovr[1][0], arm_ovr[1][1])]
    # torso (hoodie)
    d.rounded_rectangle(s(200, 440, 400, 720), 70 * S, fill=c["top"])
    d.rounded_rectangle(s(232, 600, 368, 680), 30 * S, fill=c["top2"])  # pocket
    d.polygon([s(250, 445), s(300, 500), s(350, 445)], fill=c["top2"])  # collar
    if c["hair_style"] != "cap" and c["name"] != "Bariwala":
        d.line([s(285, 480), s(282, 540)], fill=(250, 250, 250), width=5 * S); d.line([s(315, 480), s(318, 540)], fill=(250, 250, 250), width=5 * S)
    d.arc(s(215, 520, 300, 620), 100, 170, fill=c["top2"], width=5 * S); d.arc(s(300, 520, 385, 620), 10, 80, fill=c["top2"], width=5 * S)
    d.rounded_rectangle(s(205, 690, 395, 720), 14 * S, fill=c["top2"])
    for (a, m, b) in arms:
        _limb(d, s(*a), s(*m), 52 * S, c["top"]); _limb(d, s(*m), s(*b), 48 * S, c["top"])
        mx, my2 = m[0] + (b[0] - m[0]) * 0.78, m[1] + (b[1] - m[1]) * 0.78
        d.ellipse(s(mx - 26, my2 - 26, mx + 26, my2 + 26), fill=c["top2"])
        d.ellipse(s(b[0] - 26, b[1] - 26, b[0] + 26, b[1] + 26), fill=c["skin"])
    if phone is not None:
        px, py = phone
        d.rounded_rectangle(s(px - 45, py - 60, px + 45, py + 60), 14 * S, fill=(30, 30, 40)); d.rounded_rectangle(s(px - 38, py - 52, px + 38, py + 52), 10 * S, fill=(60, 140, 240))
    elif pose == "phone":
        d.rounded_rectangle(s(255, 470, 345, 590), 14 * S, fill=(30, 30, 40)); d.rounded_rectangle(s(262, 478, 338, 582), 10 * S, fill=(60, 140, 240))
    # neck + head
    d.rounded_rectangle(s(278, 400, 322, 460), 18 * S, fill=tuple(int(v * 0.9) for v in c["skin"]))
    hx, hy, hr = cx, 300, 118
    d.ellipse(s(hx - hr - 14, hy - 18, hx - hr + 22, hy + 30), fill=c["skin"]); d.ellipse(s(hx + hr - 22, hy - 18, hx + hr + 14, hy + 30), fill=c["skin"])
    d.ellipse(s(hx - hr, hy - hr * 1.05, hx + hr, hy + hr * 0.98), fill=c["skin"])
    hs = c["hair_style"]
    if hs == "spiky":
        pts = [(hx - hr - 6, hy - 10)]
        for k in range(9):
            ang = math.pi * (1 - k / 8)
            r1 = hr * (1.22 if k % 2 == 0 else 1.0)
            pts.append((hx + r1 * math.cos(ang), hy - 30 - r1 * math.sin(ang) * 0.92))
        pts += [(hx + hr + 6, hy - 10), (hx + hr - 10, hy - 60), (hx + 30, hy - 72), (hx - 40, hy - 50), (hx - hr + 8, hy - 52)]
        d.polygon([s(*p) for p in pts], fill=c["hair"])
        hl = tuple(min(255, v + 45) for v in c["hair"])
        d.arc(s(hx - hr * 0.8, hy - hr * 1.15, hx + hr * 0.5, hy - hr * 0.2), 200, 260, fill=hl, width=10 * S)
    elif hs == "side":
        d.chord(s(hx - hr - 6, hy - hr - 20, hx + hr + 6, hy + 70), 180, 360, fill=c["hair"])
        d.polygon([s(hx - hr - 6, hy - 25), s(hx + 40, hy - 70), s(hx + hr + 6, hy - 25), s(hx + hr, hy - 80), s(hx - hr, hy - 80)], fill=c["hair"])
    elif hs == "bald":
        d.chord(s(hx - hr - 4, hy - 40, hx - hr + 40, hy + 40), 90, 270, fill=c["hair"]); d.chord(s(hx + hr - 40, hy - 40, hx + hr + 4, hy + 40), 270, 90, fill=c["hair"])
    elif hs == "cap":
        d.chord(s(hx - hr - 4, hy - hr - 14, hx + hr + 4, hy + 40), 180, 360, fill=(220, 60, 60))
        d.rounded_rectangle(s(hx - 20, hy - 62, hx + hr + 50, hy - 44), 10 * S, fill=(190, 40, 40))
    # face
    ey = hy + 6
    for ex in (hx - 44, hx + 44):
        if blink:
            d.line([s(ex - 18, ey), s(ex + 18, ey)], fill=INK, width=6 * S)
        else:
            er = 24 if face in ("shock",) else 20
            d.ellipse(s(ex - er, ey - er * 1.2, ex + er, ey + er * 1.2), fill=(255, 255, 255))
            pr = 12 if face != "shock" else 9
            dy = 4 if face in ("worried", "sad") else 0
            ir = pr + 5
            ex2 = ex + look * 6
            d.ellipse(s(ex2 - ir, ey - ir + dy, ex2 + ir, ey + ir + dy), fill=(120, 76, 44))
            d.ellipse(s(ex2 - pr, ey - pr + dy, ex2 + pr, ey + pr + dy), fill=INK)
            d.ellipse(s(ex2 - pr / 2 + 3, ey - pr + 2 + dy, ex2 + 2, ey - 2 + dy), fill=(255, 255, 255))
    brow = {"normal": (-6, 0), "happy": (-10, 0), "worried": (0, 14), "sad": (0, 12), "shock": (-18, 0), "angry": (0, -14)}[face]
    for sgn, ex in ((-1, hx - 44), (1, hx + 44)):
        inner = (ex - sgn * 20, ey - 40 + brow[0] - (brow[1] if sgn < 0 else brow[1]) * 0 - (brow[1] * -1 if face == "angry" else 0))
        y_in = ey - 40 + brow[0] + (-brow[1] if face in ("worried", "sad") else (abs(brow[1]) if face == "angry" else 0))
        y_out = ey - 40 + brow[0]
        d.line([s(ex - sgn * 22 * -1, y_out), s(ex - sgn * 22, y_in)], fill=c["hair"] if c["hair_style"] != "bald" else INK, width=8 * S)
    if c["glasses"]:
        for ex in (hx - 44, hx + 44): d.rounded_rectangle(s(ex - 34, ey - 30, ex + 34, ey + 30), 14 * S, outline=INK, width=6 * S)
        d.line([s(hx - 10, ey - 4), s(hx + 10, ey - 4)], fill=INK, width=6 * S)
    d.line([s(hx, ey + 26), s(hx - 8, ey + 50), s(hx + 4, ey + 52)], fill=tuple(int(v * 0.75) for v in c["skin"]), width=5 * S)
    if c["beard"]:
        d.chord(s(hx - hr + 10, hy - 20, hx + hr - 10, hy + hr + 14), 20, 160, fill=c["hair"] if c["hair"] != (196, 196, 196) else (210, 210, 210))
    my = ey + 78
    mouth_open = max(talk, 0.0)
    if face == "happy":
        d.chord(s(hx - 40, my - 30, hx + 40, my + 28), 0, 180, fill=(150, 40, 50)); d.chord(s(hx - 40, my - 30, hx + 40, my - 6), 0, 180, fill=(255, 255, 255))
    elif face == "shock":
        d.ellipse(s(hx - 20, my - 18, hx + 20, my + 30), fill=(150, 40, 50))
    elif face in ("worried", "sad"):
        d.arc(s(hx - 32, my, hx + 32, my + 40), 200, 340, fill=INK, width=7 * S)
    elif face == "angry":
        d.line([s(hx - 30, my + 8), s(hx + 30, my + 8)], fill=INK, width=8 * S)
    else:
        if mouth_open > 0.1:
            d.ellipse(s(hx - 24, my - 6, hx + 24, my - 6 + 40 * mouth_open), fill=(150, 40, 50))
        else:
            d.arc(s(hx - 30, my - 26, hx + 30, my + 10), 30, 150, fill=INK, width=7 * S)
    # blush
    if face in ("happy", "worried"):
        for ex in (hx - 70, hx + 70): d.ellipse(s(ex - 18, ey + 34, ex + 18, ey + 50), fill=(250, 150, 150, 160))
    if face == "worried":
        d.polygon([s(hx + hr + 4, hy - 40), s(hx + hr - 12, hy), s(hx + hr + 20, hy)], fill=(110, 180, 250)); d.ellipse(s(hx + hr - 12, hy - 14, hx + hr + 20, hy + 18), fill=(110, 180, 250))
    # soft shade on the right side + outline, for a cleaner cartoon look
    a = im.split()[3]
    shade = Image.new("L", im.size, 0); ImageDraw.Draw(shade).ellipse((int(W * 0.58), -H // 4, int(W * 1.4), int(H * 1.2)), fill=70)
    shade = Image.composite(shade.filter(ImageFilter.GaussianBlur(30 * S)), Image.new("L", im.size, 0), a)
    dark = Image.new("RGBA", im.size, (30, 20, 40, 0)); dark.putalpha(shade)
    im.alpha_composite(dark)
    ol = a.filter(ImageFilter.MaxFilter(2 * (4 * S) + 1))
    base = Image.new("RGBA", im.size, INK + (0,)); base.putalpha(ol)
    base.alpha_composite(im)
    if rim:
        col, side = rim
        a2 = im.split()[3]
        sh_px = 14 * S * (1 if side == "left" else -1)
        moved = Image.new("L", im.size, 0); moved.paste(a2, (sh_px, 0))
        edge = Image.fromarray(np.clip(np.asarray(a2, np.int16) - np.asarray(moved, np.int16), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 * S))
        rl = Image.new("RGBA", im.size, col + (0,)); rl.putalpha(edge.point(lambda v: int(v * 0.5)))
        im2 = im.copy(); im2.alpha_composite(rl)
        base = Image.new("RGBA", im.size, INK + (0,)); base.putalpha(ol); base.alpha_composite(im2)
    if full:
        return base
    out = base.resize((600, 1000), Image.LANCZOS) if S > 1 else base
    return out


def shadowed(img, blur=10, op=90):
    pad = 40
    base = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((20, 10, 30, op), mask=img.split()[3])
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (pad + 6, pad + 12)); base.alpha_composite(img, (pad, pad))
    return base


if __name__ == "__main__":
    sheet = Image.new("RGBA", (4 * 520, 2 * 900), (246, 236, 222, 255))
    items = [("main", "stand", "normal"), ("main", "head", "worried"), ("main", "cheer", "happy"), ("main", "point", "shock"),
             ("main", "phone", "sad"), ("friend", "shrug", "normal"), ("landlord", "point", "angry"), ("shop", "stand", "happy")]
    for i, (k, p, f) in enumerate(items):
        ch = shadowed(draw(CAST[k], p, f)).resize((468, 780))
        sheet.alpha_composite(ch, ((i % 4) * 520 + 26, (i // 4) * 900 + 40))
    sheet.convert("RGB").save("cast_sheet.png")
    print("ok")
