"""Turns one place of the set into files for the page:  python bake.py <zone> [--final] [--size 2048] [--soft .75] [--spp 48] [--threads 3] [--dry | --test | --post]

1 build the place and its neighbours   2 give every visible face group its own island on one light map (density follows the cameras)
3 bake three pictures: direct sun, direct sky, everything that bounces   4 fill, denoise, encode   5 write the geometry and the numbers.
Format: README.md. Work files go to $DC_WORK (default: a temporary folder)."""
import sys, os, json, time, subprocess, tempfile, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
from mathutils.bvhtree import BVHTree
WORK = os.environ.get('DC_WORK') or tempfile.mkdtemp(); os.makedirs(WORK, exist_ok=True); SET = os.path.join(VERSION, 'set'); os.makedirs(SET, exist_ok=True)
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
PAD = 5                                                              # empty pixels round every island

# ------------------------------------------------------------------ 1 what stands where
def receivers(zone):
    """Objects of this zone in the order they were built (everything that carries islands)."""
    before = set(bpy.data.objects); [f() for f in ZONES[zone]['build']]; return [o for o in bpy.data.objects if o not in before and 'islands' in o]
def neighbours(zone):
    for f in ZONES[zone].get('near', []): f()

# ------------------------------------------------------------------ 2 islands
def read(o):
    me = o.data; n = len(me.loops); k = len(me.polygons); g = lambda a, w, t, m: (lambda b: (me.attributes[a].data.foreach_get(t, b), b.reshape(-1, w) if w > 1 else b)[1])(np.empty(m * w, 'i' if t == 'value' else 'f'))
    P = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); vi = np.empty(n, 'i'); me.loops.foreach_get('vertex_index', vi); st = np.empty(k, 'i'); me.polygons.foreach_get('loop_start', st); ct = np.empty(k, 'i'); me.polygons.foreach_get('loop_total', ct)
    M = np.array(o.matrix_world); R = M[:3, :3]; uv = np.empty(n * 2, 'f'); me.uv_layers['UVMap'].data.foreach_get('uv', uv)
    return dict(o=o, local=P[vi], P=P[vi] @ R.T + M[:3, 3], N=g('nrm', 3, 'vector', n) @ R.T, Nl=g('nrm', 3, 'vector', n), lm=g('lm', 2, 'vector', n), lp=g('lp', 2, 'vector', n), C=g('Col', 4, 'color', n)[:, :3], U=uv.reshape(-1, 2), isl=g('island', 1, 'value', k), bed=g('bed', 1, 'value', k), st=st, ct=ct, meta=json.loads(o['islands']))
def tree_of(objs):
    V, F = [], []
    for o in objs:
        M = o.matrix_world; k = len(V); V += [M @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)
