"""Inner-page openings: the same room later in the day, each with the sun crossing it.
    python pages.py <scene|all> <wide|tall> <out> [steps]        scenes: rail glasses wall seat letter linen evening
SCALE and SPP work as in film.py. AT=0 with one step gives the first picture of a sequence, which is how the sharp openings are made:
    SCALE=1.5 AT=0 python pages.py rail,wall,glasses,focus,letter wide final      FORCE=1 renders steps that are already there"""
import sys, time, json
from room import *
import room
from bpy_extras.object_utils import world_to_camera_view as wcv
SIZE = {'wide': (1408, 792), 'tall': (576, 1120)}
Rz = lambda a: (0, 0, a)
def lift(objs, loc, rot=(0, 0, 0), s=1., n='g'): return group(objs, n, loc, rot, s)
def props(height=3.15): load_kit(); base(height=height); window_curtains(.3, .03)

def weft(loc, L=.52, n=420, seed=2):
    """A clip-in extension weft: a band of waved strands."""
    r = np.random.default_rng(seed); V, F, C = [], [], []; K = 26; w = .105
    for i in range(n):
        x0 = (r.random() - .5) * w * 2; y0 = (r.random() - .5) * .016; ph = x0 * 9 + r.random() * .5; l = L * (.82 + .18 * r.random()); wd = .0014 + .001 * r.random(); sh = .25 + .75 * r.random(); b = len(V)
        for k in range(K + 1):
            t = k / K; am = .017 * smooth(.1, .5, t); x = x0 * (1 + .12 * t - .35 * t ** 3) + am * math.sin(t * 13 + ph); y = y0 * (1 + 1.6 * t) + am * .9 * math.cos(t * 13 + ph); z = -l * t; nx = wd * (1 - .75 * t ** 3); V += [(x - nx, y, z), (x + nx, y + .0004, z)]; C += [sh * (1 - .25 * t)] * 2
        F += [(b + 2 * k, b + 2 * k + 1, b + 2 * k + 3, b + 2 * k + 2) for k in range(K)]
    def f(nm): t = Tree(nm); a = t.n('VertexColor'); a.layer_name = 'Color'; return t.done(t.bsdf(t.mix(a.outputs[0], '#6b4528', '#d9b07c'), .34, Specular_IOR_Level=.6, Sheen_Weight=.2))
    o = [mesh('weft', V, F, mat('weftm', f), 0, cols=C)]; o.append(box('band', (w * 2 + .01, .020, .016), (0, 0, .004), m_satin('#c9a67c'), .004)); 
    for s in (-1, 0, 1): o.append(box('clip', (.028, .008, .012), (s * .07, -.013, .006), m_metal('chrome', '#cfccc4', .26), .002))
    return o
def rail_scene(kind='wide'):
    props(5.8 if kind == 'tall' else 3.15); br = m_brass(); y = -.62; z = 1.76; x0, x1 = -1.84, 1.20
    rod((x0 - .06, y, z), (x1 + .06, y, z), .0125, br)
    for x in (x0, x1):
        tube('up', [(x, y, .03), (x, y, z)], .0125, br, 20); tube('foot', bez([(x, y - .28, .016), (x, y - .1, .016), (x, y + .1, .016), (x, y + .28, .016)], 8), .0125, br, 20)
    H = z - .10; iv = m_satin('#f0ebe0', 'ivorysatin')
    lift(gown('g1', iv, m_lace('#f2ece0'), over=m_sheer('#f7f3ea', .62, 'tulle', .5), hem=(.36, .25), length=1.58) + hanger(OAK(0)), (-1.40, y, H), Rz(-.35))
    lift(gown('g2', m_satin('#8d1236'), hem=(.24, .19), depth=.13, seed=5, length=1.60, neck=.16, folds=(7, 11, 19)) + hanger(OAK(0)), (-.70, y, H), Rz(-.5))
    lift(gown('g3', m_sequin('#2f4a3f', '#c9d6bd'), hem=(.165, .125), waist=(.134, .078), depth=.05, seed=8, length=1.62, neck=.03, flare=.8, folds=(5, 9, 13)) + hanger(OAK(0)), (-.12, y, H), Rz(-.45))
    lift(weft(None) + [tube('h', bez([(-.10, 0, .012), (-.05, 0, .05), (0, 0, .06), (.05, 0, .05), (.10, 0, .012)], 20), .004, OAK(0), 12), tube('hk', [(0, 0, .055), (0, 0, .085)] + [(.018 * math.cos(a), 0, .100 + .018 * math.sin(a)) for a in np.linspace(-1.5, 2.9, 14)], .0016, br, 8)], (.38, y, z - .115), Rz(-.15))
    st = m_plain('strap', '#8d1236', .62); cx, cz = .82, 1.12; camera((cx, y - .01, cz), -.18, scale=1.25)
    for s in (-1, 1): ribbon([(cx + s * .088, y - .01, cz + .078)] + bez([(cx + s * .092, y - .01, cz + .10), (cx + s * .075, y, 1.45), (cx + s * .03, y + .004, 1.62), (cx + s * .010, y, z + .010)], 20) + [(cx, y + .002, z + .0155)], .013, st, up=(1, 0, 0) if False else (0, 1, 0))
    stool((1.72, -.50, 0), rot=.3)
    return dict(az=(27, 45), el=(17.5, 23), wide=((.26, -4.85, 1.24), (.24, 0, 1.08), 34, 8), tall=((-.36, -5.9, 1.30), (-.34, 0, 1.42), 60, 8), hot={'bridal': (-1.40, y - .2, .95), 'formals': (-.70, y - .2, .95), 'editorial': (-.12, y - .15, .95), 'hairstyling': (.38, y, 1.2), 'photography': (.82, y, 1.1)})
