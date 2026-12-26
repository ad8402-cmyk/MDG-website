"""Files of the six giant objects for the page:  python objects_bake.py [--size 2048] [--spp 128] [--threads 3] [--final] [--out folder]

The kit stands in the finished arcade while its light is taken, with the recipe of the walls (bake.py), so it sits in the same afternoon.
1 leave out what no visitor can see   2 lay every piece out flat on one sheet for all six   3 bake sun, sky and bounce, colour
4 write set/objects.glb, objects-amb, objects-sun, objects-col (.webp, and -s at half size) and objects.json. Work files go to $DC_WORK."""
import sys, os, json, math, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake as K
from sets import *
import objects as O
from mathutils.bvhtree import BVHTree
log = K.log; K.PAD = 3
# how finely each material is drawn (1 = as the others); metal and mirror need little, their look comes from what they reflect
FINE = dict(pearl=.85, gold=.62, lacquer=.8, bullet=.95, matte=.62, powder=1.25, mirror=.2, shell=1.25, silver=.7, satin=.7, leather=1.35, glass=.35, hair=1.45)
# albedo of the metals while the light is taken (they are baked as chalk in their own tone)
CHALK = dict(gold=.75, silver=.8, mirror=.35)

# ------------------------------------------------------------------ 1 pieces
def read(o):
    me = o.data; n, k, v = len(me.loops), len(me.polygons), len(me.vertices); a = np.empty(v * 3, 'f'); me.vertices.foreach_get('co', a); P = a.reshape(-1, 3).astype(float); vi = np.empty(n, 'i'); me.loops.foreach_get('vertex_index', vi); st = np.empty(k, 'i'); me.polygons.foreach_get('loop_start', st); ct = np.empty(k, 'i'); me.polygons.foreach_get('loop_total', ct)
    nl = np.empty(n * 3, 'f'); me.corner_normals.foreach_get('vector', nl); nl = nl.reshape(-1, 3).astype(float); uv = np.empty(n * 2, 'f'); me.uv_layers['UVMap'].data.foreach_get('uv', uv); c = np.empty(v * 4, 'f'); me.color_attributes['Color'].data.foreach_get('color', c); pat = np.empty(v * 3, 'f'); me.attributes['pat'].data.foreach_get('vector', pat)
    isl = np.empty(k, 'i'); me.attributes['chart'].data.foreach_get('value', isl); loose = np.empty(k, bool); me.attributes['loose'].data.foreach_get('value', loose); M = np.array(o.matrix_world)
    return dict(o=o, kind=o['kind'], local=P[vi], P=(P @ M[:3, :3].T + M[:3, 3])[vi], vi=vi, N=nl @ M[:3, :3].T, Nl=nl, C=c.reshape(-1, 4)[vi, :3], pat=pat.reshape(-1, 3)[vi], lm=uv.reshape(-1, 2).astype(float), U=np.zeros((n, 2)), isl=isl, loose=loose, st=st, ct=ct, fl=np.repeat(np.arange(k), ct), info=json.loads(o['charts']))
def eyes(x):
    """Where a visitor's eye can be while this bay is in sight."""
    return np.array([(x + a * w, y, z) for y, w in ((40.2, 6.1), (43.0, 4.2), (37.5, 7.6)) for z in (2.0, 3.4, 1.2) for a in (0, -.33, .33, -.68, .68, -1, 1)])
