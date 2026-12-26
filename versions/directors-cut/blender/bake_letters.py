"""Outlines for the evening place: the letters MDG as clean closed lines and "Makeup & Hair" as pen strokes in writing order.

1  python3 bake_letters.py trace <Cinzel 500 .ttf> <Allura 400 .ttf>      needs fontTools and opencv-contrib-python (numpy)
2  <Blender's python> bake_letters.py unite                               joins the overlapping parts of each letter, thins out the points
Result: bake_letters.json, read by sets.py. Only needed again when the words or the typefaces change."""
import sys, os, json, heapq
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bake_letters.json')

# ------------------------------------------------------------------ 1 from the fonts
def outlines(font, words, steps=14):
    """Every glyph as flat polylines, set with the font's own kerning."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    class Flat(BasePen):
        def __init__(s, gs): super().__init__(gs); s.L = []
        def _moveTo(s, p): s.L.append([p])
        def _lineTo(s, p): s.L[-1].append(p)
        def _curveToOne(s, a, b, c):
            p = s.L[-1][-1]
            for i in range(1, steps + 1): t = i / steps; u = 1 - t; s.L[-1].append(tuple(u ** 3 * p[k] + 3 * u * u * t * a[k] + 3 * u * t * t * b[k] + t ** 3 * c[k] for k in (0, 1)))
        def _qCurveToOne(s, a, c):
            p = s.L[-1][-1]
            for i in range(1, steps + 1): t = i / steps; u = 1 - t; s.L[-1].append(tuple(u * u * p[k] + 2 * u * t * a[k] + t * t * c[k] for k in (0, 1)))
        def _closePath(s): pass
    f = TTFont(font); gs = f.getGlyphSet(); cm = f.getBestCmap(); names = [cm[ord(c)] for c in words]; kern = {}; x = 0; out = []
    for lk in (f['GPOS'].table.LookupList.Lookup if 'GPOS' in f else []):
        for st in lk.SubTable:
            st = st.ExtSubTable if st.LookupType == 9 else st
            if st.LookupType != 2: continue
            if st.Format == 1:
                for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                    for r in ps.PairValueRecord:
                        if r.Value1 is not None: kern.setdefault((g, r.SecondGlyph), getattr(r.Value1, 'XAdvance', 0) or 0)
            else:
                for a in names:
                    if a in st.Coverage.glyphs:
                        for b in names:
                            v = st.Class1Record[st.ClassDef1.classDefs.get(a, 0)].Class2Record[st.ClassDef2.classDefs.get(b, 0)].Value1
                            if v is not None and (a, b) not in kern: kern[(a, b)] = getattr(v, 'XAdvance', 0) or 0
    for i, n in enumerate(names): pen = Flat(gs); gs[n].draw(pen); out.append((words[i], [[(px + x, py) for px, py in L] for L in pen.L])); x += f['hmtx'][n][0] + (kern.get((n, names[i + 1]), 0) if i + 1 < len(names) else 0)
    return out, f['OS/2'].sCapHeight

# The way a hand would write it: every stroke is a list of points it passes, read off a picture of the thinned writing
# (two rows, first half above, second half below, scale .62). The trace snaps to the centre line and follows it.
STROKES = [
    (0, [(150, 130), (200, 115), (236, 95), (247, 92)]),
    (0, [(272, 46), (247, 92), (238, 150), (205, 215), (150, 350), (55, 435), (37, 400), (120, 275), (190, 215), (236, 157), (262, 149), (375, 80), (445, 170), (414, 352), (414, 368)]),
    (0, [(414, 368), (414, 352), (432, 346), (540, 180), (655, 80), (598, 330), (625, 397), (690, 362), (722, 340), (732, 345)]),
    (0, [(938, 237), (890, 220), (780, 280), (732, 345), (740, 380), (765, 393), (850, 325), (888, 298), (899, 297)]),
    (0, [(925, 265), (899, 297), (889, 350), (910, 398), (1000, 330), (1052, 267), (1070, 265)]),
    (0, [(1070, 265), (1085, 228), (1097, 215), (1150, 110), (1240, 33), (1275, 60), (1200, 180), (1112, 220), (1086, 228), (1070, 265), (1046, 360), (1013, 405)]),
    (0, [(1050, 358), (1097, 309), (1112, 287), (1160, 245), (1205, 222)]),
    (0, [(1110, 290), (1109, 306), (1150, 420), (1230, 485), (1275, 460), (1255, 422)]),
    (0, [(1283, 324), (1360, 290), (1395, 240), (1370, 220), (1250, 300), (1236, 360), (1285, 402), (1390, 350), (1425, 324), (1436, 322)]),
    (0, [(1505, 240), (1470, 265), (1436, 322), (1435, 350), (1470, 393), (1530, 345), (1566, 298), (1583, 300)]),
    (0, [(1632, 226), (1583, 300), (1572, 350), (1590, 397), (1660, 360), (1702, 324), (1716, 320)]),
    (0, [(1755, 217), (1720, 315), (1692, 392), (1645, 520), (1600, 603)]),
    (0, [(1722, 320), (1760, 275), (1840, 227), (1876, 265), (1850, 330), (1720, 397), (1694, 393)]),
    (1, [(455, 777), (452, 745), (467, 716)]),
    (1, [(495, 700), (467, 716), (395, 683), (325, 740), (345, 810), (376, 861)]),
    (1, [(376, 861), (300, 866), (205, 960), (300, 1048), (450, 1010), (515, 900), (502, 846)]),
    (1, [(375, 992), (362, 940), (440, 875), (502, 846), (550, 815), (558, 773)]),
    (1, [(880, 770), (950, 737), (970, 729), (976, 728)]),
    (1, [(1003, 683), (976, 728), (938, 855), (820, 1060), (730, 1108), (678, 1068)]),
    (1, [(770, 945), (775, 890), (850, 852), (937, 858), (1000, 869), (1106, 889), (1180, 880), (1203, 862)]),
    (1, [(1265, 698), (1230, 688), (1170, 755), (1112, 885), (1080, 1000), (1105, 1037), (1170, 1000), (1205, 977), (1218, 977)]),
    (1, [(1425, 872), (1380, 855), (1260, 920), (1218, 977), (1225, 1015), (1250, 1028), (1320, 985), (1370, 937), (1386, 933)]),
    (1, [(1410, 902), (1386, 933), (1376, 990), (1395, 1033), (1460, 990), (1506, 948), (1524, 946)]),
    (1, [(1563, 872), (1524, 946), (1515, 1010), (1540, 1033), (1600, 990), (1700, 868), (1712, 850), (1742, 802)]),
    (1, [(1675, 853), (1712, 851), (1779, 866), (1712, 980), (1725, 1031), (1790, 1000), (1850, 938)]),
    (1, [(1588, 809), (1605, 800), (1625, 768)]),
]
def strokes(font, words):
    """Fills the writing, thins it to one-pixel lines and walks along them: x, y and half the pen's width for every point."""
    import cv2
    G, _ = outlines(font, words); P = np.concatenate([np.array(L) for _, g in G for L in g]); lo, hi = P.min(0), P.max(0); W, H = int(hi[0] - lo[0]) + 80, int(hi[1] - lo[1]) + 80; im = np.zeros((H, W), 'u1')
    for _, g in G: a = np.zeros((H, W), 'u1'); cv2.fillPoly(a, [np.round((np.array(L) - lo + 40) * 16).astype('i') for L in g], 255, shift=4); im |= a
    sk = cv2.ximgproc.thinning(im) > 0; dt = cv2.distanceTransform(im, cv2.DIST_L2, 5); ys, xs = np.nonzero(sk); Q = np.c_[xs, ys]; half = W // 2
    def snap(x, y, row): q = np.array([x / .62 + (half if row else 0), H - 1 - (y / .62 - (H if row else 0))]); return tuple(int(v) for v in Q[np.argmin(((Q - q) ** 2).sum(1))])
    def path(a, b):
        D = {a: 0.}; prev = {}; q = [(0., a)]
        while q:
            d, p = heapq.heappop(q)
            if p == b: break
            for dx, dy in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
                r = (p[0] + dx, p[1] + dy)
                if 0 <= r[0] < W and 0 <= r[1] < H and sk[r[1], r[0]] and d + (dx * dx + dy * dy) ** .5 < D.get(r, 1e18): D[r] = d + (dx * dx + dy * dy) ** .5; prev[r] = p; heapq.heappush(q, (D[r], r))
        o = [b]
        while o[-1] != a: o.append(prev[o[-1]])
        return o[::-1]
    def blur(v, s): k = int(s * 3); g = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); return np.convolve(np.r_[2 * v[0] - v[1:k + 1][::-1], v, 2 * v[-1] - v[-k - 1:-1][::-1]], g / g.sum(), 'valid') if len(v) > k + 1 else v
    out = []
    for row, way in STROKES:
        q = [snap(x, y, row) for x, y in way]; p = [q[0]]
        for a, b in zip(q, q[1:]): p += path(a, b)[1:]
        p = np.array(p, float); p = p[np.r_[True, (np.diff(p, axis=0) != 0).any(1)]]; r = dt[p[:, 1].astype(int), p[:, 0].astype(int)]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(int(s[-1] / 4), 8); t = np.linspace(0, s[-1], n); X, Y, R = np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1]), np.interp(t, s, r)
        g = min(7, (n - 2) / 3.2); out.append(np.c_[blur(X, g) - 40 + lo[0], blur(Y, g) - 40 + lo[1], blur(R, min(12, (n - 2) / 3.2))])
    return out, float(hi[0] - lo[0])
