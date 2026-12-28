"""Code-made music bed: python3 music_bed.py seconds out.wav  (Am-F-C-G pad + soft kick/hat at 92 bpm)."""
import sys, wave
import numpy as np
SR = 44100; dur = float(sys.argv[1]); t = np.arange(int(SR * dur)) / SR
beat = 60 / 92; note = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
pad = np.zeros_like(t); bar = beat * 4
for i in range(int(dur / bar) + 1):
    s = int(i * bar * SR); e = min(len(t), int((i + 1) * bar * SR)); tt = t[s:e] - i * bar
    env = np.minimum(1, tt / 0.4) * np.exp(-tt * 0.35)
    for m in chords[i % 4]:
        f = note(m); pad[s:e] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) / 3
drum = np.zeros_like(t); rng = np.random.default_rng(1)
for k in range(int(dur / beat)):
    s = int(k * beat * SR); n = int(0.25 * SR); tt = np.arange(n) / SR
    if k % 2 == 0 and s + n < len(t): drum[s:s + n] += np.sin(2 * np.pi * (55 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12) * 0.9
    hs = int((k + 0.5) * beat * SR); hn = int(0.04 * SR)
    if hs + hn < len(t): drum[hs:hs + hn] += rng.standard_normal(hn) * np.exp(-np.arange(hn) / SR * 120) * 0.12
mus = 0.5 * pad / np.abs(pad).max() + 0.5 * drum; mus = mus / np.abs(mus).max() * 0.9
mus *= np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.5))
w = wave.open(sys.argv[2], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mus * 32767).astype(np.int16).tobytes()); w.close()
