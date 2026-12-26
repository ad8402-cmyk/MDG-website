"""Tools for the giant beauty kit: exact outlines swept round an axis or along a rounded box, pieces collected by material.

Every piece carries its true normals (gold, lacquer and pearl reflect cleanly with few triangles) and its own flat pattern in metres
(`uv`, `chart`), so objects_bake.py can lay all six objects out on one light map without stretching or stray seams."""
import json
from setlib import *

class Piece:
    """Points V, normals N, faces F; uv = one (u, v) in metres per face corner; chart = pattern number per face;
    turn = {chart: length once round} for patterns that close on themselves, ball = {chart: (centre, radius)} for pearls;
    pat = one 3-vector per point for the materials (grain, petals, strands); loose = faces that only borrow the light of the surface below."""
    def __init__(s, V, N, F, uv=None, chart=None, turn=None, ball=None, pat=None, loose=None):
        s.V, s.N, s.F = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), [tuple(int(a) for a in f) for f in F]; s.uv, s.chart, s.turn, s.ball = uv, list(chart) if chart is not None else [0] * len(s.F), turn or {}, ball or {}
        s.pat = np.array(s.V) if pat is None else np.asarray(pat, float); s.loose = [False] * len(s.F) if loose is None else list(loose)
        if s.uv is None: s.flat()
    def flat(s, d=None):
        """Lays the piece out as seen straight on (from its mean normal)."""
        n = Vector(d if d is not None else s.N.mean(0)).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); A = np.array([a, b]).T; q = s.V @ A; s.uv = [[tuple(q[i]) for i in f] for f in s.F]; s.chart = [0] * len(s.F); s.turn = {}; return s
    def move(s, M):
        m = np.array(M); s.V = s.V @ m[:3, :3].T + m[:3, 3]; s.N = s.N @ np.linalg.inv(m[:3, :3]); s.N = s.N / np.maximum(np.linalg.norm(s.N, axis=1, keepdims=True), 1e-12); s.ball = {k: (np.array(M @ Vector(c)), r) for k, (c, r) in s.ball.items()}
        if np.linalg.det(m[:3, :3]) < 0: s.F = [f[::-1] for f in s.F]; s.uv = [u[::-1] for u in s.uv]
        return s

def fillet(C, n=4, sharp=20):
    """Corners (radius, height[, rounding]) from the bottom centre outwards and up -> rows (r, z, nr, nz). Hard corners get two rows, one per face."""
    P = [np.array(c[:2], float) for c in C]; out = []
    def side(a, b): d = b - a; d = d / max(np.linalg.norm(d), 1e-12); return np.array((d[1], -d[0]))
    for i, c in enumerate(C):
        a = side(P[i - 1], P[i]) if i else None; b = side(P[i], P[i + 1]) if i < len(C) - 1 else None
        if a is None or b is None: out.append((*P[i], *(b if a is None else a))); continue
        f = c[2] if len(c) > 2 else 0; turn = math.degrees(math.acos(max(-1, min(1, float(a @ b)))))
        if turn < .5: out.append((*P[i], *a)); continue
        if not f:
            if turn < sharp: m = a + b; m /= np.linalg.norm(m); out.append((*P[i], *m))
            else: out += [(*P[i], *a), (*P[i], *b)]
            continue
        u, v = P[i - 1] - P[i], P[i + 1] - P[i]; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv
        t = min(f * math.tan(math.radians(turn) / 2), lu * .499, lv * .499); r = t / math.tan(math.radians(turn) / 2); s = P[i] + u * t
        sg = 1 if -u[0] * v[1] + u[1] * v[0] > 0 else -1; ctr = s - a * r * sg                 # the centre lies inside for outer corners
        k = 1 if f < .0036 else min(2, n) if f < .0125 else max(2, math.ceil(n * turn / 90)); a0 = math.atan2(a[1], a[0]); w = math.radians(turn) * sg
        for j in range(k + 1): q = a0 + w * j / k; m = np.array((math.cos(q), math.sin(q))); out.append((*(ctr + m * r * sg), *m))
    return out

