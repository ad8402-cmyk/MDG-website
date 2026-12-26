"""The beauty kit at the size of sculpture: six objects standing in the arcade and beside the founder's arch.

    import objects
    objects.build()                     all six, in place
    objects.build('comb')               one of them (or a list of names)

Every part is named obj-<object>__<material kind>, stands in world position (origin at the object's foot) and is returned as
{'pearls': [parts], ...}. Places follow the constants in sets.py, so the kit moves with the bays."""
from sets import *
from objects_kit import *
NAMES = ['pearls', 'lipstick', 'compact', 'comb', 'camera', 'brush']
Z = .45                                                  # the arcade's floor
FACE = [ARC_Y + (.9 if i % 2 else 0) for i in range(5)]  # front of each bay's wall
PLACE = dict(pearls=(ARC[0] + 1.92, FACE[0] - .95), lipstick=(ARC[1] + 2.36, FACE[0] - .45), compact=(ARC[2] + 1.66, FACE[2] - 1.36), comb=(ARC[3] + 1.76, FACE[3] - .86), camera=(ARC[4] + 1.86, FACE[4] - .95), brush=(FOUND_X - 2.19, FACE[3] - 1.0))

# ------------------------------------------------------------------ materials (for pictures; the page has its own, see set/objects.json)
KIND = dict(pearl=dict(rough=.2, Coat_Weight=.6, Coat_Roughness=.12), gold=dict(rough=.17, metal=1.), lacquer=dict(rough=.09, Coat_Weight=1., Coat_Roughness=.03), bullet=dict(rough=.3, Coat_Weight=.25, Coat_Roughness=.2), matte=dict(rough=.9), powder=dict(rough=.95), mirror=dict(rough=.01, metal=1.),
            shell=dict(rough=.12, Coat_Weight=1., Coat_Roughness=.04), silver=dict(rough=.28, metal=1.), satin=dict(rough=.35), leather=dict(rough=.5), glass=dict(rough=.02, Coat_Weight=1., Coat_Roughness=.0), hair=dict(rough=.75))
VARIED = ('shell', 'leather', 'powder', 'hair')          # their colour changes over the surface
class Net:
    """net('Noise', inputs...) adds a shader node; inputs may be numbers or other nodes' outputs."""
    def __init__(s, t): s.t = t
    def __call__(s, kind, *a, **k):
        n = s.t.nodes.new('ShaderNode' + kind); ins = {**dict(enumerate(a)), **{q.replace('_', ' '): v for q, v in k.items() if not q.startswith('p_')}}
        for q, v in k.items():
            if q.startswith('p_'): setattr(n, q[2:], v)
        for q, v in ins.items():
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, n.inputs[q])
            else: n.inputs[q].default_value = v
        return n
    def ramp(s, f, stops):
        n = s('ValToRGB', f); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*lin(c), 1)
        return n.outputs[0]
    def pat(s, *k): return s('VectorMath', s('Attribute', p_attribute_name='pat').outputs['Vector'], k, p_operation='MULTIPLY').outputs[0]
def colour(net, kind):
    """Colour over the surface as a shader output (None: one plain colour)."""
    if kind == 'shell':                                  # tortoiseshell: blonde: cream, honey and light amber clouds lying at different depths
        a = net('TexNoise', net.pat(1, 1.5, .8), Scale=2.1, Detail=3., Roughness=.5, Distortion=1.1).outputs[0]; b = net('TexNoise', net.pat(1.3, 1, .7), Scale=6.2, Detail=4., Roughness=.6, Distortion=.6).outputs[0]
        f = net('Math', net('Math', a, .74, p_operation='MULTIPLY').outputs[0], net('Math', b, .26, p_operation='MULTIPLY').outputs[0], p_operation='ADD').outputs[0]
        return net.ramp(f, [(.36, '#f6e6cb'), (.445, '#edcfa4'), (.492, '#dcaf7d'), (.535, '#bd8758'), (.60, '#9b6843')])
    if kind == 'leather': return net.ramp(net('TexVoronoi', net.pat(1, 1, 1), Scale=62., p_feature='F1').outputs[0], [(.0, '#f0d9d3'), (.55, '#e8cdc6'), (.9, '#d5b3ab')])
    if kind == 'powder': return net.ramp(petal(net), [(.0, '#dba39a'), (.4, '#e9bcb3'), (.8, '#f3d1c9'), (1., '#f8ddd5')])
    if kind == 'hair':                                   # dark at the ferrule, pale at the tips, strands running up the bundle
        v = net.pat(1, 1, 1); z = net('SeparateXYZ', v).outputs[2]; n = [net('TexNoise', net.pat(f, f, g), Scale=1., Detail=2.).outputs[0] for f, g in ((11, 1.6), (34, 2.2))]
        m = net('Math', n[0], net('Math', n[1], .8, p_operation='MULTIPLY').outputs[0], p_operation='ADD').outputs[0]; f = net('Math', z, net('Math', net('Math', m, -.9, p_operation='ADD').outputs[0], .42, p_operation='MULTIPLY').outputs[0], p_operation='ADD').outputs[0]
        c = net.ramp(f, [(.0, '#a87c70'), (.2, '#c39a8b'), (.46, '#dcbbac'), (.68, '#f0dacd'), (.9, '#fbf0e8')]); d = net.ramp(m, [(.62, '#8f8f8f'), (.9, '#ffffff'), (1.15, '#ffffff')]); return net('VectorMath', c, d, p_operation='MULTIPLY').outputs[0]
