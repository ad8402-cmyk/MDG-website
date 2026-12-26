"""Paper grain and the blind-embossed bough, lit from the left (a) and from the right (b).   python3 build/paper.py"""
import os, numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "../img"); rng = np.random.default_rng(2)
def blur(a, r): return np.asarray(Image.fromarray(np.clip(a * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 40 - 3.2
def grain(n):
    g = rng.normal(0, 1, (n, n)).astype(np.float32); return g * .35 + blur(g, 1.2) * 1.6 + blur(g, 4) * 3
def tile(a, h, w): return np.tile(a, (h // a.shape[0] + 1, w // a.shape[1] + 1))[:h, :w]
g = grain(320); gx = np.roll(g, 1, 1) - np.roll(g, -1, 1) + np.roll(g, 1, 0) - np.roll(g, -1, 0)
Image.fromarray(np.clip(247 + gx * 1.5, 0, 255).astype(np.uint8)).convert("RGB").save(f"{IMG}/paper.webp", quality=72, method=6)
m = Image.open(f"{H}/motif.png").convert("L"); hgt = np.asarray(m.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255; big = np.asarray(m.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255; plate = np.asarray(m.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255
z = hgt * 3.4 + big * 9 + plate * 5 + tile(g, *hgt.shape) * .05
dx, dy = np.gradient(z)[1], np.gradient(z)[0]
base = np.array([247, 244, 239], np.float32)
for n, (lx, ly) in dict(a=(-.8, -.6), b=(.8, -.6)).items():
    n1 = 1 / np.sqrt(1 + dx * dx + dy * dy); d = (-dx * lx - dy * ly) * n1 * .62 + n1 * 1.0 - 1
    k = np.where(d > 0, d * .55, d * .42)[..., None]; out = np.where(k > 0, base + (255 - base) * np.clip(k * 3.2, 0, 1), base * (1 + k) + np.array([4, 0, -3]) * np.clip(-k * 3, 0, 1))
    # fade to plain card on every edge so the image has no border
    H_, W_ = z.shape; ex = np.minimum(np.arange(W_), np.arange(W_)[::-1])[None] / 60; ey = np.minimum(np.arange(H_), np.arange(H_)[::-1])[:, None] / 60; f = np.clip(np.minimum(ex, ey), 0, 1)[..., None]
    Image.fromarray(np.clip(base * (1 - f) + out * f, 0, 255).astype(np.uint8)).save(f"{IMG}/emboss-{n}.webp", quality=84, method=6)
