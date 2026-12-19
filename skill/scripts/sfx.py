"""Sound effects made with code (no music, no copyright): whoosh, impact, chime, click, pop, wind."""
import numpy as np

SR = 44100


def _env(n, attack, release):
    a = max(1, int(attack * SR))
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a)
    e[a:] = np.exp(-np.linspace(0, release, n - a))
    return e


def _lowpass(x, cutoffs):
    """One-pole low-pass with a cutoff (Hz) that may change per sample."""
    y = np.zeros_like(x)
    a = 1 - np.exp(-2 * np.pi * np.asarray(cutoffs) / SR)
    a = np.broadcast_to(a, x.shape)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(dur=0.7, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    noise = rng.standard_normal(n)
    cut = 300 + 5000 * np.sin(np.pi * t) ** 2
    y = _lowpass(noise, cut) - _lowpass(noise, cut * 0.25)
    y *= np.sin(np.pi * t) ** 1.5
    return y / (np.abs(y).max() + 1e-9)


def impact(dur=1.2, seed=1):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 42 + 60 * np.exp(-t * 12)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    click = _lowpass(rng.standard_normal(n), 2500) * np.exp(-t * 40)
    y = boom + 0.6 * click
    return y / np.abs(y).max()


def chime(dur=2.2, base=880.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k, (mult, amp, dec) in enumerate([(1, 1.0, 2.2), (1.5, 0.6, 2.8), (2.0, 0.45, 3.4), (3.0, 0.25, 4.5), (4.2, 0.12, 6.0)]):
        y += amp * np.sin(2 * np.pi * base * mult * t + k) * np.exp(-t * dec)
    y *= _env(n, 0.004, 1.0)
    return y / np.abs(y).max()


def click(seed=2):
    rng = np.random.default_rng(seed)
    n = int(0.045 * SR)
    t = np.arange(n) / SR
    y = _lowpass(rng.standard_normal(n), 4000) * np.exp(-t * 160)
    y += 0.4 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 200)
    return y / np.abs(y).max()


def pop():
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = 500 + 900 * np.exp(-t * 30)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    return y / np.abs(y).max()


def step(seed=4):
    rng = np.random.default_rng(seed)
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    y = _lowpass(rng.standard_normal(n), 700) * np.exp(-t * 30) + 0.5 * np.sin(2 * np.pi * 80 * t) * np.exp(-t * 35)
    return y / np.abs(y).max()


def gulp():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 180 + 260 * np.exp(-t * 18)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16)
    return y / np.abs(y).max()


def pour(dur=1.8, seed=5):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    y = _lowpass(x, 2200) - _lowpass(x, 500)
    y *= (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 2.3 * t)))
    y *= np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.3)
    return y / np.abs(y).max()


def wind(dur, seed=3):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = rng.standard_normal(n)
    t = np.arange(n) / SR
    cut = 380 + 220 * np.sin(2 * np.pi * t / 7.0) + 120 * np.sin(2 * np.pi * t / 2.9)
    y = _lowpass(_lowpass(x, cut), cut)
    y *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 5.3)
    return y / np.abs(y).max()


# ---- curiosity sfx (added 2026-12-19): build tension before a reveal, then pay it off
def riser(dur=1.6, seed=6):
    """Rising noise + pitch sweep that ends right on the reveal (place it at reveal - dur)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    cut = 400 + 7000 * (t / dur) ** 2
    y = _lowpass(x, cut) - _lowpass(x, cut * 0.3)
    f = 180 + 900 * (t / dur) ** 2
    y = 0.7 * y / (np.abs(y).max() + 1e-9) + 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    y *= (t / dur) ** 1.6
    return y / np.abs(y).max()


def tick(seed=7):
    """Clock tick for suspense; place 3-5 of them 0.5 s apart before a reveal."""
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 120) + 0.5 * np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 90)
    return y / np.abs(y).max()


def heartbeat():
    """Two low thumps (lub-dub) for worry/tension."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    def thump(t0, a):
        tt = np.clip(t - t0, 0, None)
        return a * np.sin(2 * np.pi * (55 + 30 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 18) * (t >= t0)
    y = thump(0.0, 1.0) + thump(0.22, 0.7)
    return y / np.abs(y).max()


def drop(dur=1.4):
    """Sub bass drop for the big reveal (pairs with a white flash and zoom punch)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 30 + 110 * np.exp(-t * 3.5)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    y += 0.3 * np.sin(2 * np.pi * 2 * np.cumsum(f) / SR) * np.exp(-t * 4)
    return y / np.abs(y).max()


def ding(base=1568.0):
    """Short bright ding for a counter step (1/3 -> 2/3 -> 3/3) or a check mark."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * base * t) * np.exp(-t * 9) + 0.4 * np.sin(2 * np.pi * base * 2.01 * t) * np.exp(-t * 14)
    return y / np.abs(y).max()


def glitch(seed=8):
    """Digital stutter for a 'wrong' moment (big loss, revenge trade)."""
    rng = np.random.default_rng(seed)
    n = int(0.35 * SR)
    y = np.zeros(n)
    pos = 0
    while pos < n:
        L = int(rng.uniform(0.01, 0.04) * SR)
        if rng.random() < 0.6:
            f = rng.uniform(200, 2400)
            tt = np.arange(min(L, n - pos)) / SR
            y[pos:pos + len(tt)] = np.sign(np.sin(2 * np.pi * f * tt)) * 0.6
        pos += L
    return y / (np.abs(y).max() + 1e-9)


def swoosh_up(seed=9):
    """Fast upward whoosh for text that slams in."""
    rng = np.random.default_rng(seed)
    n = int(0.35 * SR)
    t = np.linspace(0, 1, n)
    x = rng.standard_normal(n)
    y = _lowpass(x, 800 + 9000 * t) - _lowpass(x, 300 + 2000 * t)
    y *= np.sin(np.pi * t) ** 2
    return y / (np.abs(y).max() + 1e-9)


def build_track(total, events, path):
    """events: list of (time, kind, gain_db). Writes a 16-bit mono WAV."""
    import wave
    out = np.zeros(int(total * SR) + SR)
    makers = {
        "whoosh": lambda i: whoosh(seed=i),
        "impact": lambda i: impact(seed=i),
        "chime": lambda i: chime(),
        "chime_hi": lambda i: chime(base=1174.0),
        "click": lambda i: click(seed=i),
        "pop": lambda i: pop(),
        "step": lambda i: step(seed=i),
        "gulp": lambda i: gulp(),
        "pour": lambda i: pour(seed=i),
        "riser": lambda i: riser(seed=i),
        "tick": lambda i: tick(),
        "heartbeat": lambda i: heartbeat(),
        "drop": lambda i: drop(),
        "ding": lambda i: ding(),
        "ding_hi": lambda i: ding(2093.0),
        "glitch": lambda i: glitch(seed=i),
        "swoosh_up": lambda i: swoosh_up(seed=i),
    }
    for i, (t0, kind, gain_db) in enumerate(events):
        snd = makers[kind](i) * 10 ** (gain_db / 20)
        s = int(t0 * SR)
        out[s:s + len(snd)] += snd[: len(out) - s]
    out[: int(total * SR)] += wind(total) * 10 ** (-30 / 20)
    out = np.clip(out, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