def trace(cinzel, allura):
    G, cap = outlines(cinzel, 'MDG'); S, width = strokes(allura, 'Makeup & Hair'); json.dump(dict(cap=cap, letters=[dict(c=c, loops=g) for c, g in G], script=[s.round(1).tolist() for s in S], scriptWidth=round(width, 1), raw=True), open(OUT, 'w'), separators=(',', ':'))

# ------------------------------------------------------------------ 2 one clean line per letter
def area(P): x, y = np.array(P).T; return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
def winding(p, L):
    x, y = p; P = np.array(L); x0, y0 = P.T; x1, y1 = np.roll(P, -1, 0).T; s = (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0); return int(np.sum((y0 <= y) & (y1 > y) & (s > 0))) - int(np.sum((y0 > y) & (y1 <= y) & (s < 0)))
def union(loops):
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    V = [Vector(p) for L in loops for p in L]; E = []; k = 0
    for L in loops: n = len(L); E += [(k + i, k + (i + 1) % n) for i in range(n)]; k += n
    v, _, f, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); edges = set()
    for t in f:
        c = sum((v[i] for i in t), Vector((0, 0))) / len(t)
        if sum(winding(c, L) for L in loops): t = list(t) if area([v[i] for i in t]) > 0 else list(t)[::-1]; edges |= set(zip(t, t[1:] + t[:1]))
    B = {i: j for i, j in edges if (j, i) not in edges}; out = []
    while B:
        s = next(iter(B)); o = [s]; n = B.pop(s)
        while n != s: o.append(n); n = B.pop(n)
        out.append([tuple(v[i]) for i in o])
    return [L for L in out if abs(area(L)) > 30]
