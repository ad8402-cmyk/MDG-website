"""The footer: the same room as the sun leaves it.   python evening.py <folder with film.blend> <out> [wide|tall ...]"""
from film import *
src, out = sys.argv[1:3]
s, cam = load(src); sun = bpy.data.objects['sun']; sun.data.energy = 5.2; sun.data.color = (1., .60, .33); sun.data.angle = .02
a, e = math.radians(25), math.radians(8); sun.rotation_euler = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), -math.sin(e))).to_track_quat('-Z', 'Y').to_euler()
for o in bpy.data.objects:
    if o.name.startswith('sky'): o.data.energy = 12; o.data.color = (.72, .80, 1.)
bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.92, .84, .92, 1); bg.inputs[1].default_value = .42
for kind in sys.argv[3:] or ('wide', 'tall'):
    k = float(os.environ.get('SCALE', 1)); w, h = {'wide': (1600, 760), 'tall': (720, 1040)}[kind]; setup(int(w * k), int(h * k), int(os.environ.get('SPP', 14)), .5, True, 3); s.cycles.diffuse_bounces = 1
    pose('wide', .5, cam); p, l = {'wide': ((.0, -5.2, 1.30), 33), 'tall': ((.62, -6.0, 1.30), 62)}[kind]; look(cam, p, (p[0] - .05, 0, 1.20 if kind == 'wide' else 1.42), l, 8, 5); cam.data.sensor_fit = 'HORIZONTAL'
    s.render.filepath = os.path.join(out, f'evening-{kind}.png'); bpy.ops.render.render(write_still=True)
