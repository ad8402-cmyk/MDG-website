"""Shadow of a frangipani bough on the plaster: set/leaves.webp (sharper) and set/leaves2.webp (higher up, softer).

    python3 objects_leaves.py <folder for the files> [preview.png]

Works in the plane square to the sun, the way the page projects the mask: right = along the wall, up = up the light, and a third
axis towards the sun. Leaves are real curved blades set round the twig ends; each one casts its own shadow, blurred by its height
above the wall exactly as the sun's disc does it, and lets a little light through. 1 = sun, 0 = shade, all four edges end at 1."""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw
DOWN = np.array((0., -.857, -.515))                      # the pull of the earth in this frame
PX, SS = 1024, 2
TAU = 2 * math.pi
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)

class Bough:
    def __init__(s, seed, size, height): s.r, s.size, s.h, s.leaves, s.wood = random.Random(seed), size, height, [], []
    def leaf(s, p, d, up, L):
        """One blade from its stalk p along d; up = the side that faces the sky. Long oval, widest past the middle, short pointed tip, a shallow gutter along the midrib."""
        r = s.r; k = 22; d, up = unit(d), unit(up); W = L * r.uniform(.125, .165); droop = r.uniform(.5, 1.5); bend = r.uniform(-.55, .55); twist = r.uniform(-.7, .7); fold = r.uniform(.15, .55); M, A, B = [], [], []; q = np.array(p, float); stalk = r.uniform(.05, .10)
        for i in range(k + 1):
            t = i / k; side = unit(np.cross(d, up)); u = max(0, (t - stalk) / (1 - stalk)); w = W * (math.sin(math.pi * u ** .80) ** .78 * (1 - .22 * u ** 6)) if 0 < u < 1 else 0; w = max(w, .009 * (1 - t)); tw = twist * (t - .3); across = side * math.cos(tw) + unit(np.cross(side, d)) * math.sin(tw); lift = unit(np.cross(across, d))
            wave = .06 * math.sin(t * 9 + bend * 9); M.append(q.copy()); A.append(q - across * w * math.cos(fold) + lift * w * (math.sin(fold) + wave)); B.append(q + across * w * math.cos(fold) + lift * w * (math.sin(fold) - wave))
            q = q + d * L / k; d = unit(d + DOWN * droop / k * (.4 + t) + side * bend / k); up = unit(up - d * (up @ d))
        s.leaves.append((np.array(M), np.array(A), np.array(B)))
    def whorl(s, p, axis, n, L):
        """The rosette at a twig's end: young leaves upright in the middle, old ones hanging out below."""
        r = s.r; axis = unit(axis); a = unit(np.cross(axis, (.3, .2, .9))); b = np.cross(axis, a); o = r.uniform(0, 6.3)
        for i in range(n):
            t = i / max(n - 1, 1); f = o + i * 2.39996 + r.uniform(-.25, .25); el = math.radians(28 + 82 * t ** .7 + r.uniform(-9, 9)); d = axis * math.cos(el) + (a * math.cos(f) + b * math.sin(f)) * math.sin(el); s.leaf(np.array(p) - axis * .10 * t, d, axis * math.sin(el) - (a * math.cos(f) + b * math.sin(f)) * math.cos(el), L * r.uniform(.78, 1.12) * (.62 + .38 * min(1, t * 2.2)))
        if n > 9:                                        # a few five-petalled flowers and buds above the leaves
            for j in range(r.choice((0, 3, 4))):
                f = r.uniform(0, 6.3); c = np.array(p) + axis * r.uniform(.10, .2) + (a * math.cos(f) + b * math.sin(f)) * r.uniform(.02, .10); s.wood.append(([p, c], .004, .003)); q = unit(axis + a * r.uniform(-.8, .8) + b * r.uniform(-.8, .8)); e = unit(np.cross(q, (.2, .9, .1))); g = np.cross(q, e)
                for m in range(5): h = m * TAU / 5; v = e * math.cos(h) + g * math.sin(h); w = np.cross(q, v); P = np.array([c, c + v * .02 + w * .012, c + v * .042 + w * .02, c + v * .058 + w * .010, c + v * .056 - w * .006, c + v * .03 - w * .014]); s.leaves.append((P[:, None].repeat(1, 1)[:, 0], P, P))
    def grow(s, root, tips, L, thick=.042):
        """Joins the whorls into one tree: every twig leaves the nearest older wood in a soft curve; blunt, thick ends."""
        r = s.r; W = [(np.array(root, float), unit((1., .25, .1)), 0)]; tips = sorted(tips, key=lambda t: float(np.linalg.norm(t - W[0][0])))
        for t in tips:
            c = [(float(np.linalg.norm(t - p)) * (1 + .55 * (1 - unit(t - p) @ d)) + .10 * g, i) for i, (p, d, g) in enumerate(W)]; _, i = min(c); p, d, g = W[i]; l = float(np.linalg.norm(t - p)); m = p + d * l * r.uniform(.40, .58) + np.array([r.gauss(0, .05) for _ in range(3)]) * l; Q = [p * (1 - u) ** 2 + 2 * m * u * (1 - u) + t * u * u for u in np.linspace(0, 1, 12)]; w = thick * .80 ** min(g, 5)
            s.wood.append((Q, w, max(w * .74, .022))); W += [(Q[j], unit(Q[j] - Q[j - 1]), g + 1) for j in range(3, 10)]; ax = unit(unit(Q[-1] - Q[-2]) * .8 - DOWN * .55 + np.array([r.gauss(0, .30) for _ in range(3)])); s.wood.append(([Q[-1] - ax * .05, Q[-1] + ax * .03], .034, .026)); s.whorl(Q[-1], ax, r.randint(9, 14), L * r.uniform(.82, 1.15))
    def spots(s, n, near, rx, ry, cx=0., cy=0., deep=.9):
        """Places for the whorls: loosely even in the middle, thinning out towards the rim."""
        r = s.r; P = []; k = 0
        while len(P) < n and k < 6000:
            k += 1; a, q = r.uniform(0, TAU), r.random() ** .62; p = np.array((cx + math.cos(a) * q * rx, cy + math.sin(a) * q * ry, r.uniform(-deep, deep)))
            if all(np.hypot(*(p - o)[:2]) > near * (.8 + .5 * q) for o in P): P.append(p)
        return P