def petal(net):
    if 'petals' not in bpy.data.images:
        n = 1024; g = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(g, g); h = petals(X, Y, 1.).astype('f'); i = bpy.data.images.new('petals', n, n, float_buffer=True, is_data=True); i.pixels.foreach_set(np.stack([h, h, h, 0 * h + 1], 2).ravel())
    return net('TexImage', net('VectorMath', net.pat(.5, .5, 0), (.5, .5, 0), p_operation='ADD').outputs[0], p_image=bpy.data.images['petals'], p_extension='EXTEND').outputs[0]
def relief(net, kind):
    """Fine relief as a shader normal (None: smooth)."""
    if kind == 'leather': return net('Bump', Height=net.ramp(net('TexVoronoi', net.pat(1, 1, 1), Scale=62., p_feature='F1').outputs[0], [(.0, '#ffffff'), (.5, '#c8c8c8'), (.95, '#000000')]), Strength=.55, Distance=.006).outputs[0]
    if kind == 'powder': return net('Bump', Height=petal(net), Strength=1., Distance=.022).outputs[0]
    if kind == 'hair': return net('Bump', Height=net('TexNoise', net.pat(30, 30, 1.5), Scale=1., Detail=2.).outputs[0], Strength=.6, Distance=.02).outputs[0]
def stuff(kind):
    m = bpy.data.materials.get('obj.' + kind)
    if m: return m
    k = dict(KIND[kind]); m = bpy.data.materials.new('obj.' + kind); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; net = Net(t); b.inputs['Roughness'].default_value = k.pop('rough'); b.inputs['Metallic'].default_value = k.pop('metal', 0.)
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    c = net('VertexColor', p_layer_name='Color').outputs[0]; q = colour(net, kind); t.links.new(net('VectorMath', c, q, p_operation='MULTIPLY').outputs[0] if q else c, b.inputs['Base Color']); r = relief(net, kind)
    if r: t.links.new(r, b.inputs['Normal'])
    return m

# ------------------------------------------------------------------ 1  a string of pearls over a plinth
PLINTH = (.74, .74, 1.12)
# Where the beads came to rest when the string was let fall over the plinth: x, y, z, radius in millimetres.
BEADS = [[float(v) / 1000 for v in b.split()] for b in '''260 -1399 81 83;365 -1258 81 83;319 -1088 81 84;155 -1024 81 84;-21 -1025 81 84;-196 -999 81 84;-357 -925 82 84;-476 -793 82 84;-525 -622 82 85;-518 -442 83 86;-486 -264 96 87;-476 -212 271 88;-471 -183 454 89;-468 -164 642 91;-465 -149 834 93;-463 -137 1031 95;-393 -83 1212 98;-252 68 1218 101;-83 195 1220 103;131 238 1223 106;237 43 1225 109;127 -155 1227 111;-91 -228 1229 112;-221 -421 1217 113;-231 -480 991 113;-204 -480 759 113;-156 -479 532 112;61 -477 457 110;191 -475 641 108;226 -472 859 105;248 -469 1073 102;260 -317 1217 100;433 -210 1190 97;462 -198 993 94;462 -198 798 92'''.split(';')]
def make_pearls(x, y):
    k = Kit('pearls', (x, y, Z)); w, d, h = PLINTH; rnd = random.Random(11); R = [b[3] for b in BEADS]; X = [Vector((*b[:2], max(b[2], b[3] - .001))) for b in BEADS]
    top = fillet([(-.022, 0), (-.022, .03), (0, .03, .004), (0, h, .012), (-.05, h)], 3); top[-1] = (-.0139, h, 0, 1); k.add('matte', sweep(rbox(w, d, .014, 3), top, (False, True)), None, None, .8)
    for i, (p, r) in enumerate(zip(X, R)):
        t = (X[min(i + 1, len(X) - 1)] - X[max(i - 1, 0)]).normalized(); q = [1 + rnd.uniform(-.022, .022) for _ in range(3)]
        k.add('pearl', ball(r, 18, 10, q), Matrix.Translation(p) @ aim(t), tuple(a * b for a, b in zip(lin(BASE['pearl']), rnd.choice([(1, 1, 1), (1, .985, .985), (.985, .99, 1), (1, .99, .965)]))))
        if i: d = p - X[i - 1]; g = d.normalized(); a = X[i - 1] + g * (R[i - 1] + (d.length - r - R[i - 1]) / 2); k.add('matte', ball(.019, 7, 4, (1, 1, .9)), Matrix.Translation(a) @ aim(g), 'knot', .6)
    # clasp: a little gold barrel with its ring, lying where the string ends
    g = (X[0] - X[1]).normalized(); g = Vector((g.x, g.y, -.13)).normalized(); a = X[0] + g * (R[0] - .004)
    k.add('gold', turned([(0, 0), (.03, 0, .006), (.034, .022, .01), (.024, .034, .008), (.05, .055, .02), (.056, .072, .004), (.052, .078, .003), (.056, .084, .004), (.056, .112, .004), (.052, .118, .003), (.056, .124, .004), (.05, .141, .02), (.024, .162, .008), (.024, .178, .006), (0, .182)], 32, 3), Matrix.Translation(a) @ aim(g))
    side = g.cross(Vector((0, 0, 1))).normalized(); c = a + g * .222; c.z = .012; q = np.linspace(0, TAU, 25)[:-1]
    P = [c + g * .046 * math.cos(b) + side * .046 * math.sin(b) for b in q]; k.add('gold', rod(P, .0115, 8, closed=True))
    return k.done(stuff)

