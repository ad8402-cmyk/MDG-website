"""Grows and renders the landscape pieces for First Light (gum, jacaranda, far bank, near grasses).

    python trees.py <out-dir> <gum|jacaranda|bank|grass> [scale%] [samples]

Each piece is rendered as light, not colour, so the site can relight it at any hour:
  <name>-sun.png  R = sun low from the right, G = sun high, B = sun low from the left (all behind the trees), A = cut-out
  <name>-sky.png  R = soft light from the whole sky, G = blossom, B = bark
Needs Blender's bpy module. build/pack.py turns the results into the small textures in img/land/.
"""
import bpy, sys, os, math
import numpy as np
from mathutils import kdtree, Vector
out, name = sys.argv[1], sys.argv[2]
SCALE = int(sys.argv[3]) if len(sys.argv) > 3 else 100
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 48
rng = np.random.default_rng({"gum": 11, "jacaranda": 23, "bank": 5, "grass": 9}[name])
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# ------------------------------------------------------------------ growth
def grow(points, start, trunk, step=.28, reach=3.2, kill=.55, iters=260, droop=0., wander=.12):
    """Space colonisation: twigs grow towards free points in the crown."""
    P = np.array(points); alive = np.ones(len(P), bool)
    nodes = [np.array(start, float)]; parent = [-1]
    for q in trunk:
        a = nodes[-1]; n = max(1, int(np.linalg.norm(np.array(q) - a) / step))
        for i in range(1, n + 1):
            nodes.append(a + (np.array(q) - a) * i / n + rng.normal(0, .012, 3)); parent.append(len(nodes) - 2)
    for _ in range(iters):
        kd = kdtree.KDTree(len(nodes))
        for i, n in enumerate(nodes): kd.insert(n, i)
        kd.balance(); pull = {}
        for i in np.nonzero(alive)[0]:
            _, j, d = kd.find(P[i])
            if d < kill: alive[i] = False
            elif d < reach: pull.setdefault(j, []).append((P[i] - nodes[j]) / d)
        if not pull: break
        added = 0
        for j, v in pull.items():
            d = np.sum(v, 0); l = np.linalg.norm(d)
            if l < 1e-3: continue
            d = d / l + rng.normal(0, wander, 3); d[2] -= droop; d /= np.linalg.norm(d)
            new = nodes[j] + d * step
            if kd.find(new)[2] < step * .45: continue
            nodes.append(new); parent.append(j); added += 1
        if not added: break
    N = np.array(nodes); par = np.array(parent)
    kids = np.zeros(len(N), int)
    for p in par[1:]: kids[p] += 1
    for _ in range(4):               # relax the joints so limbs flow
        s = np.zeros_like(N); np.add.at(s, par[1:], N[1:]); k = kids > 0; k[0] = False; pp = N[np.maximum(par, 0)]
        N[k] = .4 * N[k] + .3 * pp[k] + .3 * (s[k] / kids[k][:, None])
    return N, par, kids

def radii(par, kids, tip, power):
    r = np.zeros(len(par)); acc = np.zeros(len(par))
    for i in range(len(par) - 1, -1, -1):
        r[i] = tip if kids[i] == 0 else acc[i] ** (1 / power)
        if par[i] >= 0: acc[par[i]] += r[i] ** power
    return r

# ------------------------------------------------------------------ meshes
def mesh(nm, V, F, mat):
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    m = bpy.data.meshes.new(nm); m.vertices.add(len(V)); m.vertices.foreach_set("co", V.ravel())
    m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.ravel())
    m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    m.update(calc_edges=True); m.validate(); o = bpy.data.objects.new(nm, m); m.materials.append(mat); scn.collection.objects.link(o); return o

def tubes(N, par, r, sides=7):
    idx = np.nonzero(par >= 0)[0]; A = N[par[idx]]; B = N[idx]; ra = r[par[idx]]; rb = r[idx]
    ra = np.minimum(ra, rb * 1.16); d = B - A; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; A = A - d * ra[:, None] * .3
    u = np.cross(d, [.31, .87, .39]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u)
    V = []; F = []; n = len(idx); a = np.arange(sides) / sides * 2 * np.pi
    ring = u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]
    V = np.concatenate([(A[:, None] + ring * ra[:, None, None]).reshape(-1, 3), (B[:, None] + ring * rb[:, None, None]).reshape(-1, 3)])
    for s in range(sides):
        t = (s + 1) % sides; b = np.arange(n) * sides
        F.append(np.stack([b + s, b + t, n * sides + b + t, n * sides + b + s], 1))
    return V, np.concatenate(F)