def pencil(loc, rot, c, L=.17):
    h = lathe('pb', [[0, 0], [.0036, 0, .0005], [.0036, L - .02]], m_plain('pencil' + c, c, .35, 0, Coat_Weight=.6), 6, angle=20); t = lathe('pt', [[.0036, L - .02], [.0010, L - .003]], m_plain('pw', '#d9b88a', .7), 12); d = lathe('pl', [[.0010, L - .003], [0, L]], m_plain('lead' + c, c, .6), 10); return group([h, t, d], 'pencil', loc, rot)
def fan(P, items, T=.018):
    for i, (a, tl, f) in enumerate(items):
        tl *= 1.8
        b = Vector(P) + Vector((-math.cos(a) * T, -math.sin(a) * T, .013)); f(b, Vector((math.cos(a) * math.sin(tl), math.sin(a) * math.sin(tl), math.cos(tl))).to_track_quat('Z', 'Y').to_euler())
def glasses_scene():
    props(); tx, ty = 0, -.30; table((tx, ty, 0), w=2.3); r = runner(w=1.96, drop=.20); r.location = (tx, ty, 0); Z = TZ + .0014; hs = m_plain('handleivory', '#e9e1d0', .3, 0, Coat_Weight=1., Coat_Roughness=.05); hg = m_plain('handlegum', '#5d7767', .3, 0, Coat_Weight=1., Coat_Roughness=.05); hr = m_plain('handlerasp', '#8d1236', .3, 0, Coat_Weight=1., Coat_Roughness=.05)
    xs = (-.72, -.24, .24, .72); K = lambda s, h=None, z=.1: (lambda b, r: brush(b, r, z, h, sx=s)); S = lambda i, h=None, L=.17: (lambda b, r: slim_brush(b, r, L + .008 * (i % 3), ('#6b4636', '#d8b08c', '#3b2a22')[i % 3], h, w=.005 + .0012 * (i % 3)))
    P = lambda i, x=0, y=.02: (tx + xs[i] + x, ty + y, Z)
    tumbler(P(0), .043, .105); fan(P(0), ((.2, .16, K(1.)), (1.3, .20, S(0)), (2.2, .15, K(.86)), (3.2, .22, S(1, hs)), (4.0, .16, K(.72)), (5.1, .20, K(.8, hs)), (5.8, .10, S(2)), (2.8, .06, K(.9))), .020); palette(P(0, .135, -.07), .25, 1.9); lipstick(P(0, -.115, -.09), .4)
    tumbler(P(1), .038, .10); fan(P(1), ((.5, .16, K(.9, hs)), (1.9, .18, S(1, hs)), (3.0, .14, K(.7, hs)), (4.3, .20, S(0)), (5.4, .18, S(2, hs))))
    for i, (c, h) in enumerate((('#f0cfae', .070), ('#dcae84', .066), ('#b97f55', .070), ('#7d4d31', .064))): bottle(P(1, .085 + i * .040, -.05 + .012 * (i % 2)), c, rot=.1 * (i - 1.5), h=h)
    tumbler(P(2), .038, .10); fan(P(2), ((.3, .19, lambda b, r: pencil(b, r, '#22302a')), (1.5, .17, lambda b, r: pencil(b, r, '#8d1236', .155)), (2.6, .22, S(0, hg)), (3.7, .15, K(.8, hg)), (4.7, .21, lambda b, r: pencil(b, r, '#c98a3a', .165)), (5.6, .14, lambda b, r: pencil(b, r, '#93a48f', .16))))
    book(P(2, .135, -.075), (.15, .105, .012), '#e4d9c4', .22); q = P(2, .135, -.075); pencil((q[0] - .06, q[1] - .02, Z + .0165), (0, math.pi / 2, .35), '#22302a', .15)
    tumbler(P(3), .036, .095); fan(P(3), ((.6, .17, K(.8)), (2.4, .19, S(1)), (4.4, .17, S(0, hr))))
    clock(P(3, .135, -.03), -.18); hairpins(P(3, -.085, -.12), 3); powder_puff(P(3, .02, -.13), .2)
    flowers((-1.02, ty + .06, .76), .95, seed=6)
    return dict(az=(24, 46), el=(15, 24), wide=((.02, -1.96, 1.13), (0, 0, 1.055), 32.5, 5.6), tall=None, tallpairs=1, tallcam=((-.44, -1.75, 1.12), (-.44, 0, 1.12), 54, 5.6), hot={n: (tx + xs[i] + .03, ty - .02, Z + .11) for i, n in enumerate(('marike', 'alyssa', 'darlene', 'emma'))})
