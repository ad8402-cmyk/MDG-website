"""Builds the hero scene: the studio wall of make-up-hair-011 is continued to the left and above, so the portrait
can stand in a very wide white room. The photograph itself is only toned as a whole. Also writes the silhouette
mask the veil uses to fall behind the shoulders.   python3 build/scene.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IMG = os.path.join(H, "img")
src = Image.open(os.path.join(H, "../../assets/gallery/make-up-hair-011.jpg")).convert("RGB")
P = np.asarray(src).astype(np.float32); h, w, _ = P.shape
L, T = 1720, 760                                    # wall added left and above, in photo pixels
def smooth(a, r):
    k = np.exp(-np.linspace(-2.4, 2.4, 2 * r + 1) ** 2); k /= k.sum()
    return np.stack([np.convolve(np.pad(a[:, c], r, mode="edge"), k, "valid") for c in range(3)], 1)
left = smooth(P[:, 0:14].mean(1), 60)               # wall colour down the left edge
top = P[0:6].mean(0); top[600:890] = np.linspace(1, 0, 290)[:, None] * top[596] + np.linspace(0, 1, 290)[:, None] * top[892]
top = smooth(top, 40)
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
out = np.zeros((h + T, w + L, 3), np.float32)
far = np.array([214, 213.5, 211.], np.float32)
yy = np.arange(h)[:, None, None]; xx = np.arange(L)[None, ::-1, None].astype(np.float32)
k = ss(xx / 1300)
out[T:, :L] = left[:, None, :] * (1 - k) + (far - 10 * ss(yy / h)) * k
out[T:, L:] = P
row = np.concatenate([out[T, :L], top]); up = np.arange(T)[::-1, None, None].astype(np.float32); k = ss(up / 760)
out[:T] = row[None] * (1 - k) + (far + 2) * k
# gentle seam blend inside the photo's first pixels
rng = np.random.default_rng(4); g = rng.normal(0, 1.1, out.shape[:2])[..., None]
gm = np.ones(out.shape[:2] + (1,)); gm[T:, L:] = 0
out += g * gm
x = np.clip(out / 255, 0, 1)
y = 1 - (1 - x) ** 1.32                             # lift the room towards white
y = y * 0.86 + 0.14 * (y * y * (3 - 2 * y))
y = y * np.array([1.010, 1.001, .990])
scene = Image.fromarray((np.clip(y, 0, 1) * 255 + .5).astype(np.uint8))
# silhouette
mx, mn = P.max(2), P.min(2)
wall = ((mx - mn) < 13) & (mn > 150)
m = Image.fromarray((wall * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
for s in [(2, 2), (1096, 2), (1096, 600), (2, 900), (2, 1300)]:
    if m.getpixel(s) == 255: ImageDraw.floodfill(m, s, 128)
body = np.asarray(m) != 128
body[1040:, :60] = False; body[1500:, :50] = False
body = Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(2.2))
M = Image.new("L", (w + L, h + T), 0); M.paste(body, (L, T))
def save(im, name, box, size, q=82):
    c = im.crop(box).resize(size, Image.LANCZOS)
    if name.endswith("mask"): c.save(f"{IMG}/{name}.png", optimize=True); return
    c.save(f"{IMG}/{name}.webp", quality=92, method=6); c.save(f"{IMG}/{name}.jpg", quality=q, optimize=True, progressive=True)
# scene boxes in photo pixels: (x0,y0)-(x1,y1)
def box(x0, y0, x1, y1): return (x0 + L, y0 + T, x1 + L, y1 + T)
save(scene, "scene-wide", box(-1701, -260, 1099, 1500), (2100, 1320))
save(scene, "scene-tall", box(-501, -760, 1099, 1800), (1100, 1760))
save(M, "scene-mask", box(-60, -260, 1099, 1800), (290, 515))