def tidy(L, tol=.45):
    """Straight runs get two points, curves as few as the eye allows (tol in font units)."""
    P = np.array(L); P = P[np.hypot(*(P - np.roll(P, 1, 0)).T) > .8]; again = True
    while again:
        again = skip = False; q = []; n = len(P)
        for i in range(n):
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]; d = abs((c - a)[0] * (b - a)[1] - (c - a)[1] * (b - a)[0]) / max(np.hypot(*(c - a)), 1e-9)
            if d < .05 and not skip and (b - a) @ (c - b) > 0: skip = again = True; continue
            q.append(b); skip = False
        P = np.array(q)
    n = len(P); d = np.roll(P, -1, 0) - P; l = np.hypot(*d.T); e = np.roll(d, 1, 0); ang = np.degrees(np.arctan2(e[:, 0] * d[:, 1] - e[:, 1] * d[:, 0], (e * d).sum(1))); fix = {i for i in range(n) if abs(ang[i]) > 22 or (abs(ang[i]) > 4 and min(l[i - 1], l[i]) > 90)} | {k % n for i in range(n) if l[i] > 60 for k in (i, i + 1)}; fix = sorted(fix) if len(fix) > 1 else [0, n // 2]; out = []
    for a, b in zip(fix, fix[1:] + [fix[0] + n]):
        seg = P[[k % n for k in range(a, b + 1)]]
        if len(seg) == 2: out.append(seg[0]); continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(seg, axis=0).T))]; t = np.linspace(0, s[-1], max(2, round(s[-1] / 11)) * 8 + 1); X = np.c_[np.interp(t, s, seg[:, 0]), np.interp(t, s, seg[:, 1])]
        for _ in range(26): X[1:-1] = X[1:-1] * .5 + (X[:-2] + X[2:]) * .25
        i = 0
        while i < len(X) - 1:
            out.append(X[i]); j = i + 1
            while j < len(X) - 1:
                q = X[i:j + 2]; c = q[-1] - q[0]
                if (np.abs(c[0] * (q[:, 1] - q[0, 1]) - c[1] * (q[:, 0] - q[0, 0])) / max(np.hypot(*c), 1e-9)).max() > tol: break
                j += 1
            i = j
    return np.round(out, 2).tolist()
def unite():
    import bpy                                               # brings mathutils along
    J = json.load(open(OUT))
    for l in J['letters']: l['loops'] = [tidy(L) for L in sorted(union(l['loops']), key=lambda L: -abs(area(L)))]; print(l['c'], [len(L) for L in l['loops']])
    J.pop('raw', None); json.dump(J, open(OUT, 'w'), separators=(',', ':'))
if __name__ == '__main__': unite() if sys.argv[1] == 'unite' else trace(*sys.argv[2:4])