def ring(n=48): a = np.arange(n) * TAU / n; return np.stack([0 * a, 0 * a, np.cos(a), np.sin(a)], 1)
def rbox(w, d, r, k=6):
    """Rounded rectangle seen from above, anticlockwise: points with their outward directions."""
    out = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(k + 1): a = math.pi / 2 * (q + j / k); out.append((sx * (w / 2 - r) + r * math.cos(a), sy * (d / 2 - r) + r * math.sin(a), math.cos(a), math.sin(a)))
    return np.array(out)
def sweep(loop, prof, lid=(False, False), wide=.045):
    """Runs the outline `prof` round `loop`; lid closes the first or last row with a flat face. Steep bands unroll, flat rings wider than `wide` lie down as rings."""
    L, P = np.asarray(loop, float), np.asarray(prof, float); n, k = len(L), len(P)
    X = L[None, :, 0] + L[None, :, 2] * P[:, :1]; Y = L[None, :, 1] + L[None, :, 3] * P[:, :1]; V = np.stack([X, Y, np.repeat(P[:, 1:2], n, 1)], 2).reshape(-1, 3)
    N = np.stack([L[None, :, 2] * P[:, 2:3], L[None, :, 3] * P[:, 2:3], np.repeat(P[:, 3:4], n, 1)], 2).reshape(-1, 3); F, uv, ch, turn = [], [], [], {}; axis = not np.any(L[:, :2])
    D = np.diff(P[:, :2], axis=0); S = np.hypot(*D.T); flat = np.abs(D[:, 0]) > np.abs(D[:, 1]); band = []; i = 0
    while i < k - 1:                                         # neighbouring steps of one kind belong together; short ones join what came before
        j = i
        while j < k - 1 and flat[j] == flat[i]: j += 1
        band.append([i, j, bool(flat[i]), float(np.abs(D[i:j, 0]).sum())]); i = j
    M = []
    for b in band:
        f = b[2] and b[3] > wide
        if M and M[-1][2] == f: M[-1][1] = b[1]
        else: M.append([b[0], b[1], f])
    for c, (a, b, f) in enumerate(M):
        s = np.r_[0, np.cumsum(S[a:b])]
        if not f:
            w = max(float((S[a:b] * (P[a:b, 0] + P[a + 1:b + 1, 0]) / 2).sum() / max(s[-1], 1e-9)), 1e-4) if axis else float(P[a, 0]); q = np.c_[L[:, 0] + L[:, 2] * w, L[:, 1] + L[:, 3] * w]; u = np.r_[0, np.cumsum(np.hypot(*(np.roll(q, -1, 0) - q).T))]; turn[c] = float(u[-1])
        for i in range(a, b):
            if S[i] < 1e-7: continue
            for j in range(n):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                if axis and P[i, 0] < 1e-7: q = [q[0], q[2], q[3]]
                elif axis and P[i + 1, 0] < 1e-7: q = [q[0], q[1], q[3]]
                F.append(tuple(r * n + t % n for r, t in q)); ch.append(c); uv.append([(X[r, t % n], Y[r, t % n]) for r, t in q] if f else [(u[t], s[r - a]) for r, t in q])
    c = len(M)
    if lid[0]: F.append(tuple(range(n - 1, -1, -1))); uv.append([(-X[0, j], Y[0, j]) for j in range(n - 1, -1, -1)]); ch.append(c)
    if lid[1]: F.append(tuple((k - 1) * n + j for j in range(n))); uv.append([(X[-1, j], Y[-1, j]) for j in range(n)]); ch.append(c - 1 if M[-1][2] else c + 1)
    return Piece(V, N, F, uv, ch, turn)
def turned(C, n=48, r=4, **k): return sweep(ring(n), fillet(C, r), **k)
def shut(p, r): p = list(p); p[-1] = (r, *p[-1][1:]); return p
def pad(h, soft=.008): return shut(fillet([(0, 0), (0, h, soft), (-.05, h)], 3), -.0145)

