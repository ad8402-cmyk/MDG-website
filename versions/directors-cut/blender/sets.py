"""The six places of the film, each a function that builds its plaster, floor, doors and picture panels.

Every surface is a Solid from setlib.py: it carries its colour and its own light-map islands, so the same objects serve the
renders, the baker (bake.py) and the files for the page. Constants first: other files read them."""
import re
from setlib import *
GX = 2.8                                    # centre line of the gallery
BAY = 9.; ARC_Y = 50.; ARC = [GX + BAY * i for i in range(5)]; FOUND_X = ARC[-1] + 7.4
WATER = 100.; DUSK = 160.
DOORS = (-3., 0., 3.); DOOR = (.45, 2.2, 4.3)             # sill, width, height
TOP = 6.1                                   # one level for the facade and the court walls
F0 = .45                                    # floor level behind the facade
SINK = .28                                  # how deep a picture sits in its arch
HERO = [(0, 0, 1 / 3, 1), (1 / 3, 0, 2 / 3, 1), (2 / 3, 0, 1, 1)]
SERVICE = [('img/service-bridal.jpg', None), ('img/service-formals.jpg', None), ('img/service-editorial.jpg', None), ('img/service-hair.jpg', None), ('gallery/thumbs/photography-020.jpg', None)]
CLIENT = ['img/testimonial-sarah.jpg', 'img/testimonial-emily.jpg', 'img/testimonial-jessica.jpg', 'img/testimonial-olivia.jpg']

def fill(path, w, h, cx=.5, cy=.5, zoom=1.):
    """Crop box (from the top left) that fills a w x h panel without stretching the picture."""
    im = bpy.data.images.load(os.path.join(ASSETS, path), check_existing=True); a = im.size[0] / im.size[1]; b = w / h
    u, v = (b / a, 1) if a > b else (1, a / b); u, v = u / zoom, v / zoom; x = min(max(cx - u / 2, 0), 1 - u); y = min(max(cy - v / 2, 0), 1 - v); return (x, y, x + u, y + v)
def tone(path, crop):
    """Average colour of a picture, linear: what it gives back to the walls around it."""
    im = bpy.data.images.load(os.path.join(ASSETS, path), check_existing=True); w, h = im.size; a = np.empty(w * h * im.channels, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, -1)[:, :, :3]; x0, y0, x1, y1 = crop; a = a[int((1 - y1) * h):max(int((1 - y0) * h), 1), int(x0 * w):int(x1 * w)][::7, ::7]; return (np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92)).mean((0, 1))
def picture(name, loop, frame, path, crop, glow=.35, pivot=None, parent=None, weight=.3):
    """A picture plane cut to an outline; picture coordinates 0..1 from the bottom left of the outline's box."""
    S = Solid(name, tone(path, crop), 'picture'); O, A, B, C = [Vector(v) for v in frame]; a = np.array(loop); lo, hi = a.min(0), a.max(0); S.face([O + A * float(p) + B * float(q) for p, q in a], -C, [(p, q) for p, q in a], S.island(weight, face='picture'), [((p - lo[0]) / (hi[0] - lo[0]), (q - lo[1]) / (hi[1] - lo[1])) for p, q in a]); return S.done(photo(path, crop, glow), pivot, parent)
def hoop(c, sill, w, h, t, n=48):
    """Outline of a slim arch-shaped band that stands on the ground: outer width and height, thickness t inwards."""
    out, inn = arch(c, sill, w, h, n)[1:], arch(c, sill, w - 2 * t, h - t, n)[1:]; return out + [(c - w / 2, sill), (c - w / 2 + t, sill)] + inn[::-1]
def tint(c, f): return np.array(lin(HEX[c])) * f
def foot(S, x0, x1, y0, y1, z, h=.03, d=.055): block(S, x0 + d, x1 - d, y0 + d, y1 - d, z, z + h + .02, .001, 1, rgb=S.rgb * .25)

def gate(x0, x1, foot_z, top, c, w, h, n=48):
    """Outline of a wall with a round-headed gate that stands on the ground: one closed line, so the feet of the wall stay clean. h = height of the crown."""
    r = w / 2; s = h - r; return [(x0, foot_z), (c - r, foot_z)] + [(c + r * math.cos(a), s + r * math.sin(a)) for a in np.linspace(math.pi, 0, n + 1)] + [(c + r, foot_z), (x1, foot_z), (x1, top), (x0, top)]
