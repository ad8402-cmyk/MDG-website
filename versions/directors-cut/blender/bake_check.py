"""Proof pictures:  python bake_check.py <shot>[,shot] <w|t|wt> [--true] [--size 960] [--spp 24]
--at p = another moment of the shot (0..1). Cameras come from set/cams.json. Without --true the picture uses only what the page gets: surface colour times the two light maps. With --true it is a normal render."""
import sys, os, pickle, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
import sets
WORK = os.environ['DC_WORK']; SET = os.environ.get('DC_SET') or os.path.join(VERSION, 'set'); CAMS = os.path.join(VERSION, 'set', 'cams.json'); a = sys.argv[1:]; opt = lambda n, d: type(d)(a[a.index('--' + n) + 1]) if '--' + n in a else d
true = '--true' in a; size = opt('size', 960); spp = opt('spp', 24); threads = opt('threads', 3); suffix = opt('half', ''); quick = opt('at', -1.)
def maps(zone):
    """Everything of one zone as glowing surfaces."""
    J = json.load(open(os.path.join(SET, 'zones.json')))[zone]; T = {k: bpy.data.images.load(os.path.join(SET, f'{zone}-{k}{suffix}.webp')) for k in ('amb', 'sun') + (('lamp',) if 'lampScale' in J else ())}
    for i in T.values(): i.colorspace_settings.name = 'Non-Color'
    def mat_(name, pic=None, glow=.35):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new; e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); L(e.outputs[0], o.inputs[0]); u = N('ShaderNodeUVMap'); u.uv_map = 'light'
        def vm(op, x, y):
            n = N('ShaderNodeVectorMath'); n.operation = op
            for i, v in enumerate((x, y)):
                if hasattr(v, 'links'): L(v, n.inputs[i])
                else: n.inputs[i].default_value = (v, v, v) if not hasattr(v, '__len__') else v
            return n.outputs[0]
        def tx(k): n = N('ShaderNodeTexImage'); n.image = T[k]; L(u.outputs[0], n.inputs[0]); return n.outputs[0]
        q = tx('amb'); lum = vm('MULTIPLY', vm('MULTIPLY', q, q), J['scale']); lum = vm('ADD', lum, vm('MULTIPLY', tx('sun'), tuple(J['sun'])))
        if 'lamp' in T: q = tx('lamp'); lum = vm('ADD', lum, vm('MULTIPLY', vm('MULTIPLY', q, q), J['lampScale']))
        if pic: c = N('ShaderNodeTexImage'); c.image = pic; p = N('ShaderNodeUVMap'); p.uv_map = 'pic'; L(p.outputs[0], c.inputs[0]); c = c.outputs[0]; lum = vm('ADD', lum, glow)
        else: c = N('ShaderNodeAttribute'); c.attribute_name = 'Col'; c = c.outputs['Color']
        L(vm('MULTIPLY', c, lum), e.inputs[0]); return m
    base = mat_('lit-' + zone)
    for d in pickle.load(open(os.path.join(WORK, zone + '.pkl'), 'rb')):
        V, U, C, Q, F = [], [], [], [], []; k = 0
        for f in np.nonzero(d['keep'])[0]: r = slice(d['st'][f], d['st'][f] + d['ct'][f]); n = d['ct'][f]; V.append(d['P'][r]); U.append(d['uv'][r]); C.append(d['C'][r]); Q.append(d['U'][r]); F.append(tuple(range(k, k + n))); k += n
        if not V: continue
        V, U, C, Q = [np.concatenate(x) for x in (V, U, C, Q)]; m = base
        if d['kind'] == 'picture': old = bpy.data.materials[d['mat']]; img = next(n.image for n in old.node_tree.nodes if n.type == 'TEX_IMAGE'); mp = next((n for n in old.node_tree.nodes if n.type == 'MAPPING'), None); m = mat_('pic-' + d['name'], img); Q = Q * np.array(mp.inputs['Scale'].default_value)[:2] + np.array(mp.inputs['Location'].default_value)[:2] if mp else Q
        me = bpy.data.meshes.new(d['name']); me.from_pydata([tuple(v) for v in V], [], F); [me.uv_layers.new(name=n).data.foreach_set('uv', x.astype('f').ravel()) for n, x in (('light', U), ('pic', Q))]; me.attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f').ravel()); me.update()
        if d['kind'] in ('water', 'glow'): m = bpy.data.materials[d['mat']]
        add('map-' + d['name'], me, m)
def tracked(name, kind):
    """The page's own camera for this shot (set/cams.json), if it is there."""
    p = CAMS; m = re.match(r'([a-z]+)(\d?)$', name); n, i = m[1], int(m[2] or 1) - 1
    if not os.path.exists(p): return None
    s, q = dict(hero=('forecourt', .02), door=('forecourt', .6), court=('court', .2), gallery=('gallery', .1), arcade=('arcade', i * .2 + .1), founder=('founder', .4), water=('water', i * .25 + .12), dusk=('dusk', .4))[n]
    if quick >= 0: q = quick
    K = json.load(open(p))[s]['wide' if kind == 'w' else 'tall']; f = lambda k: [*k['pos'], *k['look'], k['fov'], *k['shift']]; j = max([a for a, k in enumerate(K) if k['p'] <= q] or [0]); A = K[j]; B = K[min(j + 1, len(K) - 1)]; t = 0. if B['p'] <= A['p'] else min(max((q - A['p']) / (B['p'] - A['p']), 0), 1); t = t * t * (3 - 2 * t); v = [x + (y - x) * t for x, y in zip(f(A), f(B))]; return v[:3], v[3:6], v[6], v[7:9]
def shot(name, kind, tag=''):
    S = sets.SHOTS[name]; W, H = (size, size * 9 // 16) if kind == 'w' else (size * 860 // 1920, size * 1864 // 1920); reset(); sets.PLAIN = True; [f() for f in S['build']]
    if true: Z = ZONES[S['zone']]; Z['sky'](); (Z.get('sun', sun) or (lambda: 0))(); [f() for f in S.get('extra', [])]
    else:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        [maps(z) for z in S['zones'] if os.path.exists(os.path.join(WORK, z + '.pkl'))]; ZONES[S['zone']]['sky']()
    pos, look, fov, sh = tracked(name, kind) or S[kind]; camera(pos, look, fov, W / H, sh); p = os.path.join(WORK, f'{name}-{kind}-{"true" if true else "maps"}{tag}.png'); t = time.time(); render(p, W, H, spp if true else 8, threads); print('DONE', p, round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    for n in a[0].split(','):
        for k in a[1]: shot(n, k)
