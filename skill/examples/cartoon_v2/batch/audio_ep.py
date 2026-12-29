"""Sound design for v21: standard sfx (skill sfx.py) + custom ghost laugh, coins, train, horn, hiss; music with an
energy envelope (drops at the 'tarpor?' pause, lifts after the twist) and a low tension drone in the whisper/crash part."""
import json, sys, wave, subprocess
import numpy as np
sys.path.insert(0, "/root/.claude/skills/trading-reel-video/scripts")
import sfx
SR = 44100
import os
os.chdir(sys.argv[1])
spec = json.load(open("spec.json")); dur = spec["duration"]; B = spec["beats"]; S = spec["scenes"]
ev = [(t, "whoosh", -16) for t in spec["flashes"]] + [tuple(e) for e in spec["sfx"]]
sfx.build_track(dur, ev, "sfx_std.wav")
def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a, w.getframerate()
std, sr0 = rd("sfx_std.wav"); assert sr0 == SR
rng = np.random.default_rng(3)
def env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def laugh(scared=False):
    out = []
    pitches = [210, 195, 180, 165, 150] if not scared else [420, 460, 500, 540]
    for i, f0 in enumerate(pitches):
        n = int(0.16 * SR); t = np.arange(n) / SR
        f = f0 * (1 - 0.25 * t / 0.16)
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = sum(np.sin(k * ph) / k for k in range(1, 18))
        form = np.sin(2 * np.pi * 750 * t) * 0.3 + 1
        v = saw * form * np.sin(np.pi * t / 0.16) ** 0.8 * (1 + 0.5 * np.sin(2 * np.pi * 28 * t))
        out.append(v); out.append(np.zeros(int(0.05 * SR)))
    x = np.concatenate(out); x /= np.abs(x).max()
    y = x.copy()
    for dl, g in ((0.11, 0.45), (0.23, 0.25), (0.37, 0.12)):  # spooky echo
        k = int(dl * SR); y = np.concatenate([y, np.zeros(k)]); y[k:k + len(x)] += x * g
    return y / np.abs(y).max()
def coins():
    n = int(1.2 * SR); y = np.zeros(n)
    for i in range(10):
        s = int(rng.uniform(0, 0.8) * SR); m = int(0.35 * SR); t = np.arange(m) / SR
        f = rng.uniform(2400, 4200)
        tone = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.48 * t)) * np.exp(-t / 0.07)
        y[s:s + m] += tone[:n - s] * rng.uniform(0.5, 1)
    return y / np.abs(y).max()
def train():
    n = int(2.6 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    low = np.convolve(noise, np.ones(60) / 60, "same")
    clack = np.zeros(n)
    for k in np.arange(0.1, 2.5, 0.22):
        s = int(k * SR); m = int(0.04 * SR); clack[s:s + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / (0.008 * SR))
    e = np.minimum(1, t / 0.3) * np.clip((2.6 - t) / 1.2, 0, 1)
    y = (low * 3 + clack * 0.6) * e
    return y / np.abs(y).max()
def horn():
    n = int(1.1 * SR); t = np.arange(n) / SR
    y = sum(np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * t) for f in (311, 370))
    y = np.convolve(y, np.ones(12) / 12, "same") * np.minimum(1, t / 0.05) * np.clip((1.1 - t) / 0.2, 0, 1)
    return y / np.abs(y).max()
def hiss():
    n = int(1.1 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(6) / 6, "same")
    y = x * np.minimum(1, t / 0.08) * np.clip((1.1 - t) / 0.6, 0, 1)
    return y / np.abs(y).max()
def rattle():
    n = int(0.9 * SR); y = np.zeros(n)
    for k in np.arange(0, 0.85, 0.035):
        s = int(k * SR); m = int(0.025 * SR); y[s:s + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / (0.006 * SR))
    y = y - np.convolve(y, np.ones(4) / 4, "same")
    return y / np.abs(y).max() * np.clip((0.9 - np.arange(n) / SR) / 0.3, 0, 1)
def alarm():
    n = int(1.4 * SR); t = np.arange(n) / SR
    f = np.where((t * 4).astype(int) % 2 == 0, 880, 660)
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6
    y = np.convolve(y, np.ones(8) / 8, "same") * np.clip((1.4 - t) / 0.3, 0, 1)
    return y / np.abs(y).max()
def clang():
    n = int(1.0 * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((520, 1), (1310, 0.6), (2230, 0.4), (3170, 0.25))) * np.exp(-t / 0.25)
    return y / np.abs(y).max()
def snort():
    n = int(0.9 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); low = np.convolve(x, np.ones(25) / 25, "same")
    e = np.exp(-((t - 0.15) / 0.08) ** 2) + 0.8 * np.exp(-((t - 0.5) / 0.12) ** 2)
    y = low * e + 0.3 * np.sin(2 * np.pi * 70 * t) * e
    return y / np.abs(y).max()
def fire():
    n = int(1.6 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); x = np.convolve(x, np.ones(3) / 3, "same")
    cr = np.zeros(n)
    for k in rng.uniform(0, 1.5, 40):
        s = int(k * SR); m = int(0.012 * SR); cr[s:s + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / (0.003 * SR))
    y = (x * 0.3 + cr) * np.minimum(1, t / 0.2) * np.clip((1.6 - t) / 0.5, 0, 1)
    return y / np.abs(y).max()
