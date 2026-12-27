"""Second half of the bake (plain Python with Pillow): pictures to WebP, geometry through the packer, numbers into zones.json.
python bake_pack.py <zone> <work folder> <set folder>"""
import sys, os, json, subprocess, fcntl
import numpy as np
from PIL import Image
zone, work, out = sys.argv[1:4]; here = os.path.dirname(os.path.abspath(__file__)); Z = np.load(os.path.join(work, zone + '.npz')); info = json.load(open(os.path.join(work, zone + '.json')))
raw = os.path.join(work, zone + '.glb')
def head(path): f = open(path, 'rb').read(); return json.loads(f[20:20 + int.from_bytes(f[12:16], 'little')])
if info.pop('layout', 0) != head(raw)['asset'].get('extras', {}).get('layout'): sys.exit(f'{zone}: light and geometry do not belong together (layout marks differ), nothing published')
def place(tmp, name): os.replace(tmp, os.path.join(out, name))
def half(a): h, w = a.shape[:2]; return a.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))
def save(a, name, q, exact=False):
    """a counts from the bottom row up (like the coordinates); pictures are stored from the top row down."""
    a = a[::-1]; rng = np.random.default_rng(1); v = np.clip(a * 255 + (rng.random(a.shape[:2] + (1,)) - .5) * .8, 0, 255).round().astype('u1'); im = Image.fromarray(v if v.shape[2] == 3 else np.repeat(v, 3, 2)); t = os.path.join(out, '.' + name); im.save(t, 'WEBP', quality=q, method=6, lossless=exact, use_sharp_yuv=True); place(t, name); return os.path.getsize(os.path.join(out, name))
b = {}; ids = Z['ids']; on = ids > 0
def light(key, field):
    """Where a lamp hangs right beside a wall (gallery), the two brightest per cent are pressed together softly: so the dim surfaces get more of the 256 steps, and no bands show on them."""
    a = Z[key]; m = a.max(2, keepdims=True); k = float(np.quantile(m[on], .98)); s = float(np.quantile(m[on], .9995)) * 1.02
    if s > k * 1.9: s = k * 1.2; a = a * np.where(m > k, (k + (s - k) * (1 - np.exp(-(m - k) / (s - k)))) / np.maximum(m, 1e-6), 1)
    info[field] = round(s, 6); b[key] = save(np.sqrt(np.clip(a / s, 0, 1)), f'{zone}-{key}.webp', 92); b[key + '-s'] = save(np.sqrt(np.clip(half(a) / s, 0, 1)), f'{zone}-{key}-s.webp', 88)
light('amb', 'scale')
if 'lamp' in Z: light('lamp', 'lampScale'); info['lamp'] = info['lampScale']
s = Z['sun'][..., None] if 'sun' in Z else np.zeros((64, 64, 1)); b['sun'] = save(s, f'{zone}-sun.webp', 90); b['sun-s'] = save(half(s), f'{zone}-sun-s.webp', 84)
light_only = bool(os.environ.get('LIGHT_ONLY'))   # --post changes the light alone: the packed geometry in the set stays as it is
if light_only: raw = os.path.join(out, zone + '.glb')
if not light_only:
    t = os.path.join(out, '.' + zone + '.glb'); gt = os.environ.get('GT') or sys.exit('Set GT to a folder that holds @gltf-transform/core, extensions, functions and meshoptimizer.'); r = subprocess.run(['node', os.path.join(here, 'bake_pack.mjs'), raw, t], env={**os.environ, 'GT': gt}, capture_output=True, text=True)
    if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
    def parts(path):
        """Which numbers every mesh carries: the packed file must say the same as the raw one, or nothing is published."""
        J = head(path); return {n['name']: sorted(J['meshes'][n['mesh']]['primitives'][0]['attributes']) for n in J['nodes'] if 'mesh' in n}
    if parts(t) != parts(raw): print('packed file is not complete'); sys.exit(1)
    place(t, zone + '.glb')
b['glb'] = os.path.getsize(os.path.join(out, zone + '.glb')); info['bytes'] = b; p = os.path.join(out, 'zones.json')
with open(os.path.join(work, 'zones.lock'), 'w') as k:
    fcntl.flock(k, fcntl.LOCK_EX); J = json.load(open(p)) if os.path.exists(p) else {}; old = J.get(zone, {}); info = {**{q: v for q, v in old.items() if q == 'env'}, **info}; J[zone] = info; J = {q: J[q] for q in ('fore', 'court', 'gallery', 'arcade', 'water', 'dusk') if q in J}
    open(p + '.tmp', 'w').write('{\n' + ',\n'.join(f'"{q}": ' + json.dumps(v) for q, v in J.items()) + '\n}\n'); os.replace(p + '.tmp', p)
print(zone, 'scale', info['scale'], 'bytes', b, 'total kB', round((b['glb'] + b['amb'] + b['sun'] + b.get('lamp', 0)) / 1024))
