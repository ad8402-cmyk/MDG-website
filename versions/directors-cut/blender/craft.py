"""The fine work of the house: mouldings drawn along a line, turned and carved pieces, flowers, lamps, seats.

Two kinds of surfaces come out of here.
 run()      a moulding along a path. It lives on the light map: along the path in metres, across it in a fixed number of pixels.
 Fine       everything small and round (balusters, urns, roses, brass, pearls). Too many faces for the light map: every corner keeps its own light instead (bake.py, `fine_light`).
             One Fine per material and place; its name is fine-<material>-<place>, and the materials are those of STUFF in src/world.js."""
from setlib import *

def unit(v): v = np.asarray(v, 'd'); return v / max(np.linalg.norm(v), 1e-9)
def profile(P, soft=38.):
    """Corners of a section -> for every stretch its two ends with their normals; soft corners share one."""
    P = np.asarray(P, 'd'); d = np.diff(P, axis=0); L = np.hypot(*d.T); ok = L > 1e-6; P = P[np.r_[True, ok]]; d = np.diff(P, axis=0); L = np.hypot(*d.T); d /= L[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; out = []
    for i in range(len(d)):
        a = n[i]; b = n[i]
        if i and d[i - 1] @ d[i] > math.cos(math.radians(soft)): a = unit(n[i - 1] + n[i])
        if i + 1 < len(d) and d[i + 1] @ d[i] > math.cos(math.radians(soft)): b = unit(n[i + 1] + n[i])
        out.append((P[i], P[i + 1], a, b, L[i]))
    return out
def curve(*parts):
    """A section from parts: ('to', d, h) a straight line, ('cove'|'ovolo', d, h) a quarter round to that point, hollow or full."""
    P = [parts[0]]
    for q in parts[1:]:
        if len(q) == 2: P.append(q); continue
        k, d, h = q; d0, h0 = P[-1]
        for t in np.linspace(0, math.pi / 2, 7)[1:]:
            u, v = (math.sin(t), 1 - math.cos(t)) if k == 'cove' else (1 - math.cos(t), math.sin(t)); P.append((d0 + (d - d0) * u, h0 + (h - h0) * v))
    return P
def run(S, path, sect, frame, closed=False, weight=.35, rgb=None, px=1.7, caps=True):
    """Draws a section along a path of (across, up) points on a wall. sect = (d, h): d to the LEFT of the way the path runs, h out of the wall. frame = origin, across, up, into (as in setlib).
    A closed path that runs clockwise has its left on the outside."""
    O, A, B, C = [Vector(v) for v in frame]; P = np.asarray(path, 'd'); n = len(P); m = n if closed else n - 1; e = np.array([unit(P[(i + 1) % n] - P[i]) for i in range(m)]); left = np.c_[-e[:, 1], e[:, 0]]; way = []
    for i in range(n):
        if closed or 0 < i < n - 1: a, b = left[(i - 1) % m], left[i % m]; q = unit(a + b); way.append(q / max(q @ b, .3))
        else: way.append(left[min(i, m - 1)])
    at = lambda i, d, h: O + A * float(P[i][0] + way[i][0] * d) + B * float(P[i][1] + way[i][1] * d) - C * float(h)
    T = profile(sect); w = np.cumsum([0.] + [max(px, min(4.5, t[4] * 75)) for t in T]); isl = None; s = 0.
    for i in range(m):
        j = (i + 1) % n; L = float(np.linalg.norm(P[j] - P[i])); sharp = i and e[i - 1] @ e[i] < .82
        if isl is None or sharp: isl = S.island(weight, face='run'); s = 0.
        for k, (p, q, a, b, _) in enumerate(T):
            nrm = lambda v, z: (A * float(z[0] * v[0]) + B * float(z[1] * v[0]) - C * float(v[1])).normalized()
            zi, zj = (left[i], left[i]) if sharp or not (closed or n > 6) else (unit(way[i]), unit(way[j]))
            F = [at(i, *p), at(j, *p), at(j, *q), at(i, *q)]; N = [nrm(a, zi), nrm(a, zj), nrm(b, zj), nrm(b, zi)]; U = [(s, 0, 0, w[k]), (s + L, 0, 0, w[k]), (s + L, 0, 0, w[k + 1]), (s, 0, 0, w[k + 1])]
            if (F[1] - F[0]).cross(F[2] - F[0]).dot(N[0]) < 0: F, N, U = F[::-1], N[::-1], U[::-1]
            keep = [x for x in range(4) if (F[x] - F[x - 1]).length > 1e-6]
            if len(keep) > 2: S.face([F[x] for x in keep], [N[x] for x in keep], [U[x] for x in keep], isl, rgb=rgb)
        s += L
    if caps and not closed:
        for i, sg in ((0, 1), (n - 1, -1)):
            pts = [at(i, *p) for p in sect] + [at(i, sect[-1][0], 0), at(i, sect[0][0], 0)]; d = e[0] if i == 0 else e[-1]; N = (A * float(d[0]) + B * float(d[1])) * -sg; q = [pts[0]]
            for p in pts[1:]:
                if (p - q[-1]).length > 1e-5: q.append(p)
            if len(q) < 3: continue
            me = tessellate_polygon([[Vector(((p - O).dot(A if abs(d[1]) > .5 else B), (p - O).dot(C), 0)) for p in q]]); c = S.island(weight, face='cap')
            for t in me:
                f = [q[x] for x in t]
                if (f[1] - f[0]).cross(f[2] - f[0]).dot(N) < 0: f = f[::-1]
                S.face(f, N, [((p - O).dot(A if abs(d[1]) > .5 else B), (p - O).dot(C)) for p in f], c, rgb=rgb)
def hoop_path(c, foot, w, crown, n=40):
    """Up one side of a round-headed opening, over the crown and down again: left of it is outside."""
    r = w / 2; s = crown - r; return [(c - r, foot)] + [(c + r * math.cos(a), s + r * math.sin(a)) for a in np.linspace(math.pi, 0, n + 1)] + [(c + r, foot)]
def oblong(x0, x1, z0, z1): return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]                       # clockwise: left is outside

