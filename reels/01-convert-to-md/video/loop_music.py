"""Loops a short track (crossfaded) to the reel's length. Writes public/audio/music.wav.
Usage: python loop_music.py "path/to/track.mp3" """
import subprocess, sys, wave
from pathlib import Path
import numpy as np

SR, LENGTH, XFADE = 48000, 56.0, 2.0
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)

# level per half second, to see any quiet head or tail
rms = [np.sqrt((a[i:i + SR // 2] ** 2).mean()) for i in range(0, len(a), SR // 2)]
print("level (dB) per 0.5s:", [int(20 * np.log10(r + 1e-9)) for r in rms])
loud = np.where(np.abs(a).max(axis=1) > 0.01)[0]
a = a[loud[0]:loud[-1] + 1]

x = int(SR * XFADE)
fade = np.sin(np.linspace(0, np.pi / 2, x))[:, None]  # equal power
n = int(SR * LENGTH)
out = np.zeros((n + len(a), 2))
at = 0
while at < n:
    seg = a.copy()
    if at:
        seg[:x] *= fade
    seg[-x:] *= fade[::-1]
    out[at:at + len(a)] += seg
    at += len(a) - x
out = out[:n]
out /= np.abs(out).max() / 0.7
with wave.open(str(Path(__file__).parent / "public" / "audio" / "music.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("looped", round(len(a) / SR, 2), "s track")
