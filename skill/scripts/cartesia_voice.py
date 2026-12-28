"""Cartesia voice, one line at a time (owner's choice 2026-12-24).
usage: python3 cartesia_voice.py lines.json out_dir [locale]
lines.json: [["text", "emotion", speed, volume, pause_after], ...]
  emotion: excited / angry / sad / scared / content; speed 0.98-1.15; volume 1.0-1.4; pause 0.25-0.5 s.
Writes out_dir/voice.mp3 (loudnorm -14) and out_dir/words.json {"words": [[w, start, end]...], "segs": [[first_word, t]...]}.
The proxy adds the API key: send no auth header. Never speed the result up with atempo (owner rule)."""
import base64, json, subprocess, sys, wave
import numpy as np, requests
VOICE = "e592441d-a3ff-4b1c-9e35-35cfdc2bdd93"  # My Voice3 (owner pick 2026-12-28)
SR = 44100
lines = json.load(open(sys.argv[1])); out_dir = sys.argv[2]; loc = sys.argv[3] if len(sys.argv) > 3 else "bn"
def tts(text, emo, sp, vol):
    body = {"model_id": "sonic-3.6", "transcript": text, "voice": {"mode": "id", "id": VOICE}, "locale": loc,
            "add_timestamps": True, "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": SR},
            "generation_config": {"speed": sp, "volume": vol, "emotion": emo}}
    r = requests.post("https://api.cartesia.ai/tts/sse", json=body, stream=True, timeout=180,
                      headers={"Cartesia-Version": "2026-03-01", "Content-Type": "application/json"})
    if r.status_code != 200:
        sys.exit("cartesia %s %s" % (r.status_code, r.text[:300]))
    pcm = b""; words = []
    for line in r.iter_lines():
        if not line.startswith(b"data:"): continue
        ev = json.loads(line[5:])
        if ev.get("type") == "chunk" and ev.get("data"): pcm += base64.b64decode(ev["data"])
        elif ev.get("type") == "timestamps":
            wt = ev["word_timestamps"]; words += list(zip(wt["words"], wt["start"], wt["end"]))
        elif ev.get("type") == "error": sys.exit(str(ev))
    return np.frombuffer(pcm, np.int16), words
out = [np.zeros(int(0.12 * SR), np.int16)]; allw = []; segs = []; t = 0.12
for txt, emo, sp, vol, pause in lines:
    a, w = tts(txt, emo, sp, vol)
    idx = np.nonzero(np.abs(a.astype(np.float32)) > 600)[0]
    s0 = max(0, idx[0] - int(0.03 * SR)); s1 = min(len(a), idx[-1] + int(0.08 * SR)); lead = s0 / SR
    segs.append([len(allw), round(t, 3)])
    allw += [[x, round(t + max(0, s - lead), 3), round(t + e - lead, 3)] for x, s, e in w]
    out.append(a[s0:s1]); t += (s1 - s0) / SR
    out.append(np.zeros(int(pause * SR), np.int16)); t += pause
pcm = np.concatenate(out)
with wave.open(out_dir + "/voice_raw.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out_dir + "/voice_raw.wav", "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", out_dir + "/voice.mp3"], check=True)
json.dump({"words": allw, "segs": segs}, open(out_dir + "/words.json", "w"), ensure_ascii=False)
print("total %.2f s, %d words" % (len(pcm) / SR, len(allw)))
