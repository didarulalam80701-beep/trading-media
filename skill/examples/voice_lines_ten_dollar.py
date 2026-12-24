import json, base64, requests, numpy as np, wave, sys
SEG = [  # text, emotion, speed, volume, pause_after
 ("দশ ডলার! মাত্র দশ ডলার দিয়ে trading শুরু করলেন...", "excited", 1.12, 1.4, 0.25),
 ("মাসে কত আয় হবে, বলুন তো?", "excited", 1.08, 1.2, 0.3),
 ("আর শেষের কথাটা না শুনলে... ওই দশ ডলারও হারাবেন।", "scared", 1.02, 1.0, 0.35),
 ("Telegram-এ দেখেন না? দশ ডলার থেকে হাজার ডলার!", "excited", 1.15, 1.4, 0.35),
 ("কিন্তু দাঁড়ান! হিসাবটা দেখুন।", "angry", 1.08, 1.2, 0.25),
 ("এক trade-এ risk এক percent... মানে? মাত্র দশ cent!", "excited", 1.08, 1.25, 0.35),
 ("খুব ভালো মাসেও লাভ কত? হয়তো এক ডলারও না!", "sad", 1.08, 1.2, 0.35),
 ("তাহলে হাজার ডলার আসে কোথা থেকে?", "angry", 1.08, 1.35, 0.35),
 ("বিশাল lot নিয়ে জুয়া! আর বেশিরভাগ সময়? account একদম শূন্য!", "angry", 1.12, 1.3, 0.4),
 ("তাহলে শেষের কথাটা কী? এই দশ ডলার আয়ের টাকা না, শেখার টাকা।", "content", 1.04, 1.15, 0.3),
 ("প্রথম লক্ষ্য একটাই, account বাঁচিয়ে রাখা।", "content", 1.05, 1.15, 0.3),
 ("আপনি কত ডলার দিয়ে শুরু করেছেন? কমেন্টে লিখুন!", "excited", 1.08, 1.3, 0.0),
]
SR = 44100
def tts(text, emo, sp, vol):
    body = {"model_id": "sonic-3.6", "transcript": text, "voice": {"mode": "id", "id": "31d18ddf-afe7-4789-b117-b0941cbf7fd4"},
            "locale": "bn", "add_timestamps": True,
            "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": SR},
            "generation_config": {"speed": sp, "volume": vol, "emotion": emo}}
    r = requests.post("https://api.cartesia.ai/tts/sse", json=body, stream=True, timeout=180,
                      headers={"Cartesia-Version": "2026-03-01", "Content-Type": "application/json"})
    if r.status_code != 200:
        print(r.status_code, r.text[:300]); sys.exit(1)
    pcm = b""; words = []
    for line in r.iter_lines():
        if not line.startswith(b"data:"): continue
        ev = json.loads(line[5:])
        if ev.get("type") == "chunk" and ev.get("data"): pcm += base64.b64decode(ev["data"])
        elif ev.get("type") == "timestamps":
            wt = ev["word_timestamps"]; words += list(zip(wt["words"], wt["start"], wt["end"]))
        elif ev.get("type") == "error": print(ev); sys.exit(1)
    return np.frombuffer(pcm, np.int16), words
out = []; allw = []; seg_info = []; t = 0.12
for i, (txt, emo, sp, vol, pause) in enumerate(SEG):
    a, w = tts(txt, emo, sp, vol)
    env = np.abs(a.astype(np.float32)) > 600
    idx = np.nonzero(env)[0]
    s0 = max(0, idx[0] - int(0.03 * SR)); s1 = min(len(a), idx[-1] + int(0.06 * SR))
    lead = s0 / SR
    if not out: out.append(np.zeros(int(0.12 * SR), np.int16))
    seg_info.append([len(allw), round(t, 3)])
    for (ww, st, en) in w:
        allw.append([ww, round(t + max(0, st - lead), 3), round(t + en - lead, 3)])
    out.append(a[s0:s1]); t += (s1 - s0) / SR
    out.append(np.zeros(int(pause * SR), np.int16)); t += pause
    print(i, emo, round((s1 - s0) / SR, 2), len(w))
pcm = np.concatenate(out)
with wave.open("v2/voice_raw.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
json.dump({"words": allw, "segs": seg_info}, open("v2/words.json", "w"), ensure_ascii=False)
print("total", round(len(pcm) / SR, 2), len(allw))