# ------------------------------------------------------------------ sections (d, h) in metres
SURROUND = curve((0, 0), (0, .046), (.012, .046), ('ovolo', .022, .056), (.034, .056), (.040, .040), (.098, .044), (.104, .056), ('ovolo', .122, .074), (.140, .074), ('cove', .160, .040), (.166, .040), (.166, 0))
FRAME = curve((-.030, 0), (-.030, .006), ('ovolo', -.012, .018), (-.004, .018), (0, .026), (.014, .026), ('cove', .030, .010), (.036, .010), (.036, 0))
SKIRT = curve((0, 0), (0, .034), (.150, .034), ('cove', .168, .026), (.176, .030), ('cove', .206, .010), (.212, .010), (.212, 0))
RAIL = curve((-.040, 0), (-.040, .010), ('ovolo', -.020, .026), (-.012, .030), (.012, .044), (.024, .044), ('cove', .044, .012), (.050, .012), (.050, 0))
def cornice(h=.62, out=.30):
    """From below upwards: architrave, frieze, bed mould, corona, crown. h = height, out = how far it stands out."""
    k = h / .62; o = out / .30; f = lambda *P: [(p[0], p[1] * k, p[2] * o) if len(p) == 3 else (p[0] * k, p[1] * o) for p in P]
    return curve(*f((0, 0), (0, .024), (.060, .024), (.060, .036), (.112, .036), ('cove', .134, .056), (.144, .056), (.144, .022), (.300, .022), ('ovolo', .322, .046), (.330, .052), (.330, .066), (.400, .066), ('ovolo', .428, .118), (.436, .122), (.436, .214), (.500, .214), (.506, .226), ('cove', .560, .262), ('ovolo', .594, .294), (.620, .30), (.620, 0)))
ROOM = curve((0, 0), (0, .014), (.030, .014), (.036, .024), ('cove', .130, .090), (.138, .098), (.170, .098), ('ovolo', .204, .130), (.220, .134), (.220, 0))