def clock(loc, rot=0.):
    br = m_brass(); r = .044; o = [lathe('case', [[0, -.021], [r - .004, -.021, .004], [r, -.014, .004], [r + .001, .012, .002], [r - .003, .0165, .002], [r - .005, .012]], br, 72, (0, 0, .062), (math.pi / 2, 0, 0)), lathe('dialc', [[0, .0115], [r - .004, .0115], [r - .004, .012]], m_plain('dialface', '#f1ead9', .4), 64, (0, 0, .062), (math.pi / 2, 0, 0))]; ink = m_plain('ink', '#22302a', .6)
    for k in range(12): a = k * TAU / 12; o.append(box('tk', (.0014, .0006, .006 if k % 3 else .009), (math.sin(a) * (r - .0105), -.0123, .062 + math.cos(a) * (r - .0105)), ink, 0, 1, (0, a, 0)))
    for a, L, w in ((3 / 12 * TAU, .020, .0024), (0., .030, .0016)): o.append(box('hand', (w, .0006, L), (math.sin(a) * L * .42, -.0130 - w * .1, .062 + math.cos(a) * L * .42), ink, 0, 1, (0, a, 0)))
    o.append(lathe('pin', [[0, .0125], [.0024, .0125], [.0024, .0142, .0004], [0, .0145]], br, 20, (0, 0, .062), (math.pi / 2, 0, 0)))
    for s in (-1, 1):
        o.append(tube('foot', [(s * .022, 0, .026), (s * .032, 0, 0)], lambda t: lerp(.0036, .0026, t), br, 14)); o.append(lathe('bell', [[0, .012], [.010, .010, .004], [.0185, .001, .003], [.0185, -.001], [0, 0]], br, 44, (s * .026, 0, .105), (0, s * .52, 0)))
    o.append(tube('handle', bez([(-.018, 0, .118), (-.014, 0, .140), (.014, 0, .140), (.018, 0, .118)], 16), .0018, br, 10)); return group(o, 'clock', loc, (0, 0, rot))
FR = {'wide': [('bridal', -1.42, 1.40, .62, .86), ('bridal-party', -.66, 1.62, .70, .50), ('formal-event', -.66, 1.03, .52, .52), ('editorial', .06, 1.42, .52, .76), ('hair', .64, 1.28, .46, .62)],
      'tall': [('bridal', -.36, 1.66, .60, .80), ('bridal-party', .34, 1.84, .56, .42), ('formal-event', .34, 1.33, .44, .50), ('editorial', -.40, .90, .48, .60), ('hair', .24, .80, .44, .44)]}
