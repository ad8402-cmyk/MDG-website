#!/usr/bin/env python3
"""Paints the makeup itself: smears, pressed pans, tins and cream, as grey reliefs with transparency.

Every surface is a height map, lit from the upper left with marched shadows, occlusion and (for gloss and cream) reflected
softboxes. The result is stored as one grey picture: 50% grey means "the colour itself", darker is shade, lighter is shine.
In CSS the picture sits over any colour with  background-blend-mode: hard-light  and is its own mask, so one file makes a
smear in all nine shades.      python3 build/relief.py [name ...]
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")
FONT = os.path.join(OUT, "..", "fonts", "darker-grotesque-latin-wght-normal.woff2")
f32 = np.float32

# ------------------------------------------------------------ noise and filters
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def vnoise(h, w, sy, sx, rng):
    """value noise with cells sy by sx pixels"""
    gh, gw = int(h / sy) + 3, int(w / sx) + 3; g = rng.random((gh, gw)).astype(f32)
    y, x = np.arange(h) / sy, np.arange(w) / sx; yi, xi = y.astype(int), x.astype(int); fy, fx = y - yi, x - xi
    fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
    a = g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx; b = g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx
    return (a * (1 - fy) + b * fy).astype(f32)
def fbm(h, w, sy, sx, rng, n=5, k=.5):
    s = np.zeros((h, w), f32); a = 1; t = 0
    for i in range(n):
        s += a * vnoise(h, w, max(sy / 2 ** i, 1), max(sx / 2 ** i, 1), rng); t += a; a *= k
    return s / t
def blur(a, r):
    if r < .3: return a
    p = int(r * 3) + 1; b = np.pad(a, p, mode="edge").astype(f32)
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    o = np.fft.irfft2(np.fft.rfft2(b) * np.exp(-2 * (math.pi * r) ** 2 * (fx * fx + fy * fy)), s=b.shape)
    return o[p:-p, p:-p].astype(f32)
def shift(a, dy, dx):
    """bilinear shift, edges held"""
    h, w = a.shape; y, x = np.clip(np.arange(h) + dy, 0, h - 1.001), np.clip(np.arange(w) + dx, 0, w - 1.001)
    yi, xi = y.astype(int), x.astype(int); fy, fx = (y - yi)[:, None].astype(f32), (x - xi)[None].astype(f32)
    A = a[yi]; B = a[np.minimum(yi + 1, h - 1)]; C = A * (1 - fy) + B * fy
    return C[:, xi] * (1 - fx) + C[:, np.minimum(xi + 1, w - 1)] * fx
def crumbs(h, w, n, r0, r1, rng, power=2.5, where=None):
    """a field of broken lumps, tallest wins"""
    H = np.zeros((h, w), f32)
    for _ in range(n):
        r = r0 + (r1 - r0) * rng.random() ** power; cy, cx = rng.random() * h, rng.random() * w
        if where is not None and where[int(cy), int(cx)] < rng.random(): continue
        R = int(r) + 2; y0, y1, x0, x1 = max(int(cy) - R, 0), min(int(cy) + R, h), max(int(cx) - R, 0), min(int(cx) + R, w)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(f32); yy -= cy; xx -= cx
        t = rng.random() * 6.28; z = r * (.4 + .5 * rng.random()) + (xx * math.cos(t) + yy * math.sin(t)) * .4 * rng.random()
        for k in range(7):
            a = t + k * .9 + (rng.random() - .5) * .8; z = np.minimum(z, (r * (.6 + .4 * rng.random()) - xx * math.cos(a) - yy * math.sin(a)) * (.7 + 1.7 * rng.random()))
        H[y0:y1, x0:x1] = np.maximum(H[y0:y1, x0:x1], z)
    return H

# ------------------------------------------------------------ light
def light(H, el=34, az=215, spec=.0, rough=.35, gloss=0., glint=None, soft=26, amb=.42, ao=1., reach=46, flat=.5):
    """height (pixels) -> grey picture in which `flat` is an untouched level surface"""
    gy, gx = np.gradient(H); N = np.stack([-gx, -gy, np.ones_like(H)]); N /= np.sqrt((N * N).sum(0))
    a, e = math.radians(az), math.radians(el); L = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)], f32)
    d = np.clip(np.tensordot(L, N, 1), 0, None) / L[2]
    occ = np.zeros_like(H); t = math.tan(e); s = 1.
    while s < reach:
        occ = np.maximum(occ, (shift(H, L[1] / math.cos(e) * s, L[0] / math.cos(e) * s) - H - s * t) / (1.2 + s * .12)); s *= 1.32
    sh = 1 - smooth(0, 1, occ)
    A = np.zeros_like(H)
    for r in (2.5, 8, soft): A += np.clip((blur(H, r) - H) / r, 0, 1)
    A = 1 - np.clip(A * .62 * ao, 0, .8)
    dif = (amb * (.6 + .4 * N[2]) * A + (1 - amb) * d * (.12 + .88 * sh)) * (.6 + .4 * A)
    g = flat * np.where(dif > 1, 1 + (dif - 1) * .8, dif)
    hv = L + np.array([0, 0, 1], f32); hv /= np.linalg.norm(hv); nh = np.clip(np.tensordot(hv, N, 1), 0, 1)
    if spec: g += spec * nh ** (2 / rough ** 2) * sh
    if gloss:  # reflections of two long softboxes and a window
        rx, ry, rz = 2 * N[2] * N[0], 2 * N[2] * N[1], 2 * N[2] ** 2 - 1
        box = lambda u, v, cu, cv, hu, hv_, k: smooth(hu + k, hu - k, np.abs(u - cu)) * smooth(hv_ + k, hv_ - k, np.abs(v - cv)) * (rz > -.2)
        g += gloss * (.95 * box(rx, ry, -.42, -.55, .55, .13, .05) + .55 * box(rx, ry, .5, -.2, .1, .5, .06) + .22 * box(rx, ry, .1, .62, .7, .12, .1) + .10 * (1 - N[2]) ** 1.5 * 3)
    if glint is not None: g += glint * (.25 + .75 * sh)
    return np.clip(g, 0, 1)
def mica(h, w, dens, rng, size=1.):
    r = rng.random((h, w)); m = np.where(r > 1 - dens, rng.random((h, w)) ** 2.2, 0).astype(f32)
    return np.clip(blur(m, .55 * size) * 2.4 + m * .5, 0, 1)
def save(name, G, A, w=None, q=72):
    im = Image.merge("LA", [Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)) for x in (G, A)]).convert("RGBA")
    if w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(OUT, name + ".webp"); im.save(p, quality=q, alpha_quality=80, method=6); print(name, im.size, os.path.getsize(p) // 1024, "KB")

# ------------------------------------------------------------ smears
def smear(kind, w, h, seed, tail=.25, ragged=1.):
    """One swipe from left to right: a blob where it was pressed down, ridges at the sides, streaks where it runs dry."""
    rng = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(f32); u = x / w; c = h / 2
    mid = c + (vnoise(1, w, 1, w / 2.2, rng)[0] - .5) * h * .10
    half = h * (.40 + .035 * (vnoise(1, w, 1, w / 5, rng)[0] - .5) * 2 + .012 * (vnoise(1, w, 1, 38, rng)[0] - .5) * ragged)
    v = (y - mid) / half                                                       # -1 .. 1 across the stroke
    top = 1 + .05 * (vnoise(1, w, 1, 60, rng)[0] - .5) * ragged; bot = 1 + .05 * (vnoise(1, w, 1, 47, rng)[0] - .5) * ragged
    v = np.where(v < 0, v / top, v / bot)
    # rounded, pressed start and torn finish
    x0 = h * .42; e0 = np.sqrt(np.clip(1 - np.clip((x0 - x) / (x0 * .93), 0, 1) ** 2, 0, 1))
    streak = fbm(h, w, h / 9, w / 1.6, rng, 6, .62); streak = (streak - streak.min()) / (streak.max() - streak.min())
    fine = fbm(h, w, 5, w / 3, rng, 3, .6)
    finish = 1 - tail + tail * (streak * .75 + fine * .45) - .16 * np.abs(v) ** 2
    d = np.minimum((e0 - np.abs(v)) * half, (finish - u) * w * .55)            # distance in from the edge, in pixels
    grain = fbm(h, w, 7, 7, rng, 3)
    if kind == "gloss":
        d = np.minimum((e0 - np.abs(v)) * half, (1 - tail * .55 + .05 * (vnoise(h, 1, h / 3.4, 1, rng) - .5) - .22 * v * v * tail * 2 - u) * w * .5); d = blur(d, 5)
        H = 30 * np.sqrt(np.clip(1 - np.clip(1 - d / 52, 0, 1) ** 2, 0, 1)); H += 9 * smooth(0, 70, d) * (streak - .5) * 2 * .8 + 5 * fbm(h, w, 60, 240, rng, 3)
        H = blur(H, 4)
        for _ in range(26):                                                    # trapped bubbles
            by, bx, r = rng.random() * h, rng.random() * w * .8, 2.5 + 6 * rng.random() ** 2; q = ((y - by) ** 2 + (x - bx) ** 2) / r ** 2; H += np.where(d > 26, 2.2 * np.exp(-((np.sqrt(q) - 1) / .28) ** 2) - 1.2 * np.exp(-q * 3), 0)
        return light(H, el=40, spec=.10, rough=.3, gloss=.62, amb=.5, reach=60), smooth(-.5, 1.5, d)
    if kind == "cream":
        ridge = 15 * np.exp(-((d - 15) / 11) ** 2) + 8 * np.exp(-((d - 44) / 9) ** 2) * (streak > .4)
        H = 13 * smooth(0, 20, d) + ridge * (.7 + .6 * vnoise(h, w, 40, 160, rng)) + 34 * (blur(streak, 1.6) - .5) * smooth(10, 60, d) + 5 * (blur(fine, 1.2) - .5)
        H += 24 * np.exp(-(((x - h * .5) / (h * .30)) ** 2 + ((y - c) / (h * .27)) ** 2) ** 2) * (np.sin(np.hypot(x - h * .5, (y - c)) / h * 34) * .22 + .4)
        H = blur(H * smooth(-1, 14, d), 1.1); return light(H, el=36, spec=.16, rough=.42, gloss=.17, amb=.44, reach=60), smooth(-.5, 1.5, d)
    if kind == "stroke":                                                       # soft lipstick laid on thickly: broad rolls, few streaks
        broad = fbm(h, w, h / 5, w / 1.2, rng, 3, .5); broad = (broad - broad.min()) / (broad.max() - broad.min())
        H = 14 * smooth(0, 24, d) + (17 * np.exp(-((d - 19) / 14) ** 2) + 7 * np.exp(-((d - 58) / 13) ** 2)) * (.6 + .7 * vnoise(h, w, 50, 230, rng)) + (40 * (blur(broad, 7) - .5) + 13 * (blur(streak, 3.2) - .5)) * smooth(10, 70, d) + 3 * fbm(h, w, 90, 300, rng, 2)
        H = blur(H * smooth(-1, 14, d), 1.8); return light(H, el=38, spec=.13, rough=.36, gloss=.15, amb=.46, reach=70, ao=.8), smooth(-.5, 1.5, d)
    if kind == "matte":
        H = 7 * smooth(0, 12, d) + 7 * np.exp(-((d - 8) / 6) ** 2) + 17 * (streak - .5) + 5 * (fine - .5) + 1.8 * grain
        n = fbm(h, w, 6, 120, rng, 4, .7); dry = smooth(.50, .60, n * .62 + .62 * smooth(.45, 1.02, u + .10 * v * v)); a = smooth(-.5, 1.5, d) * (1 - dry)
        return light(H * (1 - .8 * dry), el=36, spec=.03, rough=.6, amb=.46), a
    if kind == "shimmer":
        cover = smooth(-6, 16, d + 14 * (grain - .5)) * smooth(-.15, .32, 1 - u * .95 - .45 * (1 - fbm(h, w, 5, 46, rng, 4, .7)) + .22)
        H = 4 * smooth(0, 10, d) + 11 * (streak - .5) + 4 * fbm(h, w, 3, 14, rng, 2) + 2.2 * rng.random((h, w)).astype(f32)
        G = light(H, el=33, spec=.17, rough=.5, amb=.40, glint=mica(h, w, .06, rng) * .75 + mica(h, w, .004, rng, 2.2) * 1.1)
        a = np.clip(cover * 1.25 - .45 * rng.random((h, w)) * (cover < .8), 0, 1); return G + .03, a
    if kind == "powder":
        cover = smooth(-10, 34, d + 34 * (grain - .5)) * (1 - .55 * smooth(.35, .95, u) * smooth(.35, .6, fbm(h, w, 7, 60, rng, 4, .7)))
        C = crumbs(h, w, int(w * h / 26), 1.2, 7, rng, 3, cover ** 1.6); C2 = crumbs(h, w, int(w * h / 5200), 8, 26, rng, 2, smooth(.55, .1, u) * cover * .9)
        rim = crumbs(h, w, int(w * h / 90), 1, 5, rng, 3, smooth(-44, 0, d) * smooth(26, 0, d) * .55)
        bed = smooth(.35, .6, cover); H = bed * (5 + 8 * (streak - .5)) + np.maximum(np.maximum(C, C2 + 1.2 * grain), rim)
        a = np.clip(np.maximum(bed, smooth(.0, .6, np.maximum(C, np.maximum(C2, rim)))), 0, 1)
        return light(H, el=33, spec=.03, rough=.6, amb=.40, glint=mica(h, w, .012, rng) * .35), a
SMEARS = dict(cream=(1800, 520, 11, .20), gloss=(1800, 520, 12, .16), matte=(1800, 520, 23, .16), shimmer=(1800, 520, 14, .2), powder=(1800, 520, 15, .16))
def do_smear(k):
    w, h, s, t = SMEARS[k]; G, A = smear(k, w, h, s, t); save("smear-" + k, G, A, w={"shimmer": 1300, "powder": 1500}.get(k), q={"shimmer": 42, "matte": 55}.get(k, 60))
def do_stroke():
    """the long lipstick stroke used for the wipes between colours; three of them, all solid through the middle"""
    for i, s in enumerate((31, 47, 58)):
        w, h = 2400, 560; rng = np.random.default_rng(s); G, A = smear("stroke", w, h, s, .13, 1.4); save(f"stroke-{i + 1}", G, A, w=2000, q=60)

# ------------------------------------------------------------ pans
def emboss(size, kind, rng):
    im = Image.new("L", (size, size), 0); d = ImageDraw.Draw(im); c = size / 2; y, x = np.mgrid[0:size, 0:size].astype(f32); X, Y = (x - c) / c, (y - c) / c; r = np.hypot(X, Y); a = np.arctan2(Y, X)
    if kind == "mark":
        f = ImageFont.truetype(FONT, int(size * .33)); f.set_variation_by_axes([900]); d.text((c, c * .93), "MDG", font=f, fill=255, anchor="mm"); m = np.asarray(im, f32) / 255
        rays = (.5 + .5 * np.cos(a * 60)) * smooth(.66, .72, r) * smooth(.93, .88, r); return np.maximum(blur(m, 1.4), rays * .8)
    if kind == "petal":
        o = np.zeros((size, size), f32)
        for n, R, p in ((16, .86, 1.), (16, .60, .5), (8, .34, 0.)):
            t = np.abs(((a / (2 * math.pi) * n + p * .5) % 1) - .5) * 2; edge = R * (1 - .30 * t ** 2.2); q = smooth(edge + .012, edge - .012, r); o = np.where(q > .02, q * (.45 + .55 * (r / R) ** 1.4 - .35 * smooth(.14, 0, t) * (r > .1)), o)
        return o
    if kind == "weave":
        u, v = (X + Y) * 9, (X - Y) * 9; s = (np.floor(u) + np.floor(v)) % 2; fu, fv = u % 1, v % 1
        return np.where(s > 0, np.sin(fu * math.pi) ** .6 * (.6 + .4 * np.sin(fv * math.pi * 3) ** 2), np.sin(fv * math.pi) ** .6 * (.6 + .4 * np.sin(fu * math.pi * 3) ** 2)) * smooth(.95, .9, r) * .55
def pan(size, kind, wear, seed, square=False):
    """pressed powder in its tin, seen from above. wear 0..3: fresh, dipped into, well used, through to the metal"""
    rng = np.random.default_rng(seed); s = size; c = s / 2; y, x = np.mgrid[0:s, 0:s].astype(f32); X, Y = (x - c) / c, (y - c) / c
    if square: q = np.maximum(np.abs(X), np.abs(Y)); k = .10; qx, qy = np.clip(np.abs(X) - (.985 - k), 0, None), np.clip(np.abs(Y) - (.985 - k), 0, None); r = np.where((qx > 0) & (qy > 0), .985 - k + np.hypot(qx, qy), q)
    else: r = np.hypot(X, Y)
    edge = (.985 - r) * c; E = emboss(s, kind, rng) if kind else 0
    H = 6 * smooth(0, 16, edge) + (E * 7 if kind else 0) + 1.5 * fbm(s, s, 5, 5, rng, 3) + .8 * rng.random((s, s)).astype(f32) + 3 * fbm(s, s, 90, 90, rng, 3)
    metal = np.zeros((s, s), f32)
    if wear:
        for j in range(wear * 3):                                              # finger marks: shallow swept troughs
            t = -.5 + rng.random() * 1.1; ox, oy = (rng.random(2) - .5) * (.5 + .1 * wear); U = (X - ox) * math.cos(t) + (Y - oy) * math.sin(t); W = -(X - ox) * math.sin(t) + (Y - oy) * math.cos(t)
            g = np.exp(-(U / .52) ** 4 - (W / .19) ** 4); lines = (vnoise(s, s, s, s, rng) * 0 + np.interp(W, np.linspace(-1.5, 1.5, 420), rng.random(420)).astype(f32))
            H = H * (1 - g * .86) + g * (H.mean() * .3 - 2 - 3.4 * wear + 2.6 * lines) + 5 * np.exp(-((np.abs(W) - .21) / .035) ** 2 - (U / .5) ** 4)
        if wear == 3:
            m = smooth(.42, .2, np.hypot(X * 1.05 - .06, Y * 1.4 + .02) + .16 * (fbm(s, s, 34, 34, rng, 4) - .5)); H = H * (1 - m) - 16 * m; metal = m
        C = crumbs(s, s, 420 * wear, 1.2, 7, rng, 3, smooth(1, .9, r) * .8); H = np.maximum(H, H + C)
    G = light(H, el=30, spec=.03, rough=.6, amb=.38, glint=mica(s, s, .02, rng) * .30, reach=70); A = smooth(0, 2, edge)
    # the wall of the tin throws a shadow over the powder on the lit side
    wall = np.clip((shift(-edge, -.7 * 14, -.7 * 14) + 13) / 13, 0, 1); G *= 1 - .5 * smooth(0, 1, wall)
    if wear == 3: b = .70 + .10 * (vnoise(s, s, 2, 160, rng) - .5) + .12 * X - .08 * Y; G = G * (1 - metal) + metal * b
    return G, A
def tin(size, square=False):
    """the steel rim, neutral, with a hole in the middle for the powder"""
    s = size; c = s / 2; y, x = np.mgrid[0:s, 0:s].astype(f32); X, Y = (x - c) / c, (y - c) / c
    if square: k = .13; qx, qy = np.clip(np.abs(X) - (.99 - k), 0, None), np.clip(np.abs(Y) - (.99 - k), 0, None); r = np.where((qx > 0) & (qy > 0), .99 - k + np.hypot(qx, qy), np.maximum(np.abs(X), np.abs(Y)))
    else: r = np.hypot(X, Y)
    w = .055; t = (r - (.99 - w)) / w; H = np.sqrt(np.clip(1 - (t * 2 - 1) ** 2, 0, 1)); a = np.arctan2(Y, X)
    n = (t * 2 - 1); l = -(np.cos(a + math.radians(-215) + math.pi) * n) * -1
    g = .50 + .36 * l + .30 * np.exp(-((n * .8 + .25 * np.cos(a - math.radians(225))) / .16) ** 2) * (.55 + .45 * np.cos(a * 2 + .6)); g -= .2 * (np.abs(n) > .82)
    return np.clip(g, .06, 1), smooth(-.04, .06, t) * smooth(1.02, .92, t)
def do_pans():
    kinds = ["petal", "mark", "weave"]
    for i, k in enumerate(kinds): G, A = pan(420, k, 0, 70 + i); save(f"pan-{k}", G, A, w=280, q=70)
    for w in (1, 2, 3): G, A = pan(420, "petal" if w < 3 else "mark", w, 80 + w); save(f"pan-used-{w}", G, A, w=280, q=70)
    G, A = tin(420); save("tin", G, A, w=280, q=80)
def do_slabs():
    """large pans for the price palette: plain pressed powder with a faint border, four states of wear"""
    for w in range(4):
        s = 760; G, A = slab(s, int(s * .72), w, 90 + w); save(f"slab-{w}", G, A, w=600, q=50)
def slab(w, h, wear, seed):
    rng = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(f32); e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    H = 7 * smooth(0, 14, e) - 3.4 * np.exp(-((e - 24) / 3.) ** 2) + 1.4 * fbm(h, w, 5, 5, rng, 3) + .7 * rng.random((h, w)).astype(f32) + 4 * fbm(h, w, 130, 130, rng, 3)
    for j in range(wear * 2):
        ox, oy, t = w * (.62 + .3 * rng.random()), h * (.16 + .26 * rng.random()), -.35 + .5 * rng.random(); U = ((x - ox) * math.cos(t) + (y - oy) * math.sin(t)) / (w * .24); W = (-(x - ox) * math.sin(t) + (y - oy) * math.cos(t)) / (h * .13)
        g = np.exp(-U ** 4 - W ** 4); H = H * (1 - g * .8) + g * (-3 - 2.6 * wear + 2.6 * np.interp(W, np.linspace(-4, 4, 520), rng.random(520)).astype(f32)) + 5 * np.exp(-((np.abs(W) - 1.12) / .16) ** 2 - U ** 4)
    if wear: H += crumbs(h, w, 260 * wear, 1.2, 7, rng, 3, (y < h * .7) * .9)
    G = light(H, el=31, spec=.03, rough=.6, amb=.42, glint=mica(h, w, .014, rng) * .28, reach=60)
    wall = np.clip(1 - np.minimum(x, y) / 16, 0, 1); G *= 1 - .45 * wall; return G, np.ones_like(G)
def do_cream():
    """a full compact of cream: a slow spiral smoothed by a spatula, level in the middle where the form sits"""
    w, h = 1050, 1350; rng = np.random.default_rng(5); y, x = np.mgrid[0:h, 0:w].astype(f32)
    X, Y = (x - w * .5) / (w * .5), (y - h * .5) / (h * .5); r = (np.abs(X) ** 3.2 + np.abs(Y) ** 3.2) ** (1 / 3.2); r = (np.abs(X) ** 5 + np.abs(Y) ** 5) ** .2; a = np.arctan2(Y, X); wob = fbm(h, w, 420, 420, rng, 2)
    turn = r * 7 + a / (2 * math.pi) + wob * .9; q = turn % 1; ridge = np.where(q < .82, (q / .82) ** 2.2, (1 - q) / .18)     # each turn of the spatula leaves a lip
    keep = smooth(.76, 1.0, r + .10 * (wob - .5)); H = keep * 24 * ridge + 30 * wob + 1.5 * blur(vnoise(h, w, 60, 60, rng), 14)
    save("cream", light(blur(H, 3.2), el=40, spec=.10, rough=.42, gloss=.08, amb=.56, reach=70), np.ones((h, w), f32), q=64)
def do_dust():
    """fallback for screens without the live powder: a drift for the lower left of the hero photograph"""
    w, h = 1300, 1000; rng = np.random.default_rng(21); y, x = np.mgrid[0:h, 0:w].astype(f32); n = fbm(h, w, 190, 190, rng, 5); u, v = x / w, y / h
    t = 1.5 * np.exp(-(np.abs(u - .10 + (n - .5) * .5) / .13) ** 2) + 1.6 * smooth(.55, 1.15, v + .3 * (1 - u) + (n - .5) * 1.1) * smooth(1.25, .6, u * .6 + .2)
    cover = np.clip(t * (.6 + .8 * fbm(h, w, 40, 40, rng, 4)), 0, 1) * smooth(0, .03, u + .02)
    C = np.maximum(crumbs(h, w, 30000, 1.2, 6, rng, 3, cover), crumbs(h, w, 420, 7, 22, rng, 2, cover ** 2)); bed = smooth(.5, .68, cover + .2 * (rng.random((h, w)) - .5))
    H = bed * 4 + C + 1.3 * fbm(h, w, 4, 4, rng, 3) * bed + cover ** 2 * 14
    save("drift", light(H, el=32, spec=.03, rough=.6, amb=.38, glint=mica(h, w, .01, rng) * .4), np.clip(np.maximum(bed, smooth(0, .6, C)), 0, 1), w=1000, q=50)

JOBS = {**{"smear-" + k: (lambda k=k: do_smear(k)) for k in SMEARS}, "strokes": do_stroke, "pans": do_pans, "slabs": do_slabs, "cream": do_cream, "drift": do_dust}
if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS: JOBS[n]()