# ------------------------------------------------------------------ 2  a lipstick with its cap lying beside it
def fluted(R, z0, z1, n=30, depth=.013, land=.2):
    """Cylinder wall with n hollow flutes, each ending in a round. The rim row stands twice, once with the wall's own direction and once with the hollow's: a clean crease instead of a ragged shade.
    The first and the last row lie 3 mm deeper, under the smooth bands above and below: two surfaces in one place would flicker and bake as noise."""
    w = TAU / n; hw = w * (1 - land) / 2; H = R * hw; T = np.array([-1, -1, -.6, -.2, .2, .6, 1, 1]); E = [.92, .68, .34, 0]
    rows = [(z0 - .012, 1., 1), (z0 + H * (1 - E[0]), E[0], 1)] + [(z0 + H * (1 - e), e, 0) for e in E] + [(z1 - H * (1 - e), -e if e else 0., 0) for e in reversed(E)] + [(z1 - H * (1 - E[0]), -E[0], 1), (z1 + .012, 1., 1)]; P, N = [], []
    for i, (z, e, wall) in enumerate(rows):
        plain = abs(e) == 1; s = math.sqrt(max(0, 1 - e * e)); ph, ps = [], []
        for f in range(n):
            for j, t in enumerate(T):
                a = (f + .5) * w + (hw * t if not plain else w * .5 * (j / 3.5 - 1) * .98); cut = .003 if plain else depth * max(0, 1 - (t * s) ** 2 - e * e); r = R - cut; flat = wall or j in (0, 7)
                da = 0 if flat else 2 * depth * t * s / hw; dz = 0 if flat else -2 * depth * e / H; a = (f + .5) * w + (a - (f + .5) * w) * (1 if plain else s)
                n_ = np.array((r * math.cos(a) + da * math.sin(a), r * math.sin(a) - da * math.cos(a), -r * dz if False else r * dz)); ph.append((r * math.cos(a), r * math.sin(a), z)); ps.append(n_ / np.linalg.norm(n_))
        P.append(ph); N.append(ps)
    return grid(np.array(P), np.array(N))
def bead(r, z, h=.02, out=.007): return [(r, z), (r + out, z + h * .22, h * .3), (r + out, z + h * .78, h * .3), (r, z + h)]
def bullet(R, z0, zmid, rise, turn, n=40, soft=.03, tip=.085):
    """The stick: a round bar cut by one slanted plane, its edge softened and rounder at the tip, the cut a touch hollow."""
    nx, ny = math.cos(math.radians(turn)), math.sin(math.radians(turn)); sl = rise / 2 / R; m = np.array((sl * nx, sl * ny, 1)); ln = np.linalg.norm(m); m = m / ln; c = np.array((0, 0, zmid))
    def f(p):
        rho = np.hypot(p[..., 0], p[..., 1]); hi = (1 - (p[..., 0] * nx + p[..., 1] * ny) / R) / 2; s = soft + (tip - soft) * np.clip(hi, 0, 1) ** 2; a = rho - R + s; b = (p - c) @ m + .012 * (1 - np.clip(rho / R, 0, 1) ** 2) + s
        return np.where((a > 0) & (b > 0), np.hypot(a, b), np.maximum(a, b)) - s
    def grad(p):
        g = np.stack([(f(p + d) - f(p - d)) / 2e-4 for d in np.eye(3) * 1e-4], -1); return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
    A = np.arange(n) * TAU / n; P = []
    side = [0, .45, .75, .88, .94, .97, .985, 1.]; face = [.985, .95, .9, .82, .7, .5, .25, 0]
    for s in side: P.append([(R * math.cos(a), R * math.sin(a), z0 + s * (zmid - R * sl * math.cos(a - math.radians(turn)) - z0)) for a in A])
    for s in face: P.append([(R * s * math.cos(a), R * s * math.sin(a), zmid - R * s * sl * math.cos(a - math.radians(turn))) for a in A])
    P = np.array(P)
    for _ in range(14): P[1:] -= (f(P)[..., None] * grad(P))[1:] * .9
    P[-1] = P[-1].mean(0); u = np.array((nx, ny, -sl)) / ln; w = np.array((-ny, nx, 0)); return grid(P, grad(P), lay=lambda q: np.stack([q @ w, q @ u], -1), cut=len(side) - 2)
