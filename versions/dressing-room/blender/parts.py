"""Building blocks for the dressing room: materials, geometry helpers and every object in it.
Units are metres, z is up, the plaster wall is the plane y = 0 and the room lies towards -y."""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix
TAU = math.tau
HERE = os.path.dirname(os.path.abspath(__file__))
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def smooth(a, b, v): t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t)
lerp = lambda a, b, t: a + (b - a) * t
def lin(h):
    h = h.lstrip('#'); return tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in bytes.fromhex(h))
def col(c): return lin(c) if isinstance(c, str) else c

# ------------------------------------------------------------------ materials
class Tree:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n('OutputMaterial')
    def n(s, kind, **k):
        x = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def link(s, a, b): s.t.links.new(a, b); return b
    def set(s, node, **k):
        for a, v in k.items():
            i = node.inputs[a.replace('_', ' ')]
            if hasattr(v, 'is_output'): s.link(v, i)
            else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return node
    def bsdf(s, base=(.8, .8, .8), rough=.5, metal=0, **k):
        b = s.n('BsdfPrincipled'); s.set(b, Base_Color=base, Roughness=rough, Metallic=metal, **k); return b
    def done(s, shader): s.link(shader.outputs[0], s.out.inputs[0]); return s.m
    def coords(s, scale=(1, 1, 1), kind='Object', loc=(0, 0, 0), rot=(0, 0, 0)):
        c = s.n('TexCoord'); m = s.n('Mapping'); m.inputs['Scale'].default_value = scale; m.inputs['Location'].default_value = loc; m.inputs['Rotation'].default_value = rot
        s.link(c.outputs[kind], m.inputs[0]); return m.outputs[0]
    def noise(s, vec, scale, detail=4, rough=.55, dist=0):
        x = s.n('TexNoise'); s.link(vec, x.inputs['Vector']); s.set(x, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist); return x.outputs[0]
    def ramp(s, fac, stops):
        r = s.n('ValToRGB'); s.link(fac, r.inputs[0]); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = (*col(c), 1)
        return r.outputs[0]
    def math(s, op, a, b=0., c=None, clampit=False):
        x = s.n('Math', operation=op, use_clamp=clampit)
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if hasattr(v, 'is_output'): s.link(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def bump(s, h, strength=.2, dist=.01, prev=None):
        b = s.n('Bump'); s.link(h, b.inputs['Height']); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
        if prev: s.link(prev, b.inputs['Normal'])
        return b.outputs[0]
    def mix(s, fac, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode); 
        for i, v in ((0, fac), (6, a), (7, b)):
            if hasattr(v, 'is_output'): s.link(v, x.inputs[i])
            else: x.inputs[i].default_value = (*col(v), 1) if i else v
        return x.outputs[2]

MATS = {}
def mat(key, make):
    if key not in MATS: MATS[key] = make(key)
    return MATS[key]

def m_plaster(tint='#eee7da'):
    def f(n):
        t = Tree(n); v = t.coords(); a = t.noise(v, 1.1, 6, .6, .4); b = t.noise(t.coords((1, 1, 2.2)), 5.5, 8, .62, .9); g = t.noise(v, 90, 3)
        c = t.mix(t.ramp(a, [(.3, (.0, .0, .0)), (.72, (1., 1., 1.))]), tuple(x * .93 for x in col(tint)), tuple(min(1, x * 1.05) for x in col(tint)))
        nrm = t.bump(g, .10, .002, t.bump(b, .34, .016))
        return t.done(t.bsdf(c, .9, Specular_IOR_Level=.18, Normal=nrm))
    return mat('plaster' + tint, f)
def m_paint(c, rough=.42, spec=.4):
    def f(n):
        t = Tree(n); g = t.noise(t.coords((6, 6, .6)), 30, 3); return t.done(t.bsdf(col(c), rough, Specular_IOR_Level=spec, Normal=t.bump(g, .06, .002)))
    return mat(f'paint{c}{rough}', f)
def m_wood(name, dark, mid, light, axis=0, rough=.42, scale=1.0, coat=0.):
    def f(n):
        t = Tree(n); s = [9 * scale] * 3; s[axis] = .55 * scale; v = t.coords(tuple(s)); s2 = [60 * scale] * 3; s2[axis] = 1.6 * scale; fine = t.noise(t.coords(tuple(s2)), 4, 5, .7)
        ring = t.noise(v, 1.6, 5, .55, 1.6); band = t.math('PINGPONG', t.math('MULTIPLY', ring, 9.), 1.)
        fig = t.math('ADD', t.math('MULTIPLY', band, .45), t.math('MULTIPLY', fine, .55)); c = t.ramp(fig, [(.15, dark), (.5, mid), (.85, light)])
        return t.done(t.bsdf(c, t.math('ADD', t.math('MULTIPLY', fine, .16), rough - .08), Specular_IOR_Level=.4, Coat_Weight=coat, Coat_Roughness=.25, Normal=t.bump(fine, .12, .001)))
    return mat(name, f)
def m_floor():
    def f(n):
        W = .118; t = Tree(n); c = t.n('TexCoord'); sx = t.n('SeparateXYZ'); t.link(c.outputs['Object'], sx.inputs[0]); X, Y = sx.outputs[0], sx.outputs[1]
        bi = t.math('FLOOR', t.math('DIVIDE', X, W)); wn = t.n('TexWhiteNoise', noise_dimensions='1D'); t.link(bi, wn.inputs['W']); r = wn.outputs['Value']
        joint = t.math('ADD', Y, t.math('MULTIPLY', r, 7.)); bj = t.math('FLOOR', t.math('DIVIDE', joint, 2.3)); w2 = t.n('TexWhiteNoise', noise_dimensions='2D'); cb = t.n('CombineXYZ'); t.link(bi, cb.inputs[0]); t.link(bj, cb.inputs[1]); t.link(cb.outputs[0], w2.inputs['Vector']); rr = w2.outputs['Value']
        co = t.n('CombineXYZ'); t.link(t.math('ADD', t.math('MULTIPLY', X, 14.), t.math('MULTIPLY', rr, 90.)), co.inputs[0]); t.link(t.math('MULTIPLY', Y, .75), co.inputs[1]); t.link(rr, co.inputs[2])
        g = t.noise(co.outputs[0], 1.5, 6, .6, 1.3); band = t.math('PINGPONG', t.math('MULTIPLY', g, 7.), 1.); cf = t.n('CombineXYZ'); t.link(t.math('MULTIPLY', X, 90.), cf.inputs[0]); t.link(t.math('MULTIPLY', Y, 2.), cf.inputs[1]); fine = t.noise(cf.outputs[0], 3, 4, .7)
        fig = t.math('ADD', t.math('MULTIPLY', band, .3), t.math('ADD', t.math('MULTIPLY', fine, .35), t.math('MULTIPLY', rr, .35)))
        c1 = t.ramp(fig, [(.12, '#8a6540'), (.45, '#b08a5c'), (.82, '#cdab7c')])
        fx = t.math('FRACT', t.math('DIVIDE', X, W)); gap = t.math('MINIMUM', fx, t.math('SUBTRACT', 1., fx)); gl = t.math('DIVIDE', gap, .014, clampit=True)
        fy = t.math('FRACT', t.math('DIVIDE', joint, 2.3)); gy = t.math('DIVIDE', t.math('MINIMUM', fy, t.math('SUBTRACT', 1., fy)), .0008, clampit=True); G = t.math('MINIMUM', gl, gy)
        c2 = t.mix(G, '#2d1d10', c1)
        return t.done(t.bsdf(c2, t.math('ADD', t.math('MULTIPLY', fine, .18), .27), Specular_IOR_Level=.42, Normal=t.bump(fine, .08, .001, t.bump(G, .5, .003))))
    return mat('floor', f)
def m_metal(name, c, rough=.22, brushed=0.):
    def f(n):
        t = Tree(n); g = t.noise(t.coords((3, 3, 3)), 9, 4); return t.done(t.bsdf(col(c), t.math('ADD', t.math('MULTIPLY', g, .14), rough - .07), 1, Normal=t.bump(t.noise(t.coords(), 60, 2), .03, .001)))
    return mat(name, f)
def m_brass(): return m_metal('brass', '#dabf8d', .24)
def m_plain(name, c, rough=.5, metal=0, **k): return mat(name, lambda n: (lambda t: t.done(t.bsdf(col(c), rough, metal, **k)))(Tree(n)))
def m_velvet(c, tint):
    def f(n):
        t = Tree(n); g = t.noise(t.coords((1, 1, 1)), 260, 2); big = t.noise(t.coords(), 14, 4, .6); cc = t.mix(big, tuple(x * .72 for x in col(c)), tuple(min(1, x * 1.25) for x in col(c)))
        return t.done(t.bsdf(cc, .78, Specular_IOR_Level=.15, Sheen_Weight=1., Sheen_Roughness=.32, Sheen_Tint=col(tint), Normal=t.bump(g, .25, .001)))
    return mat('velvet' + c, f)
def m_linen(c='#d9d0bf', scale=1., name=None, strength=.55):
    def f(n):
        t = Tree(n); c0 = t.n('TexCoord'); sx = t.n('SeparateXYZ'); t.link(c0.outputs['UV'], sx.inputs[0]); wob = t.noise(t.coords((1, 1, 1), 'UV'), 22, 3); F = 5200 * scale
        w = lambda axis: t.math('ADD', t.math('MULTIPLY', t.math('SINE', t.math('ADD', t.math('MULTIPLY', sx.outputs[axis], F), t.math('MULTIPLY', wob, 26.))), .5), .5)
        slubx = t.noise(t.coords((900, 14, 1), 'UV'), 1, 3, .6); sluby = t.noise(t.coords((14, 900, 1), 'UV'), 1, 3, .6); weave = t.math('MULTIPLY', w(0), w(1)); slub = t.math('MAXIMUM', slubx, sluby)
        cc = t.mix(slub, tuple(x * .8 for x in col(c)), tuple(min(1, x * 1.12) for x in col(c))); h = t.math('ADD', t.math('MULTIPLY', weave, .5), t.math('MULTIPLY', slub, 1.2))
        return t.done(t.bsdf(cc, .92, Specular_IOR_Level=.12, Sheen_Weight=.25, Sheen_Roughness=.5, Normal=t.bump(h, strength, .0012)))
    return mat(name or f'linen{c}{scale}', f)
def m_sheer(c='#f6f2ea', open_=.34, name='sheer', trans=.62, glow=0.):
    """Light cotton voile: part open weave, part glowing thread."""
    def f(n):
        t = Tree(n); d = t.n('BsdfDiffuse'); tr = t.n('BsdfTranslucent'); cl = t.n('BsdfTransparent'); lw = t.n('LayerWeight'); lw.inputs['Blend'].default_value = .35
        w = t.noise(t.coords((420, 5, 420)), 1, 0); cc = t.mix(w, tuple(x * .9 for x in col(c)), col(c))
        for x in (d, tr): t.link(cc, x.inputs['Color'])
        a = t.n('MixShader'); a.inputs[0].default_value = trans; t.link(d.outputs[0], a.inputs[1]); t.link(tr.outputs[0], a.inputs[2])
        b = t.n('MixShader'); t.link(t.math('MULTIPLY', t.math('SUBTRACT', 1., lw.outputs['Facing']), open_ * 1.25), b.inputs[0]); t.link(a.outputs[0], b.inputs[1]); t.link(cl.outputs[0], b.inputs[2])
        if glow: g = t.n('Emission'); t.link(cc, g.inputs[0]); g.inputs[1].default_value = glow; k = t.n('AddShader'); t.link(b.outputs[0], k.inputs[0]); t.link(g.outputs[0], k.inputs[1]); b = k
        return t.done(b)
    return mat(name, f)
def m_petal(name, inner, outer, trans=.35, glow=0.):
    def f(n):
        t = Tree(n); a = t.n('VertexColor'); a.layer_name = 'Color'; d = t.n('BsdfPrincipled'); c = t.mix(a.outputs[0], inner, outer); t.set(d, Base_Color=c, Roughness=.6, Specular_IOR_Level=.2, Sheen_Weight=.3); tr = t.n('BsdfTranslucent'); t.link(c, tr.inputs[0])
        x = t.n('MixShader'); x.inputs[0].default_value = trans; t.link(d.outputs[0], x.inputs[1]); t.link(tr.outputs[0], x.inputs[2])
        if glow: g = t.n('Emission'); t.link(c, g.inputs[0]); g.inputs[1].default_value = glow; k = t.n('AddShader'); t.link(x.outputs[0], k.inputs[0]); t.link(g.outputs[0], k.inputs[1]); x = k
        return t.done(x)
    return mat(name, f)
def m_glass(name='glass', c='#ffffff', rough=0.):
    def f(n):
        t = Tree(n); g = t.n('BsdfGlass'); t.set(g, Color=col(c), Roughness=rough, IOR=1.46); s = t.n('BsdfTransparent'); s.inputs[0].default_value = (.93, .95, .94, 1); lp = t.n('LightPath'); x = t.n('MixShader')
        t.link(t.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), x.inputs[0]); t.link(g.outputs[0], x.inputs[1]); t.link(s.outputs[0], x.inputs[2]); return t.done(x)
    return mat(name, f)
