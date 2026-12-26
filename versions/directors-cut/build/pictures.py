"""Right-sized copies of the owner's photos for this version, plus the plaster and satin surfaces.

Runs from build.py. A picture is only made again when its source is newer, so a normal build takes a second.
Everything here crops and scales whole photographs; nothing in a photo is ever altered.
"""
import os
import numpy as np
from PIL import Image
import mdg

ASSETS = mdg.ASSETS_DIR
OUT = lambda *p: os.path.join(mdg.OUT, "img", *p)


def fill(size, w, h, cx=.5, cy=.5):
    """Crop box in pixels that fills a w x h frame without stretching: the same rule the 3D pictures use."""
    W, H = size; a, b = W / H, w / h
    u, v = (b / a, 1) if a > b else (1, a / b)
    x = min(max(cx - u / 2, 0), 1 - u); y = min(max(cy - v / 2, 0), 1 - v)
    return (x * W, y * H, (x + u) * W, (y + v) * H)


def save(im, path, q=80):
    """Write beside the target, then rename, so nobody ever reads half a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"; im.save(tmp, "WEBP", quality=q, method=6); os.replace(tmp, path)


def fresh(src, dst):
    return os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src)


def make(rel, out, w, h, cx=.5, cy=.5, q=80):
    src = os.path.join(ASSETS, rel); dst = OUT(out)
    if fresh(src, dst): return
    im = Image.open(src).convert("RGB"); save(im.resize((w, h), Image.LANCZOS, box=fill(im.size, w, h, cx, cy)), dst, q)


def fit(rel, out, long_side=None, width=None, q=78):
    """A smaller copy in the photo's own proportions, never enlarged."""
    src = os.path.join(ASSETS, rel); dst = OUT(out)
    if fresh(src, dst): return
    im = Image.open(src).convert("RGB"); k = min(1, (width / im.width) if width else long_side / max(im.size))
    save(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS), dst, q)


def prints():
    """The 14 pictures of the dark gallery and the four portraits over the water."""
    for n in range(1, 15):
        make(f"img/slide-{n}.jpg", f"pic/print-{n:02d}.webp", 720, 960, .5, .4); make(f"img/slide-{n}.jpg", f"pic/print-{n:02d}-s.webp", 432, 576, .5, .4, 76)
    for n, (k, cx) in enumerate((("sarah", .42), ("emily", .52), ("jessica", .5), ("olivia", .62)), 1):
        make(f"img/testimonial-{k}.jpg", f"pic/portrait-{n}.webp", 720, 1124, cx, .5); make(f"img/testimonial-{k}.jpg", f"pic/portrait-{n}-s.webp", 432, 674, cx, .5, 76)


def doors():
    """The three portraits of the hero, one third of the picture each."""
    src = os.path.join(ASSETS, "img/hero-poster.jpg")
    if all(fresh(src, OUT(f"pic/door-{n}.webp")) for n in (1, 2, 3)): return
    im = Image.open(src).convert("RGB"); w, h = im.size
    for n in range(3): save(im.crop((round(w * n / 3) + 3, 0, round(w * (n + 1) / 3) - 3, h)), OUT(f"pic/door-{n + 1}.webp"), 84)


def pages():
    """Pictures the pages show on solid ground."""
    make("img/about-story.jpg", "pic/story.webp", 900, 1200, .5, .5)
    fit("img/quote-collage.jpg", "pic/collage.webp", width=900)
    for k, cx, cy in (("marike", .62, .4), ("alyssa", .55, .5), ("darlene", .5, .4), ("emma", .42, .5)):
        make(f"img/team-{k}.jpg", f"pic/team-{k}.webp", 660, 880, cx, cy, 82)
    make("img/service-events.jpg", "pic/events.webp", 720, 1120, .5, .4); make("img/service-hair-2.jpg", "pic/hair-2.webp", 720, 1120, .55, .4)
    for num, out, w, h, cx, cy in (("079", "price-bridal", 1200, 800, .5, .5), ("073", "price-formals", 900, 1200, .5, .3), ("139", "price-travel", 900, 1200, .5, .5)):
        make(mdg.photo(num)["file"], f"pic/{out}.webp", w, h, cx, cy)