def stomp():
    n = int(0.5 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (70 - 30 * t) * t) * np.exp(-t / 0.09) + 0.4 * np.convolve(rng.standard_normal(n), np.ones(40) / 40, "same") * np.exp(-t / 0.04)
    return y / np.abs(y).max()
def thunder():
    n = int(2.0 * SR); t = np.arange(n) / SR
    x = np.convolve(rng.standard_normal(n), np.ones(80) / 80, "same")
    y = x * (np.exp(-t / 0.5) + 0.5 * np.exp(-((t - 0.3) / 0.1) ** 2))
    return y / np.abs(y).max()
def howl():
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 380 + 260 * np.sin(np.pi * t / 1.6) ** 2
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.2 * np.sin(2 * np.pi * 6 * t)) * np.sin(np.pi * t / 1.6)
    return y / np.abs(y).max()
def screech():
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = 2600 + 1400 * np.sin(2 * np.pi * 9 * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.7) ** 2
    return y / np.abs(y).max()
def splash():
    n = int(1.0 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - np.convolve(x, np.ones(5) / 5, "same")
    y = x * np.exp(-t / 0.25) * np.minimum(1, t / 0.01)
    return y / np.abs(y).max()
def chatter():
    out = []
    for f0 in (700, 900, 750, 1000, 820, 1100):
        m = int(0.09 * SR); tt2 = np.arange(m) / SR
        out.append(np.sin(2 * np.pi * f0 * tt2 * (1 + 0.3 * tt2 / 0.09)) * np.sin(np.pi * tt2 / 0.09)); out.append(np.zeros(int(0.03 * SR)))
    y = np.concatenate(out); return y / np.abs(y).max()
def trumpet():
    n = int(1.3 * SR); t = np.arange(n) / SR
    f = 300 + 120 * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph) / k for k in range(1, 12)) * np.minimum(1, t / 0.05) * np.clip((1.3 - t) / 0.4, 0, 1)
    return y / np.abs(y).max()
def snore():
    n = int(1.8 * SR); t = np.arange(n) / SR
    x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, "same")
    e = np.exp(-((t - 0.45) / 0.22) ** 2) + 0.6 * np.exp(-((t - 1.3) / 0.25) ** 2)
    y = x * e * (1 + 0.6 * np.sin(2 * np.pi * 35 * t)) + 0.2 * np.sin(2 * np.pi * 90 * t) * e
    return y / np.abs(y).max()
KIND = {"laugh": laugh, "laugh_scared": lambda: laugh(True), "coins": coins, "train": train, "horn": horn, "hiss": hiss, "rattle": rattle, "alarm": alarm, "clang": clang, "snort": snort, "fire": fire, "stomp": stomp, "snore": snore, "thunder": thunder, "howl": howl, "screech": screech, "splash": splash, "chatter": chatter, "trumpet": trumpet}
cust = np.zeros(len(std) + SR * 3)
for t, k, g in spec["sfx2"]:
    x = KIND[k]() * 10 ** (g / 20); s = int(t * SR); cust[s:s + len(x)] += x[:len(cust) - s]
mix = std + cust[:len(std)]
mix /= max(1, np.abs(mix).max() / 0.95)
w = wave.open("sfx_all.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
# music with energy envelope + drone
subprocess.run(["python3", "/root/.claude/skills/trading-reel-video/examples/music_bed.py", str(dur + 1), "music_raw.wav"], check=True)
m, _ = rd("music_raw.wav"); n = len(m); tt = np.arange(n) / SR
e = np.ones(n)
def ramp(t0, t1, v0, v1):
    i0, i1 = int(t0 * SR), int(t1 * SR); e[i0:i1] = np.linspace(v0, v1, i1 - i0)
ramp(0, 0.4, 0.4, 1.0)
e[int(S["offer"][0] * SR):int(S["loss2"][0] * SR)] = 0.8
c0 = S["loss2"][0]; ramp(c0, c0 + 0.2, 0.8, 0.08); e[int((c0 + 0.2) * SR):int(B["loss2"] * SR)] = 0.08; ramp(B["loss2"], B["loss2"] + 0.6, 0.08, 0.9)
e[int(B["flip_end"] * SR):] = 1.25
ramp(S["next"][0], S["next"][0] + 0.3, 1.25, 0.25); e[int((S["next"][0] + 0.3) * SR):int(S["join"][0] * SR)] = 0.25; ramp(S["join"][0], S["join"][0] + 0.5, 0.25, 1.1)
dr = np.zeros(n)
a0, a1 = int(S["offer"][0] * SR), int(S["save"][0] * SR)
td = tt[a0:a1] - tt[a0]
drone = (np.sin(2 * np.pi * 55 * td) + 0.4 * np.sin(2 * np.pi * 82.4 * td)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * td))
drone *= np.minimum(1, td / 0.8) * np.clip((tt[a1 - 1] - tt[a0] - td) / 0.6, 0, 1)
dr[a0:a1] = drone * 0.25
a0, a1 = int(S["next"][0] * SR), int(S["join"][0] * SR); td = tt[a0:a1] - tt[a0]
dr[a0:a1] += (np.sin(2 * np.pi * 49 * td) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * td))) * 0.3 * np.minimum(1, td / 0.3)
mm = m * e + dr; mm /= np.abs(mm).max() / 0.9
w = wave.open("music.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mm * 32767).astype(np.int16).tobytes()); w.close()
print("audio ok")
