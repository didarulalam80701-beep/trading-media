"""Build the sfx track from the spec and mix it with the voice.

Usage: python3 mix.py spec.json silent.mp4 out.mp4
spec["sfx"] = [[time, kind, gain_db], ...]; a whoosh is added on every spec["flashes"] time.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx  # noqa: E402

spec_path, silent, out = sys.argv[1:4]
spec = json.load(open(spec_path))
base = os.path.dirname(os.path.abspath(spec_path))
voice = os.path.join(base, spec["voice"])
delay = int(spec.get("voice_delay", 0.12) * 1000)
ev = [(t, "whoosh", -16) for t in spec.get("flashes", [])] + [tuple(e) for e in spec.get("sfx", [])]
wav = os.path.splitext(out)[0] + "_sfx.wav"
sfx.build_track(spec["duration"], ev, wav)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", voice, "-i", wav, "-filter_complex",
                f"[1:a]adelay={delay}|{delay}[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                "-shortest", out], check=True)
print("done", out)
