"""Every object in the room, each a function that builds it at a place."""
from parts import *
FONT = os.environ.get('ROOM_FONT', os.path.join(HERE, 'Gloock.ttf'))
KIT = os.environ.get('ROOM_KIT', os.path.join(HERE, 'kit.blend'))
rng = random.Random(11)
OAK = lambda ax=0, n='oak': m_wood(n + str(ax), '#6f4a2e', '#a67c54', '#c9a47a', ax)
WHITE = lambda: m_paint('#f3eee4', .38)

# ------------------------------------------------------------------ the shell
def fret_panel(x, y0, y1, z0, z1, m):
    """A Queensland breezeway: fretted timber over the window, cut from board."""
    c = bpy.data.curves.new('fret', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = .009; c.bevel_depth = .0015
    def poly(pts):
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for q, p in zip(s.points, pts): q.co = (*p, 0, 1)
    W, H = y1 - y0, z1 - z0; poly([(0, 0), (W, 0), (W, H), (0, H)]); n = 5; w = W / n; h = H
    for i in range(n):
        cx = w * (i + .5); cy = h / 2
        # a four-petalled flower and a pair of leaves per bay
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4; px = []
            for j in range(17):
                t = j / 16 * TAU; u, v = .040 * math.cos(t) + .048, .021 * math.sin(t) * (1 + .35 * math.cos(t)); px.append((cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)))
            poly(px)
        for s in (-1, 1):
            e = []; 
            for j in range(17): t = j / 16 * TAU; e.append((cx + w / 2 * .985 * 0 + .016 * math.sin(t) * (abs(math.cos(t / 2)) ** .4), cy + s * .098 + .024 * math.cos(t)))
            poly(e)
        if i: poly([(w * i + .008 * math.cos(q / 12 * TAU), cy + (.105) * math.sin(q / 12 * TAU)) for q in range(12)])
    o = link(bpy.data.objects.new('fret', c)); o.location = (x, y0, z0); o.rotation_euler = (math.pi / 2, 0, math.pi / 2); c.materials.append(m); return o

WX = -2.45; WINDOWS = ((-1.28, 1.12), (-3.15, 1.12), (-5.56, 1.20)); WZ0, WZ1, WF = .28, 2.42, 2.76
def shell(depth=6.6, right=3.3, height=3.15):
    pl = m_plaster(); wt = WHITE(); solid = []
    # the plaster wall: slightly uneven, so raking light finds something
    n = np.random.default_rng(5); ph = n.random((9, 3)) * TAU; fr = n.random((9, 2)) * 5 + .8
    def wall(u, v): x, z = lerp(WX - .1, right, u), v * height; d = sum(math.sin(x * f[0] + p[0]) * math.sin(z * f[1] + p[1]) for f, p in zip(fr, ph)) * .0011; return x, d, z
    grid('wall_back', 120, 60, wall, pl)
    # window wall, built in panels round the openings
    ys = [0]
    for c, w in WINDOWS: ys += [c + w / 2, c - w / 2]
    ys.append(-depth)
    for i in range(0, len(ys), 2): a, b = ys[i], ys[i + 1]; box('wall_l', (.16, a - b, height), (WX - .08, (a + b) / 2, height / 2), pl, 0)
    for c, w in WINDOWS:
        box('wall_l', (.16, w, WZ0), (WX - .08, c, WZ0 / 2), pl, 0); box('wall_l', (.16, w, height - WF), (WX - .08, c, (height + WF) / 2), pl, 0)
        A = .085                                                                   # architraves, sill, transom
        for s in (-1, 1): box('arch', (.03, A, WF - WZ0 + A), (WX + .012, c + s * (w / 2 + A / 2 - .01), (WZ0 + WF + A) / 2 - .02), wt, .006)
        box('arch', (.034, w + A * 2 + .03, A + .02), (WX + .014, c, WF + A / 2), wt, .006); box('sill', (.13, w + A * 2 + .05, .035), (WX + .04, c, WZ0 - .018), wt, .008); box('apron', (.022, w + A * 2 - .02, .075), (WX + .01, c, WZ0 - .072), wt, .005)
        box('transom', (.09, w, .06), (WX - .05, c, WZ1 + .03), wt, .005); fret_panel(WX - .05, c - w / 2, c + w / 2, WZ1 + .06, WF, wt)
        # a pair of French casements
        for s in (-1, 1):
            cy = c + s * w / 4; ww = w / 2 - .008; st = .052; mm = wt; X = WX - .07
            for q in (-1, 1): box('stile', (.036, st, WZ1 - WZ0), (X, cy + q * (ww / 2 - st / 2), (WZ0 + WZ1) / 2), mm, .004)
            for z, hh in ((WZ0 + .07, .14), (WZ1 - .035, .07)): box('rail', (.036, ww, hh), (X, cy, z), mm, .004)
            for k in range(1, 4): box('glaz', (.022, ww - st, .02), (X, cy, lerp(WZ0 + .14, WZ1 - .07, k / 4)), mm, .003)
        box('knob', (.02, .014, .12), (WX - .04, c + .02, 1.22), m_brass(), .004); lathe('knob', [[0, 0], [.012, 0], [.012, .02, .003], [.008, .03], [.022, .045, .01], [.018, .062, .008], [0, .064]], m_brass(), 28, (WX - .05, c + .02, 1.22), (0, math.pi / 2, 0))
    # skirting, floor, garden
    box('skirt', (right - WX, .022, .17), ((right + WX) / 2, -.011, .085), wt, .007); box('skirt', (.022, .56, .17), (WX + .011, -.33 - .0, .085), wt, .007); box('skirt', (.022, .5, .17), (WX + .011, -2.22, .085), wt, .007)
    grid('floor', 1, 1, lambda u, v: (lerp(WX, right, u), lerp(-depth, 0, v), 0), m_floor())
    gd = grid('garden', 1, 1, lambda u, v: (WX - 3.4, lerp(-9, 5, u), lerp(-2, 6, v)), m_garden()); gd.visible_shadow = False; gd.visible_diffuse = False
    # above and beyond the window wall: seen by nothing, but the sun must not pour over the top
    for sz, lo in (((.02, 20, 9), (WX - .1, -6, height + 4.5)), ((.02, 9, 9), (WX - .1, -depth - 4.5, 0))):
        b = box('blocker', sz, lo, pl, 0); b.visible_camera = b.visible_glossy = b.visible_diffuse = b.visible_transmission = False
    # walls the camera only ever sees in the mirror: they do not block the fill light
    far = [grid('behind', 1, 1, lambda u, v: (lerp(WX, right, u), -depth, v * height), pl), grid('right', 1, 1, lambda u, v: (right, lerp(-depth, 0, u), v * height), pl), grid('ceil', 1, 1, lambda u, v: (lerp(WX, right, u), lerp(-depth, 0, v), height), m_paint('#f1efe8', .8))]
    dr = m_paint('#93a48f', .4); dx = 1.32; far += [box('door', (.86, .04, 2.12), (dx, -depth + .03, 1.06), dr, .004)]; q = -depth + .055
    for z, h in ((.52, .72), (1.52, .98)):
        for s in (-1, 1): far += [box('panel', (.27, .016, h), (dx + s * .185, q, z), dr, .007)]
    for s in (-1, 1): far += [box('arch', (.1, .035, 2.24), (dx + s * .49, q - .01, 1.12), wt, .008)]
    far += [box('arch', (1.14, .04, .12), (dx, q - .01, 2.26), wt, .008), box('skirt', (right - WX, .022, .17), ((right + WX) / 2, -depth + .011, .085), wt, .006)]
    for o in far: o.visible_diffuse = False; o.visible_shadow = False
    return far