# ------------------------------------------------------------------ small round things
class Fine(Solid):
    """One material's worth of small pieces in one place."""
    def __init__(s, material, place, colour): super().__init__(f'fine-{material}-{place}', colour, 'fine'); s.i = s.island(1., False)
    def tri(s, P, N, rgb=None):
        P = [Vector(p) for p in P]; g = (P[1] - P[0]).cross(P[2] - P[0]); many = hasattr(N[0], '__len__'); m = Vector(N) if not many else sum((Vector(n) for n in N), Vector())
        if g.dot(m) < 0: P = P[::-1]; N = list(N)[::-1] if many else N                       # the side that faces the light is the front
        s.face(P, N, [(0, 0)] * len(P), s.i, rgb=rgb)
    def grid(s, G, N=None, wrap=False, rgb=None):
        """G rows x columns of points; N the same of normals (worked out when missing). rgb one colour or a grid of them."""
        G = np.asarray(G, 'd'); r, c = G.shape[:2]
        if N is None:
            du = np.roll(G, -1, 1) - np.roll(G, 1, 1) if wrap else np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N = np.cross(du, dv); l = np.linalg.norm(N, axis=2, keepdims=True); N = N / np.maximum(l, 1e-9)
            for i in range(r):                                   # a pole takes the normal of the ring beside it
                if l[i].max() < 1e-7: N[i] = unit(N[min(i + 1, r - 1) if i < r / 2 else i - 1].mean(0))
        for i in range(r - 1):
            for j in range(c if wrap else c - 1):
                k = (j + 1) % c; I = [(i, j), (i, k), (i + 1, k), (i + 1, j)]; P = [Vector(G[q]) for q in I]; keep = [x for x in range(4) if (P[x] - P[x - 1]).length > 1e-6]
                if len(keep) < 3: continue
                col = None if rgb is None else rgb[i + .5 > r / 2 and -1 or 0] if isinstance(rgb, list) else rgb; s.tri([P[x] for x in keep], [N[I[x]] for x in keep], col)
    def lathe(s, at, prof, n=14, rgb=None, flutes=0, deep=.0, axis=None, sharp=30.):
        """Turns a section (radius, height) round an axis through `at`. Sharp corners of the section stay sharp."""
        P = [np.asarray(p, 'd') for p in prof]; Z = Vector(axis or (0, 0, 1)).normalized(); X = Z.orthogonal().normalized(); Y = Z.cross(X); at = Vector(at); a = np.linspace(0, TAU, n + 1); seg = profile(P, sharp)
        ring = lambda r, z, k: at + (X * math.cos(k) + Y * math.sin(k)) * float(max(r * (1 - (deep * (.5 + .5 * math.cos(flutes * k)) if flutes else 0)), 0)) + Z * float(z)
        for p, q, u, v, _ in seg:                                   # section runs upwards: outside is to its right
            u, v = -u, -v
            for k0, k1 in zip(a, a[1:]):
                F = [ring(*p, k0), ring(*p, k1), ring(*q, k1), ring(*q, k0)]; w = lambda t, k: (X * math.cos(k) + Y * math.sin(k)) * float(t[0]) + Z * float(t[1]); N = [w(u, k0), w(u, k1), w(v, k1), w(v, k0)]; keep = [x for x in range(4) if (F[x] - F[x - 1]).length > 1e-6]
                if len(keep) > 2: s.tri([F[x] for x in keep], [N[x] for x in keep], rgb)
    def ball(s, at, r, n=8, m=6, rgb=None, squash=1.): s.lathe(at, [(r * math.cos(t), r * squash * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, m)], n, rgb, sharp=60.)
    def tube(s, P, r, n=6, rgb=None, ends=True):
        """A round bar through points; r one radius or one per point."""
        P = [Vector(p) for p in P]; R = [r] * len(P) if not hasattr(r, '__len__') else r; G, N = [], []; up = Vector((0, 0, 1)); t0 = (P[1] - P[0]).normalized(); X = (up if abs(t0.dot(up)) < .9 else Vector((1, 0, 0))).cross(t0).normalized()
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); X = (X - t * X.dot(t)).normalized(); Y = t.cross(X); a = [X * math.cos(k) + Y * math.sin(k) for k in np.linspace(0, TAU, n, endpoint=False)]; G.append([tuple(p + q * R[i]) for q in a]); N.append([tuple(q) for q in a])
        s.grid(G, np.array(N), True, rgb)
        if ends:
            for i, sg in ((0, -1), (-1, 1)): t = ((P[1] - P[0]) if i == 0 else (P[-1] - P[-2])).normalized() * sg; F = [Vector(q) for q in G[i]]; s.tri(F if sg > 0 else F[::-1], tuple(t), rgb)
    def brick(s, x0, x1, y0, y1, z0, z1, rgb=None, skip=''):
        V = lambda *I: [Vector(((x0, x1)[a], (y0, y1)[b], (z0, z1)[c])) for a, b, c in I]
        for k, n, I in (('l', (-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))), ('r', (1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))), ('f', (0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))), ('b', (0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))), ('d', (0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))), ('u', (0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)))):
            if k not in skip: s.tri(V(*I), n, rgb)

class Kit:
    """All the Fines of one place, made when first asked for."""
    COLOUR = dict(plaster='#f6efe7', stone='#f1e9e0', brass='#dcb793', leaf='#a3b59c', petal='#f6e2dc', pearl='#fbf4ec', glass='#ffffff', velvet='#d9aeb0', lamp='#fff1df', wool='#dcb5b3')
    def __init__(k, place): k.place, k.all = place, {}
    def __getattr__(k, m):
        if m.startswith('_'): raise AttributeError(m)
        if m not in k.all: k.all[m] = Fine(m, k.place, k.COLOUR[m])
        return k.all[m]
    def done(k): return [f.done(material(m)) for m, f in k.all.items() if f.F]
