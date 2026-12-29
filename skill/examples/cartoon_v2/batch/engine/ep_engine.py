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
       "octopus": 0.78, "bat": 0.72, "peacock": 0.8,
       "goldfish": 0.85, "crab": 0.72, "sheep": 0.85, "cat": 0.85, "frog": 0.85, "robot": 0.9, "rat": 0.85, "owl": 0.85,
       "lion": 0.78, "mosquito": 0.9,
       "bull": 0.8, "rabbit": 0.8, "parrot": 0.8, "chameleon": 0.85, "turtle": 0.8, "shadow": 0.85, "detective": 0.85,
       "wick": 0.85, "doji": 0.8, "engulf": 0.8, "floor": 0.8, "wall": 0.8, "balloon": 0.85, "ruler": 0.85, "thermo": 0.8,
       "gap": 0.85, "newsbomb": 0.85,
       "hunter": 0.8, "masnake": 0.85, "cage": 0.8, "rock": 0.8, "moon": 0.85, "thief": 0.8, "wizard": 0.8, "jungle": 0.8,
       "twins": 0.85, "shield": 0.8,
       "leech": 0.8, "clock": 0.8, "fire": 0.8, "rocket": 0.75, "shovel": 0.75, "eraser": 0.8, "magnifier": 0.8,
       "scissors": 0.75, "seesaw": 0.8, "mic": 0.75,
       "banana": 0.8, "butterfly": 0.75, "paperboat": 0.8, "bell": 0.8, "star": 0.8, "crown": 0.8, "telescope": 0.75,
       "snail": 0.75, "wheel": 0.75, "whip": 0.8,
       "teeth": 0.8, "anchor": 0.8, "bee": 0.75, "sieve": 0.8, "copier": 0.8, "ant": 0.75, "pillow": 0.8,
       "scale": 0.8, "wax": 0.75, "sponge": 0.8,
       "juggler": 0.8, "calculator": 0.8, "vane": 0.8, "knife": 0.75, "oar": 0.8, "tire": 0.8, "wallet": 0.8,
       "icecream": 0.8, "needle": 0.75, "button": 0.95,
       "kite": 0.75, "donut": 0.75, "tollgate": 0.8, "kettle": 0.8, "spring": 0.8, "phone": 0.8, "revdoor": 0.8,
       "snowman": 0.75, "rulebook": 0.8, "glasses": 0.8,
       "pumpballoon": 0.75, "blankmap": 0.8, "yawnclock": 0.8, "camera": 0.8, "signpost": 0.8, "octopair": 0.75,
       "mask": 0.8, "pingpong": 0.75, "dice": 0.8, "goldlock": 0.8,
       "hourglass": 0.8, "chilli": 0.75, "memo": 0.8, "wifi": 0.8, "trophy": 0.8, "yarn": 0.8, "giftbox": 0.8,
       "tape": 0.8, "lamp": 0.8, "egomirror": 0.8,
       "blocktower": 0.75, "curtain": 0.8, "oldpaper": 0.8, "disguise": 0.8, "rumorbubble": 0.8, "rope": 0.8,
       "spook": 0.8, "tailor": 0.8, "briefcase": 0.8, "bosscap": 0.75,
       "slingshot": 0.8, "brakebike": 0.75, "well": 0.8, "quicksand": 0.8, "raincloud": 0.8, "ladder": 0.75,
       "window": 0.8, "pricetag": 0.8, "spoon": 0.8, "moneybag": 0.8,
       "trafficlight": 0.8, "ballchain": 0.8, "mushroom": 0.75, "hamsterwheel": 0.75, "slide": 0.8, "remote": 0.8, "domino": 0.75, "bigshoes": 0.75}
FXWORD = {"fox": "chromatic aberration (RGB split glitch)", "monkey": "squash and stretch", "croc": "water ripples",
          "shark": "sparkle glints", "storm": "rain particles + lightning flash", "spider": "line draw-on (web)",
          "elephant": "dust puffs + ground shake", "wolf": "spotlight cone", "octopus": "secondary motion + rising bubbles",
          "bat": "light rays (god rays)",
          "peacock": "camera flash pops", "goldfish": "echo trail (fading ghost copies)", "crab": "camera shake (screen shake)",
          "sheep": "crowd instancing (many copies)", "cat": "zoom punch", "frog": "jump arc with anticipation + overshoot",
          "robot": "CRT scanlines + glitch", "rat": "falling coin particles", "owl": "vignette (dark edges, moonlight)",
          "lion": "shockwave ring (roar)", "mosquito": "buzz path (motion path)",
          "bull": "color grading pulse (red rage)", "rabbit": "desaturation (fear grade)", "parrot": "speed lines (radial burst)",
          "chameleon": "hue cycling", "turtle": "film grain + sepia", "shadow": "god rays (volumetric light)", "detective": "spotlight",
          "wick": "lens distortion (magnifier)", "doji": "split toning", "engulf": "radial zoom blur", "floor": "screen crack overlay",
          "wall": "rack focus (depth of field)", "balloon": "heat haze (wave displacement)", "ruler": "stroke draw-on",
          "thermo": "color temperature grade (warm)", "gap": "frame hold stutter (time remap)", "newsbomb": "ticker tape crawl",
          "hunter": "crosshair lock-on (tracking reticle)", "masnake": "frame blending (temporal echo)", "cage": "letterbox bars (cinematic crop)",
          "rock": "camera drop bounce", "moon": "exposure drop (day-to-night grade)", "thief": "iris wipe", "wizard": "mirror symmetry (kaleidoscope)",
          "jungle": "glitch blocks (datamosh)", "twins": "double exposure", "shield": "freeze frame",
          "leech": "pixelate mosaic", "clock": "whip pan (directional motion blur)", "fire": "bloom glow",
          "rocket": "light leak", "shovel": "tunnel vision (narrowing vignette)", "eraser": "duotone grade",
          "magnifier": "tilt-shift (miniature blur)", "scissors": "slice slide (split transition)",
          "seesaw": "dutch angle (tilted camera)", "mic": "TV static noise",
          "banana": "spin blur (rotational motion blur)", "butterfly": "bokeh circles", "paperboat": "sketch outline (ink edges)",
          "bell": "invert flash (negative)", "star": "lens flare", "crown": "color pop (selective color)",
          "telescope": "halftone dots (comic print)", "snail": "dolly zoom-out reveal", "wheel": "card flip (3D turn)",
          "whip": "posterize (color banding)",
          "teeth": "fish-eye lens (barrel distortion)", "anchor": "underwater depth fog", "bee": "split-screen grid",
          "sieve": "pixel dissolve (particles scatter)", "copier": "photocopy threshold (xerox look)",
          "ant": "picture-in-picture inset", "pillow": "night vision (green)", "scale": "jello wobble (rolling shutter)",
          "wax": "light flicker (candle)", "sponge": "melt drip distortion",
          "juggler": "swirl distortion (twirl)", "calculator": "LED dot-matrix", "vane": "neon edge glow",
          "knife": "vertical motion blur (fall streaks)", "oar": "teal & orange grade", "tire": "film burn",
          "wallet": "emboss relief", "icecream": "high-key pastel grade", "needle": "pinch distortion",
          "button": "alarm strobe (red flash + hazard stripes)",
          "kite": "pixel sort (glitch streaks)", "donut": "tiny planet (polar wrap)", "tollgate": "venetian blinds wipe",
          "kettle": "thermal camera (heat map)", "spring": "elastic stretch (rubber warp)", "phone": "matrix code rain",
          "revdoor": "infinite zoom (droste)", "snowman": "frosted glass + snowfall", "rulebook": "ASCII text mode",
          "glasses": "rainbow prism (spectral split)",
          "pumpballoon": "confetti burst", "blankmap": "topographic contour lines", "yawnclock": "watercolor wash",
          "camera": "camcorder viewfinder (REC overlay)", "signpost": "stained glass (voronoi cells)", "octopair": "kaleidoscope",
          "mask": "CRT screen (curvature + RGB mask)", "pingpong": "hue rotate (color spin)", "dice": "jigsaw scramble",
          "goldlock": "gold foil sheen",
          "hourglass": "echo trail (ghost copies)", "chilli": "heat wave distortion", "memo": "paper fold creases",
          "wifi": "signal loss (color bars + tearing)", "trophy": "sunburst rays", "yarn": "cross hatching",
          "giftbox": "ribbon wipe", "tape": "measuring grid overlay", "lamp": "drifting smoke", "egomirror": "solarize",
          "blocktower": "rotation wobble", "curtain": "stage curtain frame", "oldpaper": "newsprint", "disguise": "channel swap",
          "rumorbubble": "floating bubbles", "rope": "paper rip tear", "spook": "spectral glow", "tailor": "stitched seams",
          "briefcase": "specular sheen sweep", "bosscap": "film noir",
          "slingshot": "scale punch", "brakebike": "motion smear", "well": "depth shadow", "quicksand": "sinking sand grain",
          "raincloud": "rain on glass", "ladder": "pastel dream grade", "window": "window pane frame", "pricetag": "barcode scan",
          "spoon": "keyhole mask", "moneybag": "coin rain",
          "trafficlight": "stage gel wash", "ballchain": "gravity sag warp", "mushroom": "spore particles", "hamsterwheel": "rotating spoke shadows",
          "slide": "skew shear", "remote": "VHS rewind tracking", "domino": "tile cascade", "bigshoes": "looming shadow"}


# ---- FX for CASE 51-60
_MG = {}
def _grid():
    if "g" not in _MG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); _MG["g"] = (yy, xx)
    return _MG["g"]


def swirl(out, k):
    yy, xx = _grid(); cx, cy, R = W / 2, 1030.0, 560.0
    dx, dy = xx - cx, yy - cy; r = np.sqrt(dx * dx + dy * dy)
    a = 2.4 * k * np.clip(1 - r / R, 0, 1) ** 2
    ca, sa = np.cos(a), np.sin(a)
    sx = np.clip(cx + dx * ca - dy * sa, 0, W - 1).astype(np.int32); sy = np.clip(cy + dx * sa + dy * ca, 0, H - 1).astype(np.int32)
    return _keep(out[sy, sx], out)