# ------------------------------------------------------------------ soft furnishings
def pleats(u, n, seed): return math.sin(u * n * TAU + seed) + .35 * math.sin(u * n * TAU * 2.13 + seed * 2.1) + .22 * math.sin(u * n * TAU * .53 + seed)
def curtain(name, a, b, z0, z1, n=9, depth=.045, m=None, seed=0., breathe=0., t=0., nu=260, nv=44, axis='y', at=0., full=1., edge=0., te=None):
    """A hanging length of voile between a and b along `axis`; t moves the air through it."""
    m = m or m_sheer(); te = t if te is None else te
    def f(u, v):
        h = 1 - v; k = lerp(.62, 1.15, h ** .8); air = breathe * h ** 1.5 * (math.sin(t * TAU + u * 2.4 + h * 1.2) * .6 + math.sin(t * TAU * 2 + u * 5 + h * 2.6 + 1) * .25 + .55)
        s = lerp(a, b, u) + edge * u ** 6 * (math.sin(h * 5.2 + 1.1 + te * 5) * .6 + math.sin(h * 2.1 + te * 9) * .8) * (.25 + h) + depth * .35 * math.cos(u * n * TAU + seed) * k * .5; d = pleats(u + .010 * math.sin(h * 3 + u * 9) * h, n, seed) * depth * k * .62 + air + .012 * math.sin(h * 9 + u * 21) * h
        z = lerp(z0, z1, v); return (at + d, s, z) if axis == 'y' else (s, at - d, z)
    return grid(name, nu, nv, f, m, uv=lambda u, v: (u * abs(b - a) * full, v * (z1 - z0)))
def rod(p, q, r, m, ends=True):
    o = [tube('rod', [p, q], r, m, 20)]
    if ends:
        for e in (p, q): bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=r * 1.9, location=e); s = bpy.context.object; s.data.materials.append(m); s.data.shade_smooth(); o.append(s)
    return o

def hanger(m, w=.2):
    p = bez([(-w, 0, -.055), (-w * .62, 0, -.03), (-w * .2, 0, .012), (0, 0, .012), (w * .2, 0, .012), (w * .62, 0, -.03), (w, 0, -.055)], 40); o = [tube('hanger', p, lambda t: .0105 - .004 * abs(t * 2 - 1) ** 6, m, 14)]
    hk = [(0, 0, .015), (0, 0, .05)] + [(.022 * math.cos(a) - .0, 0, .078 + .022 * math.sin(a)) for a in np.linspace(-math.pi * .5, math.pi * .95, 18)]; o.append(tube('hook', hk, .0016, m_brass(), 8)); return o

def gown(name, m, m2=None, seed=1, length=1.76, hem=(.43, .27), waist=(.142, .078), folds=(9, 15, 23), depth=.17, neck=.10, strap=.115, over=None, flare=1.12, back=.0, straps=True, satin=False):
    """A dress on a hanger; origin at the hanger's shoulders, falling to -length. Back towards +y."""
    r = np.random.default_rng(seed); ph = r.random(8) * TAU; m2 = m2 or m; zt, zb, zw, zh = -.115, -.165, -.40, -.62
    def half(z):                                           # half widths at height z
        if z > zb: t = smooth(zt, zb, z); return .158 - .004 * (1 - t), .088
        if z > zw: t = smooth(zb, zw, z); return lerp(.170, waist[0], t), lerp(.098, waist[1], t)
        t = clamp((zw - z) / (length + zw)); e = t ** flare; return lerp(waist[0], hem[0], e * .86 + .14 * smooth(0, .22, t)), lerp(waist[1], hem[1], e * .8 + .2 * smooth(0, .2, t))
    def fold(a, z, k):
        t = clamp((zw - z) / (length + zw)); 
        if t <= 0: return 0
        s = 0
        for i, (n, w) in enumerate(zip(folds, (.55, .32, .16))):
            p = ph[i] + .5 * math.sin(a * 2 + ph[i + 3]) + t * .35 * math.sin(a * 3 + ph[5]); s += w * (1 - 1.9 * abs(math.sin(n * a / 2 + p)) ** 1.35)
        return s * depth * (.10 * smooth(0, .08, t) + .90 * t ** 1.05) * k
    NA, NZ = 420, 150
    def surf(k=1., grow=0., lift=0.):
        def f(u, v):
            a = u * TAU; fx, fy = math.cos(a), math.sin(a); front = max(0, -fy); top = zt - neck * front ** 5 * (1 - .15 * math.cos(a * 6)) - .07 * max(0, fy) ** 2 + .018 * math.exp(-((abs(fx) - .55) / .25) ** 2) * front
            z = lerp(-length + lift, top, 1 - (1 - v) ** 1.0 if v < 1 else 1); A, B = half(z); g = fold(a, z, k); t = clamp((zw - z) / (length + zw)); q = 2.25
            rr = (abs(fx) ** q + abs(fy) ** q) ** (-1 / q); bust = .012 * math.exp(-((z + .215) / .05) ** 2) * front ** 2 * (math.exp(-((abs(fx) - .42) / .22) ** 2)) if z > zw - .05 else 0
            x, y = fx * rr * (A + g * .9 + grow * t), fy * rr * (B + g * 1.0 + grow * t + bust); pinch = .0022 * math.sin(a * 58 + 3 * math.sin(a * 5)) * math.exp(-((z - zw + .03) / .05) ** 2)
            y += pinch * fy; x += pinch * fx; z2 = z + (.012 * math.sin(a * folds[0] + ph[0]) * t if v < .05 else 0)
            if back: y = min(y, back)
            return x, y, z2
        return f
    uvf = lambda u, v: (u * 1.6, v * length)
    o = [grid(name + '_skirt', NA, NZ, surf(), m, wrap=True, uv=uvf)]
    if m2 is not m:                                        # the bodice wears its own cloth
        me = o[0].data; me.materials.append(m2)
        for p in me.polygons: p.material_index = int(p.center.z > zw + .004)
    if over: o.append(grid(name + '_over', NA, 90, surf(1.12, .035, .0), over, wrap=True, uv=uvf))
    if straps:
        for s in (-1, 1): 
            for yy in (-1, 1): o.append(tube('strap', bez([(s * strap, 0, -.028), (s * (strap + .002), yy * .035, -.05), (s * (strap - .012), yy * .07, -.09), (s * (strap - .025), yy * .083, zt - .035)], 14), .0032, m2, 8))
    b = [(waist[0] * 1.03 * math.cos(q) , waist[1] * 1.05 * math.sin(q), zw + .004) for q in np.linspace(0, TAU, 80, endpoint=False)]
    o.append(tube('sash', b, .0065, m2, 10, closed=True)); return o
