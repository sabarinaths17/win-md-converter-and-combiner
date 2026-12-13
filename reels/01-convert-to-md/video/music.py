"""Beatless, slow ambient bed (open, "looking into infinity"): long soft chords, faint high air, big reverb.
Writes public/audio/bed.wav."""
import wave
from pathlib import Path
import numpy as np

SR, LENGTH, HOLD, XFADE = 48000, 58.0, 9.0, 4.0
n = int(SR * LENGTH)
dry = np.zeros((n, 2))
rng = np.random.default_rng(7)

def hz(m):
    return 440 * 2 ** ((m - 69) / 12)

def tone(m, at, dur, amp, pan):
    i = max(0, int(at * SR))
    size = min(int(SR * dur), n - i)
    if size <= 0:
        return
    t = np.arange(size) / SR
    env = np.sin(np.pi / 2 * np.clip(t / XFADE, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((dur - t) / XFADE, 0, 1)) ** 2
    swell = 1 + 0.18 * np.sin(2 * np.pi * rng.uniform(0.05, 0.11) * t + rng.uniform(0, 6.28))
    for ch, detune in enumerate((0.9985, 1.0015)):  # slight detune per ear for width
        f = hz(m) * detune
        s = np.sin(2 * np.pi * f * t) + 0.12 * np.sin(2 * np.pi * 2 * f * t)
        dry[i:i + size, ch] += s * env * swell * amp * (1 + (pan if ch else -pan))

# Dmaj9, Gmaj7(#11), Bm11, Asus2: open and weightless, no beat, no melody
chords = [[38, 50, 57, 61, 64], [43, 50, 59, 61, 66], [47, 54, 57, 62, 64], [45, 52, 57, 59, 64]]
for k in range(int(LENGTH / HOLD) + 1):
    for j, m in enumerate(chords[k % 4]):
        tone(m, k * HOLD - XFADE / 2, HOLD + XFADE, 0.10 if j == 0 else 0.07, rng.uniform(-0.4, 0.4))
    tone(chords[k % 4][-1] + 24, k * HOLD + 1.5, HOLD, 0.008, rng.uniform(-0.8, 0.8))

# long reverb: decaying, softened noise per channel
size = int(SR * 4.0)
out = np.zeros_like(dry)
for ch in range(2):
    ir = np.convolve(rng.standard_normal(size), np.ones(12) / 12, 'same') * np.exp(-np.arange(size) / SR * 1.5)
    ir /= np.sqrt((ir ** 2).sum())
    m = n + size
    wet = np.fft.irfft(np.fft.rfft(dry[:, ch], m) * np.fft.rfft(ir, m), m)[:n]
    out[:, ch] = 0.45 * dry[:, ch] + 0.55 * wet

out /= np.abs(out).max() / 0.7
with wave.open(str(Path(__file__).parent / "public" / "audio" / "bed.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("music written")
