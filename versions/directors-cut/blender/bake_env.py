"""The arcade as the kit sees it, for reflections in gold, lacquer, pearl and glass:  python bake_env.py [--spp 64]
Result: set/env.webp, 512 x 256, an ordinary sRGB picture. Its centre looks into the set, right is +x, the top edge is straight up."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
WORK = os.environ['DC_WORK']; a = sys.argv[1:]; spp = int(a[a.index('--spp') + 1]) if '--spp' in a else 64
def glow():
    """The evening sky with the sun's warm glow behind the visitor and a few long, thin clouds."""
    w = sky(); t = w.node_tree; N, L = t.nodes.new, t.links.new; bg = t.nodes['Background']; ramp = next(n for n in t.nodes if n.type == 'VALTORGB'); co = next(n for n in t.nodes if n.type == 'TEX_COORD').outputs['Generated']
    d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(co, d.inputs[0]); d.inputs[1].default_value = tuple(-SUN); last = ramp.outputs[0]
    m = N('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1.2, 1.2, 9.); L(co, m.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 5; L(m.outputs[0], n.inputs['Vector']); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = .52; r.inputs[2].default_value = .78; r.inputs[4].default_value = .55; L(n.outputs['Fac'], r.inputs[0])
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(r.outputs[0], x.inputs['Factor']); L(last, x.inputs[6]); x.inputs[7].default_value = (1.25, 1.02, .9, 1); last = x.outputs[2]
    for power, gain, c in ((5., .55, '#ffc79a'), (40., 1.3, '#ffd9b0'), (700., 9., '#ffe9cf')):
        k = N('ShaderNodeMath'); k.operation = 'POWER'; k.use_clamp = True; q = N('ShaderNodeMath'); q.operation = 'MAXIMUM'; q.inputs[1].default_value = 0.; L(d.outputs['Value'], q.inputs[0]); L(q.outputs[0], k.inputs[0]); k.inputs[1].default_value = power
        s = N('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs[0].default_value = [v * gain for v in lin(c)]; L(k.outputs[0], s.inputs['Scale']); p = N('ShaderNodeVectorMath'); L(last, p.inputs[0]); L(s.outputs[0], p.inputs[1]); last = p.outputs[0]
    L(last, bg.inputs[0])
def around():
    """Ground up to the horizon and a long quiet wall far behind the visitor: metal needs a dark line and a bright one to hold on to."""
    S = Solid('env-floor', 'stone'); S.quad([(-90, -60, .44), (150, -60, .44), (150, 38.5, .44), (-90, 38.5, .44)], None); S.done()
    S = Solid('env-wall', 'blush'); prism(S, [rect(-150, 90, .4, 5.4)] + [arch(-x, .3, 3.2, 4.4, 24) for x in range(-74, 134, 9)], .9, ((0, 24, 0), (-1, 0, 0), (0, 0, 1), (0, -1, 0))); S.done()
if __name__ == '__main__':
    reset(); arcade(); founder(); around(); glow(); sun(); c = camera((ARC[2] + 2.2, 47.2, 1.55), (ARC[2] + 2.2, 60, 1.55), 50, 2.); c.data.type = 'PANO'
    try: c.data.panorama_type = 'EQUIRECTANGULAR'
    except AttributeError: c.data.cycles.panorama_type = 'EQUIRECTANGULAR'
    s = bpy.context.scene; p = os.path.join(WORK, 'env.png'); s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.render.threads_mode = 'FIXED'; s.render.threads = 3; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1024, 512, 100; s.render.image_settings.file_format = 'PNG'; s.render.filepath = p; s.view_settings.exposure = -.25
    bpy.ops.render.render(write_still=True); subprocess.run(['python3', '-c', "import sys, os; from PIL import Image; t = sys.argv[2] + '.tmp'; Image.open(sys.argv[1]).convert('RGB').resize((512, 256), Image.LANCZOS).save(t, 'WEBP', quality=88, method=6); os.replace(t, sys.argv[2])", p, os.path.join(VERSION, 'set', 'env.webp')], check=True)
