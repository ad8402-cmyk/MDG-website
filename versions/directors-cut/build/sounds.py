"""Makes the four small sounds of this version:   python3 build/sounds.py <folder with the original .wav files>

air    a seamless bed of courtyard air, 12 seconds long (from wind.wav)
water  a seamless pool, 9 seconds long (made here from nothing but noise and a few soft drops)
chime  one soft chime for the middle door (from ring-ting.wav)
light  a glint for the letters at dusk (from ready-shimmer.wav)

The two loops are written a little longer than one round, so the browser can loop inside the file (see "sound" in js/site.js).
"""
import os, subprocess, sys
import numpy as np

R = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sound")


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(R), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def write(name, x, rate):
    os.makedirs(OUT, exist_ok=True); part = os.path.join(OUT, name + ".part.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(R), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", rate, "-movflags", "+faststart", "-map_metadata", "-1", part], input=x.astype(np.float32).tobytes(), check=True)
    os.replace(part, os.path.join(OUT, name + ".m4a")); print(name, round(len(x) / R, 2), "s", os.path.getsize(os.path.join(OUT, name + ".m4a")), "bytes")


def band(x, lo, hi, soft=1.4):
    """Keeps lo..hi Hz with gentle shoulders. Works on a closed loop, so the ends still meet."""
    f = np.fft.rfftfreq(len(x), 1 / R) + 1e-9
    return np.fft.irfft(np.fft.rfft(x) / (1 + (lo / f) ** (2 * soft)) / (1 + (f / hi) ** (2 * soft)), len(x))


def level(x, db):
    return x * 10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def loop(x):
    return np.concatenate([x, x[:int(.7 * R)]])


def air(folder):
    w = read(os.path.join(folder, "wind.wav")); w = w[int(.35 * R):-int(.35 * R)]; n = 12 * R; fade = int(1.3 * R); out = np.zeros(n); at = 0; parts = [w, w[::-1], w * .9]
    step = n // len(parts)
    for p in parts:
        k = min(len(p), step + fade); p = p[:k].copy(); ramp = np.sin(np.linspace(0, np.pi / 2, fade)); p[:fade] *= ramp; p[-fade:] *= ramp[::-1]
        out[(np.arange(k) + at) % n] += p; at += step
    out = band(out, 110, 1500); slow = 1 + .28 * np.sin(2 * np.pi * np.arange(n) / n + 1) + .12 * np.sin(6 * np.pi * np.arange(n) / n)
    write("air", loop(level(out * slow, -25)), "48k")


def water():
    g = np.random.default_rng(12); n = 9 * R; t = np.arange(n) / R; bed = band(g.normal(size=n), 260, 1300, 1); lap = np.zeros(n)
    for k, (every, deep) in enumerate(((3.0, 1), (4.5, .7), (2.25, .45))):                           # small waves that meet the edge of the pool
        lap += deep * np.maximum(0, np.sin(2 * np.pi * (t / every + g.random()))) ** 5
    out = level(bed, -30) * (.35 + lap); hiss = level(band(g.normal(size=n), 1800, 5200, 1), -48) * (.3 + lap); out += hiss
    for _ in range(26):                                                                            # drops: short rising tones, far away
        at, f, long, a = int(g.random() * n), g.uniform(420, 1150), g.uniform(.045, .11), g.uniform(.004, .013); k = int(long * 5 * R); u = np.arange(k) / R
        drop = a * np.sin(2 * np.pi * (f * u + f * 1.6 * u ** 2)) * np.exp(-u / long) * np.minimum(1, u / .004); out[(np.arange(k) + at) % n] += drop
    write("water", loop(level(band(out, 160, 4200, 1), -27)), "56k")


def once(folder, src, name, hi, seconds, db):
    x = read(os.path.join(folder, src))[:int(seconds * R)]; pad = np.concatenate([x, np.zeros(R)]); x = band(pad, 120, hi)[:len(x)]
    tail = int(min(.9, seconds * .45) * R); x[-tail:] *= np.cos(np.linspace(0, np.pi / 2, tail)) ** 2; x[:240] *= np.linspace(0, 1, 240); write(name, x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20), "64k")


if __name__ == "__main__":
    src = sys.argv[1]; air(src); water(); once(src, "ring-ting.wav", "chime", 5200, 2.5, -9); once(src, "ready-shimmer.wav", "light", 6000, 2.9, -12)