def make_lipstick(x, y):
    k = Kit('lipstick', (x, y, Z)); R = .33; ri = .283
    def barrel(M, H, foot):
        """Fluted lacquer body with a fine gold ring at its foot; the same for base and cap."""
        k.add('gold', turned([(0, 0), (R - .006, 0, .006), (R - .004, .03, .004), (R - .03, .032)], 44, 2), M)
        k.add('lacquer', turned([(R - .03, .03), (R, .03, .01), (R, .1)], 120, 3), M); k.add('lacquer', fluted(R, .1, H - .085), M); k.add('lacquer', turned([(R, H - .085), (R, H, .014), (foot, H)], 120, 3), M)
    barrel(None, .94, ri - .01)
    c = [(ri - .012, .93), (ri, .94)] + bead(ri, .952) + bead(ri, .978) + bead(ri, 1.004) + bead(ri, 1.232, .014, .005) + bead(ri, 1.252, .014, .005) + [(ri, 1.29, .012), (.248, 1.29)]
    k.add('gold', turned(c, 48, 3)); k.add('gold', turned([(.246, 1.285), (.246, 1.375, .006), (.236, 1.378, .003), (.231, 1.36)], 44, 2))
    k.add('bullet', bullet(.229, 1.34, 2.0, .5, 222))
    # the cap on its side, open end towards the light
    H = 1.0; d = Vector((-.56, -.83, 0)).normalized(); foot = Vector((-.60, -.30, R)); M = Matrix.Translation(foot) @ aim(d) @ Matrix.Rotation(.05, 4, 'Z'); barrel(M, H, .303)
    k.add('gold', turned([(.3035, H - .0005), (.3035, H + .012, .005), (.29, H + .012, .005), (.29, H - .05), (.286, .12, .05), (0, .1)], 48, 4), M, '#e9d3ae')
    return k.done(stuff)

# ------------------------------------------------------------------ 3  an open powder compact
YAW, LEAN = 22., 17.5                                    # turned towards the visitor; the lid leans back so the mirror holds the sky
def petals(X, Y, R):
    """Height of the pressed flower: three rows of overlapping petals round a small heart (0..1)."""
    p, a = np.hypot(X, Y) / R, np.arctan2(X, -Y); h = np.zeros_like(p)
    for r0, r1, n, o in ((.0, .40, 7, .5), (.18, .70, 11, 0), (.42, .985, 16, .5)):
        w = TAU / n; t = ((a / w + o) % 1) * 2 - 1; s = (p - r0) / (r1 - r0); tip = 1 - .22 * np.abs(t) ** 2.4; e = np.clip((tip - s) / .1, 0, 1); body = (1 - .55 * np.abs(t) ** 1.6) * (.45 + .55 * np.clip(s, 0, 1)); vein = .16 * np.exp(-(t / .07) ** 2) + .05 * np.cos(t * 9 * math.pi) * np.clip(1 - np.abs(t), 0, 1)
        h = np.where((s > 0) & (s < tip), np.maximum(h * .35, (body - vein) * np.sqrt(e) * (1 if r0 else .9)), h)
    return h
