"""Building blocks for the courtyard: plaster planes, arches, steps, picture panels and light.
Units are metres. x runs right, y runs into the set, z is up. Late sun travels along SUN."""
import bpy, json, math, os, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import tessellate_polygon
TAU = math.tau
HERE = os.path.dirname(os.path.abspath(__file__)); VERSION = os.path.dirname(HERE); ASSETS = os.path.normpath(os.path.join(VERSION, '..', '..', 'assets'))
SUN = Vector((.66, .56, -.52)).normalized()
HEX = dict(petal='#f5d4ca', pearl='#f8f3ea', lilac='#dccfe6', powder='#c9dae7', celadon='#d3e0cb', champagne='#f6e3c4', marble='#f4eee5', letter='#fff6ec', gold='#dcb793', water='#b7cdd3')          # shades of pressed powder

def lin(h):
    h = h.lstrip('#'); return tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in bytes.fromhex(h))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# ------------------------------------------------------------------ materials
def mat(name, rough=.92, metal=0., bump=.12, **k):
    """Matt plaster in one of the brand colours; the grain is only for renders, the page adds its own."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(HEX.get(name.split('.')[0], '#cccccc')), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump:
        c = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .65
        p = t.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = bump; p.inputs['Distance'].default_value = .02
        t.links.new(c.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs['Fac'], p.inputs['Height']); t.links.new(p.outputs['Normal'], b.inputs['Normal'])
    return m
def photo(path, crop=None, glow=.35):
    """A picture: mostly lit by the set, partly by itself so faces never sink into shadow. crop = u0, v0, u1, v1 from the top left."""
    n = os.path.basename(path) + str(crop); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(ASSETS, path), check_existing=True)
    if crop:
        u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; q = t.nodes.new('ShaderNodeMapping'); q.inputs['Location'].default_value = (crop[0], 1 - crop[3], 0); q.inputs['Scale'].default_value = (crop[2] - crop[0], crop[3] - crop[1], 1)
        t.links.new(u.outputs[0], q.inputs['Vector']); t.links.new(q.outputs[0], i.inputs['Vector'])
    t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; b.inputs['Roughness'].default_value = .55
    return m

# ------------------------------------------------------------------ geometry
def add(name, me, m=None, where=None):
    o = bpy.data.objects.new(name, me); (where or bpy.context.scene.collection).objects.link(o)
    if m: o.data.materials.append(m)
    return o
def mesh(name, V, F, m=None, uv=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array([uv[v] for f in F for v in f], 'f').ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return add(name, me, m)
def box(name, x0, x1, y0, y1, z0, z1, m, bevel=.012, seg=2):
    V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    o = mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = False; bake_mods(o)
    return o
def bake_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old); return o
def arch(c, sill, w, h, n=40):
    """Outline of a round-headed opening: centre, foot height, width, height from foot to crown."""
    r = w / 2; s = sill + h - r; return [(c - r, sill), (c + r, sill)] + [(c + r * math.cos(a), s + r * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]
def slab(name, loops, thick, m, bevel=.012, res=3):
    """A flat wall cut from outlines in (across, up); the first outline is the wall, the others are openings. Front face at depth 0, back at `thick`."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = thick / 2 - bevel; c.bevel_depth = bevel; c.bevel_resolution = res; c.offset = -bevel
    for L in loops:
        s = c.splines.new('POLY'); s.points.add(len(L) - 1); s.points.foreach_set('co', np.array([(a, b, 0, 1) for a, b in L], 'f').ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    me.materials.clear(); me.transform(Matrix.Translation((0, thick / 2, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); me.update(); return add(name, me, m)
def rect(a0, a1, b0, b1): return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]

# ------------------------------------------------------------------ solids that know their own light map
# A Solid collects faces corner by corner: position, normal, picture coordinates, colour and the place on a light-map
# island. Island coordinates are kept as metres plus pixels (soft edges get a fixed number of pixels however thin they are),
# so bake.py can give every island the density it deserves.
EDGE = 3.                                    # pixels on the light map for a rounded edge
class Solid:
    def __init__(s, name, colour='marble', kind='plaster'):
        s.name, s.kind, s.rgb = name, kind, np.array(colour if not isinstance(colour, str) else lin(colour if colour[0] == '#' else HEX.get(colour.split('.')[0], '#cccccc')), 'd')
        s.P, s.N, s.L, s.U, s.C, s.F, s.I, s.isl = [], [], [], [], [], [], [], []
    def island(s, weight=1., bake=True, **k): s.isl.append(dict(w=float(weight), bake=bool(bake), **k)); return len(s.isl) - 1
    def face(s, P, N, L, i, U=None, rgb=None):
        """P corners, N one normal or one per corner, L island coordinates (metres across, metres up, pixels across, pixels up)."""
        k = len(P); a = len(s.P); P = [Vector(p) for p in P]; s.P += P; s.N += [Vector(N)] * k if len(N) == 3 and not hasattr(N[0], '__len__') else [Vector(n) for n in N]
        s.L += [tuple(l) + (0., 0.) if len(l) == 2 else tuple(l) for l in L]; s.U += [tuple(u) for u in U] if U is not None else [(0., 0.)] * k
        s.C += [tuple(s.rgb if rgb is None else rgb)] * k; s.F.append(tuple(range(a, a + k))); s.I.append(i)
    def quad(s, P, i, weight=1., U=None, rgb=None):
        """Flat four-cornered face with its own island when i is None."""
        P = [Vector(p) for p in P]; e = (P[1] - P[0]); f = (P[3] - P[0]); n = e.cross(f).normalized(); a = e.normalized(); b = n.cross(a); L = [((p - P[0]).dot(a), (p - P[0]).dot(b)) for p in P]
        s.face(P, n, L, s.island(weight) if i is None else i, U, rgb)
    def done(s, m=None, pivot=None, parent=None):
        me = bpy.data.meshes.new(s.name); O = Vector(pivot) if pivot is not None else Vector((0, 0, 0)); me.from_pydata([tuple(p - O) for p in s.P], [], s.F); n = len(s.P)
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array(s.U, 'f').ravel())
        for nm, w in (('lm', 0), ('lp', 2)): me.attributes.new(nm, 'FLOAT2', 'CORNER').data.foreach_set('vector', np.array(s.L, 'f')[:, w:w + 2].ravel())
        me.attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[np.array(s.C, 'f'), np.ones(n, 'f')].ravel()); me.attributes.new('island', 'INT', 'FACE').data.foreach_set('value', np.array(s.I, 'i')); bed = np.zeros(len(s.F), 'i'); bed[getattr(s, 'bed', [])] = 1; me.attributes.new('bed', 'INT', 'FACE').data.foreach_set('value', bed)
        me.attributes.new('nrm', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', np.array([tuple(v) for v in s.N], 'f').ravel())
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update(); me.normals_split_custom_set([tuple(v) for v in s.N]); o = add(s.name, me, m or paint()); o['kind'] = s.kind; o['islands'] = json.dumps(s.isl)
        if pivot is not None: o.location = O
        if parent: o.parent = parent; o.location = O - parent.location
        return o

def paint():
    """One matt material for the whole set: colour from the faces, a faint hand-trowelled unevenness in the normal."""
    m = bpy.data.materials.get('set')
    if m: return m
    m = bpy.data.materials.new('set'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfDiffuse'); a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'
    g = N('ShaderNodeNewGeometry'); t.links.new(a.outputs['Color'], b.inputs['Color']); t.links.new(b.outputs[0], out.inputs[0]); add_ = None
    for scale, amp, det in ((.55, .030, 2), (2.6, .022, 3)):
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; t.links.new(g.outputs['Position'], n.inputs['Vector'])
        c = N('ShaderNodeVectorMath'); c.operation = 'SUBTRACT'; c.inputs[1].default_value = (.5, .5, .5); t.links.new(n.outputs['Color'], c.inputs[0]); k = N('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs['Scale'].default_value = amp * TROWEL; t.links.new(c.outputs[0], k.inputs[0])
        q = N('ShaderNodeVectorMath'); t.links.new(add_ or g.outputs['Normal'], q.inputs[0]); t.links.new(k.outputs[0], q.inputs[1]); add_ = q.outputs[0]
    z = N('ShaderNodeVectorMath'); z.operation = 'NORMALIZE'; t.links.new(add_, z.inputs[0]); t.links.new(z.outputs[0], b.inputs['Normal']); return m
TROWEL = 1.

def _outline(P, r, corner=25.):
    """Rounds an outline: returns per point the inset position, the directions its edge points move in and whether it is a real corner."""
    P = np.asarray(P, 'd'); d = np.roll(P, -1, 0) - P; keep = np.hypot(*d.T) > 1e-7; P = P[keep]; d = np.roll(P, -1, 0) - P; L = np.hypot(*d.T); d /= L[:, None]; n = np.c_[d[:, 1], -d[:, 0]]; out = []
    for i in range(len(P)):
        a, b = n[i - 1], n[i]; th = math.degrees(math.atan2(d[i - 1][0] * d[i][1] - d[i - 1][1] * d[i][0], d[i - 1] @ d[i])); m = (a + b) / max(1 + a @ b, .15)
        if th > corner:
            k = 2 if th < 60 else 3; t = np.radians(th) * np.arange(k + 1) / k; c, s = np.cos(t), np.sin(t); D = [np.array((a[0] * cc - a[1] * ss, a[0] * ss + a[1] * cc)) for cc, ss in zip(c, s)]
        else: D = [m]
        out.append(dict(p=P[i] - m * r, D=D, sharp=abs(th) > corner, n0=a, n1=b, m=m / np.linalg.norm(m)))
    return out, L
def _area(P): P = np.asarray(P); x, y = P.T; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def prism(S, loops, depth, frame, r=.014, seg=2, front=1., side=1., back=1., rgb=None, side_rgb=None):
    """A thick shape cut from outlines (the first is the edge, the others are openings) with soft edges all round.
    frame = origin, across, up, into. Every face group gets its own island; bake.py drops the ones nobody can see."""
    O, A, B, C = [Vector(v) for v in frame]; at = lambda a, b, c: O + A * a + B * b + C * c; dirv = lambda q, z: (A * q[0] + B * q[1]) * 1. + C * z; rings = []
    r = min(r, depth * .45)
    for k, P in enumerate(loops):
        P = [tuple(p) for p in P]; P = P if (_area(P) > 0) == (k == 0) else P[::-1]; rings.append(_outline(P, r))
    fl = [[Vector((v['p'][0], v['p'][1], 0)) for v in R] for R, _ in rings]; flat = [v for l in fl for v in l]; tris = tessellate_polygon(fl); f0 = S.island(front, face='front'); b0 = S.island(back, face='back')
    for t in tris:
        q = [flat[i] for i in t]
        if (q[1] - q[0]).cross(q[2] - q[0]).z < 0: q = q[::-1]
        S.face([at(p.x, p.y, 0) for p in q], -C, [(p.x, p.y) for p in q], f0, rgb=rgb); q = q[::-1]; S.face([at(p.x, p.y, depth) for p in q], C, [(-p.x, p.y) for p in q], b0, rgb=rgb)
    rows = [(r * math.sin(f), r * (1 - math.cos(f)), math.sin(f), -math.cos(f), 0., EDGE * j / seg) for j in range(seg + 1) for f in (math.pi / 2 * j / seg,)]
    rows += [(r * math.cos(f), depth - r * (1 - math.sin(f)), math.cos(f), math.sin(f), depth - 2 * r, EDGE + EDGE * j / seg) for j in range(seg + 1) for f in (math.pi / 2 * j / seg,)]
    sc = rgb if side_rgb is None else side_rgb
    for R, L in rings:
        n = len(R); start = next((i for i in range(n) if R[i]['sharp']), 0); i0 = None; s = sp = 0.
        for jj in range(n):
            i = (start + jj) % n; v, w = R[i], R[(i + 1) % n]
            if v['sharp'] or i0 is None: i0 = S.island(side, face='side'); s = sp = 0.
            cols = [(v, v['D'][-1], v['n1'] if v['sharp'] else v['m'], s, sp), (w, w['D'][0], w['n0'] if w['sharp'] else w['m'], s + L[i], sp)]; s += L[i]
            if w['sharp'] and len(w['D']) > 1:
                for h, D in enumerate(w['D'][1:], 1): cols.append((w, D, D, s, sp + EDGE * h / (len(w['D']) - 1)))
            for (v0, d0, n0, s0, p0), (v1, d1, n1, s1, p1) in zip(cols, cols[1:]):
                for (q0, c0, m0, z0, t0, y0), (q1, c1, m1, z1, t1, y1) in zip(rows, rows[1:]):
                    X = [(v0, d0, n0, s0, p0, q0, c0, m0, z0, t0, y0), (v0, d0, n0, s0, p0, q1, c1, m1, z1, t1, y1), (v1, d1, n1, s1, p1, q1, c1, m1, z1, t1, y1), (v1, d1, n1, s1, p1, q0, c0, m0, z0, t0, y0)]
                    P = [at(*(a[0]['p'] + a[1] * a[5]), a[6]) for a in X]; keep = [k for k in range(4) if (P[k] - P[k - 1]).length > 1e-6]
                    if len(keep) < 3: continue
                    S.face([P[k] for k in keep], [dirv(X[k][2] * X[k][7], X[k][8]).normalized() for k in keep], [(X[k][3], X[k][9], X[k][4], X[k][10]) for k in keep], i0, rgb=sc)
    return S
FRONT = lambda y: ((0, y, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))            # face looks at the visitor (-y)
RIGHT = lambda x: ((x, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0))           # face looks right (+x)
LEFT = lambda x: ((x, 0, 0), (0, -1, 0), (0, 0, 1), (1, 0, 0))            # face looks left (-x); across = -y
UP = lambda z: ((0, 0, z), (1, 0, 0), (0, 1, 0), (0, 0, -1))              # face looks up
def block(S, x0, x1, y0, y1, z0, z1, r=.014, seg=2, **k): return prism(S, [rect(x0, x1, y0, y1)], z1 - z0, UP(z1), r, seg, **k)
def minus(rects, h):
    """Rectangles (x0, x1, y0, y1) with the rectangle h cut out of them."""
    out = []
    for x0, x1, y0, y1 in rects:
        a, b, c, d = max(x0, h[0]), min(x1, h[1]), max(y0, h[2]), min(y1, h[3])
        if a >= b - 1e-6 or c >= d - 1e-6: out.append((x0, x1, y0, y1)); continue
        out += [q for q in ((x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, c), (a, b, d, y1)) if q[1] - q[0] > 1e-5 and q[3] - q[2] > 1e-5]
    return out
def paving(S, x0, x1, y0, y1, z, slab=(1.6, 1.6), origin=(0., 0.), joint=.008, tone=.035, holes=(), parts=None, seed=1, stagger=0., dark=.70, weight=1.):
    """Large stone slabs with fine open joints; a darker bed shows through the joints. parts = list of (x0, x1, y0, y1, weight) with their own light-map density."""
    rnd = random.Random(seed); parts = parts or [(x0, x1, y0, y1, weight)]; isl = [S.island(p[4], face='floor') for p in parts]; w, h = slab
    for k, (a0, a1, b0, b1, _) in enumerate(parts):
        R = [(a0, a1, b0, b1)]
        for q in holes: R = minus(R, q)
        for a, b, c, d in R: S.face([(a, c, z - joint), (b, c, z - joint), (b, d, z - joint), (a, d, z - joint)], (0, 0, 1), [(a, c), (b, c), (b, d), (a, d)], isl[k], rgb=S.rgb * dark); S.bed = getattr(S, 'bed', []) + [len(S.F) - 1]
    for j in range(math.floor((y0 - origin[1]) / h), math.ceil((y1 - origin[1]) / h)):
        off = (j % 2) * stagger * w
        for i in range(math.floor((x0 - origin[0] - off) / w), math.ceil((x1 - origin[0] - off) / w)):
            q = joint / 2; c = (origin[0] + off + i * w + q, origin[0] + off + (i + 1) * w - q, origin[1] + j * h + q, origin[1] + (j + 1) * h - q); f = 1 + rnd.uniform(-1, 1) * tone; warm = rnd.uniform(-1, 1) * tone * .35; rgb = S.rgb * f * np.array((1 + warm, 1, 1 - warm))
            for k, (a0, a1, b0, b1, _) in enumerate(parts):
                R = [(max(c[0], a0), min(c[1], a1), max(c[2], b0), min(c[3], b1))]
                if R[0][1] - R[0][0] < 1e-4 or R[0][3] - R[0][2] < 1e-4: continue
                for g in holes: R = minus(R, g)
                for a, b, e, d in R: S.face([(a, e, z), (b, e, z), (b, d, z), (a, d, z)], (0, 0, 1), [(a, e), (b, e), (b, d), (a, d)], isl[k], rgb=rgb)
    return S

# ------------------------------------------------------------------ light
def sky(top='#a5bdd3', low='#f4e9e4', strength=.72, split=.5):
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (*lin(low), 1); r.color_ramp.elements[1].color = (*lin(top), 1); r.color_ramp.elements[1].position = split; r.color_ramp.interpolation = 'EASE'
    t.links.new(c.outputs['Generated'], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; return w
def sun(energy=5.6, colour='#ffe3c8', angle=2.4):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.color = lin(colour); l.angle = math.radians(angle); o = bpy.data.objects.new('sun', l); o.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def camera(pos, look, fov, aspect, shift=(0, 0), focus=None, fstop=5.6):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; o.location = pos; o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 12 / math.tan(math.radians(fov) / 2); c.shift_x = shift[0]; c.shift_y = shift[1]; c.clip_end = 400
    if focus: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    return o
def render(path, w, h, spp=32, threads=4, exposure=0., look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 4; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 8
    s.render.threads_mode = 'FIXED'; s.render.threads = threads; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.film_transparent = False; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = exposure
    try: s.view_settings.look = look
    except TypeError: pass
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