def drain(S, x0, x1, y, z, w=.05):
    """A slim open slot across the paving with a smooth lip on both sides; the paving leaves room for it (hole = lips and slot)."""
    lip = tint('stone', .93); i = [S.island(1., least=14.) for _ in range(4)]
    S.quad([(x0, y - w / 2, z - .07), (x1, y - w / 2, z - .07), (x1, y + w / 2, z - .07), (x0, y + w / 2, z - .07)], i[0], rgb=S.rgb * .10); S.quad([(x0, y + w / 2, z - .07), (x1, y + w / 2, z - .07), (x1, y + w / 2, z), (x0, y + w / 2, z)], i[1], rgb=S.rgb * .30)
    for k, a, b in ((2, y - w / 2 - .09, y - w / 2), (3, y + w / 2, y + w / 2 + .09)): S.quad([(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)], i[k], rgb=lip)
def gutter(x0, x1, y, w=.05): return (x0, x1, y - w / 2 - .09, y + w / 2 + .09)

# ------------------------------------------------------------------ forecourt
def forecourt(doors=(0, 0, 0)):
    s, w, h = DOOR; X0, X1, T = -17, 9, .5
    S = Solid('wall-facade', 'blush'); prism(S, [rect(X0, X1, .03, TOP)] + [arch(c, s - .06, w, h + .06, 48) for c in DOORS], T, FRONT(0)); block(S, X0, X1, -.025, T + .025, TOP, TOP + .045, .006, rgb=tint('blush', 1.03)); foot(S, X0, X1, 0, T, 0); [prism(S, [hoop(c, s - .03, w + .012, h + .036, .028)], .032, FRONT(y0), .004, 1) for c in DOORS for y0 in (.200,)]; S.done()
    for i in range(3):
        y = -1.5 + .5 * i; S = Solid(f'floor-step{i}', 'charcoal'); block(S, -5.38, 5.38, y, -.001, .15 * i + (.004 if i else 0), .15 * i + .11, .004, 1)
        if i < 2: block(S, -5.41, 5.41, y - .028, y + .53, .15 * i + .11, .15 * (i + 1), .007)
        else: L = [(-5.41, y - .028), (5.41, y - .028), (5.41, 0)] + [p for c in DOORS[::-1] for p in ((c + w / 2, 0), (c + w / 2, T), (c - w / 2, T), (c - w / 2, 0))] + [(-5.41, 0)]; prism(S, [L], .04, UP(.45), .007)
        S.done()
    S = Solid('floor-fore', 'stone'); cut = [(-5.3, 5.3, -1.42, .6), (X0, X1, .08, .6), gutter(X0, X1 + .08, -2.4)]; drain(S, -11.1, X1 + .08, -2.4, 0); paving(S, X0, X1 + .08, -18, .5, 0, (1.8, 1.8), (-.9, -1.5), holes=cut, parts=[(X0, X1 + .08, -5.1, .5, 1.), (X0, X1 + .08, -8.7, -5.1, .6), (X0, X1 + .08, -12.3, -8.7, .5), (X0, X1 + .08, -18, -12.3, .2)], seed=2); S.done()
    S = Solid('wall-fore-r', 'grey'); prism(S, [rect(0, 18, 0, 5.2)], .4, LEFT(9)); S.done(); S = Solid('wall-fore-l', 'grey'); prism(S, [rect(-18, -9.5, 0, 6.2)], .4, RIGHT(-11.1)); S.done()
    for i, c in enumerate(DOORS): door('lcr'[i], c, doors[i])
def door(k, c, turn=0):
    """A leaf with real thickness on three slim brass hinges; the picture sits in a narrow painted frame."""
    s, w, h = DOOR; g = .012; W = w - 2 * g; hx = c - W / 2; y = .24; z = s + .008; E = bpy.data.objects.new(f'door-{k}', None); bpy.context.scene.collection.objects.link(E); E.location = (hx, y, z); E.rotation_euler[2] = 0; H = h - .02; m = .026; i = 'lcr'.index(k)
    S = Solid(f'door-{k}__leaf', 'blushdeep'); out, inn = arch(c, z, W, H, 48), arch(c, z + m, W - 2 * m, H - 2 * m, 48); prism(S, [out, inn], .014, FRONT(y), .003, 1, back=0); prism(S, [out], .038, FRONT(y + .0135), .004, 1, front=0); S.done(pivot=(hx, y, z), parent=E)
    picture(f'door-{k}__picture', inn, FRONT(y + .0125), 'img/hero-poster.jpg', door_crop(i), pivot=(hx, y, z), parent=E)
    S = Solid(f'door-{k}__brass', 'gold', 'brass')
    for q in (.42, 1.95, 3.15): peg(S, (hx - .004, y + .052, z + q - .07), .011, .14, 12)
    S.done(shiny_brass(), pivot=(hx, y, z), parent=E)
    for o in E.children: o['open'] = 1
    E.rotation_euler[2] = math.radians(turn)