def make_compact(x, y):
    k = Kit('compact', (x, y, Z)); R = .70; W = Matrix.Rotation(math.radians(-YAW), 4, 'Z')
    k.add('gold', turned([(0, 0), (R - .07, .004, .02), (R - .012, .034, .02), (R - .006, .046, .004), (R, .05, .003), (R, .056)], 64, 2), W); k.add('gold', reeded(R, .054, .118), W)
    k.add('gold', turned([(R, .116), (R, .122, .003), (R - .006, .127, .004), (R - .012, .142, .012), (R - .04, .152, .012), (.606, .148, .006), (.6, .118, .004), (.566, .118, .003), (.566, .126, .004), (.556, .126, .004), (.553, .116)], 64, 2), W)
    n, m = 56, 10; r = np.linspace(.5545, 0, m + 1); a = np.arange(n) * TAU / n; X, Y = r[:, None] * np.cos(a), r[:, None] * np.sin(a); p = grid(np.stack([X, Y, .118 + .085 * (1 - (r[:, None] / .5545) ** 2) ** .8 + 0 * X], 2), lay=lambda q: q[..., :2]); p.pat = p.V / .5545; k.add('powder', p, W, None, 1.3)
    # lid: domed back, rounded rim, fine inner ring, mirror
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN)); up = Vector((0, s, c)); no = Vector((0, -c, s)); o = Vector((0, R + .03, .165)) + up * (R + .012)
    L = W @ Matrix((*[(a, b, d, e) for a, b, d, e in zip((1, 0, 0), up, no, o)], (0, 0, 0, 1)))
    k.add('gold', turned([(0, -.15), (.42, -.128, .4), (R - .03, -.06, .06), (R, -.02, .03), (R, .018, .022), (R - .022, .034, .012), (R - .05, .034, .008), (R - .058, .022, .004)] + [(R - .06, .022), (R - .064, .028, .003), (R - .072, .028, .003), (R - .076, .014)], 64, 3), L)
    k.add('mirror', Piece(np.array([(0, 0, .015)] + [(.627 * math.cos(q), .627 * math.sin(q), .015) for q in a]), np.array([(0, 0, 1)] * (n + 1), float), [(0, i + 1, (i + 1) % n + 1) for i in range(n)]), L, None, .3)
    for i in range(5): k.add('gold', turned([(0, -.036), (.03, -.036, .006), (.03, .036, .006), (0, .036)], 14, 2), W @ place((0, 90, 0), (-.16 + .08 * i, R + .022, .15)))
    k.add('gold', sweep(rbox(.17, .05, .022, 5), pad(.026), (False, True)), W @ place((90, 0, 0), (0, -R + .004, .086))); k.add('gold', sweep(rbox(.12, .034, .015, 4), pad(.05), (False, True)), L @ place((0, 0, 0), (0, R - .004, .01)))
    return k.done(stuff)
def reeded(R, z0, z1, n=132, out=.006):
    """A band of fine upright ribs, like the edge of a coin."""
    c = n * 4; a = np.arange(c) * TAU / c; w = np.array([0, .8, 1, .8]); P, N = [], []
    for z, s in ((z0, .15), (z0 + .008, 1), (z1 - .008, 1), (z1, .15)):
        r = R - out + out * s * np.tile(w, n); P.append(np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1)); t = np.tile([0, -.9, 0, .9], n) * s; N.append(np.stack([np.cos(a + t * -1), np.sin(a + t * -1), 0 * a + (-.5 if z == z0 else .5 if z == z1 else 0)], 1))
    N = np.array(N); return grid(np.array(P), N / np.linalg.norm(N, axis=2, keepdims=True))

# ------------------------------------------------------------------ 4  a tortoiseshell comb
COMB = (2.55, .68)
def make_comb(x, y):
    L, W = COMB; u0, u1 = -W / 2 + .215, W / 2; T = 5; back = lambda v: -W / 2 + .05 * (2 * v / L - 1) ** 2
    teeth = [(.155 + .118 * i, .037, .021) for i in range(10)]; e = teeth[-1][0] + .037 + .034; pitch = (L - .115 - e) / 17; teeth += [(e + pitch * (i + .5), pitch * .30, pitch * .175) for i in range(17)]
    def arc(cx, cy, r, a0, a1, n): return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
    P = arc(back(0) + .11, .11, .11, 180, 270, 7) + arc(u1 - .05, .05, .05, -90, 0, 5) + arc(u1 - .024, .068, .024, 0, 90, 4); last = .092
    for v, a, b in teeth + [(L, L - (L - .092), .024)]:
        lo = v - a; g = (lo - last) / 2; P += arc(u0 + g, last + g, g, 270, 90, T)
        if v == L: break
        P += arc(u1 - b, v, b, -84, 84, T); last = v + a
    P += arc(u1 - .024, L - .068, .024, -90, 0, 4) + arc(u1 - .05, L - .05, .05, 0, 90, 5) + arc(back(L) + .11, L - .11, .11, 90, 180, 7) + [(back(v), v) for v in np.linspace(L - .16, .16, 14)]
    t = .07; o = slab('comb', [P], t, None, bevel=.017, res=2); me = o.data; bpy.data.objects.remove(o); import bmesh; b = bmesh.new(); b.from_mesh(me)
    for u in (-W / 2 + .06, -W / 2 + .13, u0 - .02, u0 + .1, u0 + .26): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(u, 0, 0), plane_no=(1, 0, 0), dist=1e-6)
    H = lambda u: np.interp(u, [-W / 2, -W / 2 + .06, -W / 2 + .13, u0 - .02, u0 + .1, u0 + .26, u1], [.030, .043, .047, .043, .034, .025, .014])
    for v in b.verts: v.co.y = (v.co.y - t / 2) / (t / 2) * float(H(v.co.x))
    b.to_mesh(me); b.free(); k = Kit('comb', (x, y, Z)); p = split(me, 38); p.move(place((-17, 0, 0)) @ Matrix.Rotation(math.radians(3), 4, 'Y')); p.V[:, 2] -= p.V[:, 2].min() + .001; p.V[:, 1] += FACE[3] - y + .001 - p.V[:, 1].max(); k.add('shell', p); return k.done(stuff)