def material(name):
    """How a Fine looks in a true render; the page has its own (STUFF)."""
    if name in ('plaster', 'stone', 'petal', 'leaf', 'velvet', 'wool'): return paint()
    m = bpy.data.materials.get('fine-' + name)
    if m: return m
    m = bpy.data.materials.new('fine-' + name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(Kit.COLOUR[name]), 1); b.inputs['Roughness'].default_value = dict(brass=.24, pearl=.2, glass=.05, lamp=.6)[name]; b.inputs['Metallic'].default_value = float(name == 'brass')
    if name == 'glass': b.inputs['Alpha'].default_value = .25
    if name == 'lamp': b.inputs['Emission Color'].default_value = (*lin('#fff1df'), 1); b.inputs['Emission Strength'].default_value = 1.6
    return m

# ------------------------------------------------------------------ order: pilasters, dentils, keystones
def pilaster(S, K, c, w, z0, z1, frame, out=.075, rgb=None, flutes=5, back=0.):
    """A fluted pilaster on a wall: shaft on the light map, base and capital turned out of stone. frame: a face as in setlib (FRONT(y) and so on)."""
    O, A, B, C = [Vector(v) for v in frame]; base, cap = .30, .34; h0, h1 = z0 + base, z1 - cap; sect = [(-w / 2, 0), (-w / 2, out)]; e = .034; g = (w - 2 * e) / flutes; r = g * .36
    for i in range(flutes): m = -w / 2 + e + g * (i + .5); sect += [(m - r, out)] + [(m - r * math.cos(t), out - r * .75 * math.sin(t)) for t in np.linspace(0, math.pi, 6)[1:-1]] + [(m + r, out)]
    sect += [(w / 2, out), (w / 2, 0)]; run(S, [(c, h0), (c, h1)], [(-d, h) for d, h in sect][::-1], frame, weight=.4, rgb=rgb, px=1.4, caps=False)
    def ledge(P, za): run(S, [(c - w / 2, za), (c - w / 2, za), (c + w / 2, za)][1:], P, frame, weight=.4, rgb=rgb)
    def wrap(sec, zz):
        """A moulding round the three open sides."""
        for d0, d1, h0_, h1_ in sec:
            x0, x1 = c - w / 2, c + w / 2; at = lambda a, b, d: O + A * a + B * b - C * d; P = lambda d, z: [at(x0 - d, z, 0), at(x0 - d, z, out + d), at(x1 + d, z, out + d), at(x1 + d, z, 0)]; lo, hi = P(d0, zz + h0_), P(d1, zz + h1_)
            for i in range(3):
                q = [lo[i], lo[i + 1], hi[i + 1], hi[i]]
                if (hi[i] - lo[i]).length < 1e-5: continue
                n = (q[1] - q[0]).cross(q[3] - q[0]); K.stone.tri(q, n.normalized(), rgb)
    j = [(0, .034, 0, 0), (.034, .034, 0, .13), (.034, .022, .13, .14)] + [(.022 + .012 * math.sin(a), .022 + .012 * math.sin(b), .14 + .03 * (1 - math.cos(a)) , .14 + .03 * (1 - math.cos(b))) for a, b in zip(np.linspace(0, math.pi, 5), np.linspace(0, math.pi, 5)[1:])] + [(.022, .014, .20, .215), (.014, .010, .215, .235)] + [(.010 + .009 * math.sin(a), .010 + .009 * math.sin(b), .235 + .02 * (1 - math.cos(a)), .235 + .02 * (1 - math.cos(b))) for a, b in zip(np.linspace(0, math.pi, 5), np.linspace(0, math.pi, 5)[1:])] + [(.010, 0, .275, .30)]
    wrap(j, z0)
    k = [(0, .010, 0, .006), (.010, .016, .006, .020), (.016, .006, .020, .036), (.006, .006, .036, .05), (.0, .012, .05, .16), (.012, .036, .16, .24), (.036, .036, .24, .256), (.036, .052, .256, .27), (.052, .060, .27, .30), (.060, .060, .30, .34), (.060, 0, .34, .34)]; wrap(k, h1)
    # two rows of leaves round the bell of the capital
    for row, (n, zb, tall, wide) in enumerate(((5, .055, .125, w / 5.2), (4, .115, .135, w / 4.4))):
        for i in range(n):
            x = c + (i - (n - 1) / 2) * w / n * .98; G = []
            for v in np.linspace(0, 1, 6):
                lift = .006 + .022 * v + .040 * max(v - .62, 0) ** 1.4 * 3; z = h1 + zb + tall * (v if v < .85 else .85 - (v - .85) * .8); ww = wide * .52 * (math.sin(min(v * 1.15 + .28, 1) * math.pi * .5) if v < .72 else max(1 - (v - .72) / .34, .12)); G.append([tuple(O + A * (x + u * ww) + B * (z - abs(u) * .004) - C * (out + lift + .010 * (1 - abs(u)))) for u in (-1, -.5, 0, .5, 1)])
            K.stone.grid(G, rgb=rgb)
    for sg in (-1, 1): p = O + A * (c + sg * (w / 2 + .012)) + B * (h1 + .235) - C * (out + .012); K.stone.lathe(p + C * .04, [(0, -.0), (.034, 0), (.038, .012), (.038, .05), (.030, .058), (.016, .060), (.012, .066), (0, .068)], 12, rgb, axis=tuple(-C))
