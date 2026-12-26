"""Path-traced stills of the kit, posed exactly like the live scene, for visitors without 3D.
    python render_stills.py <folder with kit.blend, relief.png and poses.json> <name> [name ...]
poses.json maps a still's name to {pose, shade}, as reported by the live scene (_debug.state())."""
import bpy, json, math, os, sys, time
from mathutils import Matrix, Vector, Color
IN = os.path.join(os.path.abspath(sys.argv[1]), ''); names = sys.argv[2:]; W, H = 1120, 868
bpy.ops.wm.open_mainfile(filepath=IN + 'kit.blend'); s = bpy.context.scene; poses = json.load(open(IN + 'poses.json'))
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); mat4 = lambda a: Matrix([a[i::4] for i in range(4)])
lin = lambda h: tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3294.6 for c in bytes.fromhex(h.lstrip('#')))
relief = bpy.data.images.load(IN + 'relief.png'); relief.colorspace_settings.name = 'Non-Color'
def shader(name, col, rough, metal=0, coat=0, bump=0, vcol=False, spec=.5):
    m = bpy.data.materials[name]; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
    b = t.nodes.new('ShaderNodeBsdfPrincipled'); L(b.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if bump:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = relief; u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; n = t.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; n.inputs['Strength'].default_value = bump
        L(u.outputs[0], i.inputs[0]); L(i.outputs[0], n.inputs['Color']); L(n.outputs[0], b.inputs['Normal'])
        if coat: L(n.outputs[0], b.inputs['Coat Normal'])
    if vcol: v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; L(v.outputs[0], b.inputs['Base Color'])
    return b
lac = (.004, .0042, .0055)
shader('lacquer', lac, .4, coat=1, spec=.3); shader('engraved', lac, .4, coat=1, bump=.7, spec=.3); shader('metal', lin('#e2c398'), .28, 1); shader('polished', lin('#e8cba0'), .15, 1)
shader('powder', lin('#e6bf9f'), .9, bump=1, spec=.2); shader('pans', (1, 1, 1), .8, bump=.9, vcol=True, spec=.3)
# mirrors: true reflections of the kit, plus the same dressing room the live mirrors look out on
room = bpy.data.images.load(IN + 'mirror.png'); shader('mirror', (.93, .92, .91), .01, 1); t = bpy.data.materials['mirror'].node_tree; L = t.links.new
b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); en = t.nodes.new('ShaderNodeTexEnvironment'); en.image = room; tc = t.nodes.new('ShaderNodeTexCoord'); L(tc.outputs['Reflection'], en.inputs[0])
em = t.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = .8; L(en.outputs[0], em.inputs[0]); ad = t.nodes.new('ShaderNodeAddShader'); L(b.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
# brush hair: light passes through each ribbon, so neither side goes black
m = bpy.data.materials['fibre']; m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; di, tr, mx = t.nodes.new('ShaderNodeBsdfDiffuse'), t.nodes.new('ShaderNodeBsdfTranslucent'), t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .45
L(v.outputs[0], di.inputs[0]); L(v.outputs[0], tr.inputs[0]); L(di.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
for o in s.objects:
    if o.name.endswith('__fibre'):
        a = o.data.attributes.get('custom_normal')
        if a: o.data.attributes.remove(a)
bullet = shader('bullet', (0, 0, 0), .4, coat=.25); blush = shader('blush', (0, 0, 0), .85, bump=1, spec=.2)
kitlit = []
def box(pos, size, col, power):                              # the live scene's softboxes, as real lights
    l = bpy.data.lights.new('box', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.color = col; l.energy = power * size[0] * size[1] * math.pi
    o = bpy.data.objects.new('box', l); s.collection.objects.link(o); p = C @ Vector(pos); o.location = p; o.rotation_euler = (-p).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    kitlit.append(o)
box((0, 8, -3.5), (7, 3.2), (1, .95, .88), 4.2); box((-8, 1.5, 3), (3.6, 12), (1, .9, .8), 6.5); box((8, 1, -2), (1.3, 12), (1, .5, .44), 8); box((0, 4.4, -10), (13, 1.5), (1, .88, .76), .9); box((2, 1.2, 9), (5, 1.6), (1, .88, .75), 1.2)
# the studio lights light the kit but never appear in its mirrors
g = bpy.data.collections.new('not mirrors')
for o in s.objects:
    if '__' in o.name and not o.name.endswith('__mirror'): g.objects.link(o)
for l in kitlit: l.light_linking.receiver_collection = g
sun = bpy.data.lights.new('key', 'SUN'); sun.energy = 1.5; sun.angle = .09; sun.color = (1, .9, .8); o = bpy.data.objects.new('key', sun); s.collection.objects.link(o); o.rotation_euler = (C @ Vector((3.3, -5.2, -2.5))).to_track_quat('-Z', 'Y').to_euler()
s.world = bpy.data.worlds.new('room'); s.world.use_nodes = True; bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.020, .021, .026, 1); bg.inputs[1].default_value = 1
bpy.ops.mesh.primitive_plane_add(size=14); f = bpy.context.object; f.is_shadow_catcher = True; g.objects.link(f)
m = bpy.data.materials.new('floor'); m.use_nodes = True; f.data.materials.append(m); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.012, .013, .016, 1); b.inputs['Roughness'].default_value = .16
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.sensor_fit = 'VERTICAL'
r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, int(os.environ.get('SCALE', 100)); r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
s.cycles.samples = int(os.environ.get('SAMPLES', 72)); s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.use_adaptive_sampling = True; r.use_persistent_data = True
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .55
for n in names:
    p = poses[n]['pose']; col = lin(poses[n]['shade']); t0 = time.time()
    cam.data.angle_y = math.radians(p['fov']); cam.matrix_world = C @ mat4(p['camera'])
    for o in s.objects:
        g = o.name.split('__')[0]
        if '__' in o.name: o.matrix_world = C @ mat4(p['groups'][g]) @ C.inverted()
    bullet.inputs['Base Color'].default_value = (*col, 1); w = lin('#f6c3b4'); blush.inputs['Base Color'].default_value = (*[a + (b - a) * .38 for a, b in zip(col, w)], 1)
    r.filepath = IN + os.environ.get('PREFIX', 'still-') + n + '.png'; bpy.ops.render.render(write_still=True); print('still', n, round(time.time() - t0, 1), 's', flush=True)