_DOT = {}
def dotmatrix(out, k):
    c = 12
    if "m" not in _DOT:
        y, x = np.mgrid[0:c, 0:c].astype(np.float32); d = np.sqrt((x - c / 2 + 0.5) ** 2 + (y - c / 2 + 0.5) ** 2)
        _DOT["m"] = np.tile(np.clip((c * 0.42 - d) / 1.5, 0, 1), (H // c, W // c))[..., None]
    small = np.asarray(Image.fromarray(out).resize((W // c, H // c), Image.BOX)).astype(np.float32)
    big = small.repeat(c, 0).repeat(c, 1) * 1.25
    led = big * _DOT["m"] + 12
    a = out.astype(np.float32) * (1 - k) + led * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def neon_edge(out, k):
    l = out.astype(np.float32).mean(2)
    g = np.abs(np.diff(l, axis=1, append=l[:, -1:])) + np.abs(np.diff(l, axis=0, append=l[-1:]))
    g = np.clip(g / 40.0, 0, 1)
    gi = Image.fromarray((g * 255).astype(np.uint8)); glow = np.asarray(gi.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    e = np.clip(g + 1.6 * glow, 0, 1)[..., None]
    col = np.array([60, 240, 255], np.float32) * (1 - _YY[..., None]) + np.array([255, 60, 220], np.float32) * _YY[..., None]
    base = out.astype(np.float32) * (1 - 0.7 * k)
    a = base * (1 - e * k) + col * e * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def vblur(out, k):
    f = out.astype(np.float32); f[:430] = f[430]; acc = f.copy(); n = 1
    for d in range(8, int(8 + 70 * k), 8):
        acc[d:] += f[:-d]; acc[:d] += f[:1]; n += 1
    return _keep((acc / n).astype(np.uint8), out)


def teal_orange(out, k):
    f = out.astype(np.float32); l = f.mean(2, keepdims=True) / 255
    teal = np.array([0.80, 1.02, 1.10], np.float32); orng = np.array([1.15, 0.98, 0.78], np.float32)
    m = teal * (1 - l) + orng * l
    a = f * (1 - k + k * m)
    a = (a - 128) * (1 + 0.15 * k) + 128
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def film_burn(out, k, t):
    yy, xx = _grid()
    bx = W * (0.15 + 0.7 * fr(t * 0.23)); by = 900 + 500 * math.sin(t * 0.9)
    d = np.sqrt((xx - bx) ** 2 + ((yy - by) * 0.6) ** 2)
    edge = np.clip(1 - np.minimum(np.minimum(xx, W - xx), 400) / 400, 0, 1)
    m = np.clip(np.exp(-d / 260) * 1.2 + 0.8 * edge ** 2, 0, 1)[..., None] * k
    burn = np.array([255, 150, 40], np.float32) * (1 - m) + np.array([255, 245, 210], np.float32) * m
    a = out.astype(np.float32) * (1 - 0.85 * m) + burn * 0.85 * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def emboss(out, k):
    l = out.astype(np.float32).mean(2)
    e = 128 + 2.2 * (l - np.roll(np.roll(l, 3, 0), 3, 1))
    rel = np.clip(e, 0, 255)[..., None] * np.array([1.0, 0.92, 0.8], np.float32)
    a = out.astype(np.float32) * (1 - 0.8 * k) + rel * 0.8 * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def highkey(out, k):
    f = out.astype(np.float32)
    a = (f - 128) * (1 - 0.35 * k) + 128 + 55 * k
    a = a * (1 - 0.25 * k) + np.array([255, 205, 225], np.float32) * 0.25 * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def pinch(out, k):
    yy, xx = _grid()
    nx = (xx - W / 2) / (W / 2); ny = (yy - 1030) / (W / 2)
    r2 = nx * nx + ny * ny; f = 1 + 0.55 * k * np.exp(-r2 * 1.5)
    sx = np.clip(nx * f * (W / 2) + W / 2, 0, W - 1).astype(np.int32); sy = np.clip(ny * f * (W / 2) + 1030, 430, H - 1).astype(np.int32)
    return _keep(out[sy, sx], out)


_HAZ = {}
def alarm(out, k, t):
    on = 1.0 if math.sin(t * math.tau * 5) > 0 else 0.25
    a = out.astype(np.float32)
    a = a * (1 - 0.45 * k * on) + np.array([255, 30, 30], np.float32) * 0.45 * k * on
    a = a.astype(np.uint8)
    if "s" not in _HAZ:
        y, x = np.mgrid[0:56, 0:W]; _HAZ["s"] = (((x + y) // 40) % 2 == 0)
    st = _HAZ["s"]; hz = np.where(st[..., None], np.array([250, 210, 20], np.uint8), np.array([25, 25, 25], np.uint8))
    hh = int(56 * min(1, 2 * k))
    if hh > 0:
        a[420:420 + hh] = hz[56 - hh:]; a[1640 - hh:1640] = hz[:hh]
    return _keep(a, out)


# ---- FX for CASE 61-70
def pixel_sort(out, k):
    f = out.copy(); l = out.astype(np.float32).mean(2)
    y0, y1 = 430, H; band = f[y0:y1]; lb = l[y0:y1]
    thr = 150 - 60 * k
    m = lb > thr
    idx = np.argsort(np.where(m, lb, -1), axis=1, kind="stable")
    srt = np.take_along_axis(band, idx[..., None], axis=1)
    rows = (np.arange(y1 - y0) // 24) % 3 == 0
    a = band.astype(np.float32); b = srt.astype(np.float32)
    w = (rows[:, None, None] * k)
    f[y0:y1] = np.clip(a * (1 - w) + b * w, 0, 255).astype(np.uint8)
    return _keep(f, out)


def tiny_planet(out, k):
    yy, xx = _grid(); cx, cy = W / 2, 1030.0
    dx, dy = xx - cx, yy - cy; r = np.sqrt(dx * dx + dy * dy) / 620.0; a = np.arctan2(dy, dx)
    sx = (a / math.tau + 0.5) * (W - 1); sy = 430 + np.clip(1 - r, 0, 1) * (H - 431)
    m = (r < 1.0).astype(np.float32)[..., None]
    pl = out[np.clip(sy, 0, H - 1).astype(np.int32), np.clip(sx, 0, W - 1).astype(np.int32)].astype(np.float32)
    kk = k * m
    return _keep(np.clip(out * (1 - kk) + pl * kk, 0, 255).astype(np.uint8), out)


def blinds(out, k):
    f = out.copy(); n = 16; h = (H - 430) // n
    for i in range(n):
        y = 430 + i * h; c = int(h * k)
        if c > 0:
            f[y:y + c] = (f[y:y + c].astype(np.float32) * 0.15 + np.array([40, 30, 25], np.float32) * 0.85).astype(np.uint8)
            f[y + c - 4:y + c] = np.array([230, 200, 120], np.uint8)
    return _keep(f, out)


_TH = None
def thermal(out, k):
    global _TH
    if _TH is None:
        xs = np.array([0, 0.25, 0.5, 0.7, 0.85, 1.0]); cs = np.array([[10, 0, 60], [90, 0, 160], [220, 30, 90], [255, 120, 0], [255, 220, 40], [255, 255, 230]], np.float32)
        lut = np.stack([np.interp(np.linspace(0, 1, 256), xs, cs[:, c]) for c in range(3)], 1).astype(np.float32); _TH = lut
    l = out.astype(np.float32).mean(2)
    th = _TH[np.clip(l, 0, 255).astype(np.uint8)]
    return _keep(np.clip(out * (1 - k) + th * k, 0, 255).astype(np.uint8), out)


def elastic(out, k, t):
    yy, xx = _grid()
    nx = (xx - W / 2) / (W / 2)
    s = 1 - 0.5 * k * (1 + 0.3 * math.sin(t * 25)) * np.exp(-((yy - 1030) / 500.0) ** 2)
    sx = np.clip(nx * s * (W / 2) + W / 2, 0, W - 1).astype(np.int32)
    return _keep(out[yy.astype(np.int32), sx], out)


_MX = {}
def matrix_rain(out, k, t):
    if "c" not in _MX:
        rnd = np.random.RandomState(7); _MX["c"] = (rnd.rand(W // 30) * 3 + 1.5, rnd.rand(W // 30) * 40, rnd.randint(0, 10, (W // 30, 80)))
        _MX["f"] = font(HEAD, 30)
    sp, ph, ch = _MX["c"]
    im = Image.fromarray((out.astype(np.float32) * (1 - 0.55 * k) * np.array([0.5, 1.0, 0.6], np.float32) ** k).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for c in range(W // 30):
        head = ((t * sp[c] * 6 + ph[c]) % 70)
        for j in range(14):
            row = int(head) - j
            if row < 15 or row * 30 > H - 40:
                continue
            a = (1 - j / 14) * k
            col = (200, 255, 200) if j == 0 else (40, 230, 90)
            d.text((c * 30 + 6, row * 30), str(ch[c, row % 80]), font=_MX["f"], fill=tuple(int(v * a) for v in col))
    return _keep(np.asarray(im), out)


def droste(out, k):
    a = out.astype(np.float32); res = a.copy(); sc = 1.0
    for i in range(3):
        sc *= 0.62; w2, h2 = int(W * sc), int(H * sc)
        sm = np.asarray(Image.fromarray(out).resize((w2, h2), Image.BILINEAR)).astype(np.float32)
        x0 = (W - w2) // 2; y0 = int(1030 - h2 * 1030 / H)
        y1 = min(H, y0 + h2); res[y0:y1, x0:x0 + w2] = res[y0:y1, x0:x0 + w2] * (1 - k) + sm[:y1 - y0] * k
        res[y0:y0 + 6, x0:x0 + w2] = res[y1 - 6:y1, x0:x0 + w2] = 255 * k + res[y0:y0 + 6, x0:x0 + w2] * (1 - k)
    return _keep(np.clip(res, 0, 255).astype(np.uint8), out)


_SN = {}
def frost(out, k, t):
    if "n" not in _SN:
        rnd = np.random.RandomState(3); _SN["n"] = (rnd.rand(140) * W, rnd.rand(140) * H, rnd.rand(140) * 5 + 3, rnd.rand(140) * 6)
        g = rnd.rand(H // 4, W // 4).astype(np.float32); _SN["g"] = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    yy, xx = _grid()
    jx = np.clip(xx + (_SN["g"] - 0.5) * 18 * k, 0, W - 1).astype(np.int32); jy = np.clip(yy + (_SN["g"][::-1] - 0.5) * 18 * k, 0, H - 1).astype(np.int32)
    f = out[jy, jx].astype(np.float32)
    e = np.clip(1 - np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / 260, 0, 1) ** 1.5
    f = f * (1 - 0.6 * e[..., None] * k) + np.array([225, 240, 255], np.float32) * 0.6 * e[..., None] * k
    f = f * (1 - 0.15 * k) + np.array([200, 225, 255], np.float32) * 0.15 * k
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    x0, y0, r, ph = _SN["n"]
    for i in range(len(x0)):
        y = (y0[i] + t * 60 * r[i]) % H; x = x0[i] + 20 * math.sin(t + ph[i])
        rr = r[i] * k
        if rr > 0.5:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255))
    return _keep(np.asarray(im), out)


_AS = {}
def ascii_mode(out, k):
    cw, chh = 14, 22
    if "f" not in _AS:
        _AS["f"] = font(HEAD, 22); _AS["r"] = " .:-=+*#%@"
    sm = np.asarray(Image.fromarray(out).resize((W // cw, H // chh), Image.BOX))
    im = Image.new("RGB", (W, H), (8, 10, 12)); d = ImageDraw.Draw(im); R = _AS["r"]
    l = sm.astype(np.float32).mean(2)
    for j in range(20, H // chh):
        for i in range(W // cw):
            v = l[j, i]
            if v < 30:
                continue
            c = tuple(int(x) for x in sm[j, i])
            d.text((i * cw, j * chh), R[min(9, int(v / 25.6))], font=_AS["f"], fill=c)
    a = np.asarray(im).astype(np.float32)
    return _keep(np.clip(out * (1 - k) + a * k, 0, 255).astype(np.uint8), out)


def prism(out, k, t):
    f = out.astype(np.float32); o = int(24 * k)
    r = np.roll(f[..., 0], o, 1); b = np.roll(f[..., 2], -o, 1); g = np.roll(f[..., 1], o // 2, 0)
    a = np.stack([r, g, b], 2)
    hue = (_XX * 2 + _YY + t * 0.4) % 1.0
    rb = np.stack([np.abs(hue * 6 - 3) - 1, 2 - np.abs(hue * 6 - 2), 2 - np.abs(hue * 6 - 4)], 2)
    rb = np.clip(rb, 0, 1) * 255
    a = a * (1 - 0.3 * k) + rb * 0.3 * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


# ---- FX for CASE 71-80
_F7 = {}
def confetti(out, k, t):
    if "c" not in _F7:
        rs = np.random.RandomState(71); n = 170
        _F7["c"] = (rs.rand(n) * W, rs.rand(n) * H, rs.rand(n) * 6.28, 0.6 + rs.rand(n), rs.randint(0, 6, n))
    x0, y0, a0, sp, ci = _F7["c"]
    cols = [(255, 80, 90), (255, 210, 60), (80, 200, 255), (120, 230, 120), (255, 255, 255), (220, 120, 255)]
    im = Image.fromarray(out); d = ImageDraw.Draw(im, "RGBA")
    for i in range(len(x0)):
        y = (y0[i] + t * 420 * sp[i]) % H; x = x0[i] + 40 * math.sin(t * 3 * sp[i] + a0[i])
        if y < 440: continue
        a = a0[i] + t * 5 * sp[i]; w, h = 16 * math.cos(a), 9
        d.polygon([(x - w, y - h), (x + w, y - h * 0.3), (x + w, y + h), (x - w, y + h * 0.3)], fill=cols[ci[i]] + (int(255 * k),))
    return _keep(np.asarray(im), out)


def contour(out, k):
    l = out.astype(np.float32).mean(2)
    q = np.floor(l / 28.0)
    e = (np.abs(np.diff(q, axis=0, prepend=q[:1])) + np.abs(np.diff(q, axis=1, prepend=q[:, :1]))) > 0
    par = np.array([236, 220, 180], np.float32)
    base = par * (0.55 + 0.45 * (l[..., None] / 255.0))
    base[e] = (110, 70, 40)
    a = out * (1 - k) + base * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def watercolor(out, k):
    im = Image.fromarray(out)
    sm = np.asarray(im.resize((W // 6, H // 6), Image.BILINEAR).resize((W, H), Image.BICUBIC)).astype(np.float32)
    sm = np.floor(sm / 32.0) * 32.0 + 16
    l = sm.mean(2); gy = np.abs(np.diff(l, axis=0, prepend=l[:1])); gx = np.abs(np.diff(l, axis=1, prepend=l[:, :1]))
    edge = np.clip((gx + gy) / 40.0, 0, 1)[..., None]
    if "p" not in _F7:
        rs = np.random.RandomState(73); nz = rs.rand(H // 4, W // 4).astype(np.float32)
        _F7["p"] = np.asarray(Image.fromarray((nz * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)[..., None] / 255.0
    paper = 0.92 + 0.08 * _F7["p"]
    wc = (sm * (1 - 0.35 * edge)) * paper + 255 * 0.08 * (1 - paper)
    a = out * (1 - k) + wc * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def viewfinder(out, k, t):
    f = out.astype(np.float32)
    v = 1 - 0.35 * k * (((_XX - 0.5) * 2) ** 2 + ((_YY - 0.5) * 1.6) ** 2)
    im = Image.fromarray(np.clip(f * v[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); A = int(255 * k)
    m, L, w = 70, 110, 8
    for x, y, sx, sy in ((m, 470, 1, 1), (W - m, 470, -1, 1), (m, H - 300, 1, -1), (W - m, H - 300, -1, -1)):
        d.line((x, y, x + sx * L, y), fill=(255, 255, 255, A), width=w); d.line((x, y, x, y + sy * L), fill=(255, 255, 255, A), width=w)
    if int(t * 2) % 2 == 0:
        d.ellipse((m + 30, 510, m + 70, 550), fill=(255, 40, 40, A))
    fnt = font(HEAD, 44)
    d.text((m + 90, 506), "REC", font=fnt, fill=(255, 255, 255, A))
    s = int(t); d.text((W - m - 40, 506), f"00:{s // 60:02d}:{s % 60:02d}", font=fnt, fill=(255, 255, 255, A), anchor="ra")
    d.rectangle((W - m - 150, H - 370, W - m - 40, H - 330), outline=(255, 255, 255, A), width=5)
    d.rectangle((W - m - 145, H - 365, W - m - 90, H - 335), fill=(255, 255, 255, A))
    d.line((W / 2 - 40, H / 2, W / 2 + 40, H / 2), fill=(255, 255, 255, A // 2), width=4); d.line((W / 2, H / 2 - 40, W / 2, H / 2 + 40), fill=(255, 255, 255, A // 2), width=4)
    return _keep(np.asarray(im), out)


def stained_glass(out, k):
    if "v" not in _F7:
        rs = np.random.RandomState(75); n = 260
        sx = rs.rand(n) * W; sy = 430 + rs.rand(n) * (H - 430)
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
        best = np.full(yy.shape, 1e18, np.float32); lab = np.zeros(yy.shape, np.int32)
        for i in range(n):
            dd = (xx - sx[i]) ** 2 + (yy - sy[i]) ** 2; m = dd < best; best[m] = dd[m]; lab[m] = i
        lab = np.asarray(Image.fromarray(lab.astype(np.int32)).resize((W, H), Image.NEAREST)).astype(np.int32)
        e = (np.diff(lab, axis=0, prepend=lab[:1]) != 0) | (np.diff(lab, axis=1, prepend=lab[:, :1]) != 0)
        e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
        _F7["v"] = (lab, e, n)
    lab, e, n = _F7["v"]; f = out.astype(np.float32); fl = lab.ravel()
    cnt = np.bincount(fl, minlength=n) + 1e-6
    mean = np.stack([np.bincount(fl, f[..., c].ravel(), minlength=n) / cnt for c in range(3)], 1)
    g = mean[lab] * 1.1 + 12
    g[e] = (25, 20, 30)
    a = f * (1 - k) + g * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def kaleidoscope(out, k, t):
    yy, xx = _grid(); cx, cy = W / 2, 1130.0
    dx, dy = xx - cx, yy - cy; r = np.sqrt(dx * dx + dy * dy); a = np.arctan2(dy, dx) + t * 0.3
    seg = math.pi / 3; a2 = np.abs(((a % seg) + seg) % seg - seg / 2)
    sx = np.clip(cx + r * np.cos(a2), 0, W - 1).astype(np.int32); sy = np.clip(cy + r * np.sin(a2) * 1.0, 0, H - 1).astype(np.int32)
    kk = out[sy, sx].astype(np.float32)
    b = out * (1 - k) + kk * k
    return _keep(np.clip(b, 0, 255).astype(np.uint8), out)


def crt(out, k, t):
    yy, xx = _grid(); nx = (xx / W - 0.5) * 2; ny = (yy / H - 0.5) * 2
    rr = nx * nx + ny * ny; s = 1 + 0.08 * k * rr
    sx = np.clip((nx * s / 2 + 0.5) * W, 0, W - 1).astype(np.int32); sy = np.clip((ny * s / 2 + 0.5) * H, 0, H - 1).astype(np.int32)
    f = out[sy, sx].astype(np.float32)
    if "m" not in _F7:
        mk = np.ones((H, W, 3), np.float32) * 0.55; col3 = np.arange(W) % 3
        for c in range(3): mk[:, col3 == c, c] = 1.0
        mk *= (0.75 + 0.25 * (np.arange(H) % 4 < 2))[:, None, None]
        _F7["m"] = mk
    g = f * (1 - k + k * _F7["m"]) * (1 + 0.15 * k)
    g *= (1 - 0.5 * k * np.clip(rr - 0.6, 0, 1))[..., None]
    g *= 1 + 0.04 * k * math.sin(t * 50)
    return _keep(np.clip(g, 0, 255).astype(np.uint8), out)


def hue_rotate(out, k):
    th = 2 * math.pi * k; c, s = math.cos(th), math.sin(th)
    T = np.array([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]], np.float32)
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]], np.float32)
    M = np.linalg.inv(T) @ R @ T
    f = out.astype(np.float32) @ M.T
    return _keep(np.clip(f, 0, 255).astype(np.uint8), out)


def jigsaw(out, k, t):
    ts = 180; nx, ny = W // ts, (H - 430) // ts
    if "j" not in _F7:
        rs = np.random.RandomState(79); _F7["j"] = rs.permutation(nx * ny)
    pm = _F7["j"]; f = out.copy()
    for i in range(nx * ny):
        tx, ty = i % nx, i // nx; j = pm[i]; jx, jy = j % nx, j // nx
        x0, y0 = tx * ts, 430 + ty * ts
        ox = int((jx - tx) * ts * k); oy = int((jy - ty) * ts * k)
        x1, y1 = min(W - ts, max(0, x0 + ox)), min(H - ts, max(430, y0 + oy))
        f[y1:y1 + ts, x1:x1 + ts] = out[y0:y0 + ts, x0:x0 + ts]
        f[y1:y1 + 4, x1:x1 + ts] = 20; f[y1:y1 + ts, x1:x1 + 4] = 20
    return _keep(f, out)


def gold_foil(out, k, t):
    f = out.astype(np.float32); l = f.mean(2, keepdims=True) / 255.0
    gold = np.concatenate([90 + 165 * l, 60 + 150 * l ** 1.1, 10 + 90 * l ** 1.6], 2)
    band = np.clip(1 - np.abs(((_XX * 0.8 + _YY * 0.5 - (t * 0.35) % 1.6 + 0.3)) * 7), 0, 1)[..., None]
    g = gold + 140 * band
    a = f * (1 - k) + g * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)



# ---- FX for CASE 81-90
_F8 = {}
def echo_trail(out, k):
    f = out.astype(np.float32); acc = f.copy(); wsum = 1.0
    for i in range(1, 5):
        w = 0.55 ** i; sh = int(28 * i * k)
        acc += np.roll(f, sh, 1) * w * np.array([0.7, 0.85, 1.1], np.float32); wsum += w
    a = acc / wsum
    a = np.maximum(a, f * 0.9)
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def heat_wave(out, k, t):
    yy, xx = _grid()
    amp = 14 * k * (0.3 + 0.7 * yy / H)
    sx = np.clip(xx + amp * np.sin(yy / 23.0 + t * 7), 0, W - 1).astype(np.int32)
    sy = np.clip(yy + 0.5 * amp * np.sin(xx / 31.0 + t * 5), 0, H - 1).astype(np.int32)
    f = out[sy, sx].astype(np.float32)
    f = f * (1 + np.array([0.18, 0.04, -0.12], np.float32) * k)
    return _keep(np.clip(f, 0, 255).astype(np.uint8), out)


def paper_fold(out, k):
    if "pf" not in _F8:
        x = np.linspace(0, 1, W, dtype=np.float32)[None, :]; y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        m = np.ones((H, W), np.float32)
        for c in (1 / 3, 2 / 3):
            m *= 1 - 0.38 * np.exp(-((x - c) * 70) ** 2) + 0.06 * np.sign(x - c) * np.exp(-((x - c) * 18) ** 2)
        for c in (0.5,):
            m *= 1 - 0.38 * np.exp(-((y - c) * 90) ** 2) + 0.06 * np.sign(y - c) * np.exp(-((y - c) * 24) ** 2)
        rs = np.random.RandomState(83); nz = rs.rand(H // 3, W // 3).astype(np.float32)
        nz = np.asarray(Image.fromarray((nz * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255.0
        _F8["pf"] = (m * (0.93 + 0.07 * nz))[..., None]
    f = out.astype(np.float32)
    warm = f * 0.85 + np.array([250, 240, 215], np.float32) * 0.15
    g = warm * _F8["pf"]
    a = f * (1 - k) + g * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def color_bars(out, k, t):
    f = out.copy()
    if "cb" not in _F8:
        cols = [(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]
        bars = np.zeros((H, W, 3), np.uint8); bw = W // 7 + 1
        for i, c in enumerate(cols): bars[:, i * bw:(i + 1) * bw] = c
        _F8["cb"] = bars
    rs = np.random.RandomState(int(t * 30) % 997)
    for _ in range(int(10 * k)):
        y0 = 430 + rs.randint(0, H - 530); hh = rs.randint(20, 90); sh = rs.randint(-120, 120)
        f[y0:y0 + hh] = np.roll(out[y0:y0 + hh], sh, 1)
    if k > 0.55:
        y0 = 430 + int((H - 430) * 0.35); y1 = y0 + int(320 * (k - 0.55) / 0.45)
        f[y0:y1] = _F8["cb"][y0:y1]
        im = Image.fromarray(f); d = ImageDraw.Draw(im)
        if y1 - y0 > 120:
            d.text((W / 2, (y0 + y1) / 2), "NO SIGNAL", font=font(HEAD, 90), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        f = np.asarray(im)
    return _keep(f, out)


def sunburst(out, k, t):
    yy, xx = _grid(); cx, cy = W / 2, 1100.0
    a = np.arctan2(yy - cy, xx - cx) + t * 0.6
    ray = (np.sin(a * 12) > 0).astype(np.float32)
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / 900.0
    m = ray * np.clip(1 - r, 0, 1) * k
    f = out.astype(np.float32); l = f.mean(2) / 255.0
    m = (m * (1 - l) ** 0.7)[..., None]
    g = f + (np.array([255, 215, 90], np.float32) - f) * m * 0.75
    return _keep(np.clip(g, 0, 255).astype(np.uint8), out)


def cross_hatch(out, k):
    yy, xx = _grid(); f = out.astype(np.float32); l = f.mean(2)
    h1 = ((xx + yy) % 14) < 2.2; h2 = ((xx - yy) % 14) < 2.2; h3 = (yy % 10) < 1.8
    ink = (l < 170) & h1 | (l < 115) & h2 | (l < 65) & h3
    paper = np.array([245, 240, 228], np.float32)
    tint = paper * (0.75 + 0.25 * f / 255.0)
    g = np.where(ink[..., None], np.array([40, 45, 80], np.float32), tint)
    a = f * (1 - k) + g * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def ribbon_wipe(out, k, t):
    f = out.astype(np.float32); yy, xx = _grid()
    pos = -600 + 2800 * k
    u = (xx + (yy - 430) * 0.6) - pos
    band = (np.abs(u) < 70).astype(np.float32); edge = (np.abs(np.abs(u) - 70) < 6).astype(np.float32)
    behind = (u < -70).astype(np.float32)[..., None]
    g = f * (1 - 0.18 * behind) + np.array([255, 130, 180], np.float32) * 0.18 * behind
    g = g * (1 - band[..., None]) + np.array([255, 205, 60], np.float32) * band[..., None]
    g = g * (1 - edge[..., None]) + np.array([150, 100, 20], np.float32) * edge[..., None]
    return _keep(np.clip(g, 0, 255).astype(np.uint8), out)


def grid_overlay(out, k):
    im = Image.fromarray(out); d = ImageDraw.Draw(im, "RGBA"); A = int(200 * k)
    for x in range(0, W, 54):
        big = (x // 54) % 5 == 0
        d.line((x, 430, x, H), fill=(120, 230, 255, A if big else A // 3), width=3 if big else 1)
    for y in range(430, H, 54):
        big = ((y - 430) // 54) % 5 == 0
        d.line((0, y, W, y), fill=(120, 230, 255, A if big else A // 3), width=3 if big else 1)
    d.rectangle((0, 430, W, 470), fill=(255, 240, 170, int(220 * k)))
    fnt = font(HEAD, 26)
    for i, x in enumerate(range(0, W, 54)):
        d.line((x, 430, x, 450 if i % 5 else 468), fill=(40, 30, 10, int(255 * k)), width=2)
        if i % 5 == 0:
            d.text((x + 4, 448), str(i), font=fnt, fill=(40, 30, 10, int(255 * k)))
    return _keep(np.asarray(im), out)


def smoke(out, k, t):
    if "sm" not in _F8:
        rs = np.random.RandomState(89); L = []
        for sz in (8, 20):
            nz = rs.rand(H // (W // sz) + 2, sz).astype(np.float32)
            L.append(np.asarray(Image.fromarray((nz * 255).astype(np.uint8)).resize((W, H * 2), Image.BICUBIC)).astype(np.float32) / 255.0)
        _F8["sm"] = L
    a, b = _F8["sm"]
    o1 = int(t * 90) % H; o2 = int(t * 150) % H
    n = 0.65 * a[H - o1:2 * H - o1] + 0.35 * b[H - o2:2 * H - o2]
    m = np.clip((n - 0.45) * 2.2, 0, 1) * k
    f = out.astype(np.float32)
    g = f * (1 - 0.65 * m[..., None]) + np.array([205, 175, 255], np.float32) * 0.65 * m[..., None]
    return _keep(np.clip(g, 0, 255).astype(np.uint8), out)


def solarize(out, k):
    f = out.astype(np.float32); thr = 255 - 140 * k
    s = np.where(f > thr, 255 - f, f)
    s = s * (1 + 0.35 * k)
    a = f * (1 - k) + s * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)



_F9 = {}
def tower_sway(out, k):
    yy, xx = _grid(); a = 0.05 * k
    cx, cy = W / 2, H * 0.95
    sx = np.clip(cx + (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a), 0, W - 1).astype(np.int32)
    sy = np.clip(cy - (xx - cx) * math.sin(a) + (yy - cy) * math.cos(a), 0, H - 1).astype(np.int32)
    return _keep(out[sy, sx], out)


def stage_curtain(out, k, t):
    if "sc" not in _F9:
        x = np.arange(W, dtype=np.float32)[None, :]
        fold = 0.55 + 0.45 * np.cos(x / 22.0) ** 2
        _F9["sc"] = (x, fold)
    x, fold = _F9["sc"]
    wd = W * 0.22 * k * (1 + 0.04 * math.sin(t * 2))
    m = ((x < wd) | (x > W - wd)).astype(np.float32)
    m = np.repeat(m, H, 0)[:, :, None]
    red = np.dstack([150 * fold, 25 * fold, 45 * fold]).repeat(H, 0) if False else np.stack([150 * fold, 25 * fold, 45 * fold], -1).repeat(H, 0)
    f = out.astype(np.float32) * (1 - 0.25 * k) + 0 * m
    a = f * (1 - m) + red * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def newsprint(out, k):
    if "np" not in _F9:
        y = np.arange(H, dtype=np.float32)[:, None]; x = np.arange(W, dtype=np.float32)[None, :]
        _F9["np"] = (1 - 0.10 * ((y % 9) < 1.5)) * (1 - 0.18 * (np.abs(x - W / 2) < 2))
    f = out.astype(np.float32); g = f.mean(2, keepdims=True)
    paper = np.concatenate([g * 0.95 + 20, g * 0.88 + 16, g * 0.68 + 8], 2) * _F9["np"][:, :, None]
    a = f * (1 - k) + paper * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def channel_swap(out, k):
    f = out.astype(np.float32); sw = f[:, :, [2, 0, 1]]
    a = f * (1 - k) + sw * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def bubble_float(out, k, t):
    f = out.astype(np.float32); yy, xx = _grid()
    rng = np.random.RandomState(95); m = np.zeros((H, W), np.float32)
    for i in range(14):
        bx = rng.uniform(60, W - 60); sp = rng.uniform(60, 140); r = rng.uniform(25, 70)
        by = H - ((t * sp + rng.uniform(0, H)) % (H - 300)) - 40
        d = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2)
        m += np.clip(1 - np.abs(d - r) / 5.0, 0, 1) + 0.12 * (d < r) + 0.5 * np.clip(1 - np.hypot(xx - bx + r * 0.4, yy - by + r * 0.4) / (r * 0.18), 0, 1)
    m = np.clip(m, 0, 1)[:, :, None] * k
    tint = np.array([235, 245, 255], np.float32)
    a = f * (1 - 0.6 * m) + tint * 0.6 * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def rip_tear(out, k):
    if "rt" not in _F9:
        x = np.arange(W)
        _F9["rt"] = (H * 0.58 + 26 * np.sin(x / 17.0) + 14 * np.sin(x / 5.3)).astype(np.int32)
    edge = _F9["rt"]; sh = int(60 * k); a = out.copy()
    if sh > 0:
        yy = np.arange(H)[:, None]
        below = yy >= edge[None, :] + sh
        src = np.clip(yy - sh, 0, H - 1)
        a = np.where(below[:, :, None], out[src, np.arange(W)[None, :]], out)
        gap = (yy >= edge[None, :]) & (yy < edge[None, :] + sh)
        a = np.where(gap[:, :, None], np.array([25, 18, 15], np.uint8), a)
    return _keep(a, out)


def spectral_glow(out, k, t):
    f = out.astype(np.float32)
    g = np.roll(f, -int(18 + 6 * math.sin(t * 3)), 0)
    sm = g[::4, ::4]; sm = np.repeat(np.repeat(sm, 4, 0), 4, 1)[:H, :W]
    ghost = sm.mean(2, keepdims=True) * np.array([0.8, 0.95, 1.25], np.float32) + 30
    a = f * (1 - 0.35 * k) + np.maximum(f, ghost) * 0.35 * k
    a = a * (1 - 0.12 * k) + np.array([10, 20, 45], np.float32) * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def stitching(out, k):
    if "st" not in _F9:
        y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
        m = np.zeros((H, W), np.float32)
        for b in (40, 70):
            dash_h = ((y // 22) % 2 == 0); dash_v = ((x // 22) % 2 == 0)
            m += ((np.abs(x - b) < 3) | (np.abs(x - (W - b)) < 3)) * dash_h
            m += ((np.abs(y - (H - b)) < 3)) * dash_v
        for c in (W // 3, 2 * W // 3):
            m += (np.abs(x - c) < 2) * ((y // 30) % 2 == 0) * 0.6
        _F9["st"] = np.clip(m, 0, 1)
    m = _F9["st"][:, :, None] * k
    a = out.astype(np.float32) * (1 - m) + np.array([250, 220, 120], np.float32) * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def sheen_sweep(out, p, k):
    yy, xx = _grid()
    c = -400 + (W + H * 0.5 + 800) * p
    d = (xx + yy * 0.5) - c
    m = (np.exp(-(d / 60.0) ** 2) + 0.4 * np.exp(-((d - 130) / 25.0) ** 2))[:, :, None] * k
    a = out.astype(np.float32) * (1 + 0.6 * m) + 120 * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def noir(out, k):
    if "nr" not in _F9:
        yy, xx = _grid()
        band = 0.55 + 0.45 * (((xx * 0.6 + yy) // 70) % 2)
        v = 1 - 0.55 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
        _F9["nr"] = (band * np.clip(v, 0.2, 1))[:, :, None]
    f = out.astype(np.float32); g = f.mean(2, keepdims=True)
    g = np.clip((g - 128) * 1.6 + 118, 0, 255) * _F9["nr"]
    a = f * (1 - k) + np.repeat(g, 3, 2) * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)



_F10 = {}
def scale_punch(out, k):
    z = 1 + 0.08 * k
    yy, xx = _grid(); cx, cy = W / 2, H * 0.6
    sx = np.clip(cx + (xx - cx) / z, 0, W - 1).astype(np.int32); sy = np.clip(cy + (yy - cy) / z, 0, H - 1).astype(np.int32)
    return _keep(out[sy, sx], out)


def motion_smear(out, k):
    f = out.astype(np.float32); acc = f.copy(); n = 1
    for i in range(1, 7):
        acc += np.roll(f, int(-10 * i * k), 1); n += 1
    a = acc / n
    return _keep(np.clip(f * (1 - k) + a * k, 0, 255).astype(np.uint8), out)


def deep_shadow(out, k):
    if "ds" not in _F10:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        _F10["ds"] = np.clip((y - 0.35) / 0.65, 0, 1)
    g = _F10["ds"] * k
    f = out.astype(np.float32)
    a = f * (1 - 0.75 * g) + np.array([10, 15, 35], np.float32) * 0.75 * g
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def sand_sink(out, k, t):
    if "ss" not in _F10:
        rng = np.random.RandomState(104); _F10["ss"] = rng.randint(-40, 40, (H, W, 1)).astype(np.float32)
    sh = int(26 * k)
    a = np.roll(out, sh, 0).astype(np.float32)
    sand = np.array([215, 175, 95], np.float32)
    a = a * (1 - 0.32 * k) + sand * 0.32 * k + _F10["ss"] * 0.7 * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def rain_glass(out, k, t):
    if "rg" not in _F10:
        rng = np.random.RandomState(105); yy, xx = _grid()
        dx = np.zeros((H, W), np.float32); dy = np.zeros((H, W), np.float32); m = np.zeros((H, W), np.float32)
        for i in range(70):
            bx = rng.uniform(0, W); by = rng.uniform(380, H); r = rng.uniform(10, 30)
            x0, x1 = int(max(0, bx - r)), int(min(W, bx + r)); y0, y1 = int(max(0, by - r)), int(min(H, by + r))
            X = xx[y0:y1, x0:x1] - bx; Y = yy[y0:y1, x0:x1] - by; d = np.sqrt(X ** 2 + Y ** 2) / r
            inside = d < 1
            dx[y0:y1, x0:x1] += np.where(inside, -X * 0.6, 0); dy[y0:y1, x0:x1] += np.where(inside, -Y * 0.6, 0)
            m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], np.where(inside, 1 - d * 0.5, 0))
        _F10["rg"] = (dx, dy, m)
    dx, dy, m = _F10["rg"]; yy, xx = _grid()
    sx = np.clip(xx + dx * k, 0, W - 1).astype(np.int32); sy = np.clip(yy + dy * k, 0, H - 1).astype(np.int32)
    f = out[sy, sx].astype(np.float32)
    g = f.mean(2, keepdims=True)
    cold = g * np.array([0.85, 0.95, 1.15], np.float32)
    a = f * (1 - 0.6 * k) + cold * 0.6 * k
    a = a + (m[:, :, None] * 45 * k)
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def pastel_dream(out, k):
    f = out.astype(np.float32)
    p = f * 0.6 + np.array([110, 85, 125], np.float32)
    a = f * (1 - k) + p * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def window_pane(out, k):
    if "wp" not in _F10:
        yy, xx = _grid(); m = np.zeros((H, W), np.float32)
        m += (np.abs(xx - W / 2) < 9); m += (np.abs(yy - H * 0.62) < 9)
        m += (xx < 26) + (xx > W - 26) + (yy > H - 26)
        refl = np.clip(1 - np.abs((xx - yy * 0.4) - 200) / 60.0, 0, 1) * 0.35 + np.clip(1 - np.abs((xx - yy * 0.4) - 330) / 25.0, 0, 1) * 0.25
        _F10["wp"] = (np.clip(m, 0, 1)[:, :, None], refl[:, :, None])
    m, refl = _F10["wp"]
    f = out.astype(np.float32) * (1 + refl * k) + 60 * refl * k
    a = f * (1 - m * k) + np.array([120, 75, 40], np.float32) * m * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def barcode_scan(out, p, k):
    if "bc" not in _F10:
        rng = np.random.RandomState(108); w = rng.randint(3, 14, 200); xs = np.cumsum(w)
        bar = np.zeros(W, np.float32); on = True; x0 = 0
        for x1 in xs:
            if x0 >= W: break
            bar[x0:min(W, x1)] = 1.0 if on else 0.0; on = not on; x0 = x1
        _F10["bc"] = bar[None, :, None]
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    line = 420 + (H - 420) * p
    band = np.exp(-((yy - line) / 70.0) ** 2)
    f = out.astype(np.float32)
    a = f * (1 - 0.5 * band * _F10["bc"] * k) + np.array([255, 40, 40], np.float32) * np.exp(-((yy - line) / 6.0) ** 2) * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def keyhole(out, k):
    if "kh" not in _F10:
        yy, xx = _grid(); cx, cy = W / 2, H * 0.6
        c = np.hypot(xx - cx, yy - (cy - 120)) < 300
        tri = (yy > cy - 120) & (yy < cy + 420) & (np.abs(xx - cx) < 120 + (yy - (cy - 120)) * 0.35)
        m = (c | tri).astype(np.float32)
        sm = m[::4, ::4]; sm = np.repeat(np.repeat(sm, 4, 0), 4, 1)[:H, :W]
        _F10["kh"] = sm[:, :, None]
    m = _F10["kh"]
    f = out.astype(np.float32)
    a = f * (1 - (1 - m) * 0.85 * k)
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def coin_rain(out, p, k):
    f = out.copy(); rng = np.random.RandomState(110)
    yy, xx = _grid(); a = f.astype(np.float32)
    for i in range(18):
        bx = rng.uniform(40, W - 40); sp = rng.uniform(0.8, 1.3); r = rng.uniform(16, 28)
        by = 380 + (H - 380) * (p * sp) - rng.uniform(0, 500)
        if by < 380 or by > H: continue
        x0, x1 = int(max(0, bx - r)), int(min(W, bx + r)); y0, y1 = int(max(0, by - r)), int(min(H, by + r))
        d = np.hypot(xx[y0:y1, x0:x1] - bx, (yy[y0:y1, x0:x1] - by) * 1.4) / r
        m = (d < 1)[:, :, None] * k
        col_ = np.where((d < 0.75)[:, :, None], np.array([250, 205, 50], np.float32), np.array([170, 120, 20], np.float32))
        a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + col_ * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)



_F11 = {}
def gel_wash(out, k, t):
    ph = int(t * 1.2) % 2
    c = np.array([255, 60, 60] if ph == 0 else [255, 190, 40], np.float32)
    f = out.astype(np.float32)
    if "gw" not in _F11:
        yy, xx = _grid(); _F11["gw"] = np.clip(1 - np.hypot(xx - W / 2, yy - H * 0.35) / 1300.0, 0.3, 1)[:, :, None]
    g = _F11["gw"] * k
    a = f * (1 - 0.35 * g) + (f * c / 255.0) * 0.35 * g + c * 0.12 * g
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def gravity_sag(out, k):
    yy, xx = _grid()
    top = 420.0
    u = np.clip((yy - top) / (H - top), 0, 1)
    sy = yy - k * 120 * np.sin(np.pi * u) * (1 - 0.3 * np.abs(xx - W / 2) / (W / 2))
    sy = np.clip(sy, 0, H - 1).astype(np.int32)
    a = out[sy, np.clip(xx, 0, W - 1).astype(np.int32)].astype(np.float32)
    a = a * (1 - 0.25 * k * u[:, :, None])
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def spore_drift(out, k, t):
    a = out.astype(np.float32); rng = np.random.RandomState(113); yy, xx = _grid()
    for i in range(40):
        bx = rng.uniform(0, W) + 40 * math.sin(t * 0.7 + i); sp = rng.uniform(30, 90); r = rng.uniform(5, 12)
        by = H - ((t * sp + rng.uniform(0, H)) % (H - 420))
        x0, x1 = int(max(0, bx - 3 * r)), int(min(W, bx + 3 * r)); y0, y1 = int(max(0, by - 3 * r)), int(min(H, by + 3 * r))
        if x1 <= x0 or y1 <= y0: continue
        dd = np.hypot(xx[y0:y1, x0:x1] - bx, yy[y0:y1, x0:x1] - by) / r
        m = (np.exp(-dd ** 2) * 0.9 * k)[:, :, None]
        a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + np.array([255, 240, 200], np.float32) * m
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def spoke_shadow(out, k, t):
    yy, xx = _grid(); cx, cy = W / 2, H * 0.62
    ang = np.arctan2(yy - cy, xx - cx) + t * 2.2
    m = (0.5 + 0.5 * np.cos(ang * 8)) ** 6
    r = np.hypot(xx - cx, yy - cy)
    m = m * np.clip(r / 300.0, 0, 1)
    a = out.astype(np.float32) * (1 - 0.45 * k * m[:, :, None])
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def skew_shear(out, k):
    yy, xx = _grid()
    sx = np.clip(xx - k * 0.18 * (yy - H * 0.6), 0, W - 1).astype(np.int32)
    sy = np.clip(yy + k * 0.06 * (xx - W / 2), 0, H - 1).astype(np.int32)
    return _keep(out[sy, sx], out)


def vhs_rewind(out, k, t):
    f = out.astype(np.float32)
    yy = np.arange(H)
    band = ((yy + int(t * 900)) % 520) < 60
    shift = np.where(band, int(40 * k), 0) + (np.sin(yy * 0.05 + t * 30) * 4 * k).astype(int)
    a = f.copy()
    for y in np.nonzero(np.abs(shift) > 0)[0]:
        a[y] = np.roll(f[y], int(shift[y]), 0)
    a[band] = a[band] * (1 - 0.4 * k) + 200 * 0.4 * k
    a = a * (1 - 0.15 * k) + a.mean(2, keepdims=True) * 0.15 * k
    a[:, :, 0] = np.roll(a[:, :, 0], int(6 * k), 1)
    if k > 0.05:
        cv = a[440:520, 40:280]; cv *= 0.4
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def tile_cascade(out, p, k):
    n = 9; w = W // n; a = out.copy()
    for i in range(n):
        d = np.clip(p * 1.6 - i * 0.07, 0, 1); off = int(k * 90 * math.sin(math.pi * d))
        if off:
            x0 = i * w; x1 = W if i == n - 1 else x0 + w
            a[:, x0:x1] = np.roll(out[:, x0:x1], off, 0)
            a[:, x0:x0 + 3] = (a[:, x0:x0 + 3] * 0.5).astype(np.uint8)
    return _keep(a, out)


def looming_shadow(out, k, t):
    if "ls" not in _F11:
        yy, xx = _grid()
        e = ((xx - W / 2) / 520.0) ** 2 + ((yy - 380) / 760.0) ** 2
        _F11["ls"] = np.clip(1.2 - e, 0, 1)[:, :, None]
    g = _F11["ls"] * k * (0.85 + 0.15 * math.sin(t * 3))
    a = out.astype(np.float32) * (1 - 0.7 * g) + np.array([20, 10, 30], np.float32) * 0.25 * g
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)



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


def dayN(n, top="DAY", mid=None, color=(226, 62, 62)):
    mid = mid or f"{n}/30"
    im = rr(200, 190, 30, (255, 255, 255, 255), outline=INK + (255,), width=5); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 199, 62), 30, fill=color + (255,)); d.rectangle((0, 34, 199, 62), fill=color + (255,))
    d.text((100, 33), top, font=font(HEAD, 40), fill=(255, 255, 255), anchor="mm")
    d.text((100, 124), mid, font=font(HEAD, 82 if len(mid) < 4 else 70), fill=INK, anchor="mm")
    return shadowed(im, 8, 6, 0.35)


def coins_fall(lay, t, cx, cy, w, n=10):
    d = ImageDraw.Draw(lay)
    for i in range(n):
        q = fr(t * 0.6 + i * 0.37)
        x = cx + (fr(i * 0.71) - 0.5) * w + 30 * math.sin(t * 2 + i)
        y = cy - 500 + q * 1100
        r = 26
        a = int(255 * min(1, (1 - q) * 2))
        d.ellipse((x - r, y - r * abs(math.cos(t * 4 + i)) - 3, x + r, y + r * abs(math.cos(t * 4 + i)) + 3), fill=(255, 200, 40, a), outline=INK + (a,), width=4)


def shock(lay, t, t0, cx, cy):
    q = (t - t0) / 0.6
    if 0 <= q <= 1:
        d = ImageDraw.Draw(lay); r = 80 + 700 * q
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 240, 200, int(220 * (1 - q))), width=int(26 * (1 - q)) + 3)


def scanlines(out, k):
    o = out.astype(np.float32)
    o[::4] *= 1 - 0.35 * k
    sh = int(30 * k)
    if sh:
        o[600:700] = np.roll(o[600:700], sh, axis=1); o[1300:1360] = np.roll(o[1300:1360], -sh, axis=1)
    return np.clip(o, 0, 255).astype(np.uint8)


_VIG = {}


def vignette(out, k):
    if "m" not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG["m"] = np.clip((r - 0.55) / 0.6, 0, 1)[..., None].astype(np.float32)
    o = out.astype(np.float32) * (1 - 0.75 * k * _VIG["m"])
    return np.clip(o, 0, 255).astype(np.uint8)


# ============================================================ video
def red_pulse(out, k):
    a = out.astype(np.float32); a[..., 0] = a[..., 0] * (1 + 0.35 * k) + 40 * k; a[..., 1] *= 1 - 0.25 * k; a[..., 2] *= 1 - 0.25 * k
    return np.clip(a, 0, 255).astype(np.uint8)


def desat(out, k):
    a = out.astype(np.float32); g = a.mean(axis=2, keepdims=True)
    return np.clip(a * (1 - k) + g * k, 0, 255).astype(np.uint8)


def sepia_grain(out, k, t):
    a = out.astype(np.float32); g = a.mean(axis=2)
    sep = np.stack([g * 1.07 + 20, g * 0.95 + 8, g * 0.78], axis=2)
    rng = np.random.default_rng(int(t * 60))
    n = rng.normal(0, 18, (H // 4, W // 4)).repeat(4, 0).repeat(4, 1)[:H, :W, None]
    a = a * (1 - k) + (sep + n) * k
    return np.clip(a, 0, 255).astype(np.uint8)


def speed_lines(out, k, t, cx=540, cy=900):
    im = Image.fromarray(out).convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rng = np.random.default_rng(int(t * 30))
    for i in range(40):
        a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(420, 600); r1 = r0 + rng.uniform(300, 900)
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=(255, 255, 255, int(170 * k)), width=int(rng.uniform(4, 12)))
    im.alpha_composite(L); return np.asarray(im.convert("RGB"))


def god_rays(out, k, t, cx=540, cy=700):
    im = Image.fromarray(out).convert("RGBA"); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(14):
        a = math.radians(i * 360 / 14 + t * 12); b = a + math.radians(9)
        d.polygon([(cx, cy), (cx + 2200 * math.cos(a), cy + 2200 * math.sin(a)), (cx + 2200 * math.cos(b), cy + 2200 * math.sin(b))], fill=(255, 240, 180, int(70 * k)))
    L = L.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(L); return np.asarray(im.convert("RGB"))


def badge(E):
    if E.get("badge"):
        return dayN(E["day"], *E["badge"], color=(40, 110, 200))
    return dayN(E["day"])


def lens(out, k, cx, cy, r=210, z=1.7):
    if k <= 0:
        return out
    im = Image.fromarray(out); rr_ = int(r / z)
    crop = im.crop((cx - rr_, cy - rr_, cx + rr_, cy + rr_)).resize((2 * r, 2 * r), Image.BICUBIC)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=int(255 * k))
    im.paste(crop, (cx - r, cy - r), m)
    d = ImageDraw.Draw(im); a = int(255 * k)
    d.line((cx + int(r * .7), cy + int(r * .7), cx + int(r * 1.35), cy + int(r * 1.35)), fill=(90, 50, 20), width=34)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(30, 20, 30), width=18)
    d.arc((cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30), 200, 250, fill=(255, 255, 255), width=10)
    return np.asarray(im) if a > 0 else out


def split_tone(out, k):
    f = out.astype(np.float32); lum = f.mean(axis=2, keepdims=True) / 255
    sh = np.array([20, 120, 140], np.float32); hi = np.array([255, 160, 60], np.float32)
    tone = sh * (1 - lum) + hi * lum
    return np.clip(f * (1 - 0.35 * k) + tone * 0.35 * k, 0, 255).astype(np.uint8)


def zoom_blur(out, k, cx=540, cy=1000):
    im = Image.fromarray(out); acc = out.astype(np.float32)
    for i in range(1, 5):
        z = 1 + 0.03 * k * i
        b = im.resize((int(W * z), int(H * z)), Image.BILINEAR)
        l, tp = int(cx * z - cx), int(cy * z - cy)
        acc += np.asarray(b.crop((l, tp, l + W, tp + H)), np.float32)
    return (acc / 5).astype(np.uint8)


def crack(out, k, seed=3):
    im = Image.fromarray(out); d = ImageDraw.Draw(im); rnd = np.random.RandomState(seed)
    cx, cy = 560, 900
    for a in range(9):
        ang = a * 0.7 + rnd.rand() * 0.4; x, y = cx, cy
        for j in range(int(6 * k) + 1):
            nx, ny = x + math.cos(ang) * 120 + rnd.randn() * 30, y + math.sin(ang) * 120 + rnd.randn() * 30
            d.line((x, y, nx, ny), fill=(240, 245, 255), width=7); d.line((x + 3, y + 3, nx + 3, ny + 3), fill=(30, 30, 40), width=3)
            x, y = nx, ny
    return np.asarray(im)


def rack_blur(out, k):
    if k <= 0.02:
        return out
    return np.asarray(Image.fromarray(out).filter(ImageFilter.GaussianBlur(14 * k)))


def haze(out, k, t):
    a = out.copy(); ys = np.arange(H)
    sh = (k * 12 * np.sin(ys / 38.0 + t * 9)).astype(int)
    for y in range(0, H, 4):
        a[y:y + 4] = np.roll(out[y:y + 4], sh[y], axis=1)
    return a


def draw_on(out, prog, broke=0.0):
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 80, 1500, 1000, 700
    xe, ye = x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog
    col_ = (255, 220, 60) if broke < 0.5 else (230, 70, 70)
    d.line((x0, y0 + 30 * broke, xe, ye + 60 * broke), fill=(30, 20, 30), width=22); d.line((x0, y0 + 30 * broke, xe, ye + 60 * broke), fill=col_, width=12)
    return np.asarray(im)


def warm(out, k):
    f = out.astype(np.float32)
    f[..., 0] *= 1 + 0.22 * k; f[..., 1] *= 1 + 0.05 * k; f[..., 2] *= 1 - 0.25 * k
    return np.clip(f, 0, 255).astype(np.uint8)


def ticker(out, t, k=1.0):
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    d.rectangle((0, 1700, W, 1790), fill=(200, 30, 40)); d.rectangle((0, 1700, 230, 1790), fill=(20, 20, 30))
    d.text((115, 1745), "BREAKING", font=font(HEAD, 46), fill=(255, 255, 255), anchor="mm")
    msg = "NEWS SPIKE  •  HIGH VOLATILITY  •  SPREAD WIDE  •  WAIT 15 MIN  •  "
    f = font(HEAD, 50); wmsg = d.textlength(msg, font=f); x = 240 - (t * 260) % wmsg
    while x < W:
        d.text((x, 1745), msg, font=f, fill=(255, 255, 255), anchor="lm"); x += wmsg
    return np.asarray(im)


def crosshair(out, k, t, cx=300, cy=1450):
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    r = int(260 - 130 * k); c = (255, 60, 60)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=8)
    for a in range(4):
        ang = a * math.pi / 2 + t * 0.8
        d.line((cx + math.cos(ang) * r * 0.4, cy + math.sin(ang) * r * 0.4, cx + math.cos(ang) * r * 1.25, cy + math.sin(ang) * r * 1.25), fill=c, width=8)
    return np.asarray(im)


def letterbox(out, k):
    a = out.copy(); h = int(105 * k); hb = int(150 * k)  # thin enough to keep headlines + balance card readable
    if h > 0:
        a[:h] = 0; a[H - hb:] = 0
    return a


def exposure(out, k):
    f = out.astype(np.float32) * (1 - 0.45 * k)
    f[..., 2] = f[..., 2] + 40 * k
    return np.clip(f, 0, 255).astype(np.uint8)


def iris(out, k, cx=540, cy=1100):
    r = int(80 + 1400 * k)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    return (out * (np.asarray(m)[..., None] / 255)).astype(np.uint8)


def mirror(out, k):
    a = out.copy(); a[420:1640, W // 2:] = out[420:1640, :W // 2][:, ::-1]  # headline, badge, balance stay readable
    return (out * (1 - k) + a * k).astype(np.uint8)


def blocks(out, k, t):
    a = out.copy(); rnd = np.random.RandomState(int(t * 30))
    for _ in range(int(14 * k)):
        x, y = rnd.randint(0, W - 200), rnd.randint(0, H - 120); w, h = rnd.randint(80, 300), rnd.randint(30, 120)
        dx = rnd.randint(-120, 120); w = min(w, W - x); h = min(h, H - y)
        src = out[y:y + h, max(0, min(W - w, x + dx)):max(0, min(W - w, x + dx)) + w]
        a[y:y + h, x:x + w] = src[:, :, ::-1] if rnd.rand() < 0.3 else src
    return a


def double_exp(out, k):
    a = out.copy(); r = slice(1000, 1640)  # only the character zone doubles, text stays clean
    b = np.roll(out[r], 90, axis=1)
    a[r] = (out[r] * (1 - 0.4 * k) + b * 0.4 * k).astype(np.uint8)
    return a


def pixelate(out, k):
    b = max(2, int(4 + 40 * k))
    im = Image.fromarray(out).resize((W // b, H // b), Image.BILINEAR).resize((W, H), Image.NEAREST)
    return np.asarray(im)


def whip(out, k):
    n = 6; sh = int(14 * k) + 1; a = out.astype(np.float32)
    acc = sum(np.roll(a, i * sh, axis=1) for i in range(n)) / n
    return np.roll(acc, int(60 * k), axis=1).astype(np.uint8)


def bloom(out, k):
    sm = Image.fromarray(out).resize((W // 8, H // 8), Image.BILINEAR)
    b = np.asarray(sm.point(lambda v: max(0, v - 150) * 2).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    b[..., 2] *= 0.5
    return np.clip(out.astype(np.float32) + b * 0.9 * k, 0, 255).astype(np.uint8)


_YY = np.linspace(0, 1, H, dtype=np.float32)[:, None]; _XX = np.linspace(0, 1, W, dtype=np.float32)[None, :]


def light_leak(out, k, t):
    x0 = 0.15 + 0.25 * math.sin(t * 0.7); y0 = 0.25 + 0.2 * math.cos(t * 0.5)
    g = np.exp(-(((_XX - x0) / 0.45) ** 2 + ((_YY - y0) / 0.35) ** 2))[..., None]
    c = np.array([255, 120, 60], np.float32)
    f = out.astype(np.float32)
    return np.clip(f + (255 - f) * g * 0.95 * k * (c / 255), 0, 255).astype(np.uint8)


def tunnel(out, k, cx=540, cy=1150):
    r = np.sqrt(((_XX * W - cx) / W) ** 2 + ((_YY * H - cy) / W) ** 2)
    edge = 0.95 - 0.5 * k
    m = np.clip((r - edge) / 0.25, 0, 1)[..., None]
    f = out.astype(np.float32) * (1 - 0.85 * m)
    f[..., 0] += 40 * m[..., 0] * k
    return np.clip(f, 0, 255).astype(np.uint8)


def duotone(out, k, lo=(30, 40, 110), hi=(255, 200, 90)):
    f = out.astype(np.float32); y = (0.3 * f[..., 0] + 0.59 * f[..., 1] + 0.11 * f[..., 2])[..., None] / 255
    d = np.array(lo, np.float32) * (1 - y) + np.array(hi, np.float32) * y
    return (f * (1 - k) + d * k).astype(np.uint8)


def tilt_shift(out, k):
    if k <= 0:
        return out
    bl = np.asarray(Image.fromarray(out).resize((W // 6, H // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    m = np.clip((np.abs(_YY - 0.55) - 0.2) / 0.15, 0, 1)[..., None] * k
    f = out.astype(np.float32) * (1 - m) + bl * m
    f = (f - 128) * (1 + 0.15 * k) + 128  # punchier, toy-like contrast
    f = np.clip(f, 0, 255).astype(np.uint8)
    f[:420] = out[:420]; f[1640:] = out[1640:]  # headline + balance card stay sharp
    return f


def slice_slide(out, k):
    a = out.copy(); o = int(120 * k); y = H // 2; y0 = 270  # badge strip stays put
    if o:
        a[y0:y, :W - o] = out[y0:y, o:]; a[y0:y, W - o:] = 20
        a[y:, o:] = out[y:, :W - o]; a[y:, :o] = 20
        a[y - 4:y + 4] = 255
    return a


def dutch(out, k):
    ang = 5.0 * k; z = 1 + 0.12 * k
    im = Image.fromarray(out).rotate(ang, resample=Image.BILINEAR)
    w2, h2 = int(W * z), int(H * z)
    im = im.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
    return np.asarray(im)


def static(out, k, t):
    rng = np.random.default_rng(int(t * 600) % 100000)
    nz = rng.integers(0, 255, (H // 4, W // 4), dtype=np.uint8).repeat(4, 0).repeat(4, 1)[..., None]
    f = out.astype(np.float32) * (1 - 0.6 * k) + nz.astype(np.float32) * 0.6 * k
    f[::6] *= 0.75
    return np.clip(f, 0, 255).astype(np.uint8)


_KEEPM = {}


def _keep(a, out, top=420, bot=H):
    """put the original back above `top` (and below `bot`), with an 80-row soft edge so no seam shows"""
    key = (top, bot)
    if key not in _KEEPM:
        y = np.arange(H, dtype=np.float32)
        m = np.clip((y - (top - 40)) / 80.0, 0, 1)
        if bot < H:
            m = np.minimum(m, np.clip(((bot + 40) - y) / 80.0, 0, 1))
        _KEEPM[key] = m[:, None, None]
    m = _KEEPM[key]
    return (a.astype(np.float32) * m + out.astype(np.float32) * (1 - m)).astype(np.uint8)


def spin_blur(out, k):
    im = Image.fromarray(out); acc = out.astype(np.float32)
    for a in (-4 * k, -2 * k, 2 * k, 4 * k):
        acc += np.asarray(im.rotate(a, resample=Image.BILINEAR), dtype=np.float32)
    return _keep(np.clip(acc / 5, 0, 255).astype(np.uint8), out, 420, 1640)


def bokeh(out, k, t):
    sm = Image.new("RGB", (W // 4, H // 4)); d = ImageDraw.Draw(sm); rng = np.random.default_rng(7)
    for i in range(18):
        x = (rng.uniform(0, W // 4) + 6 * t * (1 + i % 3)) % (W // 4); y = rng.uniform(60, H // 4 - 60) - 4 * math.sin(t + i)
        r = rng.uniform(8, 26); c = [(255, 150, 220), (190, 150, 255), (255, 230, 140)][i % 3]
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    g = np.asarray(sm.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), dtype=np.float32)
    f = out.astype(np.float32) + g * 0.65 * k
    return _keep(np.clip(f, 0, 255).astype(np.uint8), out)


def sketch(out, k):
    g = out.astype(np.float32).mean(2)
    e = np.abs(np.diff(g, axis=1, prepend=g[:, :1])) + np.abs(np.diff(g, axis=0, prepend=g[:1]))
    ink = np.clip(e * 3, 0, 255)[..., None]
    paper = np.array([238, 232, 215], np.float32)
    sk = paper - ink * (paper / 255)
    f = out.astype(np.float32) * (1 - k) + sk * k
    return _keep(np.clip(f, 0, 255).astype(np.uint8), out)


def invert(out, k):
    a = (out * (1 - k) + (255 - out.astype(np.float32)) * k).astype(np.uint8)
    a[:270] = out[:270]
    return a


def lens_flare(out, k, t):
    x0, y0 = 0.82 + 0.03 * math.sin(t * 1.3), 0.30
    f = out.astype(np.float32)
    core = np.exp(-(((_XX - x0) / 0.11) ** 2 + ((_YY - y0) / 0.062) ** 2))
    streak = np.exp(-((_YY - y0) / 0.007) ** 2) * np.exp(-((_XX - x0) / 0.7) ** 2)
    m = (core * 1.0 + streak * 0.8)[..., None] * np.array([255, 235, 190], np.float32)
    for q, r, c in ((0.35, 0.03, (120, 200, 255)), (0.6, 0.05, (255, 170, 120)), (0.85, 0.02, (200, 255, 170))):
        gx, gy = x0 + (0.5 - x0) * 2 * q, y0 + (0.5 - y0) * 2 * q
        ring = np.exp(-(((_XX - gx) / r) ** 2 + ((_YY - gy) / (r * W / H)) ** 2))[..., None]
        m += ring * np.array(c, np.float32) * 0.6
    return np.clip(f + m * k, 0, 255).astype(np.uint8)


def color_pop(out, k):
    f = out.astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    keep = np.clip(((r - b) - 70) / 50, 0, 1)[..., None]  # red / orange / yellow stay in colour
    gray = (0.3 * r + 0.59 * g + 0.11 * b)[..., None].repeat(3, 2)
    a = f * keep + gray * (1 - keep)
    return _keep(np.clip(f * (1 - k) + a * k, 0, 255).astype(np.uint8), out)


def halftone(out, k, c=14):
    h2, w2 = H // c, W // c
    sm = out[:h2 * c, :w2 * c].reshape(h2, c, w2, c, 3).mean((1, 3))
    lum = sm.mean(2) / 255.0
    yy, xx = np.mgrid[0:c, 0:c]; dist = np.sqrt((yy - c / 2 + 0.5) ** 2 + (xx - c / 2 + 0.5) ** 2) / (c / 2)
    rad = np.sqrt(1 - lum)[:, None, :, None] * 1.1
    dot = (dist[None, :, None, :] < rad).astype(np.float32)
    colr = sm[:, None, :, None, :] * 0.9
    paper = np.array([245, 240, 225], np.float32)
    ht = (dot[..., None] * colr + (1 - dot[..., None]) * paper).reshape(h2 * c, w2 * c, 3)
    a = out.astype(np.float32).copy(); a[:h2 * c, :w2 * c] = a[:h2 * c, :w2 * c] * (1 - k) + ht * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def dolly_out(out, k):
    z = 1 - 0.14 * k; w2, h2 = int(W * z), int(H * z)
    im = Image.fromarray(out).resize((w2, h2), Image.BILINEAR)
    a = np.full_like(out, 18); x0, y0 = (W - w2) // 2, (H - h2) // 2
    a[y0:y0 + h2, x0:x0 + w2] = np.asarray(im)
    return a


def card_flip(out, k):
    sx = max(0.04, abs(math.cos(math.pi * k)))
    w2 = int(W * sx); im = Image.fromarray(out).resize((w2, H), Image.BILINEAR)
    a = np.full_like(out, 18); x0 = (W - w2) // 2; a[:, x0:x0 + w2] = np.asarray(im)
    a[:270] = out[:270]
    return a


def posterize(out, k, lv=3):
    q = np.round(out.astype(np.float32) / 255 * (lv - 1)) / (lv - 1) * 255
    return _keep(np.clip(out * (1 - k) + q * k, 0, 255).astype(np.uint8), out)


def fisheye(out, k):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W / 2) / (W / 2); ny = (yy - H / 2) / (W / 2)
    r2 = nx * nx + ny * ny; f = 1 + 0.35 * k * r2
    sx = np.clip((nx / f) * (W / 2) + W / 2, 0, W - 1).astype(np.int32); sy = np.clip((ny / f) * (W / 2) + H / 2, 0, H - 1).astype(np.int32)
    return _keep(out[sy, sx], out)


def underwater(out, k, t):
    f = out.astype(np.float32)
    deep = np.array([20, 70, 120], np.float32)
    g = (0.25 + 0.45 * _YY)[..., None] * k
    sh = (8 * k * np.sin(np.arange(H) / 40.0 + t * 3)).astype(np.int32)
    w = f.copy()
    for y0 in range(420, 1640, 8):
        w[y0:y0 + 8] = np.roll(f[y0:y0 + 8], int(sh[y0]), axis=1)
    a = w * (1 - g) + deep * g
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def split_grid(out, k):
    half = np.asarray(Image.fromarray(out[420:1640]).resize((W // 2, 610), Image.BILINEAR))
    grid = np.concatenate([np.concatenate([half, half], 1)] * 2, 0)
    a = out.copy(); band = out[420:1640].astype(np.float32)
    a[420:1640] = np.clip(band * (1 - k) + grid[:1220].astype(np.float32) * k, 0, 255).astype(np.uint8)
    a[420:1640, W // 2 - 3:W // 2 + 3] = 20; a[420 + 607:420 + 613] = 20
    return a


def dissolve(out, k, t):
    rng = np.random.default_rng(11); c = 12
    h2, w2 = 1220 // c, W // c
    off = rng.normal(0, 1, (h2, w2, 2)) * 90 * k + np.array([-140 * k, 0])
    a = out.copy(); a[420:1640] = (out[420:1640] * (1 - 0.6 * k)).astype(np.uint8)
    keep = rng.random((h2, w2)) > 0.6 * k
    for i in range(h2):
        for j in range(w2):
            y = 420 + i * c + int(off[i, j, 0]); x = j * c + int(off[i, j, 1])
            if keep[i, j] and 420 <= y < 1640 - c and 0 <= x < W - c:
                a[y:y + c, x:x + c] = out[420 + i * c:420 + i * c + c, j * c:j * c + c]
    return a


def xerox(out, k):
    g = out.astype(np.float32).mean(2)
    th = (g > 110).astype(np.float32) * 235 + 15
    rng = np.random.default_rng(5); nz = rng.normal(0, 18, (H, W))
    x = np.clip(th + nz, 0, 255)[..., None].repeat(3, 2)
    return _keep(np.clip(out * (1 - k) + x * k, 0, 255).astype(np.uint8), out)


def pip_inset(out, k):
    if k <= 0.01:
        return out
    w2, h2 = int(W * 0.34), int(H * 0.34)
    sm = np.asarray(Image.fromarray(out).resize((w2, h2), Image.BILINEAR)).astype(np.float32)
    a = out.copy(); x0, y0 = W - w2 - 40, 470
    sub = a[y0 - 8:y0 + h2 + 8, x0 - 8:x0 + w2 + 8].astype(np.float32)
    sub[:] = sub * (1 - k) + np.array([255, 230, 60], np.float32) * k
    sub[8:-8, 8:-8] = sub[8:-8, 8:-8] * 0 + (sm * k + a[y0:y0 + h2, x0:x0 + w2] * (1 - k))
    a[y0 - 8:y0 + h2 + 8, x0 - 8:x0 + w2 + 8] = np.clip(sub, 0, 255).astype(np.uint8)
    return a


def night_vision(out, k, t):
    g = out.astype(np.float32).mean(2) * 1.25
    rng = np.random.default_rng(int(t * 30) % 999); nz = rng.normal(0, 10, (H, W))
    nv = np.clip(g + nz, 0, 255)
    nvc = np.stack([nv * 0.25, nv, nv * 0.3], 2)
    nvc *= (1 - 0.45 * (((_XX - 0.5) ** 2 + ((_YY - 0.5) * 1.2) ** 2) * 2.2))[..., None]
    nvc[::4] *= 0.85
    a = out.astype(np.float32) * (1 - k) + nvc * k
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def jello(out, k, t):
    a = out.copy()
    for y0 in range(420, 1640, 6):
        sh = int(48 * k * math.sin(y0 / 55.0 + t * 25))
        a[y0:y0 + 6] = np.roll(out[y0:y0 + 6], sh, axis=1)
    return a


def flicker(out, k, t):
    f = 1 + k * (0.16 * math.sin(t * 13) + 0.09 * math.sin(t * 31) - 0.08)
    warm = np.array([1.06, 1.0, 0.86], np.float32)
    a = out.astype(np.float32) * (f * (1 - 0.4 * k + 0.4 * k * warm))
    return _keep(np.clip(a, 0, 255).astype(np.uint8), out)


def melt(out, k):
    rng = np.random.default_rng(3)
    drop = (np.abs(rng.normal(0, 1, W // 10)).repeat(10)[:W] * 75 * k + 20 * k).astype(np.int32)
    yy = np.arange(420, 1640)[:, None] - drop[None, :]
    yy = np.clip(yy, 420, 1639)
    a = out.copy(); a[420:1640] = out[yy, np.arange(W)[None, :]]
    return a


class V5(M.V4):
    def __init__(self, spec):
        M.V4.__init__(self, spec)
        E = spec["ep"]; self.E = E
        self.vn = E["villain"]; self.vf = VL.VIL[self.vn]; self.vs = VSC[self.vn]
        self.day = badge(E)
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
        if self.vn == "goldfish" and sil < 0.5:  # echo trail: fading ghost copies (it forgets)
            for k, a in ((3, 0.12), (2, 0.2), (1, 0.32)):
                g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                self.vf(g, x + 70 * k * sc, y - 10 * k * sc * math.sin(t * 3), sc, t - 0.12 * k, mood, sil)
                g.putalpha(g.split()[3].point(lambda v, a=a: int(v * a)))
                A.alpha_composite(g)
        if self.vn == "frog" and sil < 0.5 and mood != "sad":  # jump arc: crouch (anticipation), leap, overshoot squash
            ph = fr(t * 0.8)
            if ph < 0.2:
                sq, hop = 1 + 0.25 * math.sin(ph / 0.2 * math.pi), 0
            elif ph < 0.6:
                q = (ph - 0.2) / 0.4; sq, hop = 0.85, math.sin(q * math.pi)
            else:
                q = (ph - 0.6) / 0.4; sq, hop = 1 + 0.18 * math.exp(-5 * q) * math.cos(q * 12), 0
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            self.vf(g, x, y - 260 * hop * sc, sc, t, mood, sil)
            bb = g.getbbox()
            if bb:
                crop = g.crop(bb); cw, chh = crop.size
                nw, nh = int(cw * sq), int(chh / sq)
                crop = crop.resize((max(1, nw), max(1, nh)), Image.BILINEAR)
                A.alpha_composite(crop, (int((bb[0] + bb[2]) / 2 - nw / 2), int(bb[3] - nh)))
            return
        if self.vn == "mosquito" and sil < 0.5:  # buzz motion path
            x += 60 * sc * math.sin(t * 5.3); y += 40 * sc * math.sin(t * 7.1)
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
        elif n == "sheep" and where in ("name", "offer", "quad") and t >= B["rev"]:
            for i, (dx, dy, k) in enumerate(((-330, -60, 0.5), (300, -90, 0.45), (-200, 120, 0.38), (420, 110, 0.35), (120, -200, 0.32))):
                VL.sheep(A, x + dx, y + dy, k * self.vs, t + i * 0.4, "evil", 0.0)
        elif n == "rat" and where in ("quad", "loss2"):
            coins_fall(A, t, x, y, 500)
        elif n == "lion" and where in ("name", "offer"):
            shock(A, t, B["rev"] if where == "name" else B["esc"], x, y - 100)
        elif n == "bat" and where == "calm" and t >= B["defeat"] - 0.3:
            rays(A, t, 820, 1200, clamp((t - B["defeat"] + 0.3) / 0.4))

    def helper(self, A, t, where):
        if self.E.get("helper") != "detective":
            return
        B = self.B
        if where == "truth" and t < B["flip_end"]:
            return
        t0 = B["flip_end"] if where == "truth" else -9
        q = ease_out(clamp((t - t0) / 0.5))
        VL.detective(A, 600 + 500 * (1 - q), 1590, 0.46, t, "happy")

    def frame(self, t):
        B0 = getattr(self, "B", None)
        if self.vn == "gap" and B0:  # frame-hold stutter around the reveal and the losses
            for bt in (B0["rev"], B0["loss1"], B0["loss2"]):
                if 0 <= t - bt < 0.6:
                    t = bt + math.floor((t - bt) * 8) / 8
        if self.vn == "shield" and B0:  # freeze frame on the first loss
            if 0 <= t - B0["loss1"] < 0.6:
                t = B0["loss1"] + 0.05
        out = M.V4.frame(self, t)
        n = self.vn; B = self.B
        if n == "masnake" and B["rev"] <= t < B["flip"] and t - 0.25 > 0:
            out = (out.astype(np.float32) * 0.6 + M.V4.frame(self, t - 0.25).astype(np.float32) * 0.4).astype(np.uint8)
        if n == "shield" and 0 <= t - B["loss1"] < 0.6:
            out = desat(out, 0.6); out = out.copy(); out[:18] = 255; out[-18:] = 255; out[:, :18] = 255; out[:, -18:] = 255
        if n == "hunter" and B["rev"] <= t < B["flip"]:
            out = crosshair(out, min(1, (t - B["rev"]) / 3.0), t)
        if n == "cage" and B["rev"] <= t < B["flip"]:
            out = letterbox(out, min(1, (t - B["rev"]) / 2.0))
        if n == "rock":
            for bt in (B["rev"], B["loss1"], B["loss2"]):
                if 0 <= t - bt < 0.5:
                    q = (t - bt) / 0.5; out = np.roll(out, int(60 * math.exp(-5 * q) * math.cos(q * 18)), axis=0)
        if n == "moon" and B["rev"] <= t < B["flip"]:
            out = exposure(out, min(1, (t - B["rev"]) / 0.8))
        if n == "thief":
            for bt in (B["rev"], B["esc"]):
                if 0 <= t - bt < 0.5:
                    out = iris(out, (t - bt) / 0.5)
        if n == "wizard":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.45:
                    out = mirror(out, 1 - (t - bt) / 0.45)
        if n == "jungle":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.4:
                    out = blocks(out, 1 - (t - bt) / 0.4, t)
        if n == "twins" and B["rev"] <= t < B["flip"]:
            out = double_exp(out, min(1, (t - B["rev"]) / 0.6))
        le = min(B["flip_end"] + 1.6, self.S["rule"][0] - 0.05)
        if self.E.get("helper") == "detective" and B["flip_end"] <= t < le:
            q = t - B["flip_end"]; k = min(1, q / 0.3) * min(1, (le - t) / 0.3)
            out = lens(out, k, 850, 1420, 230, 1.6)
        if n == "doji" and B["rev"] <= t < B["flip"]:
            out = split_tone(out, min(1, (t - B["rev"]) / 0.5))
        if n == "engulf":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.4:
                    out = zoom_blur(out, 1 - (t - bt) / 0.4)
        if n == "floor":
            for i, bt in enumerate((B["loss1"], B["loss2"])):
                if 0 <= t - bt < 0.9:
                    out = crack(out, min(1, (t - bt) / 0.15), 3 + i)
        if n == "wall":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.5:
                    out = rack_blur(out, 1 - (t - bt) / 0.5)
        if n == "balloon" and B["rev"] <= t < B["flip"]:
            out = haze(out, min(1, (t - B["rev"]) / 0.5), t)
        if n == "ruler" and B["offer"] - 0.3 <= t < B["flip"]:
            out = draw_on(out, clamp((t - B["offer"] + 0.3) / 0.8), 1.0 if t >= B["loss1"] else 0.0)
        if n == "thermo" and B["rev"] <= t < B["flip"]:
            out = warm(out, min(1, (t - B["rev"]) / 1.5))
        if n == "newsbomb" and B["rev"] <= t < B["flip"]:
            out = ticker(out, t)
        if n == "storm":  # lightning flash on beats
            for bt in (B["rev"], B["loss1"], B["loss2"]):
                if 0 <= t - bt < 0.12:
                    out = np.clip(out.astype(np.float32) * 0.6 + 255 * 0.4, 0, 255).astype(np.uint8)
        if n == "peacock":  # camera flash pops
            for bt in (B["rev"], B["offer"], B["esc"], B["flip"]):
                if 0 <= t - bt < 0.1:
                    out = np.clip(out.astype(np.float32) * 0.45 + 255 * 0.55, 0, 255).astype(np.uint8)
        if n == "crab":  # camera shake on the losses
            for bt in (B["loss1"], B["loss2"]):
                if 0 <= t - bt < 0.4:
                    k = 1 - (t - bt) / 0.4
                    out = np.roll(out, (int(26 * k * math.sin(t * 90)), int(20 * k * math.cos(t * 70))), axis=(1, 0))
        if n == "cat":  # zoom punch
            for bt in (B["rev"], B["esc"], B["flip"]):
                if 0 <= t - bt < 0.25:
                    z = 1 + 0.08 * (1 - (t - bt) / 0.25)
                    im = Image.fromarray(out).resize((int(W * z), int(H * z)), Image.BILINEAR)
                    l, tp = (im.size[0] - W) // 2, (im.size[1] - H) // 2
                    out = np.asarray(im.crop((l, tp, l + W, tp + H)))
        if n == "robot":  # CRT scanlines + glitch
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.5:
                    out = scanlines(out, 1 - (t - bt) / 0.5)
        if n == "owl" and B["rev"] <= t < B["flip"]:  # dark vignette (night) until the twist
            out = vignette(out, min(1, (t - B["rev"]) / 0.5))
        if n == "bull":  # red rage color grade pulse on the losses and the escalation
            for bt in (B["loss1"], B["esc"], B["loss2"]):
                if 0 <= t - bt < 0.6:
                    out = red_pulse(out, 1 - (t - bt) / 0.6)
        if n == "rabbit" and B["rev"] <= t < B["flip"]:  # fear desaturation until the twist
            out = desat(out, 0.75 * min(1, (t - B["rev"]) / 0.5))
        if n == "parrot":  # speed-line burst when the tip is shouted
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.4:
                    out = speed_lines(out, 1 - (t - bt) / 0.4, t)
        if n == "turtle" and B["loss1"] - 0.3 <= t < B["flip"]:  # old-film sepia + grain while hoping
            out = sepia_grain(out, 0.7 * min(1, (t - B["loss1"] + 0.3) / 0.5), t)
        if n == "shadow" and B["flip_end"] <= t < B["defeat"] + 0.6:  # god rays: the light that beats the shadow
            out = god_rays(out, min(1, (t - B["flip_end"]) / 0.6), t)
        if n == "fox":  # RGB-split glitch on the reveal and the twist
            for bt in (B["rev"], B["flip"]):
                if 0 <= t - bt < 0.35:
                    k = 1 - (t - bt) / 0.35
                    o = int(22 * k); a = out.copy()
                    a[:, o:, 0] = out[:, :W - o, 0] if o else a[:, :, 0]
                    a[:, :W - o, 2] = out[:, o:, 2] if o else a[:, :, 2]
                    out = a
        if n == "leech":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.45:
                    out = pixelate(out, 1 - (t - bt) / 0.45)
        if n == "clock":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.35:
                    out = whip(out, 1 - (t - bt) / 0.35)
        if n == "fire" and B["rev"] <= t < B["flip"]:
            out = bloom(out, min(1, (t - B["rev"]) / 0.6) * (0.75 + 0.25 * math.sin(t * 8)))
        if n == "rocket" and B["rev"] <= t < B["flip"]:
            out = light_leak(out, min(1, (t - B["rev"]) / 0.8), t)
        if n == "shovel" and B["loss1"] - 0.2 <= t < B["flip"]:
            out = tunnel(out, clamp((t - B["loss1"] + 0.2) / max(1.0, B["flip"] - B["loss1"])))
        if n == "eraser" and B["rev"] <= t < B["flip"]:
            out = duotone(out, 0.85 * min(1, (t - B["rev"]) / 0.6))
        if n == "magnifier" and B["rev"] <= t < B["flip"]:
            out = tilt_shift(out, min(1, (t - B["rev"]) / 0.6))
        if n == "scissors":
            for bt in (B["rev"], B["loss1"], B["loss2"]):
                if 0 <= t - bt < 0.4:
                    q = (t - bt) / 0.4
                    out = slice_slide(out, math.sin(q * math.pi))
        if n == "seesaw" and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            top = out[:420].copy(); out = dutch(out, k * (1 + 0.15 * math.sin(t * 2))); out = out.copy(); out[:420] = top
        if n in ("banana", "bell", "wheel", "paperboat"):
            ln = {"banana": 0.4, "bell": 0.16, "wheel": 0.45, "paperboat": 0.6}[n]
            fn = {"banana": lambda o, q: spin_blur(o, q), "bell": lambda o, q: invert(o, q),
                  "wheel": lambda o, q: card_flip(o, 1 - q), "paperboat": lambda o, q: sketch(o, q)}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = (t - bt) / ln
                    out = fn(out, (1 - q) if n != "wheel" else q) if n != "paperboat" else fn(out, math.sin(math.pi * q))
        if n == "butterfly" and B["rev"] <= t < B["flip"]:
            out = bokeh(out, min(1, (t - B["rev"]) / 0.6), t)
        if n == "star" and B["rev"] <= t < B["flip"]:
            out = lens_flare(out, min(1, (t - B["rev"]) / 0.6) * (0.85 + 0.15 * math.sin(t * 5)), t)
        if n == "crown" and B["rev"] <= t < B["flip"]:
            out = color_pop(out, 0.9 * min(1, (t - B["rev"]) / 0.6))
        if n == "telescope":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.5:
                    out = halftone(out, math.sin(math.pi * (t - bt) / 0.5))
        if n == "snail":
            for bt in (B["loss1"], B["loss2"]):
                if 0 <= t - bt < 0.7:
                    out = dolly_out(out, math.sin(math.pi * (t - bt) / 0.7))
        if n == "whip" and B["rev"] <= t < B["flip"]:
            out = posterize(out, 0.85 * min(1, (t - B["rev"]) / 0.6))
        if n in ("teeth", "bee", "sieve", "copier", "scale", "sponge", "ant"):
            ln = {"teeth": 0.5, "bee": 0.6, "sieve": 0.6, "copier": 0.35, "scale": 0.5, "sponge": 0.6, "ant": 0.9}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"teeth": lambda: fisheye(out, q), "bee": lambda: split_grid(out, q), "sieve": lambda: dissolve(out, q, t),
                           "copier": lambda: xerox(out, q), "scale": lambda: jello(out, q, t), "sponge": lambda: melt(out, q),
                           "ant": lambda: pip_inset(out, min(1, 2.5 * q))}[n]()
        if n in ("anchor", "pillow", "wax") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"anchor": lambda: underwater(out, 0.9 * k, t),
                   "pillow": lambda: night_vision(out, 0.85 * k, t), "wax": lambda: flicker(out, k, t)}[n]()
        if n in ("juggler", "calculator", "vane", "knife", "wallet", "needle", "button"):
            ln = {"juggler": 0.6, "calculator": 0.5, "vane": 0.5, "knife": 0.5, "wallet": 0.5, "needle": 0.5, "button": 0.7}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"juggler": lambda: swirl(out, q), "calculator": lambda: dotmatrix(out, q), "vane": lambda: neon_edge(out, q),
                           "knife": lambda: vblur(out, q), "wallet": lambda: emboss(out, q), "needle": lambda: pinch(out, q),
                           "button": lambda: alarm(out, q, t)}[n]()
        if n in ("oar", "tire", "icecream") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"oar": lambda: teal_orange(out, k), "tire": lambda: film_burn(out, 0.8 * k, t),
                   "icecream": lambda: highkey(out, 0.85 * k)}[n]()
        if n in ("kite", "donut", "tollgate", "spring", "revdoor", "rulebook", "glasses"):
            ln = {"kite": 0.6, "donut": 0.7, "tollgate": 0.6, "spring": 0.6, "revdoor": 0.7, "rulebook": 0.6, "glasses": 0.6}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"kite": lambda: pixel_sort(out, q), "donut": lambda: tiny_planet(out, q), "tollgate": lambda: blinds(out, q),
                           "spring": lambda: elastic(out, q, t), "revdoor": lambda: droste(out, q), "rulebook": lambda: ascii_mode(out, q),
                           "glasses": lambda: prism(out, q, t)}[n]()
        if n in ("pumpballoon", "blankmap", "signpost", "octopair", "pingpong", "dice"):
            ln = {"pumpballoon": 0.7, "blankmap": 0.6, "signpost": 0.6, "octopair": 0.6, "pingpong": 0.7, "dice": 0.6}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"pumpballoon": lambda: confetti(out, q, t), "blankmap": lambda: contour(out, q), "signpost": lambda: stained_glass(out, q),
                           "octopair": lambda: kaleidoscope(out, q, t), "pingpong": lambda: hue_rotate(out, q), "dice": lambda: jigsaw(out, q, t)}[n]()
        if n in ("yawnclock", "camera", "mask", "goldlock") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"yawnclock": lambda: watercolor(out, 0.8 * k), "camera": lambda: viewfinder(out, k, t),
                   "mask": lambda: crt(out, 0.8 * k, t), "goldlock": lambda: gold_foil(out, 0.6 * k, t)}[n]()
        if n in ("hourglass", "wifi", "trophy", "giftbox", "tape"):
            ln = {"hourglass": 0.6, "wifi": 0.6, "trophy": 0.7, "giftbox": 0.8, "tape": 0.7}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"hourglass": lambda: echo_trail(out, q), "wifi": lambda: color_bars(out, q, t), "trophy": lambda: sunburst(out, q, t),
                           "giftbox": lambda: ribbon_wipe(out, (t - bt) / ln, t), "tape": lambda: grid_overlay(out, q)}[n]()
        if n in ("chilli", "memo", "yarn", "lamp", "egomirror") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"chilli": lambda: heat_wave(out, k, t), "memo": lambda: paper_fold(out, 0.9 * k), "yarn": lambda: cross_hatch(out, 0.8 * k),
                   "lamp": lambda: smoke(out, 0.9 * k, t), "egomirror": lambda: solarize(out, 0.5 * k)}[n]()
        if n in ("blocktower", "disguise", "rope", "briefcase"):
            ln = {"blocktower": 0.8, "disguise": 0.6, "rope": 0.7, "briefcase": 0.8}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"blocktower": lambda: tower_sway(out, q * math.sin((t - bt) * 18)), "disguise": lambda: channel_swap(out, 0.8 * q),
                           "rope": lambda: rip_tear(out, q), "briefcase": lambda: sheen_sweep(out, (t - bt) / ln, q)}[n]()
        if n in ("curtain", "oldpaper", "rumorbubble", "spook", "tailor", "bosscap") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"curtain": lambda: stage_curtain(out, k, t), "oldpaper": lambda: newsprint(out, 0.75 * k), "rumorbubble": lambda: bubble_float(out, k, t),
                   "spook": lambda: spectral_glow(out, 0.8 * k, t), "tailor": lambda: stitching(out, 0.85 * k), "bosscap": lambda: noir(out, 0.75 * k)}[n]()
        if n in ("ballchain", "slide", "domino"):
            ln = {"ballchain": 0.8, "slide": 0.7, "domino": 0.9}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"ballchain": lambda: gravity_sag(out, q), "slide": lambda: skew_shear(out, 0.9 * q),
                           "domino": lambda: tile_cascade(out, (t - bt) / ln, 1.0)}[n]()
        if n in ("trafficlight", "mushroom", "hamsterwheel", "remote", "bigshoes") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"trafficlight": lambda: gel_wash(out, 0.9 * k, t), "mushroom": lambda: spore_drift(out, k, t), "hamsterwheel": lambda: spoke_shadow(out, 0.9 * k, t),
                   "remote": lambda: vhs_rewind(out, 0.85 * k, t), "bigshoes": lambda: looming_shadow(out, 0.9 * k, t)}[n]()
        if n in ("slingshot", "brakebike", "pricetag", "moneybag"):
            ln = {"slingshot": 0.6, "brakebike": 0.7, "pricetag": 0.8, "moneybag": 0.9}[n]
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < ln:
                    q = math.sin(math.pi * (t - bt) / ln)
                    out = {"slingshot": lambda: scale_punch(out, q), "brakebike": lambda: motion_smear(out, 0.8 * q),
                           "pricetag": lambda: barcode_scan(out, (t - bt) / ln, q), "moneybag": lambda: coin_rain(out, (t - bt) / ln, 1.0)}[n]()
        if n in ("well", "quicksand", "raincloud", "ladder", "window", "spoon") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"well": lambda: deep_shadow(out, 1.0 * k), "quicksand": lambda: sand_sink(out, 1.0 * k, t), "raincloud": lambda: rain_glass(out, 1.0 * k, t),
                   "ladder": lambda: pastel_dream(out, 0.7 * k), "window": lambda: window_pane(out, 0.9 * k), "spoon": lambda: keyhole(out, 0.8 * k)}[n]()
        if n in ("kettle", "phone", "snowman") and B["rev"] <= t < B["flip"]:
            k = min(1, (t - B["rev"]) / 0.6) * (1 if t < B["flip"] - 0.4 else (B["flip"] - t) / 0.4)
            out = {"kettle": lambda: thermal(out, 0.8 * k), "phone": lambda: matrix_rain(out, 0.85 * k, t),
                   "snowman": lambda: frost(out, 0.9 * k, t)}[n]()
        if n == "mic":
            for bt in (B["rev"], B["offer"], B["esc"]):
                if 0 <= t - bt < 0.3:
                    out = static(out, 1 - (t - bt) / 0.3, t)
        # slow push-in on the lime twist card so a long twist line never reads as a frozen frame
        if B["flip"] <= t < B["flip_end"]:
            q = (t - B["flip"]) / max(0.5, B["flip_end"] - B["flip"])
            z = 1.0 + 0.07 * q
            im = Image.fromarray(out); w2, h2 = int(W * z), int(H * z)
            im = im.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
            zo = np.array(im); zo[:270] = out[:270]  # keep badge + progress bar fixed
            out = zo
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
        self.helper(A, t, "truth")

    def v2_rule(self, A, U, t, lt, B, flip):
        on = t >= B["big"] - 0.1
        s, al = pop(t, self.S["rule"][0] + 0.1, 0.28)
        bump = 0.07 if (B["big"] - 0.1 <= t < B["big"] + 0.1) else 0
        put(U, self.rc[on], 560, 980, s * (1 + bump + 0.012 * math.sin(t * 4)), 0, al, key=("rule", on, bump > 0))
        self.helper(A, t, "rule")

    def v2_calm(self, A, U, t, lt, B, flip):
        for i, k in enumerate(("c1", "c2", "c3")):
            if t >= B[k] - 0.1:
                s, al = pop(t, B[k] - 0.1, 0.25)
                put(U, self.chips[i], 560, 760 + i * 190, s * 0.95, (-3, 2, -2)[i], al, key=("chip", i))
        self.theme(A, U, t, "calm")
        self.helper(A, t, "calm")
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
    B["save"] = T(segs[6]); B["comment"] = TA([10, "কমেন্টে"]); B["typed"] = (TA([10, "হ্যাঁ"]) - 0.1) if any("হ্যাঁ" in x[0] for x in w[segs[10]:segs[11]]) else B["comment"] + 0.6; B["typed_end"] = B["typed"] + 0.45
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
              Hd(B["comment"] + 0.6, E.get("comment_sub", "হ্যাঁ অথবা না"), "white", 110, "sub"),
              Hd(T(segs[11]), "পরের পর্বে...", "white", 160), Hd(B["nextv"], E["next_name"] + "!", "red", 170),
              Hd(B["nextv"] + 0.3, E.get('next_sub', f"DAY {E['day'] + 1}"), "white", 110, "sub"),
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
    put(frm, badge(E), 140, 140)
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
