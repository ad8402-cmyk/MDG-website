"""Assembles the dressing room and its light. import room; room.build() then point a camera at it."""
from objects import *
import objects

def setup(w, h, samples=64, exposure=0., persistent=False, threads=0):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.use_persistent_data = persistent
    if threads: r.threads_mode = 'FIXED'; r.threads = threads
    c = s.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.sampling_pattern = 'BLUE_NOISE'; c.adaptive_threshold = .04; c.adaptive_min_samples = 5; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'HIGH'
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 30; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = True; c.seed = 7
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = exposure; return s

SUN = None
def light(az=33., el=14.6, power=6.6, colour=(1., .88, .71), sky=(.86, .93, 1.), skyp=26., fill=(1., .955, .90), fillp=.42, angle=.012):
    """Sun through the windows (azimuth from +x towards the plaster wall), soft sky at each opening, warm bounce."""
    global SUN
    s = bpy.context.scene; l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = colour; l.angle = angle; SUN = link(bpy.data.objects.new('sun', l)); aim(az, el)
    for c, w in WINDOWS:
        a = bpy.data.lights.new('sky', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = WZ1 - WZ0, w; a.energy = skyp; a.color = sky; o = link(bpy.data.objects.new('sky', a)); o.location = (WX - .20, c, (WZ0 + WZ1) / 2); o.rotation_euler = (0, -math.pi / 2, 0); o.visible_camera = False; o.visible_glossy = False; a.spread = math.radians(150)
    s.world = bpy.data.worlds.new('fill'); s.world.use_nodes = True; t = s.world.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*fill, 1); bg.inputs[1].default_value = fillp
def aim(az, el):
    a, e = math.radians(az), math.radians(el); SUN.rotation_euler = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), -math.sin(e))).to_track_quat('-Z', 'Y').to_euler()

TABLE = (1.20, -.30, 0); MIRROR = (1.20, -.004, 1.36); TZ = .7635
def dressing(tx=TABLE[0], ty=TABLE[1]):
    """Everything on the table; positions are relative to the table centre, on the linen."""
    P = lambda x, y, z=TZ + .0014: (tx + x, ty + y, z)
    table(TABLE); r = runner(); r.location = (tx + .0, ty, 0)
    flowers(P(.545, .075, .76), 1.08)
    # brushes in their glass
    g = P(-.335, .085); tumbler(g, .037, .098); T = .018; hs = [None, m_plain('handleivory', '#e9e1d0', .3, 0, Coat_Weight=1., Coat_Roughness=.05), None, m_plain('handlegum', '#5d7767', .3, 0, Coat_Weight=1., Coat_Roughness=.05)]
    for i, (a, tilt, kind) in enumerate(((.3, .33, 'k1'), (2.4, .28, 'k.82'), (3.7, .36, 's'), (5.1, .30, 'k.66'), (1.3, .38, 's'), (4.4, .16, 's'), (3.0, .40, 's'), (5.8, .24, 's'))):
        base = Vector((g[0] - math.cos(a) * T, g[1] - math.sin(a) * T, g[2] + .013)); rot = (Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))).to_track_quat('Z', 'Y').to_euler()
        if kind[0] == 'k': brush(base, rot, .1 * (.96 if kind == 'k1' else 1.), hs[i % 4], sx=float(kind[1:]))
        else: slim_brush(base, rot, .17 + .008 * (i % 3), ('#6b4636', '#d8b08c', '#3b2a22')[i % 3], hs[i % 4], w=.005 + .0012 * (i % 3))
    compact(P(-.04, -.055), .30, 1.92); lipstick(P(.115, -.085), .5); lipstick(P(.158, -.040), 1.9, .20, colour='#c0675c')
    c = kit('cap', scale=1); group([c], 'capg', P(.105, -.165, TZ + .0014 + .0103), (0, math.pi / 2, .55), .1)
    palette(P(-.20, -.105), .22, 1.95)
    brush(P(.055, -.195, TZ + .0085), (math.pi / 2 - .035, 0, -1.12), .092, hs[1]); slim_brush(P(-.13, -.205, TZ + .006), (math.pi / 2 - .02, 0, 1.30), .165)
    perfume(P(.245, .03), .5); bottle(P(.300, .075), '#d9a679', rot=.2); bottle(P(.345, .055), '#b97a52', rot=-.3, h=.062); pot(P(.265, -.075)); pot(P(.305, -.115), lid=False)
    hairpins(P(.18, -.175), 4); comb(P(.355, -.165), 1.15); powder_puff(P(-.335, -.115), .4)
    book((tx - .69, ty + .055, .76), (.25, .18, .028), '#a9b8a4', .10); book((tx - .695, ty + .055, .788), (.22, .16, .022), '#e4d9c4', -.04); camera((tx - .69, ty + .045, .8105), .22)
    card(P(.045, .085), -.10, .118, .165); telephone((tx + .745, ty - .075, .76), -.30, scale=.86)
def base(curtains=True, t=0., far=True, height=3.15):
    shell(height=height)
    if curtains:
        br = m_brass(); rod((WX + .11, -.42, 2.80), (WX + .11, -2.12, 2.80), .011, br); rod((WX + .11, -2.36, 2.80), (WX + .11, -4.02, 2.80), .011, br)
def window_curtains(t=0., breathe=.05, spans=((-.50, -.86, 5), (-1.62, -2.08, 6), (-2.40, -2.74, 5), (-3.52, -3.98, 6))):
    return [curtain('sheer', a, b, .02, 2.79, n, .036, m_sheer(), i * 1.7, breathe, t + i * .23, 110, 30, 'y', WX + .11) for i, (a, b, n) in enumerate(spans)]
def look(cam, pos, at, lens=35, fstop=None, focus=None, roll=0.):
    cam.location = pos; d = Vector(at) - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    if fstop: cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.focus_distance = focus or d.length
def new_camera(): c = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); bpy.context.scene.camera = c; c.data.clip_start = .01; c.data.sensor_width = 36; return c
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); KITP.clear()