def m_satin(c, name=None, rough=.36, bumps=.0, sheen=.25):
    def f(n):
        t = Tree(n); v = t.coords((1, 1, .25)); g = t.noise(v, 7, 2, .5, .4)
        nrm = t.bump(g, .3, .012); return t.done(t.bsdf(col(c), rough, Specular_IOR_Level=.45, Sheen_Weight=sheen, Sheen_Roughness=.4, Normal=nrm))
    return mat(name or 'satin' + c, f)
def m_lace(c):
    def f(n):
        t = Tree(n); v = t.coords((1, 1, 1)); a = t.n('TexVoronoi', feature='SMOOTH_F1'); t.link(v, a.inputs['Vector']); t.set(a, Scale=62.); b = t.n('TexVoronoi', feature='F1'); t.link(v, b.inputs['Vector']); t.set(b, Scale=230.)
        fl = t.math('PINGPONG', t.math('MULTIPLY', a.outputs['Distance'], 3.2), 1.); h = t.math('ADD', t.math('MULTIPLY', fl, .7), t.math('MULTIPLY', b.outputs['Distance'], .5)); cc = t.mix(fl, tuple(x * .80 for x in col(c)), tuple(min(1, x * 1.05) for x in col(c)))
        return t.done(t.bsdf(cc, .5, Specular_IOR_Level=.45, Sheen_Weight=.2, Normal=t.bump(h, .75, .0035)))
    return mat('lace' + c, f)
def m_sequin(c, g):
    def f(n):
        t = Tree(n); v = t.coords((1, 1, 1)); a = t.n('TexVoronoi', feature='F1'); t.link(v, a.inputs['Vector']); t.set(a, Scale=210., Randomness=.55); d = t.n('SeparateColor'); t.link(a.outputs['Color'], d.inputs[0])
        nm = t.n('NormalMap'); mix = t.mix(.28, (.5, .5, 1.), a.outputs['Color']); 
        geo = t.n('NewGeometry'); vm = t.n('VectorMath', operation='SCALE'); sub = t.n('VectorMath', operation='SUBTRACT'); sub.inputs[1].default_value = (.5, .5, .5); t.link(a.outputs['Color'], sub.inputs[0]); t.link(sub.outputs[0], vm.inputs[0]); vm.inputs['Scale'].default_value = .55; ad = t.n('VectorMath', operation='ADD'); t.link(vm.outputs[0], ad.inputs[0]); t.link(geo.outputs['Normal'], ad.inputs[1]); no = t.n('VectorMath', operation='NORMALIZE'); t.link(ad.outputs[0], no.inputs[0])
        cc = t.mix(d.outputs[0], c, g); return t.done(t.bsdf(cc, .24, .75, Normal=no.outputs[0]))
    return mat('sequin' + c, f)

