"""The Kit, modelled in Blender (bpy 5.3). Builds every part, bakes ambient occlusion and the
pressed-powder relief, and exports kit-raw.glb plus the textures.

    python model_kit.py <output folder>

Coordinates below are the web scene's (x right, y up, z towards the viewer); `B` maps them to
Blender's. Each part is centred on its pivot, so kit.js only has to place and turn the groups.
Parts are named <group>__<material>; kit.js reads both halves.
"""
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector
OUT = os.path.join(os.path.abspath(sys.argv[-1]), ''); os.makedirs(OUT, exist_ok=True)
TAU = math.tau
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
B = lambda p: (p[0], -p[2], p[1])
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def smooth(a, b, v): t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t)
lerp = lambda a, b, t: a + (b - a) * t
srgb = lambda h: tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in (h >> 16 & 255, h >> 8 & 255, h & 255))
parts = []

def material(name):
    m = bpy.data.materials.get(name)
    if not m: m = bpy.data.materials.new(name); m.use_nodes = True
    return m

def add(name, verts, faces, uv0=None, uv1=None, sharp=35, cols=None, normals=None):
    """Mesh object from web-space vertices; uv lists are per face corner."""
    me = bpy.data.meshes.new(name); me.from_pydata([B(v) for v in verts], [], faces)
    a = me.uv_layers.new(name='UVMap'); b = me.uv_layers.new(name='AO')
    if uv0: a.data.foreach_set('uv', np.array(uv0, 'f').ravel())
    if uv1: b.data.foreach_set('uv', np.array(uv1, 'f').ravel())
    if cols is not None:
        c = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.array([(*k, 1) for k in cols], 'f').ravel())
        me.color_attributes.active_color = c
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); finish(o, sharp, uv1 is None)
    if normals is not None: me.normals_split_custom_set_from_vertices([Vector(B(n)).normalized() for n in normals])
    return o

def finish(o, sharp=35, unwrap=True):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.materials.clear(); o.data.materials.append(material(o.name.split('__')[1]))
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sharp))
    if unwrap:
        for n in ('UVMap', 'AO'):
            if n not in o.data.uv_layers: o.data.uv_layers.new(name=n)
        o.data.uv_layers.active = o.data.uv_layers['AO']
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    parts.append(o); return o

# ------------------------------------------------------------------ lathe with true fillets
def profile(corners, steps=6):
    out = []
    for i, c in enumerate(corners):
        p = np.array(c[:2], float); f = c[2] if len(c) > 2 else 0
        if not f or i in (0, len(corners) - 1): out.append(tuple(p)); continue
        a, b = np.array(corners[i - 1][:2], float), np.array(corners[i + 1][:2], float); da, db = a - p, b - p
        s = p + da / np.linalg.norm(da) * min(f, np.linalg.norm(da) * .48); e = p + db / np.linalg.norm(db) * min(f, np.linalg.norm(db) * .48)
        for k in range(steps + 1):
            t = k / steps; u = 1 - t; w = .7071; d = u * u + 2 * w * u * t + t * t
            out.append(tuple((u * u * s + 2 * w * u * t * p + t * t * e) / d))
    return out

def lathe(name, corners, seg=64, steps=6, warp=None, at=(0, 0, 0), raw=False, sharp=35):
    """Revolve [radius, height, fillet] corners (bottom centre, outwards, up). warp(r, y, angle) -> (x, y, z)."""
    pr = profile(corners, steps); L = [0]
    for a, b in zip(pr, pr[1:]): L.append(L[-1] + math.dist(a, b))
    R = max(r for r, _ in pr); verts, faces, u0, u1, row = [], [], [], [], []
    for r, y in pr:
        if r < 1e-6: row.append([len(verts)] * seg); verts.append((at[0], (warp(0, y, 0)[1] if warp else y) + at[1], at[2])); continue
        row.append(list(range(len(verts), len(verts) + seg)))
        for k in range(seg):
            a = k / seg * TAU; x, yy, z = warp(r, y, a) if warp else (r * math.sin(a), y, r * math.cos(a)); verts.append((x + at[0], yy + at[1], z + at[2]))
    for j in range(len(pr) - 1):
        for k in range(seg):
            q = [row[j][k], row[j][(k + 1) % seg], row[j + 1][(k + 1) % seg], row[j + 1][k]]; uv = [(k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)]
            keep = [i for i in range(4) if q[i] != q[i - 1]]
            if len(keep) < 3: continue
            faces.append([q[i] for i in keep])
            for i in keep: s, t = uv[i]; u0.append((s / seg, L[t])); u1.append((s / seg * TAU * R * .7, L[t]))
    if raw: return verts, faces, u0, u1
    return add(name, verts, faces, u0, u1, sharp)