def portfolio(big):
    """Every portfolio photo at grid size; `big` names the ones that also hang at double size."""
    for p in mdg.PORTFOLIO + mdg.PHOTOGRAPHY:
        k = name(p); fit(p["file"], f"pf/{k}.webp", long_side=720, q=74)
        if k in big: fit(p["file"], f"pf/{k}-l.webp", long_side=1360, q=76)


def name(p):
    return os.path.splitext(os.path.basename(p["file"]))[0]


def noise(h, w, lo, hi, seed):
    """Tiling noise with detail between lo and hi waves per tile, mean 0, spread 1."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.normal(size=(h, w)))
    y = np.fft.fftfreq(h)[:, None] * h; x = np.fft.fftfreq(w)[None] * w; d = np.hypot(y, x)
    f *= np.exp(-(d / hi) ** 2) * (1 - np.exp(-(d / lo) ** 2)) / np.maximum(d, 1) ** .55
    n = np.fft.ifft2(f).real; return (n - n.mean()) / n.std()


def surfaces():
    """Plaster (a quiet tile that is multiplied over any wall colour) and the satin of the strip."""
    p = OUT("plaster.webp")
    if not os.path.exists(p):   # trowel marks and grain, 360 px a tile
        g = noise(360, 360, 3, 30, 7) * .8 + noise(360, 360, 40, 150, 8) * 1.7; im = Image.fromarray(np.uint8(np.clip(248 + g, 236, 255))).convert("RGB")
        im.save(p + ".part", "WEBP", quality=86, method=6); os.replace(p + ".part", p)
    if os.path.exists(OUT("satin.webp")): return
    W, H = 1600, 220; x = np.linspace(0, 2 * np.pi, W, endpoint=False)[None]; y = np.linspace(0, 1, H)[:, None]; r = np.random.default_rng(11)
    h = np.zeros((H, W)); s = np.zeros((H, W))
    for k, a in ((2, .8), (3, .9), (5, 1.), (8, .62), (13, .3), (21, .12)):   # folds hang down the ribbon, leaning a little, and close up on themselves
        ph, lean, bend = r.uniform(0, 6.28), r.uniform(-1.2, 1.2), r.uniform(-.9, .9); t = k * x + ph + lean * y * 2 + bend * np.sin(3.1 * y + ph)
        h += a * np.sin(t) / k ** .5; s += a * np.cos(t) * k ** .5
    s /= np.abs(s).max(); n = noise(H, W, 40, 300, 3) * .012
    lit = np.clip(.62 + .46 * s + n, 0, 1)[..., None]; gl = (np.exp(-((s - .52) / .16) ** 2) * .55 + np.exp(-((s + .1) / .07) ** 2) * .16)[..., None]
    deep, base, top = (np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float) for c in ("dd9a8f", "f9b8ad", "ffe3dc"))
    col = np.where(lit < .6, deep + (base - deep) * (lit / .6), base + (top - base) * .35 * ((lit - .6) / .4)); col = col + (top - col) * gl
    save(Image.fromarray(np.uint8(np.clip(col, 0, 255))), OUT("satin.webp"), 72)
    a = np.clip(gl[..., 0] * 1.1, 0, 1) * np.sin(np.pi * np.clip(y * 1.0, 0, 1)) ** .4; sh = np.dstack([np.full((H, W, 3), 255.), a * 210]); im = Image.fromarray(np.uint8(sh), "RGBA").resize((800, 110), Image.LANCZOS)
    im.save(OUT("satin-light.webp.part"), "WEBP", quality=50, alpha_quality=60, method=6); os.replace(OUT("satin-light.webp.part"), OUT("satin-light.webp"))


def run(big=()):
    surfaces(); doors(); prints(); pages(); portfolio(set(big))