def wall_scene(kind):
    props(); paper = m_plain('printpaper', '#f4f1ea', .7); mats = [m_brass(), OAK(0), m_brass(), OAK(2), m_brass()]; hot = {}
    for i, (n, x, z, w, h) in enumerate(FR[kind]):
        lip = .012; m = mats[i]; o = []
        for sx in (-1, 1): o.append(box('fv', (lip, .026, h + lip * 2), (x + sx * (w / 2 + lip / 2), -.013, z), m, .002))
        for sz in (-1, 1): o.append(box('fh', (w, .026, lip), (x, -.013, z + sz * (h / 2 + lip / 2)), m, .002))
        grid('print', 1, 1, lambda u, v: (x + (u - .5) * w, -.008, z + (v - .5) * h), paper); hot[n] = (x, -.008, z); hot[n + '_a'] = (x - w / 2, -.008, z + h / 2); hot[n + '_b'] = (x + w / 2, -.008, z - h / 2)
    return dict(az=(24, 40), el=(16, 23), wide=((-.60, -6.3, 1.50), (-.60, 0, 1.50), 62, 16), tall=((0, -6.3, 1.40), (0, 0, 1.40), 142, 16), hot=hot, nodof=1)
def seat_scene():
    props(); c = WINDOWS[1][0]; lin = m_linen(); W = OAK(1); x = WX
    for k in ('sheer',): pass
    box('bench', (.50, 2.3, .032), (x + .27, c, .445), W, .006, 3); box('benchf', (.03, 2.24, .41), (x + .47, c, .215), WHITE(), .004)
    for i in range(3): box('bp', (.012, .66, .29), (x + .489, c + (i - 1) * .74, .215), WHITE(), .005)
    def cushion(n, w, d, h, m, loc, rot, k=3.):
        def f(u, v):
            a, b = u * TAU, (v - .5) * math.pi; e = .30; sg = lambda q, p: math.copysign(abs(q) ** p, q); cx, cy, cz = sg(math.cos(b), .75) * sg(math.cos(a), e), sg(math.cos(b), .75) * sg(math.sin(a), e), math.sin(b)
            pinch = 1 - .10 * (abs(math.cos(a)) * abs(math.sin(a)) * 2) ** 4 * 0; edge = max(abs(cx), abs(cy)); return cx * w / 2 * pinch, cy * d / 2 * pinch, cz * h / 2 * (1 - .55 * edge ** 6) + .004 * math.sin(cx * 9 + cy * 5) * (1 - abs(cz))
        return grid(n, 96, 48, f, m, wrap=True, uv=lambda u, v: (u * w * 2, v * d), loc=loc, rot=rot)
    box('mattress', (.46, 2.24, .095), (x + .262, c, .508), lin, .036, 8); vel = m_velvet('#8d1236', '#e8a3b4'); gum = m_linen('#a9b8a4', 1., 'linengum')
    cushion('c1', .46, .46, .17, gum, (x + .16, c + .80, .765), (0, -1.20, .15)); cushion('c2', .40, .40, .16, vel, (x + .30, c + .62, .725), (0, -1.05, .22))
    cz = .557; camera((x + .335, c - .16, cz), math.pi / 2 + .42, scale=1.35)
    ribbon(bez([(x + .30, c - .05, cz + .085), (x + .22, c + .08, cz + .075), (x + .24, c + .26, cz - .01), (x + .36, c + .34, cz + .002), (x + .455, c + .16, cz + .003), (x + .44, c - .02, cz + .003), (x + .40, c - .03, cz + .03)], 60), .013, m_plain('strap', '#8d1236', .62), up=(0, 0, 1))
    book((x + .22, c - .58, cz - .004), (.24, .18, .03), '#e4d9c4', .3 + math.pi / 2); book((x + .22, c - .58, cz + .026), (.21, .155, .022), '#a9b8a4', .1 + math.pi / 2)
    e = eucalypt(m_gum(), m_stem(), [(0, 0, 0), (.02, .12, .015), (0, .24, .02), (.05, .36, .01)], 12, .022, 3); lift(e, (x + .30, c - .74, cz + .056), Rz(-.4))
    return dict(az=(-6, 16), el=(24, 15), wide=((.78, c + .22, 1.08), (WX, c - .02, .98), 39, 4), tall=((.95, c + .10, 1.10), (WX, c - .04, 1.16), 60, 4), hot={'camera': (x + .33, c - .16, cz + .06)}, focus=(x + .33, c - .16, cz + .04))