def merge(name, geos, sharp=35, cols=None):
    V, F, U0, U1, C = [], [], [], [], []; off = 0.
    for i, (v, f, a, b) in enumerate(geos):
        n = len(V); V += v; F += [[k + n for k in q] for q in f]; U0 += a; w = max(p[0] for p in b)
        U1 += [(p[0] + off, p[1]) for p in b]; off += w + .02
        if cols: C += [cols[i]] * len(v)
    return add(name, V, F, U0, U1, sharp, C or None)

def reeds(n, depth, y0, y1, rmin, ease=.012):
    """Convex vertical reeding between two heights, fading out softly at both ends."""
    def w(r, y, a):
        if r > rmin: r -= depth * (1 - abs(math.cos(n * a / 2)) ** .8) * smooth(y0, y0 + ease, y) * (1 - smooth(y1 - ease, y1, y))
        return r * math.sin(a), y, r * math.cos(a)
    return w
def rows(r, y0, y1, n=3, ease=.012):   # extra rows so reeding has somewhere to fade
    return [[r, y] for y in (y0, y0 + ease * .5, y0 + ease, y1 - ease, y1 - ease * .5, y1)]

# ------------------------------------------------------------------ LIPSTICK
N = 34
lathe('lipBase__lacquer', [[0, .012], [.0965, .012], [.0985, .016, .003]] + rows(.1, .03, .33) + [[.1, .352, .004], [.09, .356]], N * 4, 3, reeds(N, .0065, .03, .33, .09))
merge('lipBase__polished', [
    lathe('', [[0, 0], [.0985, 0, .005], [.1, .0125, .003], [.09, .0125]], 56, 3, raw=True),
    lathe('', [[.09, .353], [.1035, .353, .004], [.1035, .372, .003], [.1005, .376, .002], [.1035, .38, .003], [.1035, .402, .005], [.084, .402]], 56, 3, raw=True)])
lathe('lip__metal', [[.0855, .4], [.0855, .608], [.0842, .611, .001], [.0855, .614], [.0855, .624], [.0842, .627, .001], [.0855, .63], [.0855, .66, .004], [.0762, .66, .003], [.0752, .42]], 72, 4)
H, RB, SL = .36, .0695, 1.12
def slant(r, y, a):      # the classic slanted tip, very slightly hollowed like a freshly moulded bullet
    x, z = r * math.sin(a), r * math.cos(a); y0 = H - SL * 2 * RB - .02
    if y > y0:
        cut = H - SL * (RB - x) - .010 * (1 - (r / RB) ** 2); y = y0 + (y - y0) * (cut - y0) / (H - y0)
    return x, y, z
lathe('lipBullet__bullet', [[0, 0], [RB, 0]] + [[RB, H * k / 14] for k in range(1, 13)] + [[RB, H, .011]] + [[RB * k / 8, H] for k in range(7, -1, -1)], 80, 8, slant, sharp=60)
lathe('cap__lacquer', [[0, .385], [.092, .385, .004], [.092, .03], [.1005, .03], [.1005, .042, .002]] + rows(.1028, .05, .372) + [[.1028, .388, .004], [.1005, .392], [.0995, .4], [0, .4]], N * 4, 3, reeds(N, .0065, .05, .372, .098))
merge('cap__polished', [
    lathe('', [[.0905, .03], [.0905, 0, .002], [.1045, 0, .004], [.1045, .031, .003], [.1, .031]], 56, 3, raw=True),
    lathe('', [[.1, .39], [.103, .39, .002], [.103, .404, .005], [.094, .4115, .003], [.09, .409, .002], [0, .411]], 56, 3, raw=True)])

