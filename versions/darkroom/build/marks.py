"""Grease-pencil marks, drawn as real strokes: every mark is an outline whose width swells and thins,
revealed along its centre line. The waxy grain comes from img/wax.webp (python3 build/marks.py makes it)."""
import math, os, random

def _smooth(rnd, n, lo, hi):
    """n+1 smoothly varying values"""
    k = max(3, n // 7); pts = [rnd.uniform(lo, hi) for _ in range(k + 3)]; out = []
    for i in range(n + 1):
        t = i / n * k; a = int(t); f = t - a; f = f * f * (3 - 2 * f); out.append(pts[a] * (1 - f) + pts[a + 1] * f)
    return out

def stroke(points, width, rnd):
    """(outline path, centre path) for a list of points"""
    n = len(points) - 1; w = _smooth(rnd, n, .62, 1.18); L, R = [], []
    for i, (x, y) in enumerate(points):
        a = points[max(0, i - 1)]; b = points[min(n, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1
        t = i / n; taper = min(1, .35 + t * 9) * min(1, .22 + (1 - t) * 7); k = width / 2 * w[i] * taper
        j = rnd.uniform(-.05, .05) * width
        L.append((x - dy / m * (k + j), y + dx / m * (k + j))); R.append((x + dy / m * k, y - dx / m * k))
    f = lambda p: f"{p[0]:.1f} {p[1]:.1f}".replace(".0 ", " ")
    q = lambda ps: "".join(f"Q{f(ps[i])} {f(((ps[i][0]+ps[i+1][0])/2, (ps[i][1]+ps[i+1][1])/2))}" for i in range(1, len(ps) - 1)) + "L" + f(ps[-1])
    out = "M" + f(L[0]) + q(L) + "L" + f(R[-1]) + q(R[::-1]) + "Z"
    return out, "M" + f(points[0]) + q(points)

def ring(w, h, seed, turns=1.13):
    r = random.Random(seed); n = 46; wob = _smooth(r, n, -.035, .035); a0 = r.uniform(-2.5, -1.9); pts = []
    for i in range(n + 1):
        t = i / n; a = a0 + t * turns * 2 * math.pi; g = 1 + wob[i] - .045 + .075 * t
        pts.append((w / 2 + math.cos(a) * w / 2 * .93 * g, h / 2 + math.sin(a) * h / 2 * .93 * g))
    return [pts]
def tick(w, h, seed):
    r = random.Random(seed); P = [(0.05, .56), (.16, .70), (.30, .95), (.42, .66), (.66, .28), (.97, .03)]; return [_curve(P, w, h, 22, r)]
def line(w, h, seed):
    r = random.Random(seed); P = [(0, .45), (.25, .30), (.5, .42), (.75, .30), (1, .5)]; return [_curve(P, w, h, 26, r)]
def double(w, h, seed):
    r = random.Random(seed); return [_curve([(0, .30), (.3, .18), (.7, .24), (.99, .12)], w, h, 24, r), _curve([(.98, .5), (.6, .62), (.3, .66), (.09, .86)], w, h, 24, r)]
def arrow(w, h, seed):
    r = random.Random(seed); return [_curve([(1, .06), (.72, .06), (.36, .30), (.06, .88)], w, h, 26, r), _curve([(.02, .50), (.03, .74), (.05, .93), (.18, .86), (.33, .80)], w, h, 14, r)]
def box(w, h, seed):
    r = random.Random(seed); return [_curve([(.03, .06), (.05, .5), (.03, .95), (.5, .97), (.96, .94), (.95, .5), (.97, .05), (.5, .03), (.0, .07)], w, h, 60, r)]

def _curve(P, w, h, n, r):
    out = []; k = len(P) - 1; P = [P[0]] + list(P) + [P[-1]]
    for i in range(n + 1):
        t = i / n * k; a = min(k - 1, int(t)); f = t - a; p0, p1, p2, p3 = P[a:a + 4]
        c = lambda j: .5 * (2 * p1[j] + (p2[j] - p0[j]) * f + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * f * f + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * f ** 3)
        out.append((c(0) * w + r.uniform(-.004, .004) * w, c(1) * h + r.uniform(-.004, .004) * h))
    return out

_id = [0]
def mark(kind, w, h, width=7, seed=1, cls="", dur=.7, delay=0):
    """An inline <svg> that draws itself when it (or its parent) gets the class .drawn"""
    strokes = globals()[kind](w, h, seed); body = ""; rnd = random.Random(seed * 7 + 1); pad = width
    for i, pts in enumerate(strokes):
        _id[0] += 1; k = f"gp{_id[0]}"; o, c = stroke(pts, width, rnd)
        body += (f'<mask id="{k}" maskUnits="userSpaceOnUse" x="{-pad}" y="{-pad}" width="{w+2*pad}" height="{h+2*pad}"><path class="gp-m" pathLength="1" d="{c}" stroke-width="{width*1.9:.0f}" style="--d:{delay + i*dur*.7:.2f}s;--t:{dur}s"/></mask>'
                 f'<path mask="url(#{k})" d="{o}"/>')
    return f'<svg class="gp {cls}" viewBox="{-pad} {-pad} {w+2*pad} {h+2*pad}" aria-hidden="true" focusable="false">{body}</svg>'

if __name__ == "__main__":
    import numpy as np
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(4); n = 384
    def noise(s, sx=1, sy=1):
        a = rng.random((n, n)).astype("f4"); F = np.fft.fft2(a); fx = np.fft.fftfreq(n)[None] * sx; fy = np.fft.fftfreq(n)[:, None] * sy
        b = np.fft.ifft2(F * np.exp(-(fx ** 2 + fy ** 2) * (s * 6.3) ** 2 / 2)).real; return (b - b.mean()) / b.std()
    g = noise(1.0) * .8 + noise(2.2) * .7 + noise(9) * .45
    al = np.clip((g + 1.35) * 1.5, 0, 1) * 255
    im = Image.fromarray(np.dstack([np.zeros((n, n, 3), "uint8"), al.astype("uint8")]), "RGBA")
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "wax.webp"), quality=60, alpha_quality=70, method=6)
    al = np.clip((noise(.9) * .7 + noise(3) * .8 + noise(14) * .5 + 2.35) * 1.3, .25, 1) * 255   # stamp ink: worn, but still easy to read
    Image.fromarray(np.dstack([np.zeros((n, n, 3), "uint8"), al.astype("uint8")]), "RGBA").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "ink.webp"), quality=60, alpha_quality=65, method=6)