def seen(D, bvh, views, rng):
    """For every island: the sharpest view any camera has of it, in pixels per metre (0 = nobody sees it)."""
    out = {}
    for i in np.unique(D['isl']):
        fs = np.nonzero(D['isl'] == i)[0]; pts, nr = [], []
        for f in fs:
            c = D['P'][D['st'][f]:D['st'][f] + D['ct'][f]]; m = D['N'][D['st'][f]:D['st'][f] + D['ct'][f]]; a = np.linalg.norm(np.cross(c[1] - c[0], c[2] - c[0])); k = max(2 + int(min(40, a * 5)), 60 // len(fs))
            w = rng.dirichlet(np.ones(len(c)) * .7, k); pts.append(w @ c); nr.append(w @ m)
        pts, nr = np.concatenate(pts), np.concatenate(nr)
        if len(pts) > 260: q = rng.choice(len(pts), 260, replace=False); pts, nr = pts[q], nr[q]
        best = 0.; hits = 0
        for v in views:
            d = v['pos'] - pts; L = np.linalg.norm(d, axis=1); ok = np.einsum('ij,ij->i', d, nr) > 1e-3 * L; z = -(d @ v['fwd']); x = -(d @ v['right']); y = -(d @ v['up']); t = v['tan']; m = v['room']
            ok &= z > .15; zz = np.maximum(z, .15); ok &= np.abs(x / zz / t - 2 * v['shift'][0]) < v['asp'] * m; ok &= np.abs(y / zz / t - 2 * v['shift'][1]) < m
            idx = np.nonzero(ok)[0]
            if not len(idx): continue
            px = v['px'] / (2 * t) / np.maximum(z[idx], .6); order = np.argsort(-px); good = 0
            for j in order[:40]:
                if px[j] <= best and hits > 0: break
                p = Vector(pts[idx[j]] + nr[idx[j]] * .004); r = Vector(v['pos']) - p; h = bvh.ray_cast(p, r.normalized(), r.length)
                if h[0] is None: hits += 1; best = max(best, float(px[j])); break
        out[int(i)] = best
    return out
def glimpsed(D, objs, bvh, views, n=80):
    """The same question the other way round: rays through every camera picture. Finds the narrow strips that the points on the faces miss."""
    home = {d['o'].name: k for k, d in enumerate(D)}; back = []; out = [{} for _ in D]
    for o in objs: k = home.get(o.name, -1); back += [(k, i) for i in range(len(o.data.polygons))]
    for v in views:
        t = v['tan'] * v['room']; nx = max(int(n * min(v['asp'], 1.4)), 24); ny = max(int(nx / v['asp']), 24); p = Vector(v['pos']); f, r, u = (Vector(v[k]) for k in ('fwd', 'right', 'up')); sx, sy = 2 * v['shift'][0] * v['tan'], 2 * v['shift'][1] * v['tan']
        for j in range(ny):
            q = f + u * (((j + .5) / ny * 2 - 1) * t + sy)
            for i in range(nx):
                h = bvh.ray_cast(p, (q + r * (((i + .5) / nx * 2 - 1) * t * v['asp'] + sx)).normalized(), 260.)
                if h[2] is None: continue
                k, a = back[h[2]]
                if k >= 0: c = int(D[k]['isl'][a]); z = max((h[0] - p).dot(f), .6); out[k][c] = max(out[k].get(c, 0.), v['px'] / (2 * v['tan']) / z)
    return out
def look_at(pos, look, fov, shift, asp, px, room=1.25):
    f = Vector(look) - Vector(pos); f.normalize(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f); return dict(pos=np.array(pos, 'd'), fwd=np.array(f), right=np.array(r), up=np.array(u), tan=math.tan(math.radians(fov) / 2), shift=shift, asp=asp, px=px, room=room)
TRACKS = dict(fore=['forecourt'], court=['forecourt', 'court', 'gallery'], gallery=['court', 'gallery', 'arcade'], arcade=['gallery', 'arcade', 'founder'], water=['water'], dusk=['dusk'])
def views(zone):
    """Every place the page's camera can be in (set/cams.json, with steps in between), for wide, square and tall windows. Without that file: the list in sets.py."""
    p = os.path.join(SET, 'cams.json'); out = []
    if not os.path.exists(p): return [look_at(*v, 2.37, 1080) for v in ZONES[zone]['wide']] + [look_at(*v, .62, 1864) for v in ZONES[zone]['tall']]
    J = json.load(open(p)); T = [J[n] for n in TRACKS[zone] if n in J]; sets_ = [(16 / 9, 1080, lambda c: c['wide']), (860 / 1864, 1864, lambda c: c['tall'])]
    for m in T[0].get('more', []): sets_.append((m['a'], 1080 if m['wide'] else 1600, lambda c, a=m['a'], w=m['wide']: next((q['keys'] for q in c.get('more', []) if q['a'] == a and q['wide'] == w), c['wide' if w else 'tall'])))
    flat = lambda k: [*k['pos'], *k['look'], k['fov'], *k['shift']]
    for asp, px, get in sets_:
        K = [flat(k) for c in T for k in get(c)]
        for i, k in enumerate(K):
            for t in ((0., 1 / 3, 2 / 3) if i + 1 < len(K) else (0.,)): v = [x + (y - x) * t for x, y in zip(k, K[min(i + 1, len(K) - 1)])]; out.append(look_at(v[:3], v[3:6], v[6], v[7:9], asp, px, 1.12))
    return out

def pack(R, W, H):
    """Skyline packing of (w, h) boxes, tallest first; returns places or None."""
    order = sorted(range(len(R)), key=lambda i: (-R[i][1], -R[i][0])); sky = [(0, 0, W)]; out = [None] * len(R)
    for i in order:
        w, h = R[i]; best = None
        for k in range(len(sky)):
            x = sky[k][0]
            if x + w > W: break
            y = 0; j = k; left = w
            while left > 0: y = max(y, sky[j][1]); left -= sky[j][2] - max(0, x - sky[j][0]); j += 1
            if y + h <= H and (best is None or (y + h, x) < best[:2]): best = (y + h, x, y)
        if best is None: return None
        _, x, y = best; out[i] = (x, y); new = []
        for sx, sy, sw in sky:
            a, b = max(sx, x), min(sx + sw, x + w)
            if a >= b: new.append((sx, sy, sw)); continue
            if sx < x: new.append((sx, sy, x - sx))
            if sx + sw > x + w: new.append((x + w, sy, sx + sw - x - w))
        new.append((x, y + h, w)); new.sort(); sky = []
        for s in new:
            if sky and sky[-1][1] == s[1] and sky[-1][0] + sky[-1][2] == s[0]: sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else: sky.append(s)
    return out
def layout(I, W, H, top, low):
    """Finds the finest common density at which all islands fit. I = [need (px/m), weight, u0, u1, v0, v1, pu, pv]"""
    def boxes(k):
        out = []
        for need, w, u0, u1, v0, v1, pu, pv in I:
            d = min(max(min(need, top) * w * k, low), top); du = min(d, (W - 2 * PAD - pu - 2) / max(u1 - u0, 1e-6)); dv = min(d, (H - 2 * PAD - pv - 2) / max(v1 - v0, 1e-6)); a = math.ceil((u1 - u0) * du + pu - 1e-6) + 2 * PAD; b = math.ceil((v1 - v0) * dv + pv - 1e-6) + 2 * PAD; turn = b > a and a < H and b <= W
            out.append((b if turn else a, a if turn else b, du, dv, turn))
        return out
    lo, hi, best = .02, 3., None
    for _ in range(16):
        k = math.sqrt(lo * hi); B = boxes(k); p = pack([b[:2] for b in B], W, H) if sum(b[0] * b[1] for b in B) <= W * H else None
        if p: lo, best = k, (k, B, p)
        else: hi = k
    return best

def assign(zone, objs, W, H, top=150., low=6.):
    rng = np.random.default_rng(3); bpy.context.view_layer.update(); D = [read(o) for o in objs]; solid = [o for o in bpy.data.objects if o.type == 'MESH' and not o.get('open')]; bvh = tree_of(solid); V = views(zone); I, ref = [], []; drop = saved = 0; G = glimpsed(D, solid, bvh, V)
    for d, g in zip(D, G):
        px = seen(d, bvh, V, rng); new = [i for i in g if px.get(i, 0) <= 0]; saved += len(new); new and log('rays found', d['o'].name, [(int(i), round(g[i])) for i in new]); px = {i: max(v, g.get(i, 0.)) for i, v in px.items()}; d['uv'] = np.zeros((len(d['P']), 2)); d['keep'] = np.zeros(len(d['isl']), bool); fl = np.repeat(np.arange(len(d['ct'])), d['ct']); d['fl'] = fl
        for i, need in px.items():
            m = d['meta'][i]; need = max(need, m.get('least', 0.))
            if not m['bake']: d['keep'][d['isl'] == i] = True; continue
            if need <= 0 or m['w'] <= 0: drop += 1; continue
            q = d['isl'][fl] == i; a, p = d['lm'][q], d['lp'][q]; I.append((need, m['w'], a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), p[:, 0].max(), p[:, 1].max())); ref.append((d, i, q))
    k, B, P = layout(I, W, H, top, low); used = 0
    for (need, w, u0, u1, v0, v1, pu, pv), (bw, bh, du, dv, turn), (x, y), (d, i, q) in zip(I, B, P, ref):
        a = (d['lm'][q][:, 0] - u0) * du + d['lp'][q][:, 0] + PAD; b = (d['lm'][q][:, 1] - v0) * dv + d['lp'][q][:, 1] + PAD; a, b = (b, a) if turn else (a, b); d['uv'][q] = np.c_[(x + a) / W, (y + b) / H]; d['keep'][d['isl'] == i] = True; used += bw * bh; d.setdefault('dens', {})[i] = (round(du), round(dv))
    log(f'{len(I)} islands ({saved} found by the rays only), {drop} never seen, atlas {used / W / H:.0%} full, k {k:.2f}'); return D