def m_mirror(): return m_plain('mirrorglass', (.95, .955, .95), .004, 1)
def m_garden():
    """What the windows look out on: overexposed gum leaves and sky, far out of focus."""
    def f(n):
        t = Tree(n); v = t.coords((1, 1, 1)); a = t.noise(v, 1.1, 3, .5, .4); b = t.noise(v, 4.5, 2, .5); sx = t.n('SeparateXYZ'); t.link(v, sx.inputs[0])
        h = t.math('ADD', t.math('MULTIPLY', sx.outputs[2], .16), t.math('ADD', t.math('MULTIPLY', a, .75), t.math('MULTIPLY', b, .22))); c = t.ramp(h, [(.42, '#7f9668'), (.56, '#b9c79c'), (.68, '#e6ebd8'), (.8, '#fdfbf4')])
        e = t.n('Emission'); t.link(c, e.inputs[0]); e.inputs[1].default_value = 3.4; return t.done(e)
    return mat('garden', f)

# ------------------------------------------------------------------ geometry
COLL = None
def link(o):
    (COLL or bpy.context.scene.collection).objects.link(o); return o
def mesh(name, verts, faces, m=None, angle=40, loc=(0, 0, 0), cols=None, uv=None, rot=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.validate()
    if cols is not None:
        c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.array([(k, k, k, 1) if np.isscalar(k) else (*k, 1) for k in cols], 'f').ravel())
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); idx = np.zeros(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.array(uv, 'f')[idx].ravel())
    o = link(bpy.data.objects.new(name, me)); o.location = loc
    if rot: o.rotation_euler = rot
    if m: me.materials.append(m)
    if angle: smooth_angle(o, angle)
    return o