# ------------------------------------------------------------------ furniture
def table(loc, w=1.84, d=.50, h=.76):
    x, y, z = loc; o = []; wood = OAK(0); wl = OAK(2); T = .028
    o.append(box('table_top', (w, d, T), (0, 0, h - T / 2), wood, .007, 4)); ah = .125; iw, idp = w - .10, d - .07
    o.append(box('apron', (iw, .02, ah), (0, idp / 2 - .01, h - T - ah / 2), wood, .002))
    for s in (-1, 1): o.append(box('apron', (.02, idp, ah), (s * (iw / 2 - .01), 0, h - T - ah / 2), OAK(1), .002))
    nd = 3; dw = (iw - .05) / nd
    o.append(box('rail', (iw, .022, .014), (0, -idp / 2 + .012, h - T - .007), wood, .001)); o.append(box('rail', (iw, .022, .014), (0, -idp / 2 + .012, h - T - ah + .007), wood, .001)); o.append(box('inner', (iw - .02, .01, ah), (0, -idp / 2 + .035, h - T - ah / 2), m_plain('dark', '#2a1a10', .9), 0))
    for i in range(nd):
        cx = -iw / 2 + .025 + dw * (i + .5); o.append(box('drawer', (dw - .006, .022, ah - .034), (cx, -idp / 2 + .009, h - T - ah / 2), m_wood(f'oakd{i}', '#744d31', '#aa8058', '#cda77d', 0, scale=1.0 + .07 * i), .0035))
        o.append(lathe('pull', [[0, 0], [.0075, 0], [.006, .012], [.0135, .02, .005], [.0145, .027, .004], [0, .03]], m_brass(), 32, (cx, -idp / 2 - .002, h - T - ah / 2), (math.pi / 2, 0, 0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            rings = [[(p[0] + sx * .004 * 0, p[1], zz) for p in rrect(a, a, .006, 4)] for zz, a in ((h - T, .046), (h - T - ah - .01, .046), (.35, .037), (0, .025))]; o.append(loft('leg', rings, wl, 30, loc=(sx * (iw / 2 - .014), sy * (idp / 2 - .014), 0)))
    return group(o, 'table', (x, y, z))
def runner(w=.98, depth=.42, z=.7625, drop=.21, yb=.175, m=None, seed=2):
    """Washed linen over the table and down its front, with its ironed creases still in it. Parent space: table."""
    r = np.random.default_rng(seed); p = r.random((14, 4)); m = m or m_linen(); R = .012; ye = -.252; L1 = yb - ye
    def f(u, v):
        x = (u - .5) * w; s = v * (L1 + R * 1.57 + drop); 
        if s < L1: y, zz, ny, nz = yb - s, z, 0, 1
        elif s < L1 + R * 1.57: a = (s - L1) / R; y, zz, ny, nz = ye - math.sin(a) * R, z - R + math.cos(a) * R, -math.sin(a), math.cos(a)
        else: q = s - L1 - R * 1.57; y, zz, ny, nz = ye - R - .018 * (q / drop) * (1 + .5 * math.sin(x * 9 + 1)), z - R - q, -1, 0
        h = 0
        for k in p[:9]: a = k[0] * math.pi; c = (x * math.cos(a) + s * math.sin(a) + (k[1] - .5) * .8); h += .0011 * math.exp(-(c / (.012 + .02 * k[2])) ** 2) * (.4 + math.sin((x * math.sin(a) - s * math.cos(a)) * 7 + k[3] * 6) ** 2)
        for c in (-.245, 0., .245): h += .0016 * math.exp(-((x - c) / .0035) ** 2)
        h += .0013 * math.exp(-((s - .235) / .0035) ** 2) + .0006 * math.sin(x * 11 + s * 5) + .0006
        if s > L1: h += .009 * math.sin(x * 15 + .7) * ((s - L1) / drop) 
        hem = .0009 if min(u, 1 - u) * w < .012 or (1 - v) * (L1 + drop) < .014 else 0
        return x, y + ny * (h + hem), zz + nz * (h + hem)
    o = grid('runner', 340, 260, f, m, uv=lambda u, v: (u * w, v * (L1 + drop))); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0009; s.offset = 1; return o
def wall_mirror(loc, w=1.02, h=.68, tilt=0., m=None, name='mirror', r=.055, t=.018, lip=.011):
    m = m or m_brass(); o = []; out, inn = rrect(w, h, r, 14), rrect(w - lip * 2, h - lip * 2, r - lip, 14)
    ring = lambda P, z: [(x, -z, y) for x, y in P]
    V = ring(out, 0) + ring(out, t - .003) + ring(rrect(w - .004, h - .004, r - .002, 14), t) + ring(rrect(w - lip * 2 + .004, h - lip * 2 + .004, r - lip + .002, 14), t) + ring(inn, t - .003) + ring(inn, .004); n = len(out)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)]; o.append(mesh('frame', V, F, m, 40))
    o.append(mesh('glass', ring(inn, .006), [tuple(range(n))], m_mirror(), 0)); g = group(o, name, loc, (tilt, 0, 0)); return g
def stool(loc, c='#8d1236', tint='#e8a3b4', r=.215, h=.46, rot=0.):
    v = m_velvet(c, tint); n = 26; hb = h - .20
    ch = lambda rr, z, a: (rr - (.0095 * (1 - abs(math.cos(n * a / 2)) ** .55) * smooth(hb + .012, hb + .035, z) * (1 - smooth(h - .05, h - .034, z)) if rr > r * .9 else 0), z)
    pr = [[0, hb], [r - .012, hb], [r, hb + .006], [r + .003, hb + .03], [r + .005, hb + .07], [r + .003, h - .055], [r - .001, h - .040], [r - .009, h - .034, .002]] 
    o = [lathe('seat', pr, v, n * 14, warp=ch, angle=50), lathe('cushion', [[r - .013, h - .036], [r - .002, h - .032, .003], [r + .005, h - .016, .012], [r - .01, h + .002, .012], [r * .6, h + .012, .03], [0, h + .015]], v, 96, angle=80), lathe('piping', [[r - .012, h - .038], [r + .0015, h - .038, .002], [r + .0015, h - .031, .002], [r - .012, h - .031]], v, 96), lathe('ring', [[r - .02, hb - .012], [r - .002, hb - .012, .002], [r - .002, hb + .004, .002], [r - .02, hb + .004]], m_brass(), 96)]
    for k in range(4): a = k * TAU / 4 + TAU / 8; p, q = (math.cos(a) * (r - .035), math.sin(a) * (r - .035), hb - .005), (math.cos(a) * (r + .012), math.sin(a) * (r + .012), 0); o.append(tube('leg', [p, q], lambda t: lerp(.0145, .009, t), OAK(2), 20)); o.append(tube('foot', [Vector(p).lerp(Vector(q), .93), q], .0102, m_brass(), 20))
    return group(o, 'stool', loc, (0, 0, rot))

# ------------------------------------------------------------------ flowers
def petal_flower(name, m, layers, R, seed=1, curl=.5, nu=8, nv=7):
    """Overlapping cupped petals round a golden-angle spiral. layers: list of (count, openness 0..1, length)."""
    r = np.random.default_rng(seed); V, F, C = [], [], []; k = 0
    for li, (cnt, op, ln) in enumerate(layers):
        for i in range(cnt):
            a = k * 2.39996 + r.random() * .25; k += 1; op2 = op + (r.random() - .5) * .10; w = ln * (.78 + .2 * r.random()); base = len(V); tw = (r.random() - .5) * .25
            for jv in range(nv + 1):
                v = jv / nv; th = lerp(.12, op2 * 1.55, v ** .85); 
                for iu in range(nu + 1):
                    u = iu / nu * 2 - 1; prof = math.sin(math.pi * min(1, v * .62 + .1)) ** .7 * (1 if v < .72 else math.sqrt(max(.02, 1 - ((v - .72) / .30) ** 2 * (.45 + .55 * u * u)))); hw = w * .52 * prof; s = u * hw
                    rad = R * .04 + ln * (math.sin(th) * v * .9) + ln * .10 * (li + 1) / len(layers); h = ln * (math.cos(th * .9) * v) - ln * curl * .28 * max(0, v - .65) ** 1.5 * op2 * 3; cup = (s * s) / (ln * lerp(.55, 1.6, op2)) 
                    x, y = rad - cup * .55 * (1 - op2 * .5), s; h += cup * .35 * (1 - op2) + .02 * ln * math.sin(u * 5 + k) * v
                    ca, sa = math.cos(a + tw * v), math.sin(a + tw * v); V.append((x * ca - y * sa, x * sa + y * ca, h)); C.append(clamp(v * .75 + li / len(layers) * .45))
            for jv in range(nv):
                for iu in range(nu): p = base + jv * (nu + 1) + iu; F.append((p, p + 1, p + nu + 2, p + nu + 1))
    o = mesh(name, V, F, m, 0, cols=C); o.data.shade_smooth(); return o
def eucalypt(m, ms, pts, n=11, size=.021, seed=1):
    r = np.random.default_rng(seed); P = bez(pts, 40); parts = [tube('stem', P, lambda t: lerp(.0019, .0007, t), ms, 6)]; V, F, C = [], [], []
    for k in range(n):
        t = lerp(.16, 1, k / (n - 1)); i = min(39, int(t * 40)); p, d = P[i], (P[i + 1] - P[i]).normalized(); ang = k * math.pi / 2 + r.random() * .6
        for s in ((0, 1) if k < n - 1 else (0,)):
            a = ang + s * math.pi; side = d.orthogonal().normalized(); side = (Matrix.Rotation(a, 3, d) @ side); out = (side * .92 + d * .42).normalized() if k < n - 1 else d; nor = (d * .85 - side * .4 + Vector((0, 0, .35)) * r.random()).normalized(); tn = out.cross(nor).normalized(); nor = tn.cross(out); sz = size * lerp(1.12, .5, t) * (.85 + .3 * r.random()); b = len(V); sh = r.random() * .5
            for j in range(6):
                v = j / 5
                for q in range(7):
                    u = q / 6 * 2 - 1; ww = math.sin(math.pi * clamp(v * .93 + .045)) ** .62 * .98; V.append(p + out * (sz * (.18 + 2 * v)) + tn * (u * sz * ww) + nor * (sz * (.22 * u * u * ww + .25 * v * v * math.sin(k * 1.7)))); C.append(clamp(sh + .35 * abs(u)))
            for j in range(5):
                for q in range(6): e = b + j * 7 + q; F.append((e, e + 1, e + 8, e + 7))
    o = mesh('leaves', V, F, m, 0, cols=C); o.data.shade_smooth(); parts.append(o); return parts
def m_gum(): return m_petal('gumleaf', '#6f8a74', '#a9bba6', .3)
def m_stem(): return m_plain('stem', '#7b7a52', .6)
def flowers(loc, scale=1., seed=3, vase=True, n=13):
    r = np.random.default_rng(seed); o = []; w = m_petal('petal', '#e6e5c2', '#fffdf4', .42, .16); wb = m_petal('petal2', '#f7e6cf', '#fffaf0', .42, .16); cer = m_ceramic()
    kinds = [petal_flower('ranunculus', w, [(5, .10, .022), (7, .24, .027), (9, .42, .032), (10, .62, .036), (9, .82, .039)], .03, 1), petal_flower('rose', wb, [(4, .08, .030), (6, .22, .037), (8, .42, .043), (9, .66, .048), (8, .95, .050)], .04, 2, .9), petal_flower('bud', w, [(4, .06, .020), (6, .16, .025), (6, .30, .028)], .02, 3)]
    H = .185
    if vase: o.append(lathe('vase', [[0, 0], [.036, 0, .004], [.044, .008, .01], [.066, .06, .04], [.056, .115, .03], [.030, .150, .02], [.029, .172, .01], [.037, .186, .002], [.034, .187, .001], [.026, .172, .01], [.027, .15, .02], [.05, .11, .03], [0, .02]], cer, 72, warp=lambda rr, z, a: (rr * (1 + .006 * math.sin(3 * a + z * 40)), z)))
    for i in range(n):
        q = (i + .5) / n; th = math.acos(1 - .95 * q); a = i * 2.39996 + .3; d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a) * .85, math.cos(th) * .9 + .12)); L = .095 + .05 * r.random(); c = Vector((0, 0, H)) + d * L * (1.12 if i % 3 else .95); k = kinds[[1, 0, 0, 1, 2][i % 5]]
        rot = d.lerp(Vector((0, 0, 1)), .12).to_track_quat('Z', 'Y').to_euler(); s = (.95 + .3 * r.random()) * (1.0 if i % 5 != 4 else 1.0); f = dup(k, c, rot, s); o.append(f); o.append(tube('stem', bez([(d.x * .012, d.y * .012, H - .03), (d.x * .02, d.y * .02, H + .02), c + d * .002], 8), .0018, m_stem(), 6))
    for k in kinds: bpy.data.objects.remove(k)
    for i in range(9):
        a = i * TAU / 9 + r.random() * .5; el = .25 + .75 * r.random(); L = .17 + .12 * r.random(); d = Vector((math.cos(a), math.sin(a) * .8, 0)); o += eucalypt(m_gum(), m_stem(), [(d.x * .01, d.y * .01, H - .02), tuple(d * .03 + Vector((0, 0, H + .07))), tuple(d * L * .55 + Vector((0, 0, H + .07 + .09 * el))), tuple(d * L + Vector((0, 0, H + .22 * el - .05)))], 10, .017 + .006 * r.random(), i)
    return group(o, 'flowers', loc, (0, 0, .4), scale)