def grid_normals(P, closed=True):
    """Normals of a (rows, columns, 3) grid whose columns run anticlockwise and whose rows run upwards."""
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1) if closed else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); m = np.cross(du, dv); return m / np.maximum(np.linalg.norm(m, axis=2, keepdims=True), 1e-12)
def grid(P, N=None, closed=True, lay=None, cut=None):
    """Turns a (rows, columns, 3) grid into faces; closed = the last column meets the first. It unrolls sideways; rows from `cut` on are laid flat by `lay`(points) -> (u, v)."""
    k, n = P.shape[:2]; N = grid_normals(P, closed) if N is None else N; m = n if closed else n - 1; F, uv, ch = [], [], []; cut = k if lay is None else 0 if cut is None else cut
    q = P[:max(cut + 1, 2)]; u = np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 1) - q, axis=2).max(0))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; W = lay(P) if lay else None; p = P.reshape(-1, 3)
    for i in range(k - 1):
        for j in range(m):
            c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; I = [r * n + t % n for r, t in c]; keep = [a for a in range(4) if np.abs(p[I[a]] - p[I[a - 1]]).max() > 1e-7]
            if len(keep) > 2: F.append(tuple(I[a] for a in keep)); ch.append(int(i >= cut)); uv.append([(float(W[c[a][0], c[a][1] % n, 0]), float(W[c[a][0], c[a][1] % n, 1])) if i >= cut else (u[c[a][1]], v[c[a][0]]) for a in keep])
    return Piece(p, N.reshape(-1, 3), F, uv, ch, {0: float(u[-1])} if closed and cut else {})
def rod(P, r, n=10, up=(0, 0, 1), closed=False):
    """A round wire of radius r along the points P (closed: a ring)."""
    P = np.asarray([tuple(p) for p in P], float); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    if closed: P, T = np.vstack([P, P[:1]]), np.vstack([T, T[:1]])
    T = T / np.linalg.norm(T, axis=1, keepdims=True); a = np.arange(n) * TAU / n; u = np.asarray(up, float); U = u - (T @ u)[:, None] * T; U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-9); W = np.cross(U, T)
    D = np.cos(a)[None, :, None] * U[:, None] - np.sin(a)[None, :, None] * W[:, None]; return grid(P[:, None] + r * D, D)
def ball(r, n=20, k=12, squash=(1, 1, 1)):
    t = np.linspace(0, math.pi, k + 1); a = np.arange(n) * TAU / n; D = np.stack([np.sin(t)[:, None] * np.cos(a), np.sin(t)[:, None] * np.sin(a), -np.repeat(np.cos(t)[:, None], n, 1)], 2); q = np.asarray(squash, float); m = D / q
    b = grid(D * r * q, m / np.linalg.norm(m, axis=2, keepdims=True)); b.turn = {}; b.ball = {0: (np.zeros(3), r)}; return b
def knurl(R, z0, z1, n=36, deep=.006, side=38):
    """A grip band of n upright ridges with crisp flanks."""
    r = np.tile([R - deep, R, R, R - deep], n); s = np.tile([-1, -1, 1, 1], n) * math.radians(side)
    a = np.array([(j + e) * TAU / (2 * n) for j in range(2 * n) for e in (0, 1)]); P = np.array([[(q * math.cos(b), q * math.sin(b), z) for q, b in zip(r, a)] for z in (z0, z1)]); N = np.array([[(math.cos(b + t), math.sin(b + t), 0) for t, b in zip(s, a)]] * 2)
    F, uv = [], []; w = R * TAU / (2 * n)
    for j in range(2 * n): F.append((2 * j, 2 * j + 1, 4 * n + 2 * j + 1, 4 * n + 2 * j)); uv.append([(j * w, 0), ((j + 1) * w, 0), ((j + 1) * w, z1 - z0), (j * w, z1 - z0)])
    return Piece(P.reshape(-1, 3), N.reshape(-1, 3), F, uv, None, {0: 2 * n * w})