def dentils(K, a0, a1, z, frame, w=.062, gap=.050, h=.062, out=(.05, .122), rgb=None):
    O, A, B, C = [Vector(v) for v in frame]; n = int((a1 - a0) / (w + gap)); s = (a1 - a0) / n
    for i in range(n):
        x = a0 + (i + .5) * s; P = lambda a, b, d: O + A * a + B * b - C * d; l, r = x - w / 2, x + w / 2; d0, d1 = out
        for q, N in (([P(l, z, d1), P(r, z, d1), P(r, z + h, d1), P(l, z + h, d1)], -C), ([P(l, z, d0), P(l, z, d1), P(l, z + h, d1), P(l, z + h, d0)], -A), ([P(r, z, d1), P(r, z, d0), P(r, z + h, d0), P(r, z + h, d1)], A), ([P(l, z, d0), P(r, z, d0), P(r, z, d1), P(l, z, d1)], -B)):
            if (q[1] - q[0]).cross(q[2] - q[0]).dot(N) < 0: q = q[::-1]
            K.stone.tri(q, tuple(N), rgb)
def keystone(K, c, z, frame, h=.34, w0=.15, w1=.24, out=.13, rgb=None):
    """The wedge at the crown of an arch with a small scallop shell on it. z = crown of the opening."""
    O, A, B, C = [Vector(v) for v in frame]; at = lambda a, b, d: O + A * a + B * b - C * d; z0, z1 = z - .035, z - .035 + h; F = [at(c - w0 / 2, z0, out * .8), at(c + w0 / 2, z0, out * .8), at(c + w1 / 2, z1, out), at(c - w1 / 2, z1, out)]; G = [at(c - w0 / 2, z0, 0), at(c + w0 / 2, z0, 0), at(c + w1 / 2, z1, 0), at(c - w1 / 2, z1, 0)]
    for i in range(4):
        j = (i + 1) % 4; q = [G[i], G[j], F[j], F[i]]; K.stone.tri(q, tuple((q[1] - q[0]).cross(q[2] - q[0]).normalized()), rgb)
    K.stone.tri(F, tuple((F[1] - F[0]).cross(F[3] - F[0]).normalized()), rgb); n = 9; R = .098; m = at(c, z0 + .075, out * .86); rows = []
    for v in np.linspace(.12, 1, 6):
        row = []
        for i in range(n * 4 + 1): u = i / (n * 4); a = math.pi * (.06 + .88 * u); rib = abs(math.sin(u * n * math.pi)); r = R * v * (1 + .07 * rib * v) * (1.12 + .3 * math.sin(a) ** 2); row.append(tuple(m + A * (r * math.cos(a)) + B * (r * math.sin(a) - .02) - C * (.018 + .030 * math.sin(v * math.pi * .62) + .010 * rib * v)))
        rows.append(row)
    K.stone.grid(rows, rgb=rgb); K.stone.ball(tuple(at(c, z0 + .062, out * .86 + .022)), .017, 8, 6, rgb)