def smooth_angle(o, a):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); lim = math.radians(a)
    for f in bm.faces: f.smooth = True
    for ed in bm.edges: ed.smooth = len(ed.link_faces) != 2 or ed.calc_face_angle(0) < lim
    bm.to_mesh(me); bm.free()
def grid(name, nu, nv, fn, m, wrap=False, angle=0, loc=(0, 0, 0), cols=None, uv=None, rot=None):
    """Surface fn(u, v) with u, v in 0..1."""
    V, F, C, U = [], [], [], []; nn = nu if wrap else nu + 1
    for j in range(nv + 1):
        for i in range(nn):
            u, v = i / nu, j / nv; V.append(fn(u, v)); C.append(cols(u, v) if cols else 0); U.append(uv(u, v) if uv else (u, v))
    for j in range(nv):
        for i in range(nu): a, b = j * nn + i, j * nn + (i + 1) % nn; F.append((a, b, b + nn, a + nn))
    o = mesh(name, V, F, m, 0, loc, C if cols else None, U, rot)
    o.data.shade_smooth(); return o
def box(name, size, loc, m, bevel=.004, seg=3, rot=None):
    x, y, z = (s / 2 for s in size); v = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(name, v, f, m, 0, loc, rot=rot)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.harden_normals = False; o.data.shade_smooth(); w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return o