def focus_scene():
    """The window seat again, with a wide open lens: it opens sharp on the camera, and the focus drifts off as you scroll on to the photographs."""
    d = seat_scene(); d.update(az=(4, 8), el=(20, 18), rack=(.62, 1.0)); return d
def letter_scene():
    props(); tx, ty = 0, -.30; table((tx, ty, 0)); r = runner(w=.92); r.location = (tx - .30, ty, 0); Z = TZ + .0014
    telephone((.52, ty + .03, .76), -.32, scale=1.0); envelope((-.34, ty - .10, Z), .16); envelope((-.375, ty - .055, Z + .0045), -.10, c='#d5dccd'); envelope((-.32, ty - .085, Z + .009), .22, .16, .11); pen((-.17, ty - .185, Z + .0058), .30)
    e = eucalypt(m_gum(), m_stem(), [(0, 0, 0), (.10, .02, .012), (.2, -.01, .016), (.30, .03, .01)], 11, .02, 5); lift(e, (-.70, ty - .02, Z + .006), Rz(-.12)); lipstick((-.06, ty + .035, Z), .5)
    flowers((-.72 + .02, ty + .10, .76), 1.0, seed=9); return dict(az=(22, 34), el=(17, 8.5), warm=(1., .78, .52), wide=((.02, -2.12, 1.40), (-.02, 0, 1.07), 35, 5), tall=((.0, -2.45, 1.40), (.02, 0, 1.14), 47, 5), hot={'telephone': (.52, ty - .05, .87), 'letter': (-.32, ty - .1, Z)}, focus=(.1, ty - .05, .8))
def linen_scene(kind):
    """Top-down linen for the price cards; the light rakes across it."""
    load_kit(); L = m_linen('#ddd5c6'); n = np.random.default_rng(3); p = n.random((16, 4))
    def f(u, v):
        x, y = (u - .5) * 1.7, (v - .5) * 1.7; h = sum(.0028 * math.exp(-((x * math.cos(k[0] * 3.14) + y * math.sin(k[0] * 3.14) + (k[1] - .5) * 1.7) / (.02 + .05 * k[2])) ** 2) * (.4 + math.sin((x - y) * 5 + k[3] * 6) ** 2) for k in p)
        for c in (-.42, 0, .42): h += .0022 * math.exp(-((x - c) / .004) ** 2) + .0022 * math.exp(-((y - c * 1.05) / .004) ** 2)
        return x, y, h
    g = grid('cloth', 420, 420, f, L, uv=lambda u, v: (u * 1.7, v * 1.7)); z = .004
    if kind == 'tall':
        e = eucalypt(m_gum(), m_stem(), [(0, 0, 0), (.10, .03, .015), (.22, .02, .02), (.34, .07, .012)], 13, .022, 5); lift(e, (.335, .405, z), Rz(3.0)); palette((.19, -.01, z), -.35, 2.6, w=.13); lipstick((-.02, -.005, z + .010), .5).rotation_euler = (math.pi / 2, 0, -.7); compact((-.20, -.02, z), .5, 2.7, .085); hairpins((.26, -.50, z), 4); brush((-.32, -.52, z + .012), (math.pi / 2 - .02, 0, -.9), .1); powder_puff((.03, -.56, z), .4)
        return dict(az=(28, 44), el=(28, 38), top=1, hot={})
    e = eucalypt(m_gum(), m_stem(), [(0, 0, 0), (.10, .03, .015), (.22, .02, .02), (.34, .07, .012)], 13, .024, 5); lift(e, (-.385, .20, z), Rz(.5)); palette((.46, .19, z), -.35, 2.6); compact((-.47, -.14, z), .5, 2.7); lipstick((.40, -.02, z + .010), .5).rotation_euler = (math.pi / 2, 0, .9); brush((.60, -.335, z + .012), (math.pi / 2 - .02, 0, .42), .1); slim_brush((.52, -.34, z + .006), (math.pi / 2, 0, .30)); hairpins((-.40, .10, z), 4); powder_puff((-.50, -.27, z), .4); perfume((.60, .02, z), .3)
    return dict(az=(28, 44), el=(28, 38), top=1, hot={})