def blades(P, D, S, L, W, curve=.0):
    """Leaf cards: P base, D direction, S side, L length, W width; six points, gently folded like a real leaf."""
    n = len(P); D = D / np.linalg.norm(D, axis=1)[:, None]; S = S - D * np.sum(S * D, 1)[:, None]; S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9
    U = np.cross(D, S); L = L[:, None]; W = W[:, None]; c = curve * L
    v = np.stack([P, P + D * L * .3 + S * W * .5 + U * c * .3, P + D * L * .7 + S * W * .4 + S * c * .8, P + D * L + S * c * 1.6,
                  P + D * L * .7 - S * W * .3 + S * c * .8, P + D * L * .3 - S * W * .5 + U * c * .3], 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 6
    return v, np.concatenate([b + np.array(f) for f in ([[0, 1, 5]], [[1, 2, 4]], [[1, 4, 5]], [[2, 3, 4]])])

def material(nm, albedo, through=0., mask=(0, 0, 0)):
    m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial")
    d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (albedo,) * 3 + (1,)
    x = d
    if through:
        s = t.nodes.new("ShaderNodeBsdfTranslucent"); s.inputs[0].default_value = (albedo,) * 3 + (1,)
        x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = through; t.links.new(d.outputs[0], x.inputs[1]); t.links.new(s.outputs[0], x.inputs[2])
    em = t.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*mask, 1); em.name = "mask"
    t.links.new(x.outputs[0], o.inputs[0]); m["lit"] = x.name; return m

LEAF = material("leaf", .62, .55); BARK = material("bark", .72, 0, (0, 0, 1)); BLOOM = material("bloom", .8, .5, (0, 1, 0)); SEED = material("seed", .7, .4, (0, 0, .7))
unit = lambda n: (lambda v: v / np.linalg.norm(v, axis=1)[:, None])(rng.normal(size=(n, 3)))
def blob(c, r, n):  # points through a soft, slightly hollow ellipsoid
    d = unit(n); q = rng.random(n) ** (1 / 2.4); return np.array(c) + d * q[:, None] * np.array(r)

# ------------------------------------------------------------------ species
def gum(base=(0, 0, 0), h=15., lean=.1, crowns=None, leaves=36, size=.2, tip=.012, detail=1.):
    """A tall gum: pale limbs, open crown in separate clouds, leaves that hang straight down."""
    b = np.array(base, float); s = h / 15
    crowns = crowns or [((-2.9, 0, 10.1), (1.5, 1.2, .75)), ((-1.5, .5, 11.3), (1.2, 1., .6)), ((-4.3, .2, 9.1), (1.1, .9, .5)), ((1.4, .4, 11.6), (1.4, 1.2, .7)), ((3.1, 0, 10.7), (1.2, 1., .55)), ((-.3, -.4, 13.4), (1.5, 1.2, .8)), ((1.5, .2, 14.1), (1.1, .9, .55)), ((-1.8, .1, 14.), (.9, .8, .45)),
        ((4.2, 0, 8.9), (1.3, 1., .5)), ((5.2, .3, 7.6), (1., .8, .4)), ((3.4, -.2, 7.2), (.8, .7, .32)), ((-3.9, .3, 7.5), (1.1, .9, .42)), ((-5.1, 0, 6.7), (.9, .7, .34)), ((-2.6, -.2, 6.5), (.7, .6, .28)), ((.3, .2, 9.9), (.9, .8, .4)), ((2.3, -.3, 5.4), (.7, .6, .25))]
    pts = np.concatenate([blob(np.array(c) * s, np.array(r) * s, int(210 * detail * r[0] * r[2] + 14)) for c, r in crowns]) + b
    trunk = [b + np.array(q) * s for q in [(.1 + lean, 0, .9), (.22 + lean, 0, 1.9), (.18 + lean * 2, .05, 3.), (-.12 + lean * 3, 0, 4.2), (-.16 + lean * 4, .1, 5.1)]]
    N, par, kids = grow(pts, b, trunk, step=.24 * s, reach=5 * s, kill=.42 * s, droop=-.04, wander=.17)
    r = radii(par, kids, tip * s, 2.25)
    tips = np.nonzero((r < tip * 2.4 * s) & (np.arange(len(N)) > 30))[0]
    k = np.repeat(tips, leaves); n = len(k)
    P = N[k] + rng.normal(0, .15 * s, (n, 3)) * [1, 1, .8]; P[:, 2] -= rng.random(n) ** 1.5 * .5 * s * np.repeat(rng.uniform(.3, 1.3, len(tips)), leaves)
    D = rng.normal(0, .42, (n, 3)); D[:, 2] -= 1.; S = unit(n)
    return tubes(N, par, r), blades(P, D, S, size * s * rng.uniform(.65, 1.25, n), size * s * .17 * rng.uniform(.8, 1.2, n), rng.normal(0, .12, n)[:, None])