# ------------------------------------------------------------------ 5  a camera
def make_camera(x, y):
    k = Kit('camera', (x, y, Z)); W, D = 1.40, .40; Y = Matrix.Rotation(math.radians(6), 4, 'Z'); B = rbox(W, D, D * .46, 8); inn = -D * .45
    k.add('silver', sweep(B, fillet([(-.12, 0), (.004, 0, .028), (.004, .098, .008), (-.02, .1)], 4)), Y); k.add('leather', sweep(B, [(0, .09, 1, 0), (0, .71, 1, 0)]), Y)
    k.add('silver', sweep(B, shut(fillet([(-.02, .702), (.005, .702, .006), (.005, .73, .003), (.002, .735, .003), (.002, .93, .035), (-.17, .93)], 4), inn), (False, True)), Y)
    h = rbox(.60, .27, .05, 5); k.add('silver', sweep(h, shut(fillet([(.0, .92), (0, 1.01, .03), (-.09, 1.01)], 4), -.049), (False, True)), Y @ place(at=(.17, .01, 0)))
    f = lambda px, pz, w, h_, kind, dep=.012, r=.012, tint=None: k.add(kind, sweep(rbox(w, h_, r, 3), shut(fillet([(0, 0), (0, dep, .004), (-.03, dep)], 2), -r * .98), (False, True)), Y @ place((90, 0, 0), (px, -D / 2 - .001, pz)), tint)
    f(.37, .845, .19, .115, 'satin', .014, .016); f(.37, .845, .15, .078, 'glass', .0155, .01, '#1b2230'); f(.17, .845, .13, .085, 'satin', .014, .014); f(.17, .845, .10, .056, 'silver', .0155, .008, '#efe9dc'); f(.02, .845, .08, .072, 'satin', .014, .014); f(.02, .845, .046, .038, 'glass', .0155, .008, '#2a2230')
    # lens, seen from its foot on the body outwards
    M = Y @ place((90, 0, 0), (0, -D / 2, .43)) @ Matrix.Diagonal((.9, .9, .97, 1)); A = lambda kind, C, n=44, tint=None: k.add(kind, turned(C, n, 2), M, tint)
    A('silver', [(.372, 0), (.372, .022, .01), (.345, .034, .006), (.33, .05, .01), (.306, .052)]); A('satin', [(.306, .045), (.306, .1)]); A('silver', [(.29, .1), (.322, .1, .006), (.322, .162, .006), (.3, .162)], 48); A('satin', [(.3, .15), (.3, .205)])
    k.add('silver', scalloped(.338, .2, .325), M); A('satin', [(.3, .315), (.296, .335), (.296, .39)]); A('silver', [(.28, .388), (.29, .388, .004), (.29, .47, .004), (.284, .474, .002), (.284, .482, .002), (.29, .486, .004), (.29, .52, .016), (.262, .525, .006), (.256, .512, .003)])
    A('satin', [(.258, .513), (.25, .505, .002), (.25, .488, .002), (.228, .484, .002), (.228, .47, .002), (.206, .466, .002), (.206, .452, .002), (.186, .448, .002), (.182, .43)], 40, '#17191e')
    r = .183; q = np.linspace(1, 0, 7); a = ring(36); G = np.stack([r * q[:, None] * a[:, 2], r * q[:, None] * a[:, 3], .432 + .05 * (1 - q[:, None] ** 2) + 0 * a[:, 2]], 2); nn = np.stack([.546 * q[:, None] * a[:, 2], .546 * q[:, None] * a[:, 3], 1 + 0 * q[:, None] * a[:, 2]], 2); k.add('glass', grid(G, nn / np.linalg.norm(nn, axis=2, keepdims=True), lay=lambda q: q[..., :2]), M)
    k.add('satin', tab(.05, .11, .02), M @ Matrix.Rotation(math.radians(218), 4, 'Z') @ place((0, 90, 0), (.32, 0, .263)))
    # top: speed dial, release, winding lever, shoe, rewind knob
    def dial(px, r_, z0, h_, n, grip=0):
        """A milled wheel: chamfered top, grip band round its rim."""
        T = Y @ place(at=(px, 0, 0)); e = .006
        if grip: k.add('silver', turned([(r_ - .008, z0), (r_ - .002, z0, .003), (r_ - .002, z0 + .012)], n, 2), T); k.add('silver', knurl(r_, z0 + .012, z0 + h_ - .012, grip, .0055), T); k.add('silver', turned([(r_ - .002, z0 + h_ - .012), (r_ - .002, z0 + h_ - .002, .007), (r_ - .022, z0 + h_ + .004, .006), (r_ - .03, z0 + h_, .003), (0, z0 + h_)], n, 3), T)
        else: k.add('silver', turned([(r_ - .02, z0), (r_, z0, .004), (r_, z0 + h_, .008), (r_ - .02, z0 + h_ + e, .006), (0, z0 + h_ + e)], n, 3), T)
    dial(-.27, .105, .93, .075, 32, 30); dial(-.47, .062, .93, .03, 24); dial(-.47, .036, .955, .035, 18); dial(-.60, .075, .93, .045, 28, 20); dial(.585, .06, .93, .03, 20); dial(.585, .118, .958, .088, 36, 34); dial(.585, .05, 1.045, .018, 20)
    k.add('silver', tab(.055, .30, .016), Y @ Matrix.Translation((-.60, 0, .985)) @ Matrix.Rotation(math.radians(197), 4, 'Z') @ place((90, 0, 90), (0, 0, 0)))
    for s in (-1, 1): k.add('silver', sweep(rbox(.022, .17, .004, 2), shut(fillet([(0, 0), (0, .03, .003), (-.02, .03)], 2), -.0039), (False, True)), Y @ place(at=(.17 + s * .075, 0, 1.008)))
    # front: self-timer lever, two strap rings
    k.add('silver', turned([(.05, 0), (.05, .018, .004), (.03, .022, .006), (0, .024)], 28, 3), Y @ place((90, 0, 0), (-.49, -D / 2, .47))); k.add('silver', tab(.036, .19, .014), Y @ Matrix.Translation((-.49, -D / 2 - .02, .47)) @ Matrix.Rotation(math.radians(8), 4, 'Y'))
    for s in (-1, 1):
        k.add('silver', turned([(.032, 0), (.032, .02, .006), (0, .024)], 20, 3), Y @ place((90, 0, s * 62), (s * (W / 2 - .045), -.135, .64))); q = np.linspace(0, TAU, 21)[:-1]; k.add('silver', rod([(0, .036 * math.sin(b), .036 * math.cos(b) - .03) for b in q], .0075, 6, (1, 0, 0), True), Y @ Matrix.Translation((s * (W / 2 - .016), -.165, .64)))
    return k.done(stuff)