def m_ceramic(c='#ece6da'):
    def f(n):
        t = Tree(n); v = t.coords(); s = t.noise(v, 240, 2, .5); sp = t.ramp(s, [(.665, c), (.70, '#a98e6d')]); return t.done(t.bsdf(sp, .33, Specular_IOR_Level=.5, Coat_Weight=.25, Coat_Roughness=.12, Normal=t.bump(t.noise(t.coords((1, 1, 6)), 20, 3), .12, .002)))
    return mat('ceramic' + c, f)

# ------------------------------------------------------------------ the kit
KITP = {}
def load_kit(lac='#ece5d6', handle='#3a2117', bullet_c='#a51c3f'):
    with bpy.data.libraries.load(KIT) as (a, b): b.objects = [n for n in a.objects if '__' in n]
    rel = bpy.data.images.load(os.path.join(os.path.dirname(KIT), 'relief.png'), check_existing=True); rel.colorspace_settings.name = 'Non-Color'
    def relief(name, c, rough, st, coat=0):
        def f(n):
            t = Tree(n); i = t.n('TexImage'); i.image = rel; u = t.n('UVMap'); u.uv_map = 'UVMap'; q = t.n('NormalMap'); q.uv_map = 'UVMap'; q.inputs['Strength'].default_value = st; t.link(u.outputs[0], i.inputs[0]); t.link(i.outputs[0], q.inputs['Color'])
            b = t.bsdf(col(c) if c else (1, 1, 1), rough, Specular_IOR_Level=.3, Coat_Weight=coat, Coat_Roughness=.08, Normal=q.outputs[0])
            if not c: v = t.n('VertexColor'); v.layer_name = 'Color'; t.link(v.outputs[0], b.inputs['Base Color'])
            return t.done(b)
        return mat(name, f)
    def fib(n): t = Tree(n); v = t.n('VertexColor'); v.layer_name = 'Color'; return t.done(t.bsdf(t.mix(.68, v.outputs[0], '#c9a48c'), .6, Specular_IOR_Level=.2))
    M = {'lacquer': m_plain('lac', lac, .32, 0, Coat_Weight=1., Coat_Roughness=.05), 'handle': m_plain('handle', handle, .3, 0, Coat_Weight=1., Coat_Roughness=.05), 'engraved': relief('engr', lac, .32, .8, 1), 'metal': m_brass(), 'polished': m_metal('polished', '#e6c78e', .13), 'mirror': m_mirror(), 'powder': relief('powder', '#e3b795', .9, 1.), 'pans': relief('pans', None, .85, .9), 'blush': relief('blushp', '#c9576a', .85, 1.), 'bullet': m_plain('bullet', bullet_c, .36, 0, Coat_Weight=.3, Coat_Roughness=.2), 'fibre': mat('fibre', fib)}
    for o in b.objects:
        if o.name.startswith('brushHair'):                 # the web kit's custom normals go black when path traced
            for a in ('custom_normal', 'sharp_face'):
                if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
            o.data.shade_flat()
        g, k = o.name.split('.')[0].split('__'); o.data.materials.clear(); o.data.materials.append(M['handle' if g == 'brush' and k == 'lacquer' else k]); KITP.setdefault(g, []).append(o)