# ------------------------------------------------------------------ 3 bake
def one_mesh(name, D, keep, door=False):
    """Joins the faces that are (or are not) on the light map into one object for the baker. The door leaves get their own object:
    they are lit in their closed place, but no light is ever blocked by them."""
    V, F, U, C, N = [], [], [], [], []; k = 0
    for d in D:
        if d['o']['kind'] in ('glow', 'water') or (keep and d['o']['kind'] == 'fine') or bool(d['o'].get('open')) != door: continue
        for f in np.nonzero((d['keep'] & (d['bed'] == 0)) if keep else ((~d['keep'] | (d['o']['kind'] == 'fine')) & (d['bed'] == 0)))[0]:
            s, c = d['st'][f], d['ct'][f]; r = slice(s, s + c); V.append(d['P'][r]); U.append(d['uv'][r]); C.append(d['C'][r]); N.append(d['N'][r]); F.append(tuple(range(k, k + c))); k += c
    if not V: return None
    V, U, C, N = [np.concatenate(a) for a in (V, U, C, N)]; me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); l = me.uv_layers.new(name='light'); l.data.foreach_set('uv', U.astype('f').ravel())
    me.attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); me.normals_split_custom_set([tuple(v) for v in N]); o = add(name, me, paint())
    if door: o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return o
def bake(objs, *a): return sum(bake_one(o, *a) for o in objs)
def bake_one(o, W, H, spp, direct, indirect, bounces=6):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = bounces; s.cycles.diffuse_bounces = bounces; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 2
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 6; s.render.threads_mode = 'FIXED'; s.render.threads = THREADS; s.cycles.use_auto_tile = False; s.cycles.seed = 7
    im = bpy.data.images.new('bake', W, H, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for m in {q.material for q in o.material_slots}:
        t = m.node_tree; n = t.nodes.get('target') or t.nodes.new('ShaderNodeTexImage'); n.name = 'target'; n.image = im; t.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; f = set(); f |= {'DIRECT'} if direct else set(); f |= {'INDIRECT'} if indirect else set(); t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=f, margin=0, use_clear=True, target='IMAGE_TEXTURES'); a = np.empty(W * H * 4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); log('baked', '+'.join(sorted(f)), spp, 'spp', round(time.time() - t0), 's'); return a.reshape(H, W, 4)[..., :3].copy()
def fine_mesh(D):
    """All small pieces of the place as one object with loose corners: the light is measured at each of them."""
    V, N = [], []; F = []; k = 0
    for d in D:
        if d['o']['kind'] != 'fine': continue
        V.append(d['P']); N.append(d['N']); F += [tuple(range(k + s, k + s + c)) for s, c in zip(d['st'], d['ct'])]; k += len(d['P'])
    if not k: return None
    V, N = np.concatenate(V), np.concatenate(N); me = bpy.data.meshes.new('fine'); me.from_pydata([tuple(v) for v in V + N * .0015], [], F); me.attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.full(k * 4, .8, 'f')); me.color_attributes.new('Lit', 'FLOAT_COLOR', 'CORNER'); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); me.normals_split_custom_set([tuple(v) for v in N]); me.color_attributes.active_color = me.color_attributes['Lit']; o = add('fine-bake', me, paint()); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def fine_light(o, spp, direct, indirect, bounces):
    """Light at the corners of the small pieces."""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = s.cycles.diffuse_bounces = bounces; s.cycles.sample_clamp_indirect = 6; s.render.threads_mode = 'FIXED'; s.render.threads = THREADS; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; f = ({'DIRECT'} if direct else set()) | ({'INDIRECT'} if indirect else set()); t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=f, target='VERTEX_COLORS'); n = len(o.data.loops); a = np.empty(n * 4, 'f'); o.data.color_attributes['Lit'].data.foreach_get('color', a); a = a.reshape(n, 4)[:, :3].astype('f8'); log('small pieces', '+'.join(sorted(f)), spp, 'spp', n, 'corners', round(time.time() - t0), 's'); return a
def share(D, a):
    """Corners in the same place that face the same way share their average: that takes most of the noise away."""
    P = np.concatenate([d['P'] for d in D if d['o']['kind'] == 'fine']); N = np.concatenate([d['N'] for d in D if d['o']['kind'] == 'fine']); _, i = np.unique(np.c_[np.round(P, 3), np.round(N, 1)], axis=0, return_inverse=True); i = i.ravel(); c = np.bincount(i); return np.stack([np.bincount(i, a[:, k]) / c for k in range(a.shape[1])], 1)[i]
def coverage(D, W, H):
    """Which texel centres lie on an island face, and on which island."""
    ids = np.zeros((H, W), 'i'); n = 0
    for d in D:
        for i in np.unique(d['isl'][d['keep']]):
            if not d['meta'][i]['bake'] or d['o']['kind'] in ('water', 'fine'): continue
            n += 1
            for f in np.nonzero(d['keep'] & (d['isl'] == i))[0]:
                q = d['uv'][d['st'][f]:d['st'][f] + d['ct'][f]] * (W, H)
                for t in range(1, len(q) - 1): raster(ids, q[0], q[t], q[t + 1], n)
    return ids