def peg(S, at, r, h, n=12):
    """Small upright rod with closed ends."""
    x, y, z = at; a = np.linspace(0, TAU, n + 1); i = S.island(.6)
    for p, q in zip(a, a[1:]): S.face([(x + r * math.cos(t), y + r * math.sin(t), z + v) for t, v in ((p, 0), (q, 0), (q, h), (p, h))], [(math.cos(t), math.sin(t), 0) for t in (p, q, q, p)], [(0, 0, p, 0), (0, 0, q, 0), (0, h, q, 0), (0, h, p, 0)], i)
    j = S.island(.6); C = [(x + r * math.cos(t), y + r * math.sin(t), z + h) for t in a[:-1]]; S.face(C, (0, 0, 1), [(0, 0, 3 + 3 * math.cos(t), 3 + 3 * math.sin(t)) for t in a[:-1]], j)
def shiny_brass():
    m = bpy.data.materials.get('brass')
    if not m: m = bpy.data.materials.new('brass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(HEX['gold']), 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .28
    return m
def door_crop(i):
    w, h = DOOR[1:]; im = 1536 / 910; third = im / 3; b = w / h; u = min(1, b / third) / 3; cx = (i + .5) / 3; v = min(1, third / b); return (cx - u / 2, 0, cx + u / 2, v)

# ------------------------------------------------------------------ court
def court():
    y1 = 15.; S = Solid('floor-court', 'stone'); free = (-5.7, .35, 8.6, 9.05); under = (-5.6, .25, 8.7, 8.95); cut = [(-6.5, 1.42, y1 + .08, 16), (4.18, 6.5, y1 + .08, 16), under, gutter(-6.58, 6.58, 7.0)]; drain(S, -6.58, 6.58, 7.0, F0); paving(S, -6.58, 6.58, .5, y1 + .5, F0, (1.625, 1.6), (0, .6), holes=cut, parts=[(-6.58, 6.58, .5, 5.4, .8), (-6.58, 6.58, 5.4, 10.2, 1.), (-6.58, 6.58, 10.2, 15.5, 1.)], seed=5); S.done()
    S = Solid('wall-court-l', 'grey'); prism(S, [rect(.5, y1, F0, TOP)], .4, RIGHT(-6.5)); S.done()
    S = Solid('wall-court-r', 'blush'); prism(S, [rect(-y1, -.5, F0, TOP)], .4, LEFT(6.5)); S.done()
    S = Solid('wall-court-far', 'cream'); prism(S, [gate(-6.9, 6.9, F0 + .03, TOP, GX, 2.6, F0 + 4.4)], .5, FRONT(y1)); block(S, -6.9, 6.9, y1 - .025, y1 + .525, TOP, TOP + .045, .006); foot(S, -6.9, GX - 1.3, y1, y1 + .5, F0); foot(S, GX + 1.3, 6.9, y1, y1 + .5, F0); S.done()
    S = Solid('wall-free', 'charcoal'); prism(S, [rect(free[0], free[1], F0 + .03, 5.2)], .45, FRONT(free[2])); foot(S, *free, F0); S.done()
    n = 32; ri = (TOP - F0) / n; tr = .294; t = .15; foot_y = 13.7; A = [(foot_y, F0)]
    for i in range(n): A += [(foot_y - tr * i, F0 + ri * (i + 1)), (foot_y - tr * (i + 1), F0 + ri * (i + 1))]
    B = [(y - t, z - t) for y, z in A[1:]]; B[0] = (foot_y - t, F0); L = [(-y, z) for y, z in A + B[::-1]]; S = Solid('stair', 'blush'); S.rgb = S.rgb * .955; prism(S, [L], 1.45, LEFT(5.05), .008); S.done()

# ------------------------------------------------------------------ gallery
def gallery(prints=True):
    x0, x1, y0, y1, z0, h = GX - 2.6, GX + 2.6, 15.5, 38., F0, 4.7; t = z0 + h; gap = .3
    S = Solid('floor-gallery', 'stone'); S.rgb = S.rgb * .50; paving(S, x0 - .06, x1 + .06, y0, y1 + .5, z0, (1.3, 1.3), (GX, y0), holes=[(x0 - .06, GX - 1.46, y1 + .08, y1 + 1), (GX + 1.46, x1 + .06, y1 + .08, y1 + 1)], parts=[(x0 - .06, x1 + .06, y0, y0 + 6.5, 1.), (x0 - .06, x1 + .06, y0 + 6.5, y0 + 13, 1.), (x0 - .06, x1 + .06, y0 + 13, y1 + .5, 1.)], seed=9); S.done()
    for k, a, b in (('a', x0 - .3, GX - gap), ('b', GX + gap, x1 + .3)): S = Solid('ceil-' + k, 'charcoal'); block(S, a, b, y0, y1, t, t + .3, .01); S.done()
    S = Solid('wall-gal-l', 'charcoal'); prism(S, [rect(y0, y1, z0, t)], .3, RIGHT(x0), .004); S.done(); S = Solid('wall-gal-r', 'charcoal'); prism(S, [rect(-y1, -y0, z0, t)], .3, LEFT(x1), .004); S.done()
    S = Solid('wall-gal-end', 'charcoal'); prism(S, [gate(x0 - .3, x1 + .3, z0, 5.45, GX, 2.8, z0 + 4.1)], .5, FRONT(y1)); S.done()
    for i in range(14):
        side = -1 if i % 2 == 0 else 1; k = i // 2; a = y0 + .7 + 2.95 * k + (0 if side < 0 else 1.45); run, out = 1.9, 1.35; wx = x0 if side < 0 else x1; P = [(wx, a), (wx - side * out, a + run), (wx, a + run + .02)]
        S = Solid(f'wall-fin{i + 1:02d}', 'charcoal'); prism(S, [P], h, UP(t), .012); S.done()
        d = Vector((P[1][0] - P[0][0], P[1][1] - P[0][1], 0)).normalized(); nrm = Vector((d.y, -d.x, 0)) * (1 if side < 0 else -1); mid = Vector(((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2, z0 + 1.95)); w, hh = 1.62, 2.16; r = d * (1 if side < 0 else -1); up = Vector((0, 0, 1)); m = .022; f = f'img/slide-{i + 1}.jpg'
        S = Solid(f'wall-frame{i + 1:02d}', 'charcoal'); prism(S, [rect(-w / 2 - m, w / 2 + m, -hh / 2 - m, hh / 2 + m)], .04, (mid + nrm * .045, r, up, -nrm), .004, 1, rgb=tint('charcoal', .55)); S.done()
        picture(f'print-{i + 1:02d}', rect(-w / 2, w / 2, -hh / 2, hh / 2), (mid + nrm * .0465, r, up, -nrm), f, fill(f, w, hh, .5, .4), .5, weight=.35)
def skylight():
    """Daylight through the slot of the gallery: a narrow pool along the floor, and hidden strips that wash the walls, so that they read as charcoal plaster and not as black."""
    out = []
    for watt, spread, size, z, aim in ((POOLED, 27, .56, 5.2, (0, 0, -1)), (WASH, 120, .25, 5.0, (1, 0, -DOWN)), (WASH, 120, .25, 5.0, (-1, 0, -DOWN)), (FILL, 112, .25, 1.3, (1, 0, .1)), (FILL, 112, .25, 1.3, (-1, 0, .1))):
        l = bpy.data.lights.new('slot', 'AREA'); l.shape = 'RECTANGLE'; l.size = 22.; l.size_y = size; l.energy = watt; l.color = lin('#ffe9d6'); l.spread = math.radians(spread); o = bpy.data.objects.new('slot', l); d = Vector(aim).normalized(); y = Vector((0, 1, 0)); u = y.cross(d).normalized()
        o.matrix_world = Matrix.Translation((GX, 26.75, z)) @ Matrix((y, u, -d)).transposed().to_4x4(); bpy.context.scene.collection.objects.link(o); out.append(o)
    l = bpy.data.lights.new('slot-end', 'AREA'); l.shape = 'RECTANGLE'; l.size = .5; l.size_y = 1.6; l.energy = END; l.color = lin('#ffe9d6'); l.spread = math.radians(130); o = bpy.data.objects.new('slot-end', l); o.location = (GX, 36.4, 5.42); o.rotation_euler = Vector((0, 1, -.75)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
WASH = 290                                  # watts of each strip
DOWN = .35                                  # how far the strips look down (0 = straight at the walls)
FILL = 42                                   # watts of the two weak strips at eye level: the light the walls would throw back at each other, so that their feet do not sink into black
POOLED = 44                                 # watts of the narrow beam that draws the pool on the floor
END = 16                                    # watts of the last bit of the slot, on the wall above the end arch

# ------------------------------------------------------------------ arcade and founder
COLOUR = ['blush', 'grey', 'charcoal', 'cream', 'blush']
def bay(name, x0, x1, y, top, colour, c, w, h, path, crop, pic, left=0, right=0):
    """One wall with its arch. left, right = 1 where it stands in a corner: there its dark foot runs on under the neighbour, or a speck of bright floor shows at the end of the shadow gap."""
    S = Solid(name, colour); prism(S, [gate(x0, x1, F0 + .03, top, c, w, F0 + h)], 1.2, FRONT(y)); block(S, x0, x1, y - .025, y + 1.2, top, top + .045, .006); foot(S, x0 - .115 * left, c - w / 2 + .059, y, y + 1.2, F0); foot(S, c + w / 2 - .059, x1 + .115 * right, y, y + 1.2, F0); block(S, c - w / 2 + .002, c + w / 2 - .002, y - .03, y + 1.145, F0 - .02, F0 + .052, .006, rgb=tint('stone', 1.)); S.done()
    S = Solid('wall-back' + pic[-2:], 'charcoal'); prism(S, [arch(c, F0, w + .02, h + .01, 48)], .1, FRONT(y + SINK + .012), .002, 1, rgb=tint('charcoal', .3)); S.done()
    g = .012; b = F0 + .052 + g; picture(pic, arch(c, b, w - 2 * g, h + F0 - b - g, 48), FRONT(y + SINK), path, crop)
def arcade():
    S = Solid('floor-arcade', 'stone'); x1 = FOUND_X + 14; cut = [(-10, ARC[0] + 2.92, ARC_Y + .08, 60)] + [(ARC[i] - 5.92, ARC[i] + 2.92, ARC_Y + (.98 if i % 2 else .08), 60) for i in range(1, 5)] + [(ARC[-1] + 3.08, 80, ARC_Y + .98, 60)]; cols = [-10, 7.6, 16.6, 25.6, 34.6, 43.6, x1]; parts = [(a, b, c, d, w) for c, d, w in ((38.5, 42.1, .3), (42.1, 45.7, .6), (45.7, 51.1, 1.)) for a, b in zip(cols, cols[1:])]
    paving(S, -10, x1, 38.5, 51.1, F0, (1.8, 1.8), (GX - .6, 38.5), holes=cut, parts=parts, seed=11); S.done()
    for i, c in enumerate(ARC): f, k = SERVICE[i]; bay(f'wall-bay{i + 1}', c - 6 if i else c - 12, c + 3, ARC_Y + (.9 if i % 2 else 0), 5.35, COLOUR[i], c, 2.5, 3.9, f, fill(f, 2.5, 3.9, .5, .3), f'arch-{i + 1:02d}', i % 2, i % 2)
def founder():
    x0 = ARC[-1] + 3; f = 'img/team-marike.jpg'; bay('wall-founder', x0, x0 + 16, ARC_Y + .9, TOP, 'cream', FOUND_X, 3.1, 4.7, f, fill(f, 3.1, 4.7, .62, .4), 'arch-06', 1)

def kit():
    """The six giant objects (objects.py), so that their shadows and their colour are in the walls and the floor."""
    import objects; objects.build()

# ------------------------------------------------------------------ water and dusk
def mirror():
    m = bpy.data.materials.get('water') or bpy.data.materials.new('water'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin('#5e7478'), 1); b.inputs['Roughness'].default_value = .02; b.inputs['Specular IOR Level'].default_value = 1.
    if 'n' not in t.nodes:
        c = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.name = 'n'; n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 3; p = t.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .035; p.inputs['Distance'].default_value = .05
        t.links.new(c.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs['Fac'], p.inputs['Height']); t.links.new(p.outputs['Normal'], b.inputs['Normal'])
    return m
def pool(cx, half, depth, name, near=6., front=0., first=0.):
    """A wide shallow pool with a stone edge in front (y = front); the water runs out of every frame. The slabs in front are a third of the distance between two arches
    wide and lie so that every arch stands in the middle of one (first = place of one joint): no joint runs through the words on a phone."""
    S = Solid(f'water-{name}', lin('#5e7478'), 'water'); S.quad([(cx - half, front, 0), (cx + half, front, 0), (cx + half, depth, 0), (cx - half, depth, 0)], None, .25); S.done(mirror())
    S = Solid(f'floor-{name}-near', 'stone'); e = front - .45; w = 14 / 3; a, b = first + 3 * w, first + 6 * w; paving(S, cx - half, cx + half, -near, e, .12, (w, 1.8), (cx + first, e - 1.8 * 4), seed=4, parts=[(cx - a, cx + a, -near, e, 1.), (cx - b, cx - a, -near, e, 1.), (cx + a, cx + b, -near, e, 1.), (cx - half, cx - b, -near, e, .4), (cx + b, cx + half, -near, e, .4)]); prism(S, [rect(cx - half, cx + half, front - .44, front + .03)], .09, UP(.12), .012); block(S, cx - half, cx + half, front - .4, front, -.3, .03, .004, 1, rgb=S.rgb * .6); S.done()
POOL = [79., 93., 107., 121.]; PLAN = [91.6, 97.2, 102.8, 108.4]                       # the arches stand at POOL; in the file they stay on the first plan, because the page moves them
def on_plan(name): m = re.match(r'(portrait-|wall-arch|wall-portback)(\d)', name); return PLAN[int(m[2]) - 1] - POOL[int(m[2]) - 1] if m else 0.
def water():
    pool(WATER, 52, 16, 'pool'); cs = ['blush', 'grey', 'charcoal', 'cream']; y = 8.; w, h = 2.5, 3.9
    for i in range(4):
        c = POOL[i]; S = Solid(f'wall-arch{i + 1}', cs[i]); prism(S, [arch(c, -.06, 3.5, 4.66, 56), arch(c, .35, w, h, 48)], .7, FRONT(y), .018); S.done()
        f = CLIENT[i]; S = Solid(f'wall-portback{i + 1}', 'charcoal'); prism(S, [arch(c, .34, w + .02, h + .02, 48)], .08, FRONT(y + SINK + .012), .002, 1, rgb=tint('charcoal', .3)); S.done(); picture(f'portrait-{i + 1}', arch(c, .362, w - .024, h - .024, 48), FRONT(y + SINK), f, fill(f, w, h, *[(.42, .5), (.52, .5), (.5, .5), (.62, .5)][i]))
    S = Solid('wall-water-far', 'blush'); S.rgb = S.rgb * np.array((.90, .84, .84)); prism(S, [rect(WATER - 52, WATER + 52, -.06, 3.4)], .5, FRONT(16)); block(S, WATER - 52, WATER + 52, 15.975, 16.525, 3.4, 3.445, .006); S.done()
def lettering(): return json.load(open(os.path.join(HERE, 'bake_letters.json')))
CAP = 4.4; LETTER_Y = 8.8; SCRIPT_Y = 8.2; SCRIPT_W = 13.8; SCRIPT_Z = 1.25       # height of MDG, its front, the script's place, width and base line
def dusk(fonts=None):
    pool(DUSK, 45, 24, 'dusk', 27.5, -16., 7 / 3); S = Solid('wall-dusk-far', 'charcoal'); block(S, DUSK - 45, DUSK + 45, 24, 24.3, -.1, .07, .01, 1); S.done()
    J = lettering(); k = CAP / J['cap']; P = np.concatenate([np.array(q) for l in J['letters'] for q in l['loops']]); mid = (P[:, 0].min() + P[:, 0].max()) / 2; S = Solid('letters', lin('#f7ddd3'))
    for l in J['letters']: prism(S, [[((x - mid) * k + DUSK, y * k - .02) for x, y in q] for q in l['loops']], .7, FRONT(LETTER_Y), .02, 2)
    S.done(); script(J)
def script(J):
    """The writing as one slim tube, stroke after stroke; its picture coordinate x runs 0..1 in the order a hand would write it."""
    k = SCRIPT_W / J['scriptWidth']; T = [np.array(q) for q in J['script']]; x0 = min(q[:, 0].min() for q in T); x1 = max(q[:, 0].max() for q in T); S = Solid('script', '#fcbcb2', 'glow'); S.rgb = np.array(lin('#fcbcb2')); i = S.island(1., False); L = [np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))] * k for q in T]; total = sum(l[-1] for l in L); done = 0.; m = 6
    for q, l in zip(T, L):
        X = np.c_[(q[:, 0] - (x0 + x1) / 2) * k + DUSK, q[:, 1] * k + SCRIPT_Z]; r = np.clip(.026 + .42 * (q[:, 2] * k - .010), .027, .046); d = np.gradient(X, axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); pick = [0]
        for j in range(1, len(X)):
            if abs(a[j] - a[pick[-1]]) > .22 or l[j] - l[pick[-1]] > .32 or j == len(X) - 1: pick.append(j)
        rings = []
        for n, j in enumerate(pick): t = Vector((math.cos(a[j]), 0, math.sin(a[j]))); u = Vector((-t.z, 0, t.x)); c = Vector((X[j, 0], SCRIPT_Y, X[j, 1])); rings.append((c, u, t, r[j], (done + l[j]) / total))
        (c, u, t, rr, w), (c1, u1, t1, r1, w1) = rings[0], rings[-1]; rings = [(c - t * rr * .95, u, t, rr * .05, w), (c - t * rr * .6, u, t, rr * .75, w)] + rings + [(c1 + t1 * r1 * .6, u1, t1, r1 * .75, w1), (c1 + t1 * r1 * .95, u1, t1, r1 * .05, w1)]
        for (c, u, t, ra, w), (c1, u1, t1, rb, w1) in zip(rings, rings[1:]):
            for h in range(m):
                f, g = TAU * h / m, TAU * (h + 1) / m; D = [u * math.cos(v) + Vector((0, 1, 0)) * math.sin(v) for v in (f, g)]; E = [u1 * math.cos(v) + Vector((0, 1, 0)) * math.sin(v) for v in (f, g)]
                S.face([c + D[0] * ra, c1 + E[0] * rb, c1 + E[1] * rb, c + D[1] * ra], [D[0], E[0], E[1], D[1]], [(0, 0)] * 4, i, [(w, h / m), (w1, h / m), (w1, (h + 1) / m), (w, (h + 1) / m)])
        done += l[-1]
    n = bpy.data.materials.get('script') or bpy.data.materials.new('script'); n.use_nodes = True; t = n.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); e.inputs[0].default_value = (*lin('#ffb09f'), 1); e.inputs[1].default_value = 3.4; o = S.done(n); o['lamp'] = 1; return o