def split(me, angle=40, grow=52):
    """A Piece from any mesh: flat faces kept flat, hard edges kept hard, laid out in patches of similar direction."""
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle)); o = add('t', me); b = o.modifiers.new('w', 'WEIGHTED_NORMAL'); b.keep_sharp = True; b.weight = 100; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh()
    P = np.empty(len(e.vertices) * 3, 'f'); e.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float); I = np.empty(len(e.loops), 'i'); e.loops.foreach_get('vertex_index', I); N = np.array([c.vector for c in e.corner_normals], float); S = [(p.loop_start, p.loop_total) for p in e.polygons]; n = np.array([p.normal for p in e.polygons]); area = np.array([p.area for p in e.polygons])
    near = {}; ch = np.full(len(S), -1); uv = [None] * len(S); lim = math.cos(math.radians(grow)); c = 0
    for f, p in enumerate(e.polygons):
        for q in p.edge_keys: near.setdefault(q, []).append(f)
    keys = [p.edge_keys for p in e.polygons]
    for f in np.argsort(-area):
        if ch[f] >= 0: continue
        ch[f] = c; todo, got = [f], [f]
        while todo:
            for q in keys[todo.pop()]:
                for g in near[q]:
                    if ch[g] < 0 and n[g] @ n[f] > lim: ch[g] = c; todo.append(g); got.append(g)
        m = Vector((n[got] * area[got][:, None]).sum(0)).normalized(); a = m.orthogonal().normalized(); A = np.array([a, m.cross(a)]).T; Q = P[np.unique(np.concatenate([I[S[g][0]:sum(S[g])] for g in got]))] @ A; _, _, W = np.linalg.svd(Q - Q.mean(0), full_matrices=False); W = W if np.linalg.det(W) > 0 else W * [[1], [-1]]
        for g in got: uv[g] = [tuple(v) for v in P[I[S[g][0]:sum(S[g])]] @ A @ W.T]
        c += 1
    K, W = np.unique(np.round(np.c_[P[I], N], 5), axis=0, return_inverse=True); W = np.asarray(W).ravel(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return Piece(K[:, :3], K[:, 3:], [tuple(W[a:a + n].tolist()) for a, n in S], uv, ch.tolist())
def place(rot=(0, 0, 0), at=(0, 0, 0), then=None):
    """Matrix: turn by degrees about x, y, z, then move, then apply another matrix."""
    M = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4(); return then @ M if then else M
def aim(d):
    """Turns +z into the direction d."""
    return Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()

BASE = dict(pearl='#f3e6db', gold='#e6bd84', lacquer='#13161c', blush='#efaea2', bullet='#89223c', matte='#fbf4e8', powder='#ffffff', mirror='#eef3f5', shell='#ffffff', silver='#cfcac2', satin='#17191e', leather='#c4c4c6', glass='#10151d', hair='#ffffff', knot='#e9d6c2')
class Kit:
    """Collects pieces by material kind; done() makes one object per kind, origin at the foot of the thing."""
    def __init__(s, name, at): s.name, s.at, s.k = name, Vector(at), {}
    def add(s, kind, piece, M=None, tint=None, weight=1.):
        if M is not None: piece.move(M)
        piece.tint, piece.weight = tint, weight; s.k.setdefault(kind, []).append(piece); return s
    def done(s, stuff):
        out = []
        for kind, P in s.k.items():
            V, F, C, L, U, I, H, loose, info, o, c0 = [], [], [], [], [], [], [], [], [], 0, 0
            for p in P:
                V.append(p.V); F += [tuple(a + o for a in f) for f in p.F]; o += len(p.V); L.append(p.N[[a for f in p.F for a in f]]); U += [t for f in p.uv for t in f]; ids = {c: c0 + i for i, c in enumerate(sorted(set(p.chart)))}; I += [ids[c] for c in p.chart]; c0 += len(ids); H.append(p.pat); loose += p.loose
                t = p.tint; t = lin(BASE.get(t, t)) if isinstance(t, str) else t if t is not None else lin(BASE[kind]); C.append(np.broadcast_to(np.asarray(t, float), (len(p.V), 3)))
                for c in ids: info.append(dict(w=p.weight, turn=p.turn.get(c), ball=[*map(float, p.ball[c][0]), float(p.ball[c][1])] if c in p.ball else None))
            me = bpy.data.meshes.new(f'obj-{s.name}__{kind}'); me.from_pydata(np.vstack(V).tolist(), [], F); me.update(); n = len(me.vertices)
            c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.vstack(C), np.ones(n)].astype('f').ravel()); me.color_attributes.active_color = c; me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, 'f').ravel())
            me.attributes.new('chart', 'INT', 'FACE').data.foreach_set('value', np.array(I, 'i')); me.attributes.new('loose', 'BOOLEAN', 'FACE').data.foreach_set('value', loose); me.attributes.new('pat', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.vstack(H).astype('f').ravel())
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set(np.vstack(L).tolist()); a = add(me.name, me, stuff(kind)); a.location = s.at; a['charts'] = json.dumps(info); out.append(a)
        return out