# ------------------------------------------------------------------ COMPACT
CR, CH, HZ = .39, .07, .39 + .008
lathe('compact__lacquer', [[0, 0], [CR - .03, 0, .006], [CR - .012, .012, .012], [CR - .006, CH - .024, .004], [CR - .012, CH - .02], [CR - .012, CH, .002], [.352, CH, .004], [.350, .044], [0, .044]], 96, 5)
def coin(n, d): return lambda r, y, a: ((r - (d * (.5 - .5 * math.cos(n * a)) if r > CR - .003 else 0)) * math.sin(a), y, (r - (d * (.5 - .5 * math.cos(n * a)) if r > CR - .003 else 0)) * math.cos(a))
def rod(x0, x1, r, y, z, seg=20):      # hinge barrel lying along x, with rounded ends
    v, f, a, b = lathe('', [[0, x0], [r, x0, .003], [r, x1, .003], [0, x1]], seg, 3, raw=True)
    return [(p[1], y + p[0], z + p[2]) for p in v], [q[::-1] for q in f], a[::1], b
merge('compact__polished', [
    lathe('', [[CR - .014, CH - .024], [CR, CH - .024, .002], [CR, CH - .003, .002], [CR - .014, CH - .003]], 96 * 3, 1, coin(96, .0035), raw=True),
    lathe('', [[0, .0445], [.344, .0445], [.344, .070, .003], [.3225, .070, .004], [.3225, .052], [0, .052]], 128, 4, raw=True),
    rod(-.105, -.036, .0165, CH, -HZ), rod(.036, .105, .0165, CH, -HZ)], sharp=40)
# quadrant UVs into relief.webp: planar from above, u = x, v = -z
def planar(o, quad, R):
    me = o.data; uv = me.uv_layers['UVMap'].data
    for l in me.loops:
        c = me.vertices[l.vertex_index].co; uv[l.index].uv = (quad[0] + .25 + clamp(c.x / R, -1, 1) * .235, quad[1] + .25 + clamp(c.y / R, -1, 1) * .235)
o = lathe('compact__powder', [[0, .052], [.3215, .052], [.3215, .0625, .005]] + [[.31 * k / 6, .0655 - .001 * (k / 6) ** 2] for k in range(6, -1, -1)], 128, 5); planar(o, (0, .5), .3215)
inlid = lambda g: ([(x, y - CH, z + HZ) for x, y, z in g[0]], *g[1:])
dome = lambda r: .137 - .022 * (r / CR) ** 2
o = merge('compactLid__engraved', [inlid(lathe('', [[.336, dome(.336)]] + [[.336 * k / 10, dome(.336 * k / 10)] for k in range(9, -1, -1)], 128, 4, raw=True))])
for l in o.data.loops:
    c = o.data.vertices[l.vertex_index].co; o.data.uv_layers['UVMap'].data[l.index].uv = (.75 + c.x / .336 * .235, .25 + (c.y + HZ) / .336 * .235)
