# The set: how it is built and how to read it

| file | what it does |
|---|---|
| `setlib.py` | building blocks: walls cut from outlines with soft edges, paving, light, camera |
| `craft.py` | the joiner's and the florist's work: mouldings swept along a line, pilasters, keystones, dentils, urns with roses, lanterns, chandelier, benches |
| `sets.py` | the six places, their lights and suggested cameras; all measures are constants at the top of each part |
| `objects.py`, `objects_kit.py` | the six giant objects of the beauty kit |
| `bake.py` | turns one place into files for the page |
| `bake_pack.py`, `bake_pack.mjs` | second half of the bake: pictures to WebP, geometry compressed, numbers into `zones.json` |
| `bake_check.py` | proof pictures: only the baked files, or a true render of the same view |
| `bake_env.py` | round view of the arcade for reflections |
| `bake_letters.py`, `bake_letters.json` | outlines of MDG and the pen strokes of "Makeup & Hair" |

```
export DC_WORK=<any work folder>        big in-between files
export GT=<folder with node_modules>    @gltf-transform/core, extensions, functions and meshoptimizer
export DC_SET=<another set folder>      only for bake_check.py: look at files that are not published yet
<Blender's python> bake.py court                 quick look: 1024, few samples, about a minute
<Blender's python> bake.py court --final         2048 for the sun, 1536 for the soft light
<Blender's python> bake.py court --dry           no light, only counts islands and triangles (its files are called court-dry.*)
<Blender's python> bake.py court --test          bakes into the work folder only, publishes nothing
<Blender's python> bake.py court --post          takes the kept raw light, removes the noise again and publishes: one to four minutes, no new bake
<Blender's python> bake_check.py court wt        picture made of the baked files (w = wide, t = tall); add --true for the render to compare it with, --at 0.4 for a point on the camera track
python3 bake_pack.py court $DC_WORK <set folder>  packs the finished light again (new WebP quality, new surface colours)
<Blender's python> bake_env.py                   set/env.webp
```
`bake.py` reads `set/cams.json`: every surface gets as many light-map pixels as the page's cameras need, and faces no camera can see are left out.
**When a camera track moves by more than a metre or looks round a new corner, bake that place again.**
Neighbouring places and the kit stand there during the bake, so their shadows and their colour are in the light. When an object moves or changes its shape, bake its place again.
Surface colours live only in `COLOR_0`; the light maps hold light on white. A slightly different colour needs no new light, a very different one does (its bounce changes).
No hole may be left in a floor or under a wall: the sky also shines from below, and a gap shows as a bright line. `bake_pack.py` refuses to publish a geometry file that lost an attribute.
Light and geometry of one bake belong together. Both carry the same mark (`layout`); `bake_pack.py` refuses a pair whose marks differ.

**From raw light to finished picture** (`clean` in `bake.py`): texels half under another solid take the light of good ones close by; while the noise is removed every island goes on past its edge as in a mirror,
so its borders come out as clean as its middle; faint blotches and very narrow strips (shadow gaps, noses, rebates, the faces of the steps) are evened out, less and less towards their two ends, so that the dark corner where a step meets the wall stays; and so is the noisy light right beside a contact, along the line and never across it; at last the margin gets the finished light of the edge beside it.
The raw light stays in `$DC_WORK/<zone>-raw.npz`.

## Files per place (`fore court gallery arcade water dusk`; `founder` is part of `arcade`)
| file | what |
|---|---|
| `set/<zone>.glb` | geometry, meshopt-compressed, y-up: page x, y, z = set x, z, -y. World position is already in the points; only doors have a pivot |
| `set/<zone>-amb.webp`, `-amb-s.webp` | colour light from sky and all bounces on a white surface |
| `set/<zone>-sun.webp`, `-sun-s.webp` | grey: how much direct sun arrives, cosine included (0 = shade, 1 = square on), linear |
| `set/dusk-lamp.webp`, `-lamp-s.webp` | colour light thrown by the glowing script alone, at full strength |
| `set/env.webp` | round view for reflections |
| `set/zones.json` | the numbers below |

The maps of one place share the same coordinates but not always the same number of pixels.

