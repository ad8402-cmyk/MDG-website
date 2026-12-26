"""Bakes the costliest procedural surfaces (plaster, boards, timber, linen) to images once, so each
film frame spends its time on light instead of noise functions."""
from objects import *
import parts
TMP = os.environ.get('ROOM_TMP', '/tmp/room-textures')
def _plane(size, vertical=False):
    w, h = size; V = [(x * w, 0 if vertical else y * h, y * h if vertical else 0) for y in (0, 1) for x in (0, 1)]
    o = mesh('tile', V, [(0, 1, 3, 2)], None, 0, uv=[(x * w, y * h) for y in (0, 1) for x in (0, 1)]); b = o.data.uv_layers.new(name='Bake')
    b.data.foreach_set('uv', np.array([(0, 0), (1, 0), (1, 1), (0, 1)], 'f').ravel()); o.data.uv_layers['UVMap'].active_render = True; o.data.uv_layers.active = b; return o
def bake(o, m, name, res, kind, spp=2):
    fp = os.path.join(TMP, f'{name}-{kind.lower()}.png'); im = bpy.data.images.new(f'{name}-{kind}', *res, alpha=False); im.colorspace_settings.name = 'sRGB' if kind == 'DIFFUSE' else 'Non-Color'
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = False; t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; t.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    k = dict(pass_filter={'COLOR'}) if kind == 'DIFFUSE' else {}; bpy.ops.object.bake(type=kind, margin=2, **k); t.nodes.remove(n); im.filepath_raw = fp; im.file_format = 'PNG'; im.save(); im.pack(); return im
def seamless(im, k=.12):
    w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    for ax, n in ((1, w), (0, h)):
        q = int(n * k); r = np.linspace(0, 1, q); r = r * r * (3 - 2 * r); r = r[None, :, None] if ax else r[:, None, None]; A = np.take(a, range(q), ax); Z = np.take(a, range(n - q, n), ax); 
        body = np.take(a, range(q, n), ax); m = Z * (1 - r) + A * r; idx = [slice(None)] * 3; idx[ax] = slice(n - 2 * q, n - q); body[tuple(idx)] = m; a = body
    h, w = a.shape[:2]; j = bpy.data.images.new(im.name + 't', w, h, alpha=False); j.colorspace_settings.name = im.colorspace_settings.name; j.pixels.foreach_set(a.ravel()); j.filepath_raw = os.path.join(TMP, im.name + 't.png'); j.file_format = 'PNG'; j.save(); j.pack(); return j
def rewire(m, colour=None, normal=None, vec=None, scale=(1, 1, 1), box=False, rough=None, nstr=1.):
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); L = t.links
    c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale; L.new(c.outputs[vec or 'UV'], mp.inputs[0])
    for i in ('Normal',) + (('Roughness',) if rough is not None else ()):
        for l in list(b.inputs[i].links): L.remove(l)
    if rough is not None: b.inputs['Roughness'].default_value = rough
    if colour:
        n = t.nodes.new('ShaderNodeTexImage'); n.image = colour; L.new(mp.outputs[0], n.inputs[0]); L.new(n.outputs[0], b.inputs['Base Color'])
        if box: n.projection = 'BOX'; n.projection_blend = .15
    if normal: n = t.nodes.new('ShaderNodeTexImage'); n.image = normal; L.new(mp.outputs[0], n.inputs[0]); q = t.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nstr; L.new(n.outputs[0], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal'])
def run():
    os.makedirs(TMP, exist_ok=True); D = bpy.data; hid = [o for o in D.objects if not o.hide_render]
    for o in hid: o.hide_render = True
    ob = D.objects; pl = MATS['plaster#eee7da']; fl = MATS['floor']
    def whole(name, m, res):
        o = ob[name]; o.hide_render = False; c, n = bake(o, m, name, res, 'DIFFUSE'), bake(o, m, name, res, 'NORMAL', 4); o.hide_render = True; return c, n
    wc, wn = whole('wall_back', pl, (2600, 1430)); fc, fn = whole('floor', fl, (2400, 2700))
    w2 = pl.copy(); w2.name = 'plaster_wall'; ob['wall_back'].data.materials[0] = w2; rewire(w2, wc, wn); rewire(pl, wc, None, 'Object', (.17, .17, .3), True); rewire(fl, fc, fn, rough=.33)
    for k, m in list(MATS.items()):
        if k.startswith('oak'):
            ax = 2 if k == 'oak2' else 1 if k == 'oak1' else 0; vert = ax == 2; size = (.45, 1.6) if vert else (1.6, .45) if ax == 0 else (.45, 1.6); p = _plane(size, vert); p.data.materials.append(m); res = tuple(int(v * 900) for v in size); im = seamless(bake(p, m, k, res, 'DIFFUSE')); D.objects.remove(p); rewire(m, im, None, 'Object', (1 / size[0], 1 / size[1] if not vert else 1, 1 / size[1]) if vert else (1 / size[0], 1 / size[1], 1 / size[1]), True, .36)
        elif k.startswith('linen') or k in ('cardstock', 'paperflap') or k.startswith('paper') or k.startswith('cloth'):
            if k.startswith('linen'): p = _plane((.42, .42)); p.data.materials.append(m); im, nm = seamless(bake(p, m, k.replace('#', ''), (1200, 1200), 'DIFFUSE')), seamless(bake(p, m, k.replace('#', ''), (1200, 1200), 'NORMAL', 3)); D.objects.remove(p); q = 1 / (.42 * .88); rewire(m, im, nm, 'UV', (q, q, 1))
            else: rewire(m)
        elif k.startswith('paint'): rewire(m)
        elif k in ('brass', 'polished', 'chrome'): rewire(m, rough={'brass': .23, 'polished': .13, 'chrome': .25}[k])
    for o in hid: o.hide_render = False
