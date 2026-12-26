"""The home page film: one camera move through the room, for wide and tall screens.
    python film.py build <out>                      saves <out>/film.blend and <out>/track-*.json
    python film.py stills <wide|tall> <out> 0 .36 1      quick looks at a few moments
    python film.py render <wide|tall> <out> [threads]    every frame, skipping those already there"""
import sys, time, json
from room import *
import mathutils, quicken
from bpy_extras.object_utils import world_to_camera_view as wcv
SIZE = {'wide': (1408, 792, 132), 'tall': (648, 1260, 84)}
# time: position, look-at, lens (mm across the frame's width), f-stop, focus point
G, KITC = (-1.32, -.2, 1.1), (1.10, -.38, .80)
KEYS = {'wide': [
    (0.00, (.30, -5.20, 1.40), (-.08, 0, 1.22), 30, 13, (.8, -.3, 1.0)),
    (0.14, (.02, -4.35, 1.40), (-.28, 0, 1.20), 31, 5.6, (-.9, -.2, 1.1)),
    (0.29, (-.50, -2.95, 1.30), (-.55, 0, 1.17), 34, 4.0, G),
    (0.44, (.55, -2.50, 1.30), (.70, 0, 1.10), 35, 4.0, (1.1, -.3, .9)),
    (0.64, (1.42, -.98, 1.06), (1.20, -.30, .83), 44, 2.0, (1.33, -.37, .81)),
    (0.78, (.98, -.92, 1.05), (1.00, -.34, .84), 46, 2.0, (.985, -.40, .79)),
    (0.905, (1.14, -1.02, 1.32), (1.19, 0, 1.335), 36, 2.8, (1.2, -.004, 1.36)),
    (1.00, (1.20, -.74, 1.36), (1.20, 0, 1.36), 30, 4.0, (1.2, 1.5, 1.36))],
 'tall': [
    (0.00, (.10, -5.25, 1.36), (.22, 0, 1.42), 52, 18, (.8, -.3, 1.0)),
    (0.14, (-.35, -4.55, 1.38), (-.40, 0, 1.45), 50, 5.6, (-.9, -.2, 1.1)),
    (0.29, (-1.02, -3.25, 1.30), (-1.14, 0, 1.48), 55, 4.0, G),
    (0.44, (.86, -3.10, 1.36), (1.14, 0, 1.44), 56, 4.0, (1.1, -.3, .9)),
    (0.64, (1.40, -1.10, 1.16), (1.24, -.30, .93), 58, 2.0, (1.33, -.37, .81)),
    (0.78, (.94, -1.04, 1.14), (.98, -.34, .92), 60, 2.0, (.985, -.40, .79)),
    (0.905, (1.12, -1.30, 1.34), (1.18, 0, 1.335), 50, 2.8, (1.2, -.004, 1.36)),
    (1.00, (1.165, -.74, 1.36), (1.165, 0, 1.36), 86, 4.0, (1.165, 1.5, 1.36))]}
def at(kind, t):
    K = KEYS[kind]; X = [k[0] for k in K]; Y = np.array([[*k[1], *k[2], k[3], math.log2(k[4]), *k[5]] for k in K]); n = len(K); D = np.zeros_like(Y); h = np.diff(X); S = np.diff(Y, axis=0) / h[:, None]
    for i in range(1, n - 1):                               # monotone cubic: no overshoot, no bounce at the holds
        a, b = S[i - 1], S[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; D[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
        D[i] = D[i] * .6 + .4 * np.where(a * b > 0, D[i], (a * h[i] + b * h[i - 1]) / (h[i] + h[i - 1]) * .5)
    D[0] = S[0] * .8
    i = min(n - 2, max(0, int(np.searchsorted(X, t, 'right') - 1))); u = (t - X[i]) / h[i]; a, b, c, d = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u, -2 * u**3 + 3 * u**2, u**3 - u**2
    v = a * Y[i] + b * h[i] * D[i] + c * Y[i + 1] + d * h[i] * D[i + 1]; pos, tgt = v[:3], v[3:6]; f = v[8:11]; fwd = (Vector(tgt) - Vector(pos)).normalized(); return pos, tgt, v[6], 2 ** v[7], max(.2, (Vector(f) - Vector(pos)).dot(fwd))
VEIL = []
def veil_span(kind, t):
    e = smooth(.012, .23, t); return (-2.42, lerp(.26 if kind == 'wide' else .17, -2.0, e))
def pose(kind, t, cam, air=0.):
    p, a, l, f, d = at(kind, t); look(cam, p, a, l, f, d); cam.data.sensor_fit = 'HORIZONTAL'
    # the curtains: rebuilt each frame, breathing as the scroll moves
    for o in list(bpy.data.objects):
        if o.name.startswith(('sheer', 'drape')): m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    window_curtains(t * 2.2 + air, .055)
    if t < .30:
        x0, x1 = veil_span(kind, t); w = x1 - x0; curtain('drape', x0, x1, .01, 3.1, 15, lerp(.095, .062, clamp(w / 2.6)), MATS['drapecloth'], 1.1, .05, t * 3 + air, 420, 40, 'x', -4.22, 2.45 / max(.3, w), .035, t * 3 + .035 * math.sin(air * TAU) + .02 * (1 - math.cos(air * TAU)))
def build(out):
    fresh(); load_kit(); base(); dressing(); wall_mirror(MIRROR); stool((.62, -1.02, 0))
    g = gown('gown', m_satin('#f0ebe0', 'ivorysatin'), m_lace('#f2ece0'), over=m_sheer('#f7f3ea', .62, 'tulle', .5)); group(g + hanger(OAK(0)), 'gown', (-1.32, -.20, 1.88)); lathe('hook', [[0, 0], [.012, 0, .002], [.012, .004, .002], [.005, .006], [.005, .18], [0, .181]], m_brass(), 24, (-1.32, -.02, 1.975), (math.pi / 2, 0, 0))
    m_sheer('#f8f3e9', .22, 'drapecloth', .42, .05); m_sheer(); light()
    b = gown('maid', m_satin('#8d1236', rough=.38), hem=(.36, .22), depth=.12, length=1.5, seed=4, neck=.13); G = group(b + hanger(OAK(0)), 'maid', (1.32, -6.6 + .22, 1.90), (0, 0, math.pi)); [setattr(o, 'visible_shadow', False) for o in b]; new_camera(); quicken.run()
    for m in MATS.values(): m.use_fake_user = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'film.blend'))