def raster(ids, a, b, c, n):
    H, W = ids.shape; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + .5).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); A = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if abs(A) < 1e-9: return
    w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / A; w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / A; e = 1e-6; m = (w1 >= -e) & (w2 >= -e) & (w1 + w2 <= 1 + e); ids[y0:y1, x0:x1][m] = n
def spread(ids, ok):
    """Nearest good texel for every texel (inside an island only from the same island)."""
    H, W = ids.shape; Y, X = np.meshgrid(np.arange(H), np.arange(W), indexing='ij'); src = np.where(ok, Y * W + X, -1); own = np.where(ids > 0, ids, 0); dist = np.where(ok, 0., 1e18); lab = np.where(ok, ids, 0)
    def step(dy, dx):
        nonlocal src, dist, lab
        s = np.full_like(src, -1); l = np.zeros_like(lab); a = slice(max(dy, 0), H + min(dy, 0)); b = slice(max(-dy, 0), H + min(-dy, 0)); c = slice(max(dx, 0), W + min(dx, 0)); e = slice(max(-dx, 0), W + min(-dx, 0)); s[a, c] = src[b, e]; l[a, c] = lab[b, e]
        d = np.where(s >= 0, (s // W - Y) ** 2. + (s % W - X) ** 2., 1e18); g = (d < dist) & ((own == 0) | (own == l)); src = np.where(g, s, src); dist = np.where(g, d, dist); lab = np.where(g, l, lab)
    for k in [1, 1, 1, 2, 4, 8, 16, 32, 64, 128, 64, 32, 16, 8, 4, 2, 1, 1]:
        for dy, dx in ((k, 0), (-k, 0), (0, k), (0, -k), (k, k), (-k, k), (k, -k), (-k, -k)): step(dy, dx)
    return np.where(src >= 0, src, 0).ravel()
def beside(ids):
    """For the eight neighbours of every texel: a function that fetches a picture from there, and where that neighbour lies on the same island."""
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)): yield (lambda a, dy=dy, dx=dx: np.roll(a, (dy, dx), (0, 1))), np.roll(ids, (dy, dx), (0, 1)) == ids
def lit(ids, ok, a, least=.06):
    """What lies hidden behind a frame still catches a stray ray here and there. Such texels show less than a few per cent of their island's light: they are no witnesses."""
    y = a.mean(2); n = ids.max() + 1; top = np.zeros(n, 'f4'); at = np.argwhere(ok); i = ids[ok]; v = y[ok]; o = np.lexsort((v, i)); i, v = i[o], v[o]; cut = np.searchsorted(i, np.arange(n + 1))
    for k in range(1, n):
        if cut[k + 1] > cut[k]: top[k] = v[cut[k] + int((cut[k + 1] - cut[k]) * .9)]
    return ok & (y > least * top[ids])
def trusted(ids, ok, a=None):
    """A texel that lies half under another solid got half the light and would draw a ragged dark line along the contact: it takes its neighbours' light instead.
    Not from far away, though: where no good texel lies within two steps (in a groove, on a narrow strip) it keeps its own, unless it is far darker than the others
    around it on its island (a = their light): on a rim thinner than a texel one such witness would speak for a whole stretch and show as a dash."""
    bad = (ids > 0) & ~ok; g = bad.copy()
    for at, same in beside(ids): g |= at(bad) & same
    new = ok & ~g; near = new
    for _ in range(2):
        q = near.copy()
        for at, same in beside(ids): q |= at(near) & same
        near = q
    keep = new | (ok & ~near)
    if a is not None:
        y = a.mean(2); out = []
        for i, j in np.argwhere(ok & ~near):
            w = lambda r: (slice(max(i - r, 0), i + r + 1), slice(max(j - r, 0), j + r + 1)); own = lambda r: keep[w(r)] & (ids[w(r)] == ids[i, j])
            if own(3).sum() < 4 and own(11).sum() > 5 and y[i, j] < .6 * np.median(y[w(11)][own(11)]): out.append((i, j))
        for i, j in out: keep[i, j] = False
    return keep
def veiled(ids, ok, a, share=.25, reach=8):
    """What lies behind an arch frame or a skirting still gets a tenth of the light, and beside open wall that reads as a dark ragged edge. A texel counts as hidden when it shows less than
    a quarter of the brightest calm light a few texels away and its neighbours are as dark; a single dark speck is only noise and stays a witness."""
    y = np.where(ids > 0, a.mean(2), 0); s, n = y.copy(), (ids > 0).astype('f4')
    for at, same in beside(ids): s += at(y) * same; n += same & (ids > 0)
    top = s / np.maximum(n, 1)
    for _ in range(reach):
        q = top.copy()
        for at, same in beside(ids): q = np.maximum(q, at(top) * same)
        top = q
    dark = (ids > 0) & ((y < share * top) | (y <= 3e-7)); near = np.zeros(ids.shape, 'i1')
    for at, same in beside(ids): near += at(dark) & same
    near2 = np.zeros(ids.shape, 'i1'); firm = dark & (near >= 3)
    for at, same in beside(ids): near2 += at(firm) & same
    hid = (firm & (near2 >= 2)) | ((ids > 0) & (near2 >= 6)); return (ids > 0) & ~hid & (ok | (y > 0))
def opened(ids, ok):
    """Specks of noise inside an open surface (most of their neighbours are good) count as good."""
    n = np.zeros(ids.shape, 'i1')
    for at, same in beside(ids): n += at(ok) & same
    return (ids > 0) & (n >= 5)
def straight(ids, ok, wide=5):
    """The border between seen and hidden runs straight in the building; in the noise single texels jump to the other side of it and would draw dots. Not on islands of a few texels' width."""
    n = int(ids.max()) + 1; y, x = np.nonzero(ids > 0); k = ids[y, x]; lo = np.full((n, 2), 10 ** 9); hi = np.zeros((n, 2), 'i8')
    for j, v in enumerate((y, x)): np.minimum.at(lo[:, j], k, v); np.maximum.at(hi[:, j], k, v)
    big = (np.bincount(k, minlength=n) / np.maximum((hi - lo + 1).max(1), 1) >= wide)[ids] & (ids > 0); m = ok
    for _ in range(4):
        c = np.zeros(ids.shape, 'i1')
        for at, same in beside(ids): c += at(m) & same
        m = np.where(big, (c >= 5) | (m & (c >= 4)), m)
    return m