def fillet(pr, steps=5):
    out = []
    for i, c in enumerate(pr):
        p = np.array(c[:2], float); f = c[2] if len(c) > 2 else 0
        if not f or i in (0, len(pr) - 1): out.append(tuple(p)); continue
        a, b = np.array(pr[i - 1][:2], float), np.array(pr[i + 1][:2], float); da, db = a - p, b - p; la, lb = np.linalg.norm(da), np.linalg.norm(db); s, e = p + da / la * min(f, la * .48), p + db / lb * min(f, lb * .48)
        for k in range(steps + 1): t = k / steps; q = 1 - t; out.append(tuple(q * q * s + 2 * q * t * p + t * t * e))
    return out
def lathe(name, pr, m, seg=64, loc=(0, 0, 0), rot=None, steps=5, warp=None, angle=38):
    pr = fillet(pr, steps); V, F, U = [], [], []
    for j, (r, z) in enumerate(pr):
        for k in range(seg):
            a = k / seg * TAU; rr, zz = warp(r, z, a) if warp else (r, z); V.append((rr * math.cos(a), rr * math.sin(a), zz)); U.append((k / seg, j / len(pr)))
    for j in range(len(pr) - 1):
        for k in range(seg): a, b = j * seg + k, j * seg + (k + 1) % seg; F.append((a, b, b + seg, a + seg))
    if pr[0][0] < 1e-5 or pr[-1][0] < 1e-5:
        pass
    o = mesh(name, V, F, m, 0, loc, uv=U, rot=rot); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth_angle(o, angle); return o