def evening(): return sky('#343a49', '#f5ab9a', .60, .42)
def afterglow():
    """The last light of the day from behind the visitor: it gives the letters a front, a side and an edge."""
    l = bpy.data.lights.new('afterglow', 'AREA'); l.shape = 'RECTANGLE'; l.size = 16.; l.size_y = 5.; l.energy = 3900; l.color = lin('#ffcdb9'); l.spread = math.radians(100); o = bpy.data.objects.new('afterglow', l); o.location = (DUSK - 17, -17, 8); o.rotation_euler = (Vector((DUSK, 9, 1.5)) - o.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return [o]

# ------------------------------------------------------------------ cameras the light maps are made for: position, look, vertical angle, shift
def line(a, b, n): return [tuple(tuple(p + (q - p) * i / (n - 1) for p, q in zip(u, v)) if hasattr(u, '__len__') else u + (v - u) * i / (n - 1) for u, v in zip(a, b)) for i in range(n)]
walk = lambda *K, n=5: [c for a, b in zip(K, K[1:]) for c in line(a, b, n)]
bays = lambda dx, y, z, fov, sh: [((c + dx, y, z), (c + dx, 50, z), fov, sh) for c in ARC]
ZONES = dict(
    fore=dict(build=[forecourt], near=[court], sky=sky, wide=walk(((0, -14, 1.9), (0, 0, 1.9), 30, (-.34, .19)), ((0, -5.6, 2.3), (0, 0, 2.3), 44, (0, .02)), ((0, -.6, 2.2), (.1, 9, 2.2), 46, (0, .06))), tall=walk(((0, -15.4, 2.2), (0, 0, 2.2), 58, (0, -.10)), ((0, -7.4, 2.4), (0, 0, 2.4), 50, (0, 0)), ((0, -.6, 2.2), (.1, 9, 2.2), 60, (0, .03)))),
    court=dict(build=[court], near=[forecourt, gallery], sky=sky, wide=walk(((0, -4, 2.3), (0, 9, 2.3), 44, (0, .02)), ((.9, 1.2, 2.15), (.9, 15, 2.15), 46, (0, .1)), ((GX, 12, 2.1), (GX, 38, 2.2), 48, (0, .03))), tall=walk(((0, -4, 2.3), (0, 9, 2.3), 50, (0, .02)), ((.4, .8, 2.15), (.4, 15, 2.15), 62, (0, .05)), ((GX, 12, 2.1), (GX, 38, 2.2), 62, (0, .0)))),
    gallery=dict(build=[gallery], near=[court, arcade], sky=sky, lights=skylight, wide=walk(((GX, 12, 2.1), (GX, 38, 2.2), 48, (0, .03)), ((GX, 17, 2.1), (GX, 38, 2.3), 50, (0, 0)), ((GX, 37, 2.1), (GX, 50, 2.1), 44, (0, .05)), n=9), tall=walk(((GX, 12, 2.1), (GX, 38, 2.2), 62, (0, 0)), ((GX, 37, 2.1), (GX, 50, 2.1), 58, (0, 0)), n=12)),
    arcade=dict(build=[arcade, founder], near=[gallery, kit], sky=sky, size=(4096, 2048), wide=walk(((GX, 37, 2.1), (GX, 50, 2.1), 44, (0, .05)), bays(-.75, 40.2, 1.9, 36, (0, .17))[0]) + bays(-.75, 40.2, 1.9, 36, (0, .17)) + [((FOUND_X + 2.4, 40.2, 2.2), (FOUND_X + 2.4, 50, 2.2), 38, (0, .15))], tall=walk(((GX, 37, 2.1), (GX, 50, 2.1), 58, (0, 0)), bays(.75, 39.6, 2.3, 48, (0, -.08))[0]) + bays(.75, 39.6, 2.3, 48, (0, -.08)) + [((FOUND_X - .3, 39.6, 2.3), (FOUND_X - .3, 50, 2.3), 50, (0, -.08))]),
    dusk=dict(build=[dusk], sky=evening, sun=None, lights=afterglow, bounces=8, wide=walk(((DUSK, -9, 1.2), (DUSK, 8, 1.2), 40, (0, .19)), ((DUSK - 4, -4, 1.4), (DUSK - 4, 8, 1.4), 40, (0, .15)), n=3), tall=walk(((DUSK, -27, 1.4), (DUSK, 8, 1.4), 56, (0, 0)), ((DUSK, -14, 1.4), (DUSK, 8, 1.4), 56, (0, .13)), n=3)),
    water=dict(build=[water], sky=sky, moved=on_plan, wide=[((WATER + x, -7, 1.7), (WATER + x, 8, 1.7), 38, (0, .02)) for x in (-10, -3, 2.6, 8.2, 13.8)], tall=[((WATER + x, -7.5, 1.7), (WATER + x, 8, 1.7), 50, (0, -.02)) for x in (-8.4, -2.8, 2.8, 8.4)]),
)
# Suggested pictures (the page keeps its own list in set/cams.json): w = wide, t = tall
SHOTS = dict(
    hero=dict(zone='fore', zones=['fore', 'court'], build=[forecourt, court], w=((0, -14, 1.9), (0, 0, 1.9), 30, (-.34, .19)), t=((0, -15.4, 2.2), (0, 0, 2.2), 58, (0, -.10))),
    door=dict(zone='fore', zones=['fore', 'court', 'gallery'], build=[lambda: forecourt((0, 62, 0)), court, gallery], w=((0, -5.6, 2.3), (0, 0, 2.3), 44, (0, .02)), t=((0, -7.4, 2.4), (0, 0, 2.4), 50, (0, .0))),
    court=dict(zone='court', zones=['fore', 'court', 'gallery', 'arcade'], build=[forecourt, court, gallery, arcade, founder, kit], w=((.9, 1.2, 2.15), (.9, 15, 2.15), 46, (0, .1)), t=((.4, .8, 2.15), (.4, 15, 2.15), 62, (0, .05))),
    gallery=dict(zone='gallery', zones=['gallery', 'arcade'], build=[court, gallery, arcade, founder, kit], extra=[skylight], w=((GX, 17.0, 2.1), (GX, 38, 2.3), 50, (0, 0)), t=((GX, 16.4, 2.1), (GX, 38, 2.3), 62, (0, 0))),
    **{f'arcade{i + 1}': dict(zone='arcade', zones=['arcade'], build=[arcade, founder, kit], w=((c - .75, 40.2, 1.9), (c - .75, 50, 1.9), 36, (0, .17)), t=((c + .75, 39.6, 2.3), (c + .75, 50, 2.3), 48, (0, -.08))) for i, c in enumerate(ARC)},
    founder=dict(zone='arcade', zones=['arcade'], build=[arcade, founder, kit], w=((FOUND_X + 2.4, 40.2, 2.2), (FOUND_X + 2.4, 50, 2.2), 38, (0, .15)), t=((FOUND_X - .3, 39.6, 2.3), (FOUND_X - .3, 50, 2.3), 50, (0, -.08))),
    dusk=dict(zone='dusk', zones=['dusk'], build=[dusk], extra=[afterglow], w=((DUSK, -9, 1.2), (DUSK, 8, 1.2), 40, (0, .19)), t=((DUSK, -26.5, 1.4), (DUSK, 8, 1.4), 56, (0, 0))),
    **{f'water{i + 1}': dict(zone='water', zones=['water'], build=[water], w=((WATER + a, -7, 1.7), (WATER + a, 8, 1.7), 38, (0, .02)), t=((WATER + b, -7.5, 1.7), (WATER + b, 8, 1.7), 50, (0, -.02))) for i, (a, b) in enumerate(((-3, -8.4), (2.6, -2.8), (8.2, 2.8), (13.8, 8.4)))},
)