def rims(ids, ok, wide=12):
    """The outermost row of an island lies half under its neighbour (a skirting on the floor, a wall behind a skirting) and still catches stray light, so it passes for a good one:
    on islands that are wide enough it is left out and takes the light of the row beside it."""
    n = int(ids.max()) + 1; y, x = np.nonzero((ids > 0) & ok); k = ids[y, x]; lo = np.full((n, 2), 10 ** 9); hi = np.zeros((n, 2), 'i8')
    for j, v in enumerate((y, x)): np.minimum.at(lo[:, j], k, v); np.maximum.at(hi[:, j], k, v)
    area = np.bincount(k, minlength=n); big = area / np.maximum((hi - lo + 1).max(1), 1) >= wide; rim = np.zeros(ids.shape, bool); g = (ids > 0) & ok; most = g.astype('i1') * 0
    for at, same in beside(ids): most += at(g) & same
    g = (ids > 0) & (most >= 4)                                            # a single dark speck of noise is no edge
    for at, same in beside(ids): rim |= ~same | ~at(g)
    deep = g & ~rim                                                         # not where the wall itself is only a few texels wide (between a frame and an arch): every one is needed there
    for _ in range(3):
        q = deep.copy()
        for at, same in beside(ids): q &= at(deep) & same
        deep = q
    for _ in range(4):
        q = deep.copy()
        for at, same in beside(ids): q |= at(deep) & same
        deep = q
    return ok & ~(rim & big[ids] & deep)
def mirrored(ids, ok):
    """While the noise is taken out every island seems to go on past its edge: the margin shows its own texels mirrored at the edge. Returns where each texel looks, and the island it then counts for."""
    H, W = ids.shape; near = spread(ids, ok); Y, X = np.divmod(np.arange(H * W), W); y, x = np.divmod(near, W); y, x = 2 * y - Y, 2 * x - X; inside = (y >= 0) & (y < H) & (x >= 0) & (x < W); at = np.where(inside, y * W + x, near); flat = ids.ravel(); return np.where(ok.ravel()[at] & (flat[at] == flat[near]), at, near), flat[near].reshape(H, W)
def clean(a, ids, ok, even=True):
    """From the noisy bake to the finished picture: borders, noise, last blotches and narrow strips; then the margin gets the finished light of the edge beside it."""
    px = lambda a, i: a.reshape(-1, a.shape[-1])[i].reshape(a.shape); ok = trusted(ids, ok, a); at, home = mirrored(ids, ok); a = denoise(px(a, at), home); a, take = strips(along(calm(a, ids), ids, ok), ids, ok) if even else (a, ids > 0); seen = np.bincount(ids[ok], minlength=ids.max() + 1) > 0; return soften(px(a, spread(ids, take & (ok | ~seen[ids]) if even else take)), ids)
def up2(a):
    for ax in (0, 1): a = np.moveaxis(a, ax, 0); p = np.concatenate([a[:1], a, a[-1:]]); a = np.moveaxis(np.stack([p[1:-1] * .75 + p[:-2] * .25, p[1:-1] * .75 + p[2:] * .25], 1).reshape(-1, *a.shape[1:]), 0, ax)
    return a