def jacaranda(base=(0, 0, 0), h=9., crowns=None, tip=.014, bloom=34, detail=1., green=9):
    """Wide, layered umbrella crown, smothered in blossom, with a little fern-like green."""
    b = np.array(base, float); s = h / 9
    crowns = crowns or [((-3.6, 0, 5.6), (2.4, 2., .9)), ((-1., .3, 7.3), (2.8, 2.2, 1.1)), ((2.4, -.2, 6.7), (2.7, 2.1, 1.)), ((4.6, .2, 5.), (1.9, 1.6, .7)), ((-5.4, .2, 4.3), (1.5, 1.2, .55)), ((.6, -.5, 5.4), (2., 1.5, .6)), ((-2.6, -.6, 4.5), (1.5, 1.1, .4)), ((1.2, 0, 8.3), (1.7, 1.4, .6))]
    pts = np.concatenate([blob(np.array(c) * s, np.array(r) * s, int(130 * detail * r[0] * r[2])) for c, r in crowns]) + b
    trunk = [b + np.array(q) * s for q in [(.1, 0, .6), (.02, .02, 1.1), (-.12, 0, 1.6), (-.1, 0, 1.95)]]
    N, par, kids = grow(pts, b, trunk, step=.2 * s, reach=5 * s, kill=.36 * s, droop=.02, wander=.2)
    r = radii(par, kids, tip * s, 2.3)
    tips = np.nonzero((r < tip * 2. * s) & (np.arange(len(N)) > 18))[0]
    k = np.repeat(tips, bloom); n = len(k)
    P = N[k] + rng.normal(0, .15 * s, (n, 3)) * [1, 1, .85]
    fl = blades(P, unit(n) + [0, 0, -.25], unit(n), .11 * s * rng.uniform(.7, 1.3, n), .085 * s * rng.uniform(.7, 1.2, n), rng.normal(0, .2, n)[:, None])
    k = np.repeat(tips[rng.random(len(tips)) < .5], green); n = len(k); D = rng.normal(0, 1, (n, 3)); D[:, 2] = -.35 + rng.normal(0, .3, n)
    lf = blades(N[k] + rng.normal(0, .14 * s, (n, 3)), D, unit(n), .3 * s * rng.uniform(.6, 1.2, n), .035 * s * np.ones(n), rng.normal(0, .1, n)[:, None])
    return tubes(N, par, r), fl, lf

# ------------------------------------------------------------------ the four pieces
if name == "gum":
    W, H, wide, cx, cz = 1280, 1600, 12.8, 0, 7.75
    t, l = gum(); mesh("t", *t, BARK); mesh("l", *l, LEAF)
elif name == "jacaranda":
    W, H, wide, cx, cz = 1600, 1200, 14.6, -.25, 4.75
    t, f, l = jacaranda(); mesh("t", *t, BARK); mesh("f", *f, BLOOM); mesh("l", *l, LEAF)
elif name == "bank":
    W, H, wide, cx, cz = 3200, 400, 120., 0, 6.6
    x = -64.
    kinds = []
    while x < 64:
        y = rng.uniform(-6, 9); u = rng.random()
        if u < .07:
            t, f, l = jacaranda((x, y, 0), rng.uniform(5.5, 8), tip=.03, bloom=22, detail=.35, green=4); mesh("t", *t, BARK); mesh("f", *f, BLOOM); mesh("l", *l, LEAF); x += rng.uniform(5, 8)
        else:
            tall = rng.uniform(7, 14.5); wd = rng.uniform(2.2, 4.4); c = []
            for _ in range(rng.integers(13, 20)):        # a loose dome of overlapping clouds
                a = rng.uniform(0, math.pi); q = rng.uniform(.35, 1.) ** .6
                c.append(((math.cos(a) * wd * q * 15 / tall, rng.uniform(-1.2, 1.2), 6.2 + 7.6 * math.sin(a) * q + rng.normal(0, .5)), (rng.uniform(.9, 2.), 1.4, rng.uniform(.5, .95))))
            t, l = gum((x, y, 0), tall, rng.uniform(-.25, .25), c, leaves=22, size=.42, tip=.022, detail=.3); mesh("t", *t, BARK); mesh("l", *l, LEAF); x += rng.choice([rng.uniform(.9, 2.3), rng.uniform(4, 9)], p=[.8, .2])
    n = 260000; X = rng.uniform(-66, 66, n); top = 1.7 + 1.5 * np.sin(X * .31) * np.sin(X * .083 + 1) + 1.1 * np.sin(X * .9 + 2) * np.sin(X * .21) + .5 * np.sin(X * 2.1)
    P = np.stack([X, rng.uniform(-9, 9, n), rng.random(n) ** .8 * np.maximum(top, .35)], 1); D = rng.normal(0, .6, (n, 3)); D[:, 2] += .5
    mesh("u", *blades(P, D, unit(n), .55 * rng.uniform(.5, 1.2, n), .12 * np.ones(n), np.zeros((n, 1))), LEAF)