# ------------------------------------------------------------------ flowers
ROSE = [('#fbeee8', '#eebfb6'), ('#fdf6f1', '#f3d5cb'), ('#f3cdc6', '#d9958f'), ('#fdf4e9', '#f0d6b6')]
def mixc(a, b, t): return np.array(lin(a)) * (1 - t) + np.array(lin(b)) * t
def rose(F, at, R, up, seed=1, tone=0):
    rnd = random.Random(seed); Z = Vector(up).normalized(); X = Z.orthogonal().normalized(); Y = Z.cross(X); at = Vector(at); pale, deep = ROSE[tone]
    for l, (n, r0, r1, h, curl, wide) in enumerate(((4, .06, .30, .92, .03, 1.25), (5, .18, .56, .80, .10, .95), (5, .20, .82, .62, .22, .86), (6, .20, 1.06, .36, .34, .74))):
        for i in range(n):
            a0 = TAU * (i + rnd.uniform(-.14, .14)) / n + l * .7; k = rnd.uniform(.93, 1.07); G, N, C = [], [], []
            for v in (0., .4, .75, 1.):
                rr = r0 + (r1 - r0) * math.sin(v * math.pi / 2) ** .9 + curl * max(v - .7, 0) * 1.3; z = h * math.sin(v * math.pi * .5) - curl * max(v - .72, 0) ** 1.3 * 2.4; row, nr = [], []
                for u in (-1., -.36, .36, 1.):
                    a = a0 + u * wide * (.55 + .45 * math.sin(min(v * 1.2, 1) * math.pi / 2)); q = rr * (1 - .10 * u * u * v) * k; zz = z - .14 * u * u * v; d = X * math.cos(a) + Y * math.sin(a); row.append(tuple(at + (d * q + Z * (zz - .28)) * R)); nr.append(tuple((d * (.55 + .5 * (v if l > 1 else -.1)) + Z * (.35 + .5 * v)).normalized()))
                G.append(row); N.append(nr)
            G, N = np.array(G), np.array(N)
            for r in range(3):
                c = mixc(deep, pale, min(max((r + .5) / 3 * .75 + l * .11 + .02, 0), 1)) * rnd.uniform(.97, 1.03)
                for j in range(3): q = [Vector(G[p]) for p in ((r, j), (r, j + 1), (r + 1, j + 1), (r + 1, j))]; F.tri(q, [N[p] for p in ((r, j), (r, j + 1), (r + 1, j + 1), (r + 1, j))], c)
def leaf(F, at, d, up, L, w, rgb):
    d = Vector(d).normalized(); s = d.cross(Vector(up)); s = s.normalized() if s.length > 1e-4 else d.orthogonal().normalized(); n = s.cross(d).normalized(); at = Vector(at); G = []
    for v, ww in ((0, .08), (.28, .82), (.62, .92), (1, .05)): m = at + d * (L * v) - n * (L * .22 * v * v); G.append([tuple(m - s * w * ww * .5 + n * w * .10 * ww), tuple(m), tuple(m + s * w * ww * .5 + n * w * .10 * ww)])
    F.grid(G, np.array([[tuple((n + Vector((0, 0, .5))).normalized())] * 3] * 4), rgb=rgb)
def sprig(K, at, d, L, seed, size=.05, green='#a9bba4'):
    """A bough of eucalyptus: round leaves in pairs along a stem that gives way to its own weight."""
    rnd = random.Random(seed); d = Vector(d).normalized(); p = Vector(at); P = [p.copy()]; n = 8
    for i in range(n): d = (d + Vector((0, 0, -.085 - .02 * i)) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * .05).normalized(); p = p + d * L / n; P.append(p.copy())
    K.leaf.tube(P, [.004 * (1 - .6 * i / n) for i in range(n + 1)], 4, lin('#a59e86'), False)
    for i in range(2, n + 1):
        t = (P[i] - P[i - 1]).normalized(); s = t.orthogonal().normalized(); a = rnd.uniform(0, TAU)
        for sg in (0, math.pi): e = (Matrix.Rotation(a + sg, 3, t) @ s + t * .45).normalized(); c = np.array(lin(green)) * rnd.uniform(.86, 1.14); leaf(K.leaf, P[i], e, (0, 0, 1), size * rnd.uniform(.8, 1.15) * (1.15 - .4 * i / n), size * .8, c)
def bouquet(K, at, R, seed=1, n=15, rise=.75, size=.075, front=None):
    """Roses in a loose dome over the mouth of a vase, with leaves and sprigs between them. front = direction it is looked at from: nothing is wasted on the back."""
    rnd = random.Random(seed); at = Vector(at); ga = math.pi * (3 - math.sqrt(5)); K.leaf.ball(at + Vector((0, 0, R * .22)), R * .74, 9, 6, np.array(lin('#8ea088')) * .72, rise)
    for i in range(n):
        t = (i + .5) / n; e = math.acos(1 - t * .98); a = i * ga + rnd.uniform(-.2, .2); d = Vector((math.sin(e) * math.cos(a), math.sin(e) * math.sin(a), math.cos(e)))
        if front is not None and d.dot(Vector(front)) < -.45: continue
        p = at + Vector((d.x * R, d.y * R, d.z * R * rise + R * .2)) * rnd.uniform(.92, 1.08); rose(K.petal, p, size * rnd.uniform(.78, 1.18), d + Vector((0, 0, .25)), seed * 31 + i, rnd.choice((0, 0, 1, 1, 2, 3)))
    for i in range(n * 2): a = rnd.uniform(0, TAU); e = rnd.uniform(.5, 1.7); d = Vector((math.sin(e) * math.cos(a), math.sin(e) * math.sin(a), math.cos(e))); leaf(K.leaf, at + Vector((d.x * R * .8, d.y * R * .8, d.z * R * rise * .8 + R * .2)), d + Vector((0, 0, .15)), (0, 0, 1), R * .5, R * .26, np.array(lin('#94a88d')) * rnd.uniform(.85, 1.12))
    for i in range(9): a = TAU * i / 9 + rnd.uniform(-.3, .3); d = Vector((math.cos(a), math.sin(a), rnd.uniform(.25, 1.1))); sprig(K, at + d.normalized() * R * .55, d, R * rnd.uniform(1.1, 1.7), seed * 77 + i, R * .22)