def scalloped(R, z0, z1, n=16, deep=.016):
    """Focus ring with finger hollows and fine grooves between them."""
    c = n * 6; a = np.arange(c) * TAU / c; w = .5 - .5 * np.cos(a * n); cut = deep * np.clip((w - .35) / .65, 0, 1) ** .8; P = []
    for z, d, s in ((z0, .02, 0), (z0, .004, 0), (z0 + .005, 0, .4), (z0 + .016, 0, 1), (z1 - .016, 0, 1), (z1 - .005, 0, .4), (z1, .004, 0), (z1, .02, 0)): r = R - d - cut * s; P.append(np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1))
    return grid(np.array(P))
def tab(w, l, t):
    """A flat finger lever: round at its pivot, narrower towards the round tip, hanging down from the origin; thickness along -y."""
    a = np.radians(np.linspace(0, 180, 9)); P = [(w / 2 * math.cos(q), w / 2 * math.sin(q)) for q in a] + [(-w * .36 * math.cos(q), -l - w * .36 * math.sin(q)) for q in a]; o = slab('tab', [P], t, None, bevel=t * .3, res=2); me = o.data; bpy.data.objects.remove(o); me.transform(Matrix.Translation((0, -t, 0))); return split(me, 40)

# ------------------------------------------------------------------ 6  the powder brush
def flow(C, n):
    """Smooth outline through (radius, height) points, with true normals."""
    P = np.array(C, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for s in np.linspace(0, d[-1], n): i = min(np.searchsorted(d, s, 'right') - 1, len(P) - 2); u = (s - d[i]) / (d[i + 1] - d[i]); a, b, c, e = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
    out = np.array(out); t = np.gradient(out, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); return [(max(r, 0), z, b, -a) for (r, z), (a, b) in zip(out, t)]
HEAD = [(.150, 2.13), (.186, 2.28), (.234, 2.47), (.272, 2.68), (.282, 2.86), (.262, 3.01), (.206, 3.115), (.112, 3.17), (0, 3.185)]
def bundle(rnd):
    """The bristles: a smooth core whose pattern follows the strands, long hairs lying along it and short ends standing out at the crown."""
    S = np.array(flow(HEAD, 26)); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(S[:, :2], axis=0).T))]; full = arc[-1]; wide = int(np.argmax(S[:, 0])); at = lambda s, c: float(np.interp(s, arc, S[:, c])); m = 26
    P = np.array([[(r * math.cos(b), r * math.sin(b), z) for b in np.arange(48) * TAU / 48] for r, z, _, _ in S]); N = np.array([[(nr * math.cos(b), nr * math.sin(b), nz) for b in np.arange(48) * TAU / 48] for _, _, nr, nz in S]); cut = int(np.searchsorted(arc, full * .72)); core = grid(P, N, lay=lambda q: q[..., :2], cut=cut); U = core.turn[0] / TAU
    env = lambda z: np.interp(z, S[:wide + 1, 1], S[:wide + 1, 0]); pat = lambda V, s: np.c_[V[:, :2] / env(V[:, 2])[:, None], s]; core.pat = pat(core.V, np.repeat(arc / full, 48)); V, NN, F, uv, ch, q = [], [], [], [], [], []; o = len(core.V)
    def hair(a, s, l, w, lift, stray, k):
        """One flat tapering strand of k steps from arc position s, rising from the surface by `lift` at its end."""
        top = s + l * .5 > arc[cut]; base = o + len(V); pts = []
        for i in range(k + 1):
            t = i / k; si = min(s + l * t, full * .995); over = max(s + l * t - full * .995, 0); b = a + stray * t * t; r, z, nr, nz = [at(si, c) for c in range(4)]; d = np.array((math.cos(b), math.sin(b), 0)); e = np.array((-math.sin(b), math.cos(b), 0)); n = d * nr + np.array((0, 0, nz)); p = d * r + np.array((0, 0, z)) + n * (.0015 + lift * t ** 1.6); h = w * (1 - t) ** .7 if i < k else 0
            for sd in ((-1, 1) if i < k else (0,)): v = p + e * sd * h; V.append(v); NN.append(n); q.append(si / full); pts.append((b * U + sd * h, min(si, arc[cut])) if not top else tuple(v[:2] * min(1, at(arc[cut], 0) / max(np.hypot(*v[:2]), 1e-6))))
        for i in range(k):
            f = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if i < k - 1 else (2 * i, 2 * i + 1, 2 * i + 2); F.append(tuple(base + j for j in f)); uv.append([pts[j] for j in f]); ch.append(int(top))
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(420): hair((i * ga) % TAU, rnd.uniform(-.02, .52) * full * .9 + .01, rnd.uniform(.24, .46), rnd.uniform(.003, .0062), rnd.uniform(.003, .013), rnd.uniform(-.07, .07), 3)
    for i in range(620):                                 # the crown: ends of the inner hairs
        s = full * (.60 + .40 * math.sqrt((i + .5) / 620) if i % 3 else rnd.uniform(.45, .8)); a = i * ga; r, z, nr, nz = [at(s, c) for c in range(4)]; d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-math.sin(a), math.cos(a), 0)); p = d * r + np.array((0, 0, z)); g = p - np.array((0, 0, 1.55)); g = g / np.linalg.norm(g) + e * rnd.uniform(-.16, .16); n = d * nr + np.array((0, 0, nz)); l = rnd.uniform(.022, .052); w = rnd.uniform(.0022, .004); top = s > arc[cut]; b = o + len(V)
        for v, h in ((p - e * w - g * .012, 0), (p + e * w - g * .012, 0), (p + g * l, 1)): V.append(v); NN.append(n); q.append(min(s / full + .10 * h, 1.05))
        F.append((b, b + 1, b + 2)); t = tuple(p[:2]) if top else ((a % TAU) * U, s); uv.append([t] * 3); ch.append(int(top))
    V = np.array(V); n = len(core.F); return Piece(np.vstack([core.V, V]), np.vstack([core.N, NN]), core.F + F, core.uv + uv, core.chart + ch, core.turn, None, np.vstack([core.pat, pat(V, np.array(q))]), [False] * n + [True] * len(F))