def velvet_scene():
    props(); curtain('vel', -1.7, 1.7, .2, 2.7, 9, .13, m_velvet('#8d1236', '#e8a3b4'), .6, 0, 0, 700, 60, 'x', -.35, 3.4)
    return dict(az=(24, 34), el=(13, 15), wide=((0, -2.5, 1.35), (0, 0, 1.35), 40, 11), tall=((-.2, -2.6, 1.3), (-.2, 0, 1.3), 62, 11), hot={})
def items_scene(): d = rail_scene(); d['items'] = {'bridal': (-1.40, 1.18, 1.35), 'formals': (-.70, 1.16, 1.35), 'editorial': (-.12, 1.16, 1.35), 'hairstyling': (.38, 1.44, .82), 'photography': (.82, 1.36, .95)}; return d
SCENES = dict(velvet=velvet_scene, items=items_scene, rail=rail_scene, glasses=glasses_scene, wall=wall_scene, seat=seat_scene, focus=focus_scene, letter=letter_scene, linen=linen_scene)
def run(name, kind, out, steps):
    W, H = SIZE[kind]; k = float(os.environ.get('SCALE', 1)); fresh(); c = SCENES[name](kind) if name in ('wall', 'linen', 'rail') else SCENES[name](); light(); cam = new_camera()
    if c.get('warm'): room.SUN.data.color = c['warm']
    s = setup(int(W * k), int(H * k), int(os.environ.get('SPP', 12)), float(os.environ.get('EXP', .55)), True, int(os.environ.get('THREADS', 3))); s.cycles.diffuse_bounces = 1; cam.data.sensor_fit = 'HORIZONTAL'; views = [('', c.get(kind))] if c.get(kind) else []
    if name == 'glasses' and kind == 'tall': p, a, l, f = c['tallcam']; views = [('', (p, a, l, f)), ('b', ((p[0] + .96, *p[1:]), (a[0] + .96, *a[1:]), l, f))]
    if name == 'linen': views = [('', ((0, 0, 1.62 if kind == 'wide' else 1.9), (0, .0001, 0), 46 if kind == 'wide' else 110, 11))]
    if name == 'items':
        W, H = 720, 960; s.render.resolution_x, s.render.resolution_y = int(W * k), int(H * k); views = [('-' + q, ((x - .10, -3.2, z + .05), (x, -.62, z), 36 * 2.6 / (h * .75), 5.6)) for q, (x, z, h) in c['items'].items()]
    for suf, (p, a, l, f) in views:
        look(cam, p, a, l, None if c.get('nodof') else f); cam.data.sensor_fit = 'HORIZONTAL'
        if c.get('focus') and not c.get('nodof'): cam.data.dof.focus_distance = (Vector(c['focus']) - Vector(p)).dot((Vector(a) - Vector(p)).normalized())
        if name == 'linen': cam.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update(); hot = {q: [round(v, 4) for v in (lambda r: (r.x, 1 - r.y))(wcv(s, cam, Vector(v)))] for q, v in c['hot'].items()}; json.dump(hot, open(os.path.join(out, f'hot-{name}-{kind}{suf}.json'), 'w'))
        for i in range(steps):
            t = i / max(1, steps - 1) if steps > 1 else .62 if name == 'items' else float(os.environ.get('AT', .4)); fp = os.path.join(out, f'{name}-{kind}{suf}-{i:02d}.png' if steps > 1 else f'{name}-{kind}{suf}.png')
            if steps > 1 and os.path.exists(fp) and 'FORCE' not in os.environ: continue
            aim(lerp(*c['az'], t), lerp(*c['el'], t));
            if c.get('rack'): near = (Vector(c['focus']) - Vector(p)).dot((Vector(a) - Vector(p)).normalized()); e = t * t * (3 - 2 * t); cam.data.dof.focus_distance = 1 / lerp(1 / near, 1 / c['rack'][0], e); cam.data.dof.aperture_fstop = c['rack'][1]
            t0, c0 = time.time(), time.process_time(); s.render.filepath = fp[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, fp); print(name, kind + suf, i, 'wall', round(time.time() - t0, 1), 'cpu', round(time.process_time() - c0, 1), flush=True)
if __name__ == '__main__':
    names = list(SCENES) if sys.argv[1] == 'all' else sys.argv[1].split(','); os.makedirs(sys.argv[3], exist_ok=True)
    for n in names: run(n, sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