# ------------------------------------------------------------------ furniture of the house
def urn(K, at, h=.72, r=.25, seed=1, flowers=True, front=(0, -1, 0)):
    """A stone vase on a foot, ribbed below, full of roses."""
    x, y, z = at; k = h / .72; q = r / .25; K.stone.brick(x - .17 * q, x + .17 * q, y - .17 * q, y + .17 * q, z, z + .06 * k, skip='d')
    K.stone.lathe((x, y, z + .06 * k), [(.150 * q, 0), (.150 * q, .012 * k), (.128 * q, .034 * k), (.070 * q, .058 * k), (.056 * q, .090 * k), (.062 * q, .112 * k), (.076 * q, .118 * k), (.076 * q, .132 * k)], 20); body = [(.076, .132), (.120, .146), (.172, .182), (.205, .232), (.218, .290)]
    K.stone.lathe((x, y, z + .06 * k), [(a * q, b * k) for a, b in body], 64, flutes=16, deep=.085); K.stone.lathe((x, y, z + .06 * k), [(a * q, b * k) for a, b in ((.218, .290), (.226, .296), (.226, .312), (.212, .320), (.198, .400), (.192, .470), (.200, .530), (.226, .572), (.250, .590), (.256, .604), (.256, .626), (.236, .634), (.205, .626), (.190, .60))], 28)
    if flowers: bouquet(K, (x, y, z + .06 * k + .60 * k), r * 1.42, seed, n=19, size=r * .40, front=front)
def lantern(K, c, z, frame, s=1.):
    """Wall lantern: brass back plate and arm, a slender glass body with brass edges, a warm lamp inside."""
    O, A, B, C = [Vector(v) for v in frame]; at = lambda a, b, d: O + A * (c + a * s) + B * (z + b * s) - C * (d * s); b = K.brass; b.lathe(at(0, .02, 0), [(.0, .0), (.050 * s, 0), (.054 * s, .008 * s), (.046 * s, .018 * s), (.022 * s, .024 * s), (.012 * s, .04 * s), (0, .042 * s)], 16, axis=tuple(-C))
    b.tube([at(0, .02 + .17 * math.sin(t) * (1 if t < 1.6 else 1), .03 + .16 * (1 - math.cos(t)) * .62) for t in np.linspace(0, math.pi * .62, 9)], .007 * s, 6); hang = at(0, .02 + .17 * math.sin(math.pi * .62), .03 + .16 * (1 - math.cos(math.pi * .62)) * .62); b.tube([hang, hang - B * .05 * s], .004 * s, 5); top = hang - B * .05 * s
    lat = lambda F, P, **k: F.lathe(top - B * (.42 * s), [(r * s, h * s) for r, h in P], 6, **k); lat(b, [(0, .42), (.012, .415), (.018, .400), (.026, .385), (.070, .340), (.078, .330), (.078, .318), (.070, .312)]); lat(b, [(.040, 0), (.052, .008), (.056, .020), (.050, .030), (.040, .034)]); lat(b, [(0, -.045), (.012, -.036), (.014, -.022), (.022, -.010), (.040, 0)]); m = top - B * (.42 * s); X = Vector((0, 0, 1)).orthogonal().normalized(); Y = Vector((0, 0, 1)).cross(X)
    for i in range(6): a = TAU * i / 6; q = X * math.cos(a) + Y * math.sin(a); b.tube([m + q * .046 * s + B * .03 * s, m + q * .070 * s + B * .316 * s], .0032 * s, 4, ends=False)
    lat(K.lamp, [(.044, .03), (.067, .315)])