def make_brush(x, y):
    k = Kit('brush', (x, y, Z)); M = place((-14, 0, 0), (0, -.012, .012)) @ Matrix.Rotation(math.radians(4), 4, 'Y'); rnd = random.Random(5)
    h = flow([(.0, .0), (.022, .004), (.034, .03), (.046, .16), (.066, .5), (.086, .92), (.092, 1.2), (.086, 1.45), (.077, 1.60), (.077, 1.68)], 26); h[0] = (0, 0, 0, -1); k.add('lacquer', sweep(ring(28), h), M, 'blush')
    k.add('gold', turned([(.076, 1.655), (.084, 1.655, .004), (.088, 1.70, .01), (.092, 1.745, .008), (.088, 1.757, .005), (.094, 1.769, .008), (.096, 1.79, .008), (.092, 1.802, .005), (.098, 1.814, .008), (.128, 2.0, .06), (.146, 2.085, .008), (.141, 2.097, .005), (.148, 2.109, .008), (.150, 2.13, .008), (.146, 2.142, .005), (.153, 2.154, .008), (.158, 2.2, .01), (.150, 2.206, .003), (.146, 2.18)], 40, 2), M)
    k.add('hair', bundle(rnd), M, None, 1.4); return k.done(stuff)

def build(only=None):
    """Stands the six objects (or only the named ones) in the set; returns {name: [parts]}."""
    want = NAMES if only is None else [only] if isinstance(only, str) else list(only)
    return {n: globals()['make_' + n](*PLACE[n]) for n in want}