def soften(a, ids, grow=3):
    """Between the islands (a few pixels away from them) the light fades softly from one to the next: small files, safe mipmaps."""
    g = ids > 0
    for _ in range(grow): q = g.copy(); q[1:] |= g[:-1]; q[:-1] |= g[1:]; q[:, 1:] |= g[:, :-1]; q[:, :-1] |= g[:, 1:]; g = q
    lv = [(a * g[..., None], g.astype('f'))]
    while min(lv[-1][1].shape) > 2 and not any(q % 2 for q in lv[-1][1].shape): c, w = lv[-1]; h, v = w.shape; c = c.reshape(h // 2, 2, v // 2, 2, -1).sum((1, 3)); w = w.reshape(h // 2, 2, v // 2, 2).sum((1, 3)); lv.append((c / np.maximum(w, 1)[..., None], np.minimum(w, 1)))
    up = lv[-1][0] / np.maximum(lv[-1][1], 1e-6)[..., None]
    for c, w in lv[-2::-1]: up = c + up2(up) * (1 - w[..., None])
    return up
def calm(a, ids, s=.05, levels=5):
    """Evens out the last faint blotches inside an island (steps of a few per cent); shadows and corners are far bigger steps and stay."""
    for l in range(levels):
        k = 1 << l; t = s * .8 ** l
        for ax in (0, 1):
            y = a.mean(2) + 1e-4; acc = a * .375; w = np.full(y.shape, .375, 'f')
            for d, h in ((-2, .0625), (-1, .25), (1, .25), (2, .0625)): b = np.roll(a, d * k, ax); z = np.roll(y, d * k, ax); g = h * np.exp(-((z - y) / (z + y) * 2 / t) ** 2) * (np.roll(ids, d * k, ax) == ids); acc = acc + b * g[..., None]; w = w + g
            a = acc / w[..., None]
    return a.astype('f')
def from_end(w, long, wide, reach=26):
    """About how many texels it is to the nearer end of a narrow island: a window around an end holds only half as much of it as one around the middle."""
    r = int(min(reach, (long - 1) // 2)); p = np.pad(w, r + 1)[:-1, :-1].astype('f8').cumsum(0).cumsum(1); k = 2 * r + 1; h, v = w.shape; p = np.pad(p, ((0, 1), (0, 1)), mode='edge')
    n = p[k:k + h, k:k + v] - p[:h, k:k + v] - p[k:k + h, :v] + p[:h, :v]; top = np.quantile(n[w > 0], .95); return np.clip(n / top * 2 - 1, 0, 1) * r
def strips(a, ids, ok, thin=9, rounds=260):
    """Long, very narrow islands (a shadow gap, a door rebate, the nose of a step, also when they bend round an arch), and big ones of which only a narrow strip lies in the open (under a coping):
    evened out along their length, where the noise of a few texels would show as dashes; less and less towards their two ends, so that the dark corner where a step meets a wall stays. Returns the light and the texels that hold it."""
    n = int(ids.max()); lo = np.full((n + 1, 2), 10 ** 9); hi = np.zeros((n + 1, 2), 'i8'); y, x = np.nonzero((ids > 0) & ok); k = ids[y, x].astype(int); a = a.copy(); take = ids > 0; done = 0
    for j, v in enumerate((y, x)): np.minimum.at(lo[:, j], k, v); np.maximum.at(hi[:, j], k, v)
    area = np.bincount(k, minlength=n + 1)
    for i in np.nonzero(area)[0]:
        long = (hi[i] - lo[i] + 1).max(); wide = area[i] / long
        if wide > thin or long < 8 * wide or long < 24: continue
        r = slice(max(lo[i, 0] - 1, 0), hi[i, 0] + 2), slice(max(lo[i, 1] - 1, 0), hi[i, 1] + 2); m = ((ids[r] == i) & ok[r]).astype('f'); c = np.pad(a[r] * m[..., None], ((1, 1), (1, 1), (0, 0))); w = np.pad(m, 1); q = w > 0; done += 1; take[(ids == i) & ~ok] = False
        box = lambda t: (lambda u: u + np.roll(u, 1, 1) + np.roll(u, -1, 1))(t + np.roll(t, 1, 0) + np.roll(t, -1, 0)); s = np.maximum(box(w), 1)[..., None]
        turns = np.clip(.375 * from_end(w, long, wide) ** 2, 1, rounds)[..., None]
        for n in range(rounds): c = np.where(turns > n, box(c) / s * q[..., None], c)
        a[r] = np.where(m[..., None] > 0, c[1:-1, 1:-1], a[r])
    log('strips evened out:', done); return a, take
def along(a, ids, ok, rounds=(200, 60, 25, 12, 6)):
    """Beside every contact (a wall foot, the edge of another solid) few rays get out and the noise is strongest: there the light is evened out along the line, never across it. One row of texels after the other, less and less."""
    H, W = ids.shape; near = (ids > 0) & ~ok; f = a.reshape(-1, a.shape[-1]).copy()
    for n in rounds:
        g = near.copy()
        for at, same in beside(ids): g |= at(near) & same
        ring = g & ~near; near = g; i = np.nonzero(ring.ravel())[0]
        if not len(i): break
        slot = np.full(H * W, len(i)); slot[i] = np.arange(len(i)); slot = slot.reshape(H, W); nb = [np.where(at(ring) & same, at(slot), len(i)).ravel()[i] for at, same in beside(ids)]; w = 1 + sum((q < len(i)).astype('f') for q in nb)[:, None]; v = np.concatenate([f[i], np.zeros((1, f.shape[1]), 'f')])
        for _ in range(n): v[:-1] = (v[:-1] + sum(v[q] for q in nb)) / w
        f[i] = v[:-1]
    return f.reshape(a.shape)
def denoise(img, ids):
    """Open Image Denoise through the compositor; a made-up normal per island keeps the islands apart."""
    H, W = img.shape[:2]; s0 = bpy.context.scene; s = bpy.data.scenes.new('dn'); bpy.context.window.scene = s; rng = np.random.default_rng(5); n = rng.normal(size=(ids.max() + 1, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; tmp = os.path.join(WORK, f'dn-{os.getpid()}.exr')
    def pic(a, name): i = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.concatenate([a, np.ones((H, W, 1))], 2).astype('f').ravel()); i.update(); return i
    g = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); s.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); d = g.nodes.new('CompositorNodeDenoise'); o = g.nodes.new('NodeGroupOutput'); I = [pic(img, 'dn1'), pic(np.ones_like(img) * .5, 'dn2'), pic(n[ids], 'dn3')]
    for im, k in zip(I, ('Image', 'Albedo', 'Normal')): q = g.nodes.new('CompositorNodeImage'); q.image = im; g.links.new(q.outputs[0], d.inputs[k])
    g.links.new(d.outputs[0], o.inputs[0]); s.render.engine = 'CYCLES'; s.cycles.samples = 1; s.render.threads_mode = 'FIXED'; s.render.threads = THREADS; s.camera = bpy.data.objects.new('dn', bpy.data.cameras.new('dn')); s.collection.objects.link(s.camera)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; s.render.use_compositing = True; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = tmp; bpy.ops.render.render(write_still=True, scene=s.name)
    r = bpy.data.images.load(tmp); r.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, 'f'); r.pixels.foreach_get(a); [bpy.data.images.remove(i) for i in I + [r]]; bpy.context.window.scene = s0; bpy.data.scenes.remove(s); bpy.data.node_groups.remove(g); os.remove(tmp); return np.maximum(a.reshape(H, W, 4)[..., :3], 0)

# ------------------------------------------------------------------ 5 geometry
def layout_mark(D):
    """Short mark of the light-map layout: written into the geometry and beside the light, so that nobody can pair the wrong two."""
    import hashlib; h = hashlib.md5()
    for d in [d for d in D if d['o']['kind'] != 'fine']: h.update(np.round(np.asarray(d['uv'], 'f8') * np.repeat(d['keep'], d['ct'])[:, None], 5).astype('<f4').tobytes())
    return h.hexdigest()[:12]
def write_glb(path, D, moved=None):
    """Plain glTF binary, one node per object (doors: an empty node on the hinge with its parts as children). moved(name) = metres to the right to add in the file."""
    blob = bytearray(); J = dict(asset=dict(version='2.0', extras=dict(layout=layout_mark(D))), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[], materials=[]); mats = {}; tri = 0; up = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]
    def acc(a, kind, target, mm=False):
        while len(blob) % 4: blob.append(0)
        J['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes()); e = dict(bufferView=len(J['bufferViews']) - 1, componentType=5125 if a.dtype == np.uint32 else 5126, count=len(a), type=kind)
        if mm: e.update(min=[float(v) for v in a.min(0)], max=[float(v) for v in a.max(0)])
        J['accessors'].append(e); return len(J['accessors']) - 1
    parents = {}
    for d in D:
        o = d['o']; K = np.nonzero(d['keep'])[0]
        if not len(K): continue
        L = np.concatenate([np.arange(d['st'][f], d['st'][f] + d['ct'][f]) for f in K]); pic = o['kind'] in ('picture', 'glow', 'fine'); W = np.c_[np.round(d['local'][L], 5), np.round(d['Nl'][L], 3), np.round(d['uv'][L], 6), np.round(d['C'][L], 5), np.round(d['U'][L], 5) if pic else np.zeros((len(L), 2))]
        W[:, 0] += moved(o.name) if moved else 0.; u, inv = np.unique(W, axis=0, return_inverse=True); inv = inv.ravel(); T = []; k = 0
        for f in K:
            c = d['ct'][f]; T += [(inv[k], inv[k + t], inv[k + t + 1]) for t in range(1, c - 1)]; k += c
        T = np.array([t for t in T if len(set(t)) == 3], np.uint32); tri += len(T); n = u[:, 3:6] / np.maximum(np.linalg.norm(u[:, 3:6], axis=1), 1e-9)[:, None]; at = dict(POSITION=acc(up(u[:, :3]).astype('<f4'), 'VEC3', 34962, True), NORMAL=acc(up(n).astype('<f4'), 'VEC3', 34962), TEXCOORD_1=acc(u[:, 6:8].astype('<f4'), 'VEC2', 34962), COLOR_0=acc(u[:, 8:11].astype('<f4'), 'VEC3', 34962))
        if pic: at['TEXCOORD_0'] = acc(u[:, 11:13].astype('<f4'), 'VEC2', 34962)
        else: at['TEXCOORD_0'] = None; at.pop('TEXCOORD_0')
        if o['kind'] not in mats: mats[o['kind']] = len(mats); J['materials'].append(dict(name=o['kind'], pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=1), doubleSided=False))
        J['meshes'].append(dict(name=o.name, primitives=[dict(attributes=at, indices=acc(T.ravel(), 'SCALAR', 34963), material=mats[o['kind']])])); J['nodes'].append(dict(name=o.name, mesh=len(J['meshes']) - 1, extras=dict(kind=o['kind']))); me = len(J['nodes']) - 1; loc = o.location
        if any(abs(v) > 1e-7 for v in loc): J['nodes'][me]['translation'] = [loc.x, loc.z, -loc.y]
        if o.parent:
            p = o.parent
            if p.name not in parents: l = p.location; J['nodes'].append(dict(name=p.name, translation=[l.x, l.z, -l.y], children=[])); parents[p.name] = len(J['nodes']) - 1; J['scenes'][0]['nodes'].append(parents[p.name])
            J['nodes'][parents[p.name]]['children'].append(me)
        else: J['scenes'][0]['nodes'].append(me)
    while len(blob) % 4: blob.append(0)
    J['buffers'].append(dict(byteLength=len(blob))); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(b'glTF' + np.array([2, 28 + len(j) + len(blob), len(j)], '<u4').tobytes() + b'JSON' + j + np.array([len(blob)], '<u4').tobytes() + b'BIN\0' + bytes(blob))
    return tri