merge('compactLid__lacquer', [inlid(lathe('', [[0, .083], [.342, .083], [.342, .0712, .002], [CR - .012, .0712, .002], [CR - .012, .078], [CR - .004, .080, .002], [CR - .002, .1, .02], [.352, dome(.352), .006], [.346, dome(.346)]], 96, 5, raw=True))])
bead = lambda r0, r1, h: [[r0, dome(r0) - .002], [r0, dome(r0) + h, (r1 - r0) / 2], [r1, dome(r1) + h, (r1 - r0) / 2], [r1, dome(r1) - .002]]
merge('compactLid__polished', [
    inlid(lathe('', bead(.335, .347, .0045), 128, 5, raw=True)),
    inlid(lathe('', [[CR - .014, CH + .001], [CR, CH + .001, .002], [CR, CH + .0095, .002], [CR - .014, CH + .0095]], 288, 1, coin(96, .0035), raw=True)),
    inlid(lathe('', [[.3365, .083], [.3365, .0802, .001], [.3425, .0802, .001], [.3425, .083]], 128, 3, raw=True)),
    rod(-.033, .033, .0165, 0, 0)], sharp=40)
def disc(r, y, z, seg=96):
    v = [(r * math.sin(k / seg * TAU), y, z + r * math.cos(k / seg * TAU)) for k in range(seg)]; f = [list(range(seg))[::-1]]; u = [(v[i][0], v[i][2]) for i in f[0]]
    return v, f, u, u
merge('compactLid__mirror', [disc(.3372, .0818 - CH, HZ)])

# ------------------------------------------------------------------ PALETTE: solids, booleans and bevels
PW, PL, PT = .8, 1.35, .07
def arch(inset, z0=0, seg=48):          # outline in (x, z); hinge along the back at z = 0, arch towards the viewer
    w, r = PW / 2 - inset, PW / 2 - inset; c = PL - PW / 2
    return [(-w, z0 + inset), (w, z0 + inset)] + [(r * math.cos(a), z0 + c + r * math.sin(a)) for a in [math.pi * k / seg for k in range(seg + 1)]]