def load(out):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(out, 'film.blend')); MATS.clear(); s = bpy.context.scene
    for m in bpy.data.materials: MATS[m.name] = m
    MATS['sheer'] = bpy.data.materials['sheer']; return s, s.camera
HOT = {'mirror': (1.2, -.01, 1.52), 'gown': (-1.32, -.42, 1.02), 'palette': (1.0, -.40, .80), 'card': (1.245, -.225, .86), 'camera': (.51, -.28, .855), 'telephone': (1.945, -.40, .86), 'brushes': (.865, -.215, .86), 'lipstick': (1.33, -.37, .83), 'stool': (.62, -1.02, .4), 'wall_gown': (-.30, 0, 1.45), 'wall_table': (.02, 0, 1.42), 'veil': (0, 0, 0)}
def track(out):
    s, cam = load(out)
    for kind, (w, h, n) in SIZE.items():
        s.render.resolution_x, s.render.resolution_y = w, h; F = []
        for i in range(n):
            t = i / (n - 1); p, a, l, f, d = at(kind, t); look(cam, p, a, l, f, d); cam.data.sensor_fit = 'HORIZONTAL'; bpy.context.view_layer.update()
            pr = lambda q: [round(v, 4) for v in (lambda c: (c.x, 1 - c.y, c.z))(wcv(s, cam, Vector(q)))]; x1 = veil_span(kind, t)[1]
            q = [pr((1.2 + sx * .498, -.010, 1.36 + sz * .328)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; vm = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=w, y=h) @ cam.matrix_world.inverted()
            F.append(dict(hot={k: pr(v) for k, v in HOT.items() if k != 'veil'}, veil=pr((x1, -4.22, 1.4)), quad=q, m=[round(v, 5) for r in (vm[0], vm[1], vm[3]) for v in r], focus=round(d, 3), f=round(f, 2), lens=round(l, 1)))
        json.dump(dict(size=[w, h], n=n, frames=F), open(os.path.join(out, f'track-{kind}.json'), 'w'))
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'build': build(sys.argv[2]); track(sys.argv[2])
    elif mode == 'track': track(sys.argv[2])
    else:                                                  # `breathe`: the opening frame again, 16 times, as the air moves the drape
        kind, out = sys.argv[2:4]; W, H, N = SIZE[kind]; s, cam = load(out); q = mode == 'stills'; br = mode == 'breathe'; k = float(os.environ.get('SCALE', .4)) if q else 1
        setup(int(W * k), int(H * k), int(os.environ.get('SPP', 9)), float(os.environ.get('EXP', .55)), True, int(sys.argv[4]) if not q and len(sys.argv) > 4 else int(os.environ.get('THREADS', 3))); s.cycles.diffuse_bounces = int(os.environ.get('DB', 1))
        os.makedirs(os.path.join(out, kind), exist_ok=True); todo = [float(v) for v in sys.argv[4:]] if q else [i / (N - 1) for i in sorted(range(N), key=lambda i: (i % 4 != 0, i))]
        if br: todo = range(1, 16)
        for t in todo:
            i = t if br else round(t * (N - 1)); fp = os.path.join(out, kind, f'still-{t:.2f}.png' if q else f'b{i:02d}.png' if br else f'{i:03d}.png')
            if not q and os.path.exists(fp): continue
            t0, c0 = time.time(), time.process_time(); pose(kind, 0 if br else t, cam, i / 16 if br else 0.); tmp = fp[:-4] + '.part.png'; s.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, fp); print(kind, i, 'wall', round(time.time() - t0, 1), 'cpu', round(time.process_time() - c0, 1), flush=True)
