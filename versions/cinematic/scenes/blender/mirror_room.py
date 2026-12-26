"""mirror.png: what the kit's mirrors look out on. A dim dressing room with warm vanity bulbs,
draped curtains and a softbox, rendered in Cycles with a panoramic camera.
    python mirror_room.py <output folder>"""
import bpy, math, os, sys, random
OUT = os.path.join(os.path.abspath(sys.argv[-1]), ''); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
def mat(name, col=(0, 0, 0), rough=.8, emit=None, power=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = power
    return m
def ball(p, r, m): bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=p); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
def panel(p, sx, sy, m, look=(0, 0, 0)):
    from mathutils import Vector
    bpy.ops.mesh.primitive_plane_add(size=1, location=p); o = bpy.context.object; o.scale = (sx, sy, 1); o.rotation_euler = (Vector(look) - Vector(p)).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m)
# curtain: a pleated cylinder all round (viewer side is -y in Blender)
v, f = [], []; n = 900; R = 7
for k in range(n):
    a = k / n * math.tau; r = R + .22 * math.sin(a * 46) + .09 * math.sin(a * 101 + 1)
    v += [(r * math.sin(a), r * math.cos(a), z) for z in (-4, 7)]
for k in range(n): a, b = k * 2, (k + 1) % n * 2; f.append((a, b, b + 1, a + 1))
me = bpy.data.meshes.new('c'); me.from_pydata(v, [], f); o = bpy.data.objects.new('c', me); s.collection.objects.link(o); me.materials.append(mat('curtain', (.14, .088, .082), .75)); me.shade_smooth()
panel((0, 0, 7), 16, 16, mat('ceil', (.05, .04, .045))); panel((0, 0, -3), 16, 16, mat('floor', (.10, .095, .11), .3))
warm, blush = mat('bulb', emit=(1, .78, .56), power=9), mat('blush', emit=(1, .60, .54), power=4)
# two vanity frames of bulbs, either side of the viewer
for side in (-1, 1):
    cx = side * 3.1; y = -5.2
    for i in range(6): 
        for dx in (-1.15, 1.15): ball((cx + dx, y, -.6 + i * .78), .16, warm)
    for i in range(1, 4): ball((cx - 1.15 + i * .575, y, 3.3), .16, warm)
for i in range(16): ball((random.uniform(-6, 6), random.uniform(-6, -4.4), random.uniform(3.6, 6.2)), random.uniform(.05, .13), random.choice((warm, blush)))
panel((-2.6, -3.0, 6.2), 3.2, 1.6, mat('soft', emit=(1, .93, .86), power=2.6)); panel((4.6, 2.5, 3.4), .7, 3.4, blush)
s.world = bpy.data.worlds.new('w'); s.world.color = (.01, .01, .012)
cam = bpy.data.cameras.new('cam'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; c = bpy.data.objects.new('cam', cam); s.collection.objects.link(c); s.camera = c
c.rotation_euler = (math.pi / 2, 0, -math.pi / 2)     # image centre looks along +x, as three.js expects
s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.max_bounces = 3; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1024, 512
s.view_settings.view_transform = 'AgX'; s.render.filepath = OUT + 'mirror.png'; bpy.ops.render.render(write_still=True)