def slab(name, outline, y0, y1):
    n = len(outline); v = [(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline]
    f = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata([B(p) for p in v], [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); return o
def apply(o, *mods):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for kind, kw in mods:
        m = o.modifiers.new(kind, kind)
        for k, v in kw.items(): setattr(m, k, v)
        bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def cut(o, cutters):
    for c in cutters: apply(o, ('BOOLEAN', dict(object=c, operation='DIFFERENCE', solver='EXACT'))); bpy.data.objects.remove(c)
    return o
bev = lambda w, s=4: ('BEVEL', dict(width=w, segments=s, limit_method='ANGLE', angle_limit=math.radians(40), harden_normals=False))
WELLS = [(0, .95, .262), (-.19, .2, .14), (.19, .2, .14), (-.19, .5, .14), (.19, .5, .14)]
circle = lambda x, z, r, n=72: [(x + r * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for k in range(n)]
body = cut(slab('palette__lacquer', arch(.002), 0, PT), [slab('c', circle(x, z, r), .036, .2) for x, z, r in WELLS])
finish(apply(body, bev(.0055)), 32)
tins, pans, cols = [], [], []
for i, (x, z, r) in enumerate(WELLS):
    ro = r - .003
    tins.append(lathe('', [[0, .038], [ro, .038], [ro, PT + .0015, .003], [ro - .011, PT + .0015, .003], [ro - .013, .046], [0, .046]], 48, 3, at=(x, 0, z), raw=True))
    pan = [[0, .046], [ro - .0135, .046], [ro - .0135, PT - .008, .004]] + [[(ro - .02) * k / 4, PT - .0055 - .0012 * (k / 4) ** 2] for k in range(4, -1, -1)]
    if i == 0: o = lathe('palette__blush', pan, 72, 4, at=(x, 0, z)); bl = o
    else: pans.append(lathe('', pan, 48, 3, at=(x, 0, z), raw=True)); cols.append(srgb([0xecd3ba, 0xcf9488, 0x9a625a, 0x54332f][i - 1]))
def quad_uv(o, centres, quad):
    me = o.data; uv = me.uv_layers['UVMap'].data
    for l in me.loops:
        c = me.vertices[l.vertex_index].co; x, z, r = min(centres, key=lambda w: math.hypot(c.x - w[0], -c.y - w[1]) / w[2]); uv[l.index].uv = (quad[0] + .25 + (c.x - x) / r * .235, quad[1] + .25 + (c.y + z) / r * .235)
quad_uv(bl, WELLS[:1], (.5, .5)); o = merge('palette__pans', pans, cols=cols); quad_uv(o, WELLS[1:], (0, 0))
HY, HP = PT + .004, -.004                                     # hinge axis
merge('palette__polished', tins + [rod(-.29, -.145, .0135, HY, HP), rod(.145, .29, .0135, HY, HP)])
lid = slab('paletteLid__lacquer', arch(.002, .004), .001, .036)
cut(lid, [slab('c', arch(.044, .004), -.1, .0045)]); finish(apply(lid, bev(.005)), 32)
def ribbon(ins0, ins1, y0, y1):                                # a raised champagne line following the arch
    a, b = arch(ins0, .004), arch(ins1, .004); n = len(a); v = [(x, y, z) for ring, y in ((a, y0), (a, y1), (b, y1), (b, y0)) for x, z in ring]
    return v, [[r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i] for r in range(3) for i in range(n)]
v, f = ribbon(.07, .079, .034, .0385); v2, f2 = ribbon(.093, .096, .034, .0375); k = len(v); v3, f3 = ribbon(.0425, .047, .005, .0008)
o = add('paletteLid__metal', v + v2 + v3, f + [[i + k for i in q] for q in f2] + [[i + k * 2 for i in q] for q in f3])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
v = [(x, .0020, z) for x, z in arch(.045, .004)]; f = [list(range(len(v)))]; add('paletteLid__mirror', v, f, [(p[0], p[2]) for p in v], [(p[0], p[2]) for p in v])
if (o := bpy.data.objects['paletteLid__mirror']).data.polygons[0].normal.z > 0: o.data.flip_normals()

# ------------------------------------------------------------------ BRUSH
hp = [[0, 0], [.010, .001], [.017, .006], [.0205, .013]]
for i in range(1, 33):
    t = i / 32; e = clamp(t / .78); hp.append([lerp(.0215, .0475, -(math.cos(math.pi * e) - 1) / 2) - .007 * clamp((t - .8) / .2) ** 1.4, .013 + t])
lathe('brush__lacquer', hp, 56)
lathe('brush__metal', [[.038, 1.0], [.0445, 1.0, .002], [.0475, 1.012, .004], [.0475, 1.022, .004], [.0445, 1.034, .004], [.0445, 1.044, .003], [.0475, 1.054, .004], [.0475, 1.064, .004], [.0448, 1.078, .005],
    [.050, 1.13], [.0605, 1.262], [.0622, 1.272, .003], [.0622, 1.284, .003], [.0565, 1.284, .002], [.0545, 1.22]], 72, 4)
R0, RM, LEN, Y0 = .054, .150, .50, 1.262
def env(t):                                                     # silhouette: leaves the ferrule, swells, closes in a soft dome
    return lerp(R0, RM, smooth(0, .55, t) ** .9) * math.sqrt(max(0, 1 - smooth(.5, 1.06, t) ** 2.1))
C_ROOT, C_MID, C_TIP = np.array(srgb(0x2b1a17)), np.array(srgb(0xa9705f)), np.array(srgb(0xfbe9df))
tone = lambda t: C_ROOT + (C_MID - C_ROOT) * smooth(.02, .42, t) if t < .42 else C_MID + (C_TIP - C_MID) * smooth(.42, .86, t)
core = [[max(.0004, env(i / 30) * .9), Y0 + i / 30 * LEN * .955] for i in range(31)]; core[-1][0] = 0
o = lathe('brush__fibre', core, 48, sharp=80)
c = o.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
for i, vtx in enumerate(o.data.vertices): c.data[i].color = (*(tone(clamp((vtx.co.z - Y0) / LEN)) * .8), 1)
rng = np.random.default_rng(7); V, F, Nn, C = [], [], [], []; COUNT, K = 2700, 3
clumps = [(rng.random() * TAU, rng.random() ** .5) for _ in range(150)]
for s in range(COUNT):
    rho = rng.random() ** .28; phi = rng.random() * TAU                                        # mostly the outside, where they are seen
    cp = min(clumps, key=lambda q: (math.cos(q[0]) * q[1] - math.cos(phi) * rho) ** 2 + (math.sin(q[0]) * q[1] - math.sin(phi) * rho) ** 2)
    top = (1 - .012 * rng.random()) * (1 - (.30 * rho ** 3) * rng.random() ** 1.6); w0 = .0038 + .0020 * rng.random(); shade = .82 + .30 * rng.random(); wob = (rng.random(2) - .5) * .006; n0 = len(V)
    for k in range(K + 1):
        t = k / K; h = t * top; e = env(h) * rho; ph = phi + .10 * t * math.sin(cp[0] - phi) * .5
        x, z = math.cos(ph) * e + wob[0] * t * t, math.sin(ph) * e + wob[1] * t * t; y = Y0 + h * LEN; w = w0 * (1 - .82 * t ** 2.2)
        tx, tz = -math.sin(ph), math.cos(ph); sl = (env(min(1, h + .03)) - env(max(0, h - .03))) / (.06 * LEN); nx, ny, nz = math.cos(ph), -sl * .8, math.sin(ph)
        col = tone(h) * shade * lerp(.55, 1, smooth(.0, .25, h)) * lerp(.62, 1, rho ** 3)
        for sd in (-1, 1): V.append((x + tx * w * sd, y, z + tz * w * sd)); Nn.append((nx + tx * sd * .55, ny, nz + tz * sd * .55)); C.append(tuple(col))
    for k in range(K): a = n0 + k * 2; F.append([a, a + 1, a + 3, a + 2])
hair = add('brushHair__fibre', V, F, [(0, 0)] * (len(F) * 4), [(0, 0)] * (len(F) * 4), 180, C, Nn); parts.remove(hair)

# ------------------------------------------------------------------ relief map: pressed powder and lid engraving
def relief(n=1024):
    q = n // 2; g = (np.arange(q) + .5) / q * 2 - 1; X, Y = np.meshgrid(g / .94, g / .94); r = np.hypot(X, Y); a = np.arctan2(Y, X)
    st = lambda a0, b0, v: np.clip((v - a0) / (b0 - a0), 0, 1) ** 2 * (3 - 2 * np.clip((v - a0) / (b0 - a0), 0, 1))
    line = lambda d, w: 1 - st(w * .45, w, np.abs(d))
    grain = np.random.default_rng(3).normal(size=(q, q)); grain = sum(np.roll(grain, s, ax) for s, ax in ((0, 0), (1, 0), (-1, 0), (1, 1), (-1, 1))) / 5
    def flower(R, n, turn=0.):                                   # n overlapping pointed petals: 0 outside, domed towards each spine
        best = np.zeros_like(r)
        for k in range(n):
            t = a - (k + turn) * TAU / n; u, v = r * np.cos(t) / R, r * np.sin(t) / R      # along / across the petal
            half = np.where((u > 0) & (u < 1), .36 * np.sin(np.pi * np.clip(u, 0, 1) ** .8) ** .8, 1e-6); best = np.maximum(best, np.sqrt(np.clip(1 - (v / half) ** 2, 0, 1)) * (.55 + .45 * st(0, .5, u)))
        return best
    rays = lambda n: (np.cos(a * n) * .5 + .5) ** .8
    back, front, bud = flower(.60, 8, .5), flower(.46, 8), np.sqrt(np.clip(1 - (r / .10) ** 2, 0, 1))
    rose = np.maximum(np.maximum(.75 * back, np.where(front > .05, .35 + .8 * front, 0)), np.where(r < .10, 1.0 + .45 * bud, 0))
    powder = np.maximum(rose, .45 * rays(40) * st(.50, .62, r) * (1 - st(.72, .79, r))) + .9 * line(r - .83, .022) \
        + .75 * np.maximum(0, 1 - np.hypot((np.mod(a * 48 / TAU, 1) - .5) * TAU * .905 / 48, r - .905) / .033) ** .5
    blush = np.maximum(.55 * rays(30) * st(.30, .42, r) * (1 - st(.76, .84, r)), .8 * flower(.36, 6)) + 1.0 * line(r - .88, .025)
    s2 = 1 / math.sqrt(2); weave = (np.cos((X + Y) * s2 * 34) * .5 + .5) ** 3 + (np.cos((X - Y) * s2 * 34) * .5 + .5) ** 3; linen = .45 * weave * (1 - st(.80, .88, r)) + .9 * line(r - .9, .03)
    # lid: a guilloche of overlapping circles round a plain medallion
    guil = sum(line(np.hypot(X - .46 * math.cos(k * TAU / 16), Y - .46 * math.sin(k * TAU / 16)) - .46, .024) for k in range(16)); guil = np.minimum(guil, 1.2) * st(.30, .32, r) * (1 - st(.93, .95, r))
    lidr = -.8 * guil - 1.0 * line(r - .30, .02) - 1.0 * line(r - .955, .02)
    out = np.zeros((n, n, 3))
    for (yy, xx), h, amp, gr in (((1, 0), powder, 5.0, .030), ((1, 1), blush, 5.0, .035), ((0, 0), linen, 4.2, .04), ((0, 1), lidr, 2.6, 0)):
        for _ in range(2): h = (h + np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 5
        h = h + grain * gr; gy, gx = np.gradient(h); nx, ny = -gx * amp, -gy * amp; l = np.sqrt(nx * nx + ny * ny + 1)
        out[yy * q:(yy + 1) * q, xx * q:(xx + 1) * q] = np.stack([nx / l, ny / l, 1 / l], -1) * .5 + .5
    return out
def save(name, arr):
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.concatenate([arr, np.ones((h, w, 1))], -1).astype('f').ravel()); im.filepath_raw = OUT + name + '.png'; im.file_format = 'PNG'; im.save(); return im
save('relief', relief())

# ------------------------------------------------------------------ ambient occlusion, baked in Cycles into one shared map
t0 = time.time(); bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['AO']
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
scene.render.engine = 'CYCLES'; scene.cycles.samples = 96; scene.cycles.device = 'CPU'
scene.world = bpy.data.worlds.new('w'); scene.world.light_settings.distance = .28
ao = bpy.data.images.new('ao', 1024, 1024, alpha=False); ao.colorspace_settings.name = 'Non-Color'; ao.pixels.foreach_set(np.ones(1024 * 1024 * 4, 'f'))
for m in bpy.data.materials:
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = ao; m.node_tree.nodes.active = n
rigid = lambda o: {'lipBase': 'lip', 'lip': 'lip'}.get(o.name.split('__')[0], o.name.split('__')[0])
for o in parts:
    if 'mirror' in o.name: continue
    for q in scene.objects: q.hide_render = q.name == 'brushHair__fibre' or (q in parts and rigid(q) != rigid(o))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', use_clear=False, margin=6)
ao.filepath_raw = OUT + 'ao.png'; ao.file_format = 'PNG'; ao.save(); print('ao baked', round(time.time() - t0, 1), 's')
for m in bpy.data.materials: m.node_tree.nodes.remove(m.node_tree.nodes.active)
for o in scene.objects: o.hide_render = False; o.data.uv_layers.active = o.data.uv_layers['UVMap']

tri = 0
for o in scene.objects: o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); tri += k; print(f'{o.name:24s}{k:7d}')
print('triangles', tri)
bpy.ops.wm.save_as_mainfile(filepath=OUT + 'kit.blend')
bpy.ops.export_scene.gltf(filepath=OUT + 'kit-raw.glb', export_apply=True, export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_attributes=False)
print('raw glb', os.path.getsize(OUT + 'kit-raw.glb'))