def chandelier(K, at, R=.55, top=2.2, tiers=3, strands=26, arms=8):
    """Rings of brass joined by strings of pearls, with small candle lamps round the widest one. at = middle of the lowest pearl."""
    at = Vector(at); z = lambda h: at + Vector((0, 0, h)); H = R * 1.75; b = K.brass; ring = lambda h, r, t: b.grid([[tuple(z(h) + Vector(((r + t * math.cos(v)) * math.cos(u), (r + t * math.cos(v)) * math.sin(u), t * 1.5 * math.sin(v)))) for u in np.linspace(0, TAU, 40, endpoint=False)] for v in np.linspace(math.pi, math.pi * 3, 7)], None, True)
    L = [(H, R * .20), (H * .56, R), (H * .33, R * .62)][:tiers]; [ring(h, r, R * .017) for h, r in L]; b.tube([z(H * .1), z(H + .06)], R * .018, 8); b.tube([z(H), z(top)], .007, 6); b.lathe(z(H * .96), [(0, -.02), (R * .1, 0), (R * .22, R * .05), (R * .2, R * .08), (R * .07, R * .13), (R * .03, R * .22), (0, R * .24)], 18); [b.ball(z(q), .017, 7, 5, squash=1.4) for q in np.arange(H + .16, top, .11)]
    def string(p, q, sag, r):
        l = (q - p).length; n = max(int(l * (1 + sag) / (r * 2.02)), 2)
        for i in range(n + 1): t = i / n; c = p.lerp(q, t); c.z -= sag * l * 4 * t * (1 - t) * .5; K.pearl.ball(c, r * (.82 + .3 * math.sin(t * math.pi)), 6, 4)
    P = lambda i, h, r, n: z(h) + Vector((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0)); r = R * .030
    for i in range(strands): string(P(i, *L[0], strands), P(i, *L[1], strands), .22, r)
    for i in range(strands * 2 // 3): string(P(i, *L[1], strands * 2 // 3), P(i, *L[2], strands * 2 // 3), .16, r); 
    for i in range(strands // 2): string(P(i, *L[2], strands // 2), z(H * .06), .18, r)
    K.pearl.ball(z(0), R * .085, 12, 9)
    for i in range(arms):
        p = P(i, *L[1], arms); o = Vector((p.x - at.x, p.y - at.y, 0)).normalized(); q = p + o * R * .16; b.tube([p, p + o * R * .1 - Vector((0, 0, R * .07)), q + Vector((0, 0, -.01))], R * .013, 6); b.lathe(q, [(0, -.02), (R * .035, -.006), (R * .07, .012), (R * .072, .018), (R * .03, .02), (R * .03, .035)], 10); K.plaster.lathe(q + Vector((0, 0, .03)), [(R * .024, 0), (R * .024, R * .17), (0, R * .175)], 8); K.lamp.lathe(q + Vector((0, 0, .03 + R * .175)), [(0, 0), (R * .022, R * .03), (R * .024, R * .06), (R * .008, R * .13), (0, R * .15)], 8, sharp=60)
def bench(K, x, y, z, w=1.15, d=.40, h=.46):
    """A velvet bench on turned brass legs, edged with a fine cord."""
    zt = z + h; n = 26; m = 10; G = []
    for j in range(m + 1):
        v = j / m * 2 - 1; row = []
        for i in range(n + 1): u = i / n * 2 - 1; q = (1 - abs(u) ** 7) ** .5 * (1 - abs(v) ** 5) ** .5; tuft = .010 * (abs(math.sin((u + 1) * math.pi * 2.5)) * abs(math.sin((v + 1) * math.pi))) ** .5; row.append((x + u * w / 2, y + v * d / 2, zt - .085 + .078 * q + tuft * q))
        G.append(row)
    K.velvet.grid(G); K.velvet.brick(x - w / 2, x + w / 2, y - d / 2, y + d / 2, zt - .16, zt - .085, skip='u'); K.brass.brick(x - w / 2 - .004, x + w / 2 + .004, y - d / 2 - .004, y + d / 2 + .004, zt - .172, zt - .160)
    for a in (-1, 1):
        for b in (-1, 1): K.brass.lathe((x + a * (w / 2 - .05), y + b * (d / 2 - .05), z), [(.010, 0), (.012, .02), (.009, .03), (.015, h * .30), (.018, h * .5), (.012, h * .54), (.021, h * .57), (.021, h * .61), (.014, h - .172)], 10)
def picture_light(K, c, z, y, w=.44):
    """The brass lamp over a framed picture (front of the frame at y)."""
    b = K.brass; b.tube([(c, y + .03, z + .02), (c, y - .02, z + .10), (c, y - .11, z + .125), (c, y - .17, z + .10)], .006, 6); G = []
    for a in np.linspace(-.3, math.pi + .3, 9): G.append([(c - w / 2, y - .17 - .024 * math.cos(a), z + .085 + .024 * math.sin(a)), (c + w / 2, y - .17 - .024 * math.cos(a), z + .085 + .024 * math.sin(a))])
    b.grid(G); K.lamp.brick(c - w / 2 + .01, c + w / 2 - .01, y - .186, y - .154, z + .074, z + .078)
    for s in (-1, 1): b.lathe((c + s * w / 2, y - .17, z + .085), [(0, 0), (.026, 0), (.026, .006), (.012, .012), (0, .014)], 12, axis=(s, 0, 0))