## Reading the light
```
amb  = zone.scale * texel(amb).rgb ^ 2           (^2 per channel, no sRGB conversion: load as plain data)
sun  = texel(sun).r                              (plain data, linear)
lamp = zone.lampScale * texel(lamp).rgb ^ 2      (dusk only)
light  = amb * uAmb + zone.sun * sun * uSun * leaves + lamp * uLamp      (uAmb, uSun, uLamp = 1 is the true picture)
colour = COLOR_0 * light                         (linear), then exposure and the filmic curve
```
`zone.sun` is the linear colour of full sun, already multiplied by its strength. In three.js set `texture.colorSpace = NoColorSpace` for all maps.
The approved stills were made with the AgX curve, "Medium High Contrast", exposure 0.

**Orientation.** Both coordinate sets count from the **bottom left** corner of the picture (u right, v up), like the pictures on the doors.
three.js `TextureLoader` does this by itself (`flipY = true`); with `createImageBitmap` ask for `imageOrientation: 'flipY'` or use `1 - v`.
Between the islands the light fades softly from one to the next; two mipmap steps are safe.

`env.webp` is an ordinary sRGB picture. For a direction d in page axes: `u = atan2(d.x, -d.z) / 2π + 0.5`, `v = acos(d.y) / π` from the top. Its centre looks into the set.

## Geometry
Attributes: `POSITION`, `NORMAL`, `COLOR_0` (linear surface colour), `TEXCOORD_1` (light map, every lit surface, pictures too), `TEXCOORD_0` (picture coordinates, picture planes only; the script has its progress in x).
The material name, and `extras.kind` of the node, say what a mesh is made of:

| kind | meaning |
|---|---|
| `plaster` | walls, stairs, steps, ceilings, letters: matt, grain welcome |
| `stone` | paving: matt, a touch of soft sheen is fine |
| `picture` | a picture plane: `door-*__picture`, `print-01..14`, `arch-01..06`, `portrait-1..4` |
| `brass` | hinges: warm metal, may use env.webp |
| `water` | flat water plane, no thickness: the page draws the mirror |
| `glow` | the script line |
| `fine` | small pieces (`fine-<material>-<place>`). They have no light map: `bake.py` measures the light at every corner and writes it into the two texture coordinates (soft light red, green, blue and the sun, as square roots; the scale is `fine` in `zones.json`). The materials are in `STUFF` in `src/world.js` |

Nodes: `wall-*`, `floor-*`, `stair`, `ceil-*`, `print-*`, `arch-*`, `portrait-*`, `letters`, `script`, `water-*`.

**Doors.** `door-l`, `door-c`, `door-r` are empty nodes **on the hinge** (turn them round their up axis; page `rotation.y` = +angle opens into the court) with the children `door-c__picture`
(lies 12 mm behind its painted frame), `door-c__leaf` (frame, edge, painted back) and `door-c__brass` (hinges). The leaves are lit in their closed place, but they block no light: what stands behind an open door is lit rightly.

**Script.** `TEXCOORD_0.x` runs from 0 to 1 along the writing in the order a hand would write it, 26 strokes, even speed; `.y` runs round the tube.

**Water.** The four arches are lit where they stand on the page (x = 79, 93, 107, 121) but keep the first plan's places in the file (91.6, 97.2, 102.8, 108.4), because the page moves them. Both lists are in `sets.py`.

`water` and `dusk` are stages of their own; they overlap other places on the plan, so show them alone.

## zones.json
```
"fore": {
  "scale": 1.77,             amb = scale * texel^2
  "size": [2048, 2048],      size of the sun map (-s files are half)
  "sun": [r, g, b],          linear colour of full sun; 0 0 0 at dusk
  "sunDir": [x, y, z],       the way sunlight travels (set axes)
  "sky": { "low": [r,g,b], "top": [r,g,b], "split": 0.5, "strength": 0.72 },
  "bounds": [[x,y,z],[x,y,z]],   set axes
  "faces": 6400,             triangles
  "lampScale": 1.2,          dusk only ("lamp" is the same number)
  "bytes": { "glb": …, "amb": …, "sun": … },
  "quality": "quick" | "final"
}
```
Sky for a view direction with up component z (set axes): `t = clamp(z / split, 0, 1); t = t*t*(3 - 2t); colour = strength * mix(low, top, t)`, linear.
