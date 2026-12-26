"""Second half of objects_bake.py (plain Python with Pillow): pictures to WebP, geometry through the packer, numbers into set/objects.json.
python objects_pack.py <work folder> <set folder>          GT = folder with @gltf-transform and meshoptimizer (see objects_pack.mjs)"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image
work, out = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(work, 'objects.npz')); info = json.load(open(os.path.join(work, 'objects.json')))
# kind: what it is, base colour (COLOR_0 of the glb holds the same, multiplied by objects-col), metal, roughness, strength at normal view (F0), what it should mirror and how strongly
LOOK = dict(
    pearl=('large pearls', '#ecdcd1', 0, .20, .05, 'soft window of sky from the left, long lens highlight; a breath of rose to green towards the rim', .35), gold=('polished gold', '#e8c4a0', 1, .17, 1, 'sky above, pale floor below, dark line at the horizon', 1),
    lacquer=('ivory lacquer (brush handle: petal)', '#f6ece2', 0, .09, .05, 'crisp sky and sun line on every flute', 1), bullet=('lipstick', '#9e585b', 0, .30, .045, 'broad soft highlight, no sharp mirror', .5), matte=('plinth and silk knots', '#efd6cd', 0, .90, .02, 'nothing', 0),
    powder=('pressed blush', 'objects-col', 0, .95, .02, 'nothing', 0), mirror=('mirror of the compact', '#eef3f5', 1, .0, 1, 'the live sky, sharp', 1), shell=('blonde tortoiseshell acetate', 'objects-col', 0, .12, .05, 'crisp sky, warm glow through the honey parts', .9),
    silver=('satin chrome', '#e4dcd2', 1, .28, 1, 'sky and floor, slightly soft', 1), satin=('ivory enamel', '#efe2d8', 0, .35, .04, 'soft sky', .6), leather=('camera leather', 'objects-col', 0, .50, .04, 'a dull sheen only', .35),
    glass=('coated lenses', '#1d1a22', 0, .02, .06, 'sky at the top edge; coating: violet to amber in a thin ring, dark in the middle', 1), hair=('bristles', 'objects-col', 0, .75, .03, 'a silky band across the strands, light tips', .2))
half = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3)); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); lin = lambda h: [round(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92, 5) for i in (1, 3, 5)]
def save(a, name, q):
    """Counted from the bottom row up like the coordinates; stored from the top row down."""
    a = a[::-1]; rng = np.random.default_rng(1); v = np.clip(a * 255 + (rng.random(a.shape[:2] + (1,)) - .5) * .6, 0, 255).round().astype('u1'); im = Image.fromarray(v if v.shape[2] == 3 else np.repeat(v, 3, 2)); t = os.path.join(out, '.' + name); im.save(t, 'WEBP', quality=q, method=6); os.replace(t, os.path.join(out, name)); return os.path.getsize(os.path.join(out, name))
b = {}; on = Z['ids'] > 0; amb = Z['amb'].astype('f8'); s = float(np.quantile(amb[on].max(1), .9985)) * 1.02; info['scale'] = round(s, 6); QA, QS, QC = [int(v) for v in os.environ.get('Q', '76,75,75').split(',')]
sun = Z['sun'][..., None].astype('f8'); col = Z['col'].astype('f8')
for t, f in (('', lambda a: a), ('-s', half)): b['amb' + t] = save(np.sqrt(np.clip(f(amb) / s, 0, 1)), f'objects-amb{t}.webp', QA); b['sun' + t] = save(f(sun), f'objects-sun{t}.webp', QS); b['col' + t] = save(srgb(np.clip(f(col), 0, 1)), f'objects-col{t}.webp', QC)
t = os.path.join(out, '.objects.glb'); gt = os.environ.get('GT') or sys.exit('Set GT to a folder that holds @gltf-transform/core, extensions, functions and meshoptimizer.'); r = subprocess.run(['node', os.path.join(here, 'objects_pack.mjs'), os.path.join(work, 'objects.glb'), t], env={**os.environ, 'GT': gt}, capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
os.replace(t, os.path.join(out, 'objects.glb')); b['glb'] = os.path.getsize(os.path.join(out, 'objects.glb')); info['col'] = True; info['bytes'] = b
info['kinds'] = {k: dict(what=w, base='from objects-col.webp' if c == 'objects-col' else c, linear=lin(dict(leather='#ffffff').get(k, '#ffffff')) if c == 'objects-col' else lin(c), metal=m, rough=r_, f0=f, mirrors=t_, strength=s_) for k, (w, c, m, r_, f, t_, s_) in LOOK.items()}
p = os.path.join(out, 'objects.json'); open(p + '.tmp', 'w').write('{\n' + ',\n'.join(f'"{q}": ' + ('{\n  ' + ',\n  '.join(f'"{x}": ' + json.dumps(y) for x, y in v.items()) + '\n}' if q == 'kinds' else json.dumps(v)) for q, v in info.items()) + '\n}\n'); os.replace(p + '.tmp', p)
print('objects scale', info['scale'], 'bytes', b, 'all files kB', round((sum(b.values()) + os.path.getsize(p)) / 1024))