else:  # grasses and reeds on the near bank
    W, H, wide, cx, cz = 2600, 460, 13., 0, 1.13
    V = []; F = []; VS = []; FS = []; o = os_ = 0
    tuft = np.concatenate([rng.uniform(-7, 7, 60), rng.normal(-5.4, 1., 26), rng.normal(5.6, 1., 24)])
    for tx in tuft:
        ty = rng.uniform(-1.2, 1.2); hh = rng.uniform(.5, 1.05) * (1 + .75 * min(1, abs(tx) / 6.5) ** 3)
        for _ in range(rng.integers(38, 75)):
            a = rng.normal(0, .42); L = hh * rng.uniform(.55, 1.2); w = rng.uniform(.006, .014); seg = 7; y0 = ty + rng.normal(0, .12); x0 = tx + rng.normal(0, .13); bend = a * rng.uniform(.6, 1.6) + rng.normal(0, .1)
            s = np.linspace(0, 1, seg); px = x0 + L * (a * .35 * s + bend * .5 * s ** 2.4); pz = L * (s - .28 * abs(bend) * s ** 2.6) - .1; ww = w * (1 - s ** 2.2 * .96)
            v = np.concatenate([np.stack([px - ww, np.full(seg, y0), pz], 1), np.stack([px + ww, np.full(seg, y0 + rng.normal(0, .01)), pz], 1)])
            V.append(v); F.append(np.stack([np.arange(seg - 1), np.arange(1, seg), seg + np.arange(1, seg), seg + np.arange(seg - 1)], 1) + o); o += 2 * seg
            if rng.random() < .07:   # feathery seed heads
                m = 46; q = rng.random(m); bx = px[-1] + bend * .22 * q * hh; bz = pz[-1] + q * .3 * hh
                P = np.stack([bx, np.full(m, y0), bz], 1); D = np.stack([rng.normal(bend * .4, .6, m), rng.normal(0, .5, m), rng.uniform(.3, 1.2, m)], 1)
                vv, ff = blades(P, D, unit(m), .1 * (1.1 - q) * hh + .02, np.full(m, .011), np.zeros((m, 1))); VS.append(vv); FS.append(ff + os_); os_ += len(vv)
    n = 26000; X = rng.uniform(-7, 7, n); P = np.stack([X, rng.uniform(-1, 1, n), rng.random(n) * (.16 + .08 * np.sin(X * 1.7) + .16 * (np.abs(X) / 7) ** 3) - .05], 1); D = rng.normal(0, .4, (n, 3)); D[:, 2] += 1
    mesh("g", np.concatenate(V), np.concatenate(F), LEAF); mesh("s", np.concatenate(VS), np.concatenate(FS), SEED); mesh("u", *blades(P, D, unit(n), .2 * rng.uniform(.5, 1.3, n), .02 * np.ones(n), np.zeros((n, 1))), LEAF)

# ------------------------------------------------------------------ light and camera
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam); scn.camera = cam
cam.data.type = "ORTHO"; cam.data.sensor_fit = "HORIZONTAL"; cam.data.ortho_scale = wide; cam.data.clip_end = 400; cam.location = (cx, -120, cz); cam.rotation_euler = (math.pi / 2, 0, 0)
def sun(col, d, e, ang):
    l = bpy.data.lights.new("s", "SUN"); l.color = col; l.energy = e; l.angle = math.radians(ang); o = bpy.data.objects.new("s", l); scn.collection.objects.link(o)
    o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); return o
suns = [sun((1, 0, 0), (.62, .72, .2), 4.2, 3), sun((0, 1, 0), (.12, .1, 1), 3.4, 2), sun((0, 0, 1), (-.62, .72, .2), 4.2, 3)]
r = scn.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = SCALE; r.film_transparent = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; scn.view_settings.view_transform = "Standard"
scn.cycles.samples = SAMPLES; scn.cycles.max_bounces = 5; scn.cycles.diffuse_bounces = 3; scn.cycles.transmission_bounces = 4; scn.cycles.use_denoising = False
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0, 0, 0, 1)
def shot(tag): r.filepath = os.path.join(out, f"{name}-{tag}.png"); bpy.ops.render.render(write_still=True)
shot("sun")
for s in suns: s.hide_render = True
bg.inputs[0].default_value = (1, 1, 1, 1); shot("sky")
bg.inputs[0].default_value = (0, 0, 0, 1); scn.cycles.samples = 16
for m in (LEAF, BARK, BLOOM, SEED): m.node_tree.links.new(m.node_tree.nodes["mask"].outputs[0], m.node_tree.nodes["Material Output"].inputs[0])
shot("mask")
print("done", name)