def tube(name, pts, rad, m, seg=10, loc=(0, 0, 0), closed=False, caps=True):
    """Sweep a circle along points; rad may be a number or f(t)."""
    P = [Vector(p) for p in pts]; n = len(P); V, F = [], []; up = Vector((0, 0, 1)); prev = None
    for i, p in enumerate(P):
        d = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); d.normalize()
        if prev is None: x = d.cross(up if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
        else: x = (prev - d * prev.dot(d)).normalized()
        prev = x; y = d.cross(x); r = rad(i / (n - 1)) if callable(rad) else rad
        for k in range(seg): a = k / seg * TAU; V.append(p + x * math.cos(a) * r + y * math.sin(a) * r)
    for i in range(n if closed else n - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; j = (i + 1) % n * seg; F.append((a, b, j + (k + 1) % seg, j + k))
    if not closed and caps: F += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return mesh(name, V, F, m, 60, loc)
def bez(p, n=24):
    p = [Vector(q) for q in p]; out = []
    for k in range(n + 1):
        q = p[:]; t = k / n
        while len(q) > 1: q = [a.lerp(b, t) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out
def join(objs, name):
    """Merge meshes, keeping materials, uvs and colours, into one object."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; return objs[0]
def dup(o, loc, rot=None, scale=None, name=None):
    q = o.copy(); q.location = loc
    if rot is not None: q.rotation_euler = rot
    if scale is not None: q.scale = (scale,) * 3 if np.isscalar(scale) else scale
    if name: q.name = name
    return link(q)
def group(objs, name, loc, rot=(0, 0, 0), scale=1.):
    e = link(bpy.data.objects.new(name, None)); 
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = (scale,) * 3; return e
def rrect(w, h, r, seg=10):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)):
        out += [(cx + r * math.cos((a0 + k / seg) * math.pi / 2), cy + r * math.sin((a0 + k / seg) * math.pi / 2)) for k in range(seg + 1)]
    return out
def loft(name, rings, m, angle=40, cap=True, **k):
    n = len(rings[0]); V = [p for r in rings for p in r]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    if cap: F += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return mesh(name, V, F, m, angle, **k)
def slab(name, outline, t, m, r=.003, **k):
    """Rounded plate: outline in x, y; thickness t up z with softened edges."""
    c = np.mean(np.array(outline), 0); L = np.array(outline); d = L - c; ins = lambda q: [(c[0] + p[0] - np.sign(p[0]) * min(q, abs(p[0])), c[1] + p[1] - np.sign(p[1]) * min(q, abs(p[1]))) for p in d]
    rings = [[(x, y, z) for x, y in ins(q)] for q, z in ((r, 0), (r * .3, r * .3), (0, r), (0, t - r), (r * .3, t - r * .3), (r, t))]; return loft(name, rings, m, **k)
def text(name, body, size, loc, rot, m, font=None, align='CENTER', extrude=0.0002):
    c = bpy.data.curves.new(name, 'FONT'); c.body = body; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.extrude = extrude; c.resolution_u = 4
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    o = link(bpy.data.objects.new(name, c)); o.location = loc; o.rotation_euler = rot; c.materials.append(m); return o