def kit(*names, loc=(0, 0, 0), rot=(0, 0, 0), scale=.1, mats=None):
    o = []
    for n in names:
        for p in KITP[n]:
            q = p.copy(); q.parent = None; q.matrix_world = Matrix(); link(q); o.append(q)
            if mats and p.name.split('__')[1].split('.')[0] in mats: q.data = q.data.copy(); q.data.materials.clear(); q.data.materials.append(mats[p.name.split('__')[1].split('.')[0]])
    return group(o, 'kit_' + names[0], loc, rot, scale)
def compact(loc, rot=0., open_=1.9, scale=.1):
    b = kit('compact', scale=1); l = kit('compactLid', scale=1); l.location = (0, .398, .07); l.rotation_euler = (-open_, 0, 0); g = group([b, l], 'compact', loc, (0, 0, rot), scale); return g
def lipstick(loc, rot=0., out=.27, scale=.1, colour=None):
    b = kit('lipBase', 'lip', scale=1); u = kit('lipBullet', scale=1, mats={'bullet': m_plain('bullet' + colour, colour, .36, 0, Coat_Weight=.3, Coat_Roughness=.2)} if colour else None); u.location = (0, 0, .40 + out - .02); return group([b, u], 'lipstick', loc, (0, 0, rot), scale)
def brush(loc, rot, scale=.1, handle=None, sx=1.):
    g = kit('brush', 'brushHair', loc=loc, rot=rot, scale=scale, mats={'lacquer': handle} if handle else None); g.scale = (scale * sx, scale * sx, scale); return g
def slim_brush(loc, rot, L=.165, tip='#6b4636', handle=None, flat=.45, w=.0055, tl=.013):
    """An eye or lip brush."""
    h = handle or m_plain('handle', '#3a2117', .3, 0, Coat_Weight=1., Coat_Roughness=.05); a = L - .034 - tl
    o = [lathe('h', [[0, 0], [.0016, .001], [.0022, .006], [.0044, a * .55], [.0046, a * .8], [.0030, a]], h, 24), lathe('f', [[.0030, a - .002], [.0034, a, .0004], [.0036, a + .010], [w * .62, a + .034, .0004], [w * .5, a + .034]], m_brass(), 24)]
    t = lathe('t', [[w * .58, a + .032], [w * .85, a + .034 + tl * .35], [w * .80, a + .034 + tl * .7], [w * .35, a + .034 + tl * .97], [0, a + .034 + tl]], m_hair(tip), 24, angle=80); t.scale = (1, flat, 1); o.append(t); return group(o, 'slim', loc, rot)
def m_hair(c):
    def f(n): t = Tree(n); g = t.noise(t.coords((900, 900, 12)), 1, 2); return t.done(t.bsdf(t.mix(g, tuple(x * .5 for x in col(c)), tuple(min(1, x * 1.5) for x in col(c))), .7, Specular_IOR_Level=.2, Normal=t.bump(g, .8, .001)))
    return mat('hair' + c, f)
def palette(loc, rot=0., open_=1.75, cols=('#efdcc4', '#dcae91', '#c98a78', '#a4584f', '#e7c08e', '#b06a45', '#7a4330', '#4a2a22'), w=.150, d=.086, shell='#ece5d6'):
    """Eight pans in an ivory tray, lid open with its own mirror."""
    m = m_plain('lac' + shell, shell, .32, 0, Coat_Weight=1., Coat_Roughness=.05); o = [slab('tray', rrect(w, d, .010, 8), .011, m, .002)]; pr = .0148
    for i, c in enumerate(cols):
        x, y = (-1.5 + i % 4) * .0345, (.5 - i // 4) * .036; o.append(lathe('tin', [[pr - .0008, .0108], [pr - .0008, .0132, .0004], [pr + .0008, .0132, .0004], [pr + .0008, .0108]], m_metal('polished', '#e6c78e', .13), 48, (x, y, 0)))
        def pm(n, c=c): t = Tree(n); g = t.noise(t.coords(), 900, 2); return t.done(t.bsdf(col(c), .75 if i % 3 else .45, .0 if i % 3 else .35, Specular_IOR_Level=.3, Normal=t.bump(g, .35, .0004)))
        dip = .0012 if i in (1, 2, 5) else .0003; o.append(lathe('pan', [[pr - .0008, .0126]] + [[(pr - .001) * k / 7, .0125 - dip * math.exp(-((k / 7) / .5) ** 2)] for k in range(6, -1, -1)], mat('pan' + c, pm), 40, (x, y, 0), angle=80))
    lid = [slab('lid', [(x, y + d / 2) for x, y in rrect(w, d, .010, 8)], .006, m, .0018), mesh('lm', [(x, y + d / 2, .00605) for x, y in rrect(w - .012, d - .012, .006, 8)], [tuple(range(36))], m_mirror(), 0)]
    hinge = group(lid, 'lid', (0, d / 2 + .001, .0125), (math.pi - open_, 0, 0))                # modelled lying flat back, its mirror face up
    o.append(hinge); o.append(tube('hin', [(-w * .3, d / 2 + .001, .0115), (w * .3, d / 2 + .001, .0115)], .0022, m_brass(), 14)); return group(o, 'palette', loc, (0, 0, rot))
def tumbler(loc, r=.036, h=.095, m=None):
    return lathe('tumbler', [[0, 0], [r - .004, 0, .003], [r - .001, .006, .004], [r, h, .0012], [r - .0022, h, .0012], [r - .0034, .014, .006], [0, .012]], m or m_glass(), 72, loc)
def pot(loc, c='#e9ded0', r=.026, h=.03, lid=True):
    g = [lathe('jar', [[0, 0], [r - .001, 0, .003], [r, .004, .003], [r, h * .62, .002], [r - .004, h * .62]], m_glass('frost', '#f3ece0', .35), 56)]
    g.append(lathe('jarlid', [[r - .003, h * .6], [r + .0012, h * .6, .001], [r + .0012, h, .003], [0, h + .0004]], m_metal('polished', '#e6c78e', .13) if lid else m_plain('cream', '#f2ead9', .5), 56)); return group(g, 'pot', loc)
def bottle(loc, liquid='#d9a679', w=.034, d=.024, h=.068, rot=0.):
    g = [loft('bott', [[(x * s, y * s, z) for x, y in rrect(w, d, .005, 5)] for s, z in ((.93, 0), (1, .002), (1, h * .9), (.94, h * .96), (.55, h), (.42, h + .002))], m_plain('liq' + liquid, liquid, .12, 0, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.2), 40), lathe('cap', [[.0068, h], [.0078, h, .001], [.0078, h + .026, .002], [0, h + .027]], m_brass(), 40)]; return group(g, 'bottle', loc, (0, 0, rot))
def perfume(loc, rot=0.):
    g = [loft('perf', [[(x * s, y * s, z) for x, y in rrect(.052, .034, .010, 7)] for s, z in ((.94, 0), (1, .003), (1, .055), (.9, .064), (.4, .068))], m_glass('perfglass', '#f7e6d6'), 40), lathe('col', [[.0085, .066], [.0095, .067, .001], [.0095, .075, .001], [.007, .076]], m_brass(), 40), lathe('st', [[0, .074], [.009, .075, .002], [.0155, .090, .010], [.009, .104, .008], [0, .105]], m_brass(), 48)]; return group(g, 'perfume', loc, (0, 0, rot))
def hairpins(loc, n=5, seed=4):
    r = np.random.default_rng(seed); o = []; pearl = m_plain('pearl', '#f3eee6', .18, 0, Coat_Weight=.8, Coat_Roughness=.1, Sheen_Weight=.4)
    for i in range(n):
        a = r.random() * 1.2 - .6 + .3; x, y = (r.random() - .5) * .05, i * .016; pts = [(.0028, .045, .0014), (.0032, 0, .0014), (.0016, -.0035, .0016), (-.0016, -.0035, .0016), (-.0032, 0, .0014), (-.0028, .045, .0014)]; g = [tube('pin', pts, .0006, m_brass(), 7)]
        for k in range(3): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=(.0034, .0026, .0021)[k], location=((-.002, .0022, -.0024)[k], (-.006, -.0095, -.0125)[k], .0034)); s = bpy.context.object; s.data.materials.append(pearl); s.data.shade_smooth(); g.append(s)
        o.append(group(g, 'pin', (x, y, 0), (0, 0, a)))
    return group(o, 'pins', loc)