def visible(D, tree):
    """Faces some visitor can see (plus the ring next to them, so that no gap opens at an outline)."""
    P, st, ct = D['P'], D['st'], D['ct']; k = len(st); mid = np.add.reduceat(P, st) / ct[:, None]; a, b, c = P[st], P[st + 1], P[st + 2]; n = np.cross(b - a, c - a); q = ct > 3; n[q] += np.cross(c[q] - a[q], P[st[q] + 3] - a[q]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; E = eyes(float(P[:, 0].mean())); see = np.zeros(k, bool)
    for f in range(k):
        d = E - mid[f]; L = np.linalg.norm(d, axis=1); ok = np.nonzero(d @ n[f] > .015 * L)[0]
        if not len(ok): continue
        r = P[st[f]:st[f] + ct[f]]; pts = [mid[f]] + [mid[f] + (p - mid[f]) * .8 for p in r[::max(1, len(r) // 4)]]
        for e in ok:
            for p in pts:
                p = Vector(p + n[f] * .0015)
                if tree.ray_cast(p, Vector(d[e] / L[e]), L[e])[0] is None: see[f] = True; break
            if see[f]: break
    key = np.round(P / .0004).astype(np.int64); key = key[:, 0] * 73856093 ^ key[:, 1] * 19349663 ^ key[:, 2] * 83492791; hot = np.unique(key[see[D['fl']]]); near = np.isin(key, hot); near = np.bincount(D['fl'], near, k) >= 2; face = ((E[None] - mid[:, None]) * n[:, None]).sum(2).max(1) > -2.
    return see | (near & face & ~D['loose'])

# ------------------------------------------------------------------ 2 one sheet for all
def unroll(D):
    """Final pattern of every visible piece in metres: round bands open where nobody looks, pearls become discs seen from the visitor's side."""
    lm, st, ct, fl = D['lm'], D['st'], D['ct'], D['fl']
    for c in np.unique(D['isl'][D['keep']]):
        i = D['info'][c]; F = np.nonzero(D['keep'] & (D['isl'] == c) & ~D['loose'])[0]; q = np.isin(fl, np.nonzero(D['isl'] == c)[0])
        if not len(F): continue
        if i['ball']:
            m = np.array(D['o'].matrix_world)[:3, :3]; ctr = np.array(i['ball'][:3]); r = i['ball'][3]; d = D['local'][q] - ctr; d /= np.linalg.norm(d, axis=1)[:, None]; w = eyes(float(D['P'][:, 0].mean()))[0] - np.array(D['o'].matrix_world @ Vector(ctr)); w = w @ m; w /= np.linalg.norm(w); a = np.array(Vector(w).orthogonal().normalized()); b = np.cross(w, a); t = np.arccos(np.clip(d @ w, -1, 1)); rho = 2 * r * np.sin(t / 2); s = np.maximum(np.sin(t), 1e-9); lm[q] = np.c_[rho * (d @ a) / s, rho * (d @ b) / s]
        elif i['turn']:
            L = i['turn']; mid = np.array([lm[st[f]:st[f] + ct[f], 0].mean() for f in F]); wd = np.array([np.ptp(lm[st[f]:st[f] + ct[f], 0]) for f in F]); o = np.argsort(mid); x = mid[o]; gap = np.diff(np.r_[x, x[0] + L]); g = int(np.argmax(gap))
            if gap[g] < wd.max() * 1.6: continue             # seen all the way round: stays as it is
            cut = (x[g] + gap[g] / 2) % L; al = np.nonzero(D['isl'] == c)[0]
            for f in al:
                r = slice(st[f], st[f] + ct[f]); lm[r, 0] += L if lm[r, 0].mean() < cut else 0
def sheet(DD, W, H):
    I, ref = [], []
    for d in DD:
        unroll(d); d['uv'] = np.full((len(d['P']), 2), -1.); fl = d['fl']
        for c in np.unique(d['isl'][d['keep']]):
            hard = d['keep'] & (d['isl'] == c) & ~d['loose']; q = hard[fl]
            if not q.any(): d['keep'][d['isl'] == c] = False; continue
            a = d['lm'][q]; I.append((420., FINE[d['kind']] * d['info'][c]['w'], a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), 0, 0)); ref.append((d, c))
    got = K.layout(I, W, H, 1600., 24.); k, B, P = got; used = 0
    for (need, w, u0, u1, v0, v1, _, _), (bw, bh, du, dv, turn), (x, y), (d, c) in zip(I, B, P, ref):
        q = (d['keep'] & (d['isl'] == c))[d['fl']]; a = (np.clip(d['lm'][q][:, 0], u0, u1) - u0) * du + K.PAD; b = (np.clip(d['lm'][q][:, 1], v0, v1) - v0) * dv + K.PAD; a, b = (b, a) if turn else (a, b); d['uv'][q] = np.c_[(x + a) / W, (y + b) / H]; used += bw * bh
    log(len(I), 'pieces on the sheet,', f'{used / W / H:.0%} full,', round(420 * k), 'dots per metre at weight 1')

# ------------------------------------------------------------------ 3 light
def chalk(kind, glow=False):
    """Matt stand-in with the piece's own colour and fine relief; glow = gives out its colour instead (for the colour sheet)."""
    m = bpy.data.materials.new(('col.' if glow else 'chalk.') + kind); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); net = O.Net(t); out = net('OutputMaterial'); c = O.colour(net, kind)
    if glow: t.links.new(net('Emission', c if c else (1, 1, 1, 1)).outputs[0], out.inputs[0]); return m
    v = net('Attribute', p_attribute_name='Color').outputs['Color']; v = net('VectorMath', v, c, p_operation='MULTIPLY').outputs[0] if c else v; f = CHALK.get(kind); v = net('VectorMath', v, (f, f, f), p_operation='MULTIPLY').outputs[0] if f else v; r = O.relief(net, kind); t.links.new(net('BsdfDiffuse', v, Normal=r).outputs[0], out.inputs[0]); return m
def joined(name, DD, take, mats):
    V, F, U, C, N, G, M = [], [], [], [], [], [], []; k = 0; kinds = sorted({d['kind'] for d in DD})
    for d in DD:
        for f in np.nonzero(take(d))[0]: s, c = d['st'][f], d['ct'][f]; r = slice(s, s + c); V.append(d['P'][r]); U.append(d['uv'][r]); C.append(d['C'][r]); N.append(d['N'][r]); G.append(d['pat'][r]); F.append(tuple(range(k, k + c))); M.append(kinds.index(d['kind'])); k += c
    V, U, C, N, G = [np.concatenate(a) for a in (V, U, C, N, G)]; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.uv_layers.new(name='light').data.foreach_set('uv', U.astype('f').ravel()); me.attributes.new('Color', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f').ravel()); me.attributes.new('pat', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', G.astype('f').ravel())
    for q in kinds: me.materials.append(mats[q])
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); me.normals_split_custom_set(N.tolist()); o = add(name, me, None); o.shadow_terminator_geometry_offset = .1; o.shadow_terminator_shading_offset = .05; return o
def picture(o, W, H, spp, kind, **k):
    """Any other pass of the baker: colour (EMIT) or the direction of the surface (NORMAL)."""
    s = bpy.context.scene; s.cycles.samples = spp; im = bpy.data.images.new('p', W, H, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for m in {q.material for q in o.material_slots}: t = m.node_tree; n = t.nodes.get('target') or t.nodes.new('ShaderNodeTexImage'); n.name = 'target'; n.image = im; t.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type=kind, margin=0, use_clear=True, target='IMAGE_TEXTURES', **k); a = np.empty(W * H * 4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)[..., :3].copy()

def run(W, H, spp, final):
    t0 = time.time(); reset(); arcade(); founder(); R = O.build(); parts = []
    for n, ps in R.items():
        e = bpy.data.objects.new('obj-' + n, None); bpy.context.scene.collection.objects.link(e); e.location = ps[0].location
        for p in ps: p['kind'] = p.name.split('__')[1]; p.parent = e; p.location = (0, 0, 0); parts.append(p)
    bpy.context.view_layer.update(); DD = [read(p) for p in parts]; V, F, k = [], [], 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.get('open'):
            a = [o.matrix_world @ v.co for v in o.data.vertices]; l = o.data.attributes.get('loose'); l = [x.value for x in l.data] if l else None; V += a; F += [tuple(k + i for i in p.vertices) for p in o.data.polygons if not (l and l[p.index])]; k += len(a)
    tree = BVHTree.FromPolygons(V, F); T = lambda d: int((d['ct'][d['keep']] - 2).sum()); tot = {}
    for d in DD: d['keep'] = visible(d, tree); tot[d['o'].parent.name] = tot.get(d['o'].parent.name, 0) + T(d)
    log('triangles a visitor can see', tot, sum(tot.values())); sheet(DD, W, H)
    for d in DD: d['meta'] = [dict(bake=True)] * (int(d['isl'].max()) + 1); d['bed'] = np.zeros(len(d['ct']), 'i')
    tri = K.write_glb(os.path.join(K.WORK, 'objects.glb'), DD); log('geometry', tri, 'triangles'); lo = np.min([d['P'].min(0) for d in DD], 0); hi = np.max([d['P'].max(0) for d in DD], 0)
    kinds = {d['kind'] for d in DD}; dull = {q: chalk(q) for q in kinds}; rec = joined('bake', DD, lambda d: d['keep'] & ~d['loose'], dull); joined('rest', DD, lambda d: ~d['keep'] & ~d['loose'], dull)
    for p in parts: p.hide_render = True; p.hide_set(True)
    hard = [dict(d, keep=d['keep'] & ~d['loose']) for d in DD]; ids = K.coverage(hard, W, H); log('sheet covered', round(float((ids > 0).mean()), 3)); w = sky(); L = sun(); bg = w.node_tree.nodes['Background']; power = bg.inputs[1].default_value
    bg.inputs[1].default_value = 0.; S = K.bake_one(rec, W, H, max(24, spp // 4), True, False, 1); col = np.array(L.data.color) * L.data.energy / math.pi; S = (S / col).mean(2, keepdims=True); bg.inputs[1].default_value = power; L.hide_render = True; A = K.bake_one(rec, W, H, spp, True, False, 1); L.hide_render = False; B = K.bake_one(rec, W, H, max(6, spp * 3 // 4), False, True, 6)
    N = picture(rec, W, H, 4, 'NORMAL', normal_space='OBJECT') * 2 - 1
    for q in range(len(rec.data.materials)): rec.data.materials[q] = chalk(rec.data.materials[q].name.split('.')[1], True)
    C = picture(rec, W, H, 16, 'EMIT'); amb = A + B; ok = (ids > 0) & (amb.sum(2) > 1e-6); src = K.spread(ids, ok); full = lambda a: a.reshape(-1, a.shape[-1])[src].reshape(a.shape); N = full(N); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6)
    out = dict(amb=K.soften(clean(full(amb), N), ids), sun=np.clip(K.soften(full(S), ids)[..., 0], 0, 1), col=np.clip(K.soften(full(C), ids), 0, 1), ids=ids.astype('i2')); np.savez(os.path.join(K.WORK, 'objects.npz'), **out)
    info = dict(size=[W, H], sun=[round(float(v), 5) for v in col], bounds=[[round(float(v), 3) for v in q] for q in (lo, hi)], faces=int(tri), triangles={a[4:]: b for a, b in tot.items()}, quality='final' if final else 'quick'); json.dump(info, open(os.path.join(K.WORK, 'objects.json'), 'w')); subprocess.run(['python3', os.path.join(HERE, 'objects_pack.py'), K.WORK, OUT], check=True); log('objects done in', round(time.time() - t0), 's')
def clean(img, N):
    """Takes the grain out of the soft light; the surface directions keep petals, strands and leather crisp."""
    H, W = img.shape[:2]; s0 = bpy.context.scene; s = bpy.data.scenes.new('dn'); bpy.context.window.scene = s; tmp = os.path.join(K.WORK, 'dn.exr')
    def pic(a, name): i = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.concatenate([a, np.ones((H, W, 1))], 2).astype('f').ravel()); i.update(); return i
    g = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); s.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); d = g.nodes.new('CompositorNodeDenoise'); o = g.nodes.new('NodeGroupOutput'); I = [pic(img, 'dn1'), pic(np.ones_like(img) * .5, 'dn2'), pic(N, 'dn3')]
    for im, k in zip(I, ('Image', 'Albedo', 'Normal')): q = g.nodes.new('CompositorNodeImage'); q.image = im; g.links.new(q.outputs[0], d.inputs[k])
    g.links.new(d.outputs[0], o.inputs[0]); s.render.engine = 'CYCLES'; s.cycles.samples = 1; s.render.threads_mode = 'FIXED'; s.render.threads = K.THREADS; s.camera = bpy.data.objects.new('dn', bpy.data.cameras.new('dn')); s.collection.objects.link(s.camera); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; s.render.use_compositing = True
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = tmp; bpy.ops.render.render(write_still=True, scene=s.name); r = bpy.data.images.load(tmp); r.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, 'f'); r.pixels.foreach_get(a); bpy.context.window.scene = s0; return np.maximum(a.reshape(H, W, 4)[..., :3], 0)
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n, d: type(d)(a[a.index('--' + n) + 1]) if '--' + n in a else d; final = '--final' in a; K.THREADS = opt('threads', 3); OUT = opt('out', K.SET); os.makedirs(OUT, exist_ok=True); n = opt('size', 2048); run(n, n, opt('spp', 256 if final else 24), final)
