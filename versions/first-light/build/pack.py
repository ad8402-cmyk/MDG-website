"""Packs the rendered landscape pieces (src/landscape/trees.py) into the small textures the sky uses.
    python3 build/pack.py <folder with the rendered PNGs>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "land"); os.makedirs(OUT, exist_ok=True)
def spread(rgb, a):
    """Fill the empty space around leaves with their own colour, so edges never pick up a dark fringe."""
    acc = np.zeros_like(rgb); wt = np.zeros(a.shape)
    for r in (2, 8, 40, 200):
        A = Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)); w = np.asarray(A, float) / 255
        C = np.stack([np.asarray(Image.fromarray(np.clip(rgb[..., i] * a, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float) for i in range(3)], -1)
        need = (wt < .02) & (w > .01); acc[need] = C[need] / w[need][:, None]; wt[need] = 1
    return np.where(a[..., None] > .5, rgb, acc)
for n in ("gum", "jacaranda", "bank", "grass"):
    if not os.path.exists(f"{SRC}/{n}-sun.png"): continue
    s = Image.open(f"{SRC}/{n}-sun.png").convert("RGBA"); a = np.asarray(s, float)[..., 3] / 255; rgb = np.asarray(s, float)[..., :3]
    # smooth the render grain inside the foliage a touch, keep the cut-out crisp
    full = Image.fromarray(np.dstack([spread(rgb, a), a * 255]).clip(0, 255).astype("uint8"), "RGBA")
    full.save(f"{OUT}/{n}.webp", quality=58, alpha_quality=70, method=6)
    q = .5 if n in ("gum", "jacaranda") else .55
    full.resize((int(full.width * q), int(full.height * q)), Image.LANCZOS).save(f"{OUT}/{n}-s.webp", quality=58, alpha_quality=70, method=6)
    sky = np.asarray(Image.open(f"{SRC}/{n}-sky.png").convert("RGB"), float)[..., 0]; m = np.asarray(Image.open(f"{SRC}/{n}-mask.png").convert("RGB"), float)
    b = spread(np.dstack([sky, m[..., 1], m[..., 2]]), a); Image.fromarray(b.clip(0, 255).astype("uint8")).resize((full.width // 3, full.height // 3), Image.LANCZOS).save(f"{OUT}/{n}-b.webp", quality=50, method=6)
    print(n, full.size, *(os.path.getsize(f"{OUT}/{n}{x}.webp") // 1024 for x in ("", "-s", "-b")), "KB")