def comb(loc, rot=0.):
    m = m_plain('horn', '#7a4a22', .22, 0, Coat_Weight=1., Coat_Roughness=.05, Subsurface_Weight=.15); o = [slab('spine', rrect(.17, .014, .006, 6), .004, m, .0012)]
    for i in range(38): o.append(box('t', (.0019, .026, .0026), (-.078 + i * .0042, -.019, .002), m, .0004, 1))
    j = join(o, 'comb'); j.location = loc; j.rotation_euler = (0, 0, rot); return j
def powder_puff(loc, rot=0.):
    p = lathe('puff', [[0, 0], [.030, .001, .006], [.034, .010, .008], [.028, .019, .008], [0, .021]], m_velvet('#e7cfc2', '#ffffff'), 64, angle=80); b = grid('band', 30, 3, lambda u, v: ((u - .5) * .058, (v - .5) * .014, .0215 + .0012 * math.cos((u - .5) * 3) - .013 * (abs(u - .5) * 2) ** 6), m_satin('#8d1236')); return group([p, b], 'puff', loc, (0, 0, rot))

# ------------------------------------------------------------------ stationery, camera, telephone
def card(loc, rot, w=.105, h=.15, lines=('Price list', '2027'), m=None, size=.019):
    """A folded card standing on the linen."""
    p = m or m_linen('#f4efe4', .7, 'cardstock', .12); o = [box('front', (w, .0007, h), (0, 0, h / 2), p, .0002, 1, (-.18, 0, 0)), box('rear', (w, .0007, h), (0, .055, h / 2), p, .0002, 1, (.18, 0, 0))]; ink = m_plain('ink', '#22302a', .6); q = Matrix.Rotation(-.18, 4, 'X'); y0 = -.0007
    pos = lambda z: q @ Vector((0, y0, z - h / 2)) + Vector((0, 0, h / 2)); zz = h * .60
    for i, l in enumerate(lines): o.append(text('t', l, size * (1 if i == 0 else .72), pos(zz - i * size * 1.25), (math.pi / 2 - .18, 0, 0), ink, FONT))
    b = q; o.append(box('rule', (.022, .0003, .0005), pos(zz - size * 2.15), m_plain('ruleink', '#8d1236', .6), 0, 1, (-.18, 0, 0))); return group(o, 'card', loc, (0, 0, rot))
def camera(loc, rot=0., strap=False, scale=1.):
    bk = mat('leather', lambda n: (lambda t: t.done(t.bsdf(col('#1c1b1a'), .5, Specular_IOR_Level=.4, Normal=t.bump(t.noise(t.coords(), 700, 3), .5, .0008))))(Tree(n))); sv = m_metal('chrome', '#cfccc4', .26); dk = m_plain('blackm', '#141414', .35, 0, Coat_Weight=.5); W, D, H = .138, .036, .082; o = []
    plan = rrect(W, D, .016, 8); o.append(loft('body', [[(x, y, z) for x, y in plan] for z in (.012, .058)], bk, 40)); ins = rrect(W - .001, D - .001, .0155, 8)
    o.append(loft('base', [[(x * s, y * s, z) for x, y in ins] for s, z in ((.985, 0), (1, .0012), (1, .012))], sv, 40)); o.append(loft('top', [[(x * s, y * s, z) for x, y in ins] for s, z in ((1, .058), (1, .0735), (.985, .075))], sv, 40)); o.append(loft('prism', [[(x * s, y * s2 - .001, z) for x, y in rrect(.044, .034, .005, 5)] for s, s2, z in ((1.0, 1, .074), (.96, 1, .080), (.62, .72, .092), (.56, .66, .0935))], sv, 30))
    L = lambda pr, m, seg=72, warp=None: o.append(lathe('lens', pr, m, seg, (.004, -D / 2 + .001, .037), (math.pi / 2, 0, 0), warp=warp)); kn = lambda rr, z, a: (rr - (.0006 if int(a / TAU * 72 * 2) % 2 else 0), z)
    L([[0, 0], [.031, 0], [.031, .004, .001], [.0285, .004], [.0285, .010], [.0275, .010]], sv); L([[.027, .009], [.0290, .010, .001], [.0290, .020, .001], [.027, .021]], dk, 288, kn); L([[.027, .020], [.0282, .021], [.0282, .026]], sv); L([[.0275, .026], [.0290, .026, .001], [.0290, .038, .001], [.0265, .039]], dk, 288, kn); L([[.0265, .038], [.0275, .040], [.0275, .047, .0008], [.0252, .047, .0008], [.0225, .036], [.0225, .030]], dk); L([[0, .0375], [.010, .0368], [.0185, .034], [.0226, .031]], m_plain('coated', '#0d1420', .03, .35, Coat_Weight=1., Coat_Roughness=.01, Coat_Tint=col('#a8b8ff')))
    for x, r, h in ((-.050, .0095, .008), (.045, .0105, .007), (.028, .0055, .006)): o.append(lathe('dial', [[0, 0], [r, 0], [r, h, .0008], [0, h]], sv, 96, (x, 0, .075), warp=lambda rr, z, a, r=r: (rr - (.0004 if rr > r * .95 and int(a / TAU * 96) % 2 else 0), z)))
    o.append(lathe('btn', [[0, 0], [.003, 0], [.003, .004, .001], [0, .004]], m_brass(), 24, (.045, -.001, .082)))
    if strap: 
        s = m_plain('strap', '#8d1236', .6)
        o += strap if isinstance(strap, list) else []
    return group(o, 'camera', loc, (0, 0, rot), scale)