# ------------------------------------------------------------------ all together
def keep_parts(D, name):
    """The faces with their light-map places, for bake_check.py."""
    import pickle; pickle.dump([dict(name=d['o'].name, kind=d['o']['kind'], P=d['P'], N=d['N'], uv=d['uv'], C=d['C'], U=d['U'], st=d['st'], ct=d['ct'], keep=d['keep'], mat=d['o'].data.materials[0].name) for d in D], open(os.path.join(WORK, name + '.pkl'), 'wb'))
def develop(zone, raw):
    """The finished light of one place from its raw bake (kept as <zone>-raw.npz, so that this step can be repeated: --post)."""
    ids, id2, ok = raw['ids'].astype('i4'), raw['id2'].astype('i4'), raw['ok']; H, W = ids.shape
    far = lit(id2, ok, raw['amb'].astype('f4'), .06 if ZONES[zone].get('hung') else .03); ok = veiled(id2, ok, raw['amb'].astype('f4')); ok = rims(id2, straight(id2, ok & (far | opened(id2, far))))
    h2, w2 = id2.shape; out = dict(ids=raw['id2'], **{k: clean(raw[k].astype('f4'), id2, ok) for k in ('amb', 'lamp') if k in raw})
    if 'sun' in raw: hid = ((id2 > 0) & ~trusted(id2, ok))[np.linspace(0, h2 - 1e-3, H).astype(int)][:, np.linspace(0, w2 - 1e-3, W).astype(int)]; out['sun'] = np.clip(clean(np.repeat(raw['sun'].astype('f4'), 3, 2), ids, (ids > 0) & ~hid, False).mean(2), 0, 1)
    np.savez(os.path.join(WORK, zone + '.npz'), **out)