def disc(n, r):
    """Transform of a sun-disc of radius r pixels, for blurring by multiplication."""
    f = np.fft.fftfreq(n)[:, None]; g = np.fft.rfftfreq(n)[None]; q = 2 * math.pi * r * np.sqrt(f * f + g * g); x = np.linspace(0, float(q.max()) + 1, 6000); t = np.linspace(0, math.pi, 400); j = np.trapezoid(np.cos(t[None] - x[:, None] * np.sin(t[None])), t, axis=1) / math.pi; v = np.where(x > 1e-4, 2 * j / np.maximum(x, 1e-4), 1); return np.interp(q, x, v).astype('f')
def shadow(b, hazy=1.25, through=.10, bins=12):
    """Multiplies the soft shadows of all leaves, sorted into layers by their height over the wall."""
    n = PX * SS; m = n / b.size; it = [('l', float(np.mean(M[:, 2])), (M, A, B)) for M, A, B in b.leaves] + [('w', float(np.mean([p[2] for p in P])), (P, r0, r1)) for P, r0, r1 in b.wood]; it.sort(key=lambda q: q[1]); T = np.ones((n, n), 'f'); xy = lambda p: (float(p[0]) * m + n / 2, n / 2 - float(p[1]) * m)
    for part in np.array_split(np.arange(len(it)), bins):
        if not len(part): continue
        h = b.h + np.mean([it[i][1] for i in part]); two = [Image.new('L', (n, n)) for _ in range(2)]; D = [ImageDraw.Draw(i) for i in two]
        for z, i in enumerate(part):
            kind, _, g = it[i]; dr = D[z % 2]
            if kind == 'l':
                M, A, B = g; c = [xy(p) for p in A] + [xy(p) for p in B[::-1]]; dr.polygon(c, fill=255)
                if A is not M: dr.polygon([xy(p) for p in A] + [xy(p) for p in M[::-1]], fill=255); dr.polygon([xy(p) for p in M] + [xy(p) for p in B[::-1]], fill=255)
            else:
                P, r0, r1 = g
                for j in range(len(P) - 1): dr.line([xy(P[j]), xy(P[j + 1])], fill=255, width=max(1, round(2 * m * (r0 + (r1 - r0) * j / max(len(P) - 1, 1))))); q = xy(P[j + 1]); w = m * (r0 + (r1 - r0) * j / max(len(P) - 1, 1)); dr.ellipse([q[0] - w, q[1] - w, q[0] + w, q[1] + w], fill=255)
        K = disc(n, max(.6, max(h, .2) * .00465 * hazy * m))
        for i in two: a = np.asarray(i, 'f') / 255; T *= 1 - (1 - through) * np.clip(np.fft.irfft2(np.fft.rfft2(a) * K, s=(n, n)), 0, 1).astype('f')
    return T.reshape(PX, SS, PX, SS).mean((1, 3))
def fade(T, inner=.30, outer=.485):
    """Lets the bough thin out towards the picture's rim so that no straight edge can ever show."""
    g = (np.arange(PX) + .5) / PX - .5; X, Y = np.meshgrid(g, g); d = (np.abs(X) ** 3.2 + np.abs(Y) ** 3.2) ** (1 / 3.2); k = np.clip((outer - d) / (outer - inner), 0, 1); k = k * k * (3 - 2 * k); return 1 - (1 - T) * k
def bough1(seed=1):
    """The near bough, reaching in from the left."""
    b = Bough(seed, 6.6, 3.1); b.grow((-3.5, -.9, -.4), b.spots(30, .62, 2.55, 2.5, .0, .05, 2.3), .55, .050); return b
def bough2(seed=12):
    """The same tree higher up."""
    b = Bough(seed, 5.0, 8.0); b.grow((-2.6, .9, 0), b.spots(14, .72, 1.95, 1.95, .0, .0, .6), .50, .044); return b
if __name__ == '__main__':
    out = sys.argv[1]; S = []
    for name, b, k in (('leaves', bough1(), {}), ('leaves2', bough2(), dict(through=.22, bins=6))):
        T = fade(shadow(b, **k)); S.append(T); i = Image.fromarray((np.clip(T[::-1], 0, 1) * 255 + .5).astype('u1')); f = os.path.join(out, name + '.tmp.webp'); i.convert('RGB').save(f, quality=88, method=6); os.replace(f, f.replace('.tmp', '')); print(name, len(b.leaves), 'leaves', os.path.getsize(f.replace('.tmp', '')), 'bytes, darkest', round(float(T.min()), 3), 'mean', round(float(T.mean()), 3), 'rim', float(min(T[0].min(), T[-1].min(), T[:, 0].min(), T[:, -1].min())))
    if len(sys.argv) > 2: Image.fromarray((np.hstack(S) * 255).astype('u1')).save(sys.argv[2])