def ribbon(pts, w, m, up=(0, 0, 1), t=.0012, name='ribbon'):
    P = [Vector(p) for p in pts]; V, F = [], []; prev = Vector(up)
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); side = d.cross(prev).normalized(); prev = side.cross(d); V += [p - side * w / 2, p + side * w / 2]
    for i in range(len(P) - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    o = mesh(name, V, F, m, 0); o.data.shade_smooth(); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = t; return o
def telephone(loc, rot=0., c='#8fa68f', scale=1.):
    m = m_plain('bakelite' + c, c, .22, 0, Coat_Weight=1., Coat_Roughness=.05); br = m_brass(); o = []; D = lambda s, dy, z, w=.20, d=.19, r=.03: [(x * s, y * s + dy, z) for x, y in rrect(w, d, r, 8)]
    o.append(loft('body', [D(.97, 0, .004), D(1, 0, .008), D(1, 0, .018), D(.965, .002, .026), D(.90, .010, .040, r=.034), D(.78, .024, .065, r=.036), D(.68, .035, .088, r=.036), D(.62, .040, .102, r=.034), D(.56, .042, .108, r=.03)], m, 60))
    sl = .60; q = Matrix.Rotation(sl, 4, 'X'); base = Vector((0, -.040, .058)); P = lambda v: base + (q @ Vector(v))
    g = [lathe('bez', [[0, 0], [.050, 0], [.050, .012, .003], [.046, .013]], m, 72), lathe('face', [[0, .0115], [.047, .0115], [.047, .0125], [0, .0125]], m_plain('dialface', '#f1ead9', .4), 72)]
    ring = lathe('ringd', [[.0205, .0165], [.0455, .0165, .001], [.0465, .0185, .001], [.0195, .0195, .001], [.0195, .0168]], br, 72); g.append(ring)
    for i in range(10):
        a = math.radians(52 + i * 28.5); h = lathe('hole', [[0, 0], [.0052, 0], [.0052, .0004], [.0056, .0008]], m_plain('holed', '#efe8d6', .5), 28, (.0335 * math.cos(a), .0335 * math.sin(a), .0192)); g.append(h); g.append(lathe('hr', [[.0052, 0], [.0052, .0009, .0003], [.0062, .0009, .0003], [.0062, 0]], br, 28, (.0335 * math.cos(a), .0335 * math.sin(a), .0190)))
    g.append(lathe('hub', [[0, .019], [.0175, .019], [.0165, .0215, .001], [0, .022]], m_plain('dialface', '#f1ead9', .4), 48)); g.append(tube('stop', [(.040, -.022, .0205), (.049, -.030, .0205)], .0014, br, 10)); dg = group(g, 'dial', tuple(base), (sl, 0, 0)); o.append(dg)
    for s in (-1, 1): o.append(box('crad', (.012, .05, .022), (s * .044, .042, .114), m, .004)); 
    hs = []; n = 60
    for i in range(n + 1):
        t = i / n; x = lerp(-.098, .098, t); z = .142 + .026 * math.sin(math.pi * t) ** .8; e = abs(t * 2 - 1); r = lerp(.0125, .016, e ** 3); hs.append([(x, .042 + r * 1.1 * math.cos(a), z + r * .85 * math.sin(a)) for a in np.linspace(0, TAU, 24, endpoint=False)])
    o.append(loft('handle', hs, m, 60))
    for s in (-1, 1): o.append(lathe('ear', [[0, -.034], [.022, -.034, .004], [.0285, -.026, .005], [.0275, -.012, .006], [.018, .006, .01], [.010, .014, .006], [0, .016]], m, 56, (s * .088, .042, .140), (0, s * -.10, 0)))
    cord = []; path = bez([(-.10, .05, .118), (-.20, .03, .0), (-.17, -.05, -.02), (-.09, .02, .012), (-.10, .10, .014)], 400)
    for i, p in enumerate(path): t = i / 400; a = t * TAU * 34; cord.append((p.x + .0048 * math.cos(a), p.y + .0048 * math.sin(a) * .8, max(.0055, p.z) + .0048 * math.sin(a)))
    o.append(tube('cord', cord, .0015, m, 7)); return group(o, 'telephone', loc, (0, 0, rot), scale)
def envelope(loc, rot=0., w=.165, h=.115, c='#efe7d8', back=True):
    p = m_linen(c, .8, 'paper' + c, .10); o = [box('env', (w, h, .0014), (0, 0, .0007), p, .0004, 1)]
    if back: 
        y0 = h / 2 - .0005; o.append(mesh('flap', [(-w / 2 + .001, y0, .0016), (w / 2 - .001, y0, .0016), (.006, -.008, .0019), (-.006, -.008, .0019), (0, .02, .0024)], [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)], m_linen('#e6dcca', .8, 'paperflap', .1), 0)); o.append(lathe('seal', [[0, .0018], [.0125, .0018], [.0138, .0030, .001], [.0125, .0044, .001], [.0095, .0040, .001], [0, .0040]], m_plain('wax', '#8d1236', .3, 0, Coat_Weight=.6, Coat_Roughness=.15, Subsurface_Weight=.1), 48, (0, -.004, 0), warp=lambda r, z, a: (r * (1 + .05 * math.sin(3 * a + 1) + .03 * math.sin(7 * a)), z)))
    return group(o, 'envelope', loc, (0, 0, rot))
def pen(loc, rot=0., c='#22403a'):
    m = m_plain('pen' + c, c, .2, 0, Coat_Weight=1., Coat_Roughness=.04); o = lathe('pen', [[0, 0], [.0032, .001, .001], [.0052, .02], [.0055, .066]], m, 32); b = lathe('pen2', [[.0055, .066], [.0059, .066, .0004], [.0059, .070, .0004], [.0051, .071], [.0046, .108], [.0032, .113]], m_brass(), 32); c2 = lathe('nib', [[.0032, .113], [.0026, .122], [.0004, .136], [0, .1362]], m_metal('polished', '#e6c78e', .13), 24); g = group([o, b, c2], 'pen', loc, (0, math.pi / 2, rot)); return g
def book(loc, size=(.22, .15, .025), c='#b9c4b4', rot=0.):
    x, y, z = size; m = m_linen(c, .55, 'cloth' + c, .3); o = [box('cov', (x, y, .0025), (0, 0, .00125), m, .0008, 2), box('cov', (x, y, .0025), (0, 0, z - .00125), m, .0008, 2), box('spine', (x, .003, z), (0, -y / 2 + .0015, z / 2), m, .0012, 2), box('pages', (x - .008, y - .008, z - .005), (0, .003, z / 2), m_plain('pages', '#efe6d4', .9), 0)]; return group(o, 'book', loc, (0, 0, rot))