def publish(zone): subprocess.run(['python3', os.path.join(HERE, 'bake_pack.py'), zone, WORK, SET], check=True)
def run(zone, W, H, spp, final, soft=1.):
    """W x H = size of the sun map (crisp edges); the soft light is baked at soft times that size."""
    Z = ZONES[zone]; reset(); t0 = time.time(); objs = receivers(zone); neighbours(zone); log(zone, len(objs), 'objects built'); D = assign(zone, objs, W, H, Z.get('top', 150.)); tri = write_glb(os.path.join(WORK, zone + ('-dry' if DRY else '') + '.glb'), D, Z.get('moved')); log('geometry', tri, 'triangles')
    if DRY: keep_parts(D, zone + '-dry'); return
    lo = np.min([d['P'][np.repeat(d['keep'], d['ct'])].min(0) for d in D if d['keep'].any()], 0); hi = np.max([d['P'][np.repeat(d['keep'], d['ct'])].max(0) for d in D if d['keep'].any()], 0); rec = [o for o in (one_mesh('bake', D, True), one_mesh('leaves', D, True, True)) if o]; one_mesh('rest', D, False)
    for d in D:
        if d['o']['kind'] not in ('glow', 'water'): d['o'].hide_render = True; d['o'].hide_set(True)
    w = Z['sky'](); sk = Z.get('sun', sun); L = sk() if sk else None; ids = coverage(D, W, H); w2, h2 = int(W * soft), int(H * soft); id2 = ids if soft == 1 else coverage(D, w2, h2); extra = Z.get('lights'); X = extra() if extra else []; bg = w.node_tree.nodes['Background']; power = bg.inputs[1].default_value; bn = Z.get('bounces', 6)
    lampobj = [o for o in bpy.data.objects if o.get('lamp')]
    for o in lampobj: o.hide_render = True
    if L:
        bg.inputs[1].default_value = 0.; [setattr(x, 'hide_render', True) for x in X]; S = bake(rec, W, H, 16, True, False, 1); col = np.array(L.data.color) * L.data.energy / math.pi; S = (S / col).mean(2, keepdims=True); bg.inputs[1].default_value = power; [setattr(x, 'hide_render', False) for x in X]; L.hide_render = True
    A = bake(rec, w2, h2, spp, True, False, 1)
    if L: L.hide_render = False
    Fo = fine_mesh(D); fine_top = 0
    if Fo:
        n = 160 if final else 48; fs = np.zeros((len(Fo.data.loops), 1))
        if L: bg.inputs[1].default_value = 0.; [setattr(x, 'hide_render', True) for x in X]; fs = (fine_light(Fo, 12, True, False, 1) / col).mean(1, keepdims=True); bg.inputs[1].default_value = power; [setattr(x, 'hide_render', False) for x in X]; L.hide_render = True
        fa = fine_light(Fo, n, True, False, 1)
        if L: L.hide_render = False
        fa = share(D, np.c_[fa + fine_light(Fo, n, False, True, bn), fs]); k = 0
        for d in D:                                                        # a corner that sticks in a wall or in its neighbour is black: it takes the light of its piece instead
            if d['o']['kind'] != 'fine': continue
            m = len(d['P']); part = fa[k:k + m, :3]; lum_ = part.mean(1); mid = np.median(lum_); low_ = mid * (.62 if d['o'].name.split('-')[1] in ('plaster', 'stone') else .34); usual = np.median(part[lum_ >= mid * .5], 0) * .75; part *= (np.maximum(lum_, low_) / np.maximum(lum_, 1e-6))[:, None]; part[lum_ < mid * .02] = usual; k += m
        fine_top = float(np.quantile(fa[:, :3].max(1), .999)) * 1.02; q = np.round(np.c_[np.sqrt(np.clip(fa[:, :3] / fine_top, 0, 1)), np.clip(fa[:, 3:], 0, 1)] * 65535 / 512) * 512 / 65535; k = 0
        for d in D:
            if d['o']['kind'] == 'fine': m = len(d['P']); d['U'] = q[k:k + m, :2]; d['uv'] = q[k:k + m, 2:]; k += m
        bpy.data.objects.remove(Fo); write_glb(os.path.join(WORK, zone + '.glb'), D, Z.get('moved'))
    amb = A + bake(rec, w2, h2, spp, False, True, bn); raw = dict(ids=ids.astype('i2'), id2=id2.astype('i2'), amb=amb.astype('f2'), ok=(id2 > 0) & (amb.sum(2) > 1e-6))
    if L: raw['sun'] = S.astype('f2')
    if lampobj:
        for o in lampobj: o.hide_render = False
        if L: L.hide_render = True
        for x in X: x.hide_render = True
        bg.inputs[1].default_value = 0.; raw['lamp'] = bake(rec, w2, h2, spp, True, True, bn).astype('f2')
    np.savez(os.path.join(WORK, zone + '-raw.npz'), **raw); develop(zone, raw); keep_parts(D, zone); r = w.node_tree.nodes.get('Color Ramp') or next(n for n in w.node_tree.nodes if n.type == 'VALTORGB'); el = r.color_ramp.elements; info = dict(layout=layout_mark(D), size=[W, H], sun=[round(float(v), 5) for v in (col if L else np.zeros(3))], sunDir=[round(v, 5) for v in SUN], sky=dict(low=[round(v, 5) for v in el[0].color[:3]], top=[round(v, 5) for v in el[1].color[:3]], split=round(el[1].position, 4), strength=round(power, 4)), bounds=[[round(float(v), 3) for v in q] for q in (lo, hi)], faces=int(tri), fine=round(fine_top, 6), quality='final' if final else 'quick')
    json.dump(info, open(os.path.join(WORK, zone + '.json'), 'w'))
    if TEST: log(zone, 'light kept in the work folder only'); return
    publish(zone); log(zone, 'done in', round(time.time() - t0), 's')
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n, d: type(d)(a[a.index('--' + n) + 1]) if '--' + n in a else d; final = '--final' in a; DRY = '--dry' in a; TEST = '--test' in a; THREADS = opt('threads', 3)
    if '--post' in a: os.environ['LIGHT_ONLY'] = '1'; [(develop(z, dict(np.load(os.path.join(WORK, z + '-raw.npz')))), publish(z)) for z in a[0].split(',')]; sys.exit()
    for z in a[0].split(','): size = ZONES[z].get('size', (2048, 2048)); k = opt('size', 2048 if final else 1024) / 2048; run(z, int(size[0] * k), int(size[1] * k), opt('spp', 48 if final else 32), final, opt('soft', .75 if final else 1.))
