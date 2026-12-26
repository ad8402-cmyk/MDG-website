# scenes: the interactive 3D for the Cinematic version

`scenes.min.js` is one self-contained ES module (three.js 0.188.0 bundled, MIT: see
`THREE-LICENSE.txt`). It makes no network requests of its own beyond the poster and video
URLs it is given, plus the Kit's own four files in `kit/`. Load it lazily: `const scenes = await import('./scenes/scenes.min.js')`.

    supported()                                     // false: no WebGL2, reduced motion, or Save-Data
    await mountStage(el,   { items, onReady })
    await mountKit(el,     { onChange, onReady })
    await mountGallery(el, { items, onSelect, onReady })
    // each resolves to { setProgress(0..1), select(x), pause(), resume(), resize(), destroy() }

`el` must be positioned and have a size. Each mount appends one `<canvas aria-hidden="true">`
that fills it (absolute, `touch-action: pan-y`) and removes it on `destroy()`. The Stage canvas
is opaque and clears to `#121317`. The Kit and The Looks canvases are transparent: they draw only
the objects, their shadows and reflections, so they sit on any dark section without a visible box
(no CSS mask is needed). `items` are `[{ id, label, poster, video?, href?, focus? }]`; `focus` is an optional
`[x, y]` (0..1 from the top left, default `[0.5, 0.34]`) that the cover-fit crop keeps in view.

| Scene | What it shows | `select(x)` | `setProgress(p)` | Callback |
|---|---|---|---|---|
| Stage | 3 to 5 arched panels at different depths; item 0 stands in the centre, then inner left, inner right, outer left, outer right. Pointer eases the camera. | index or id: puts the light on that panel; `-1` restores | 0 = opening wide shot, 1 = close on the centre panel, passing through the champagne arch on the way (starts at 0) | `onReady()` |
| The Kit | lipstick, compact, brush, arched palette. Drag orbits, click selects. | `'lipstick' \| 'compact' \| 'brush' \| 'palette'`: brings it forward and opens it (lipstick up, lid open, brush lifted); the same name again toggles it. `'shade:#rrggbb'` recolours the bullet and the blush pan and raises the bullet. `'none'` sends everything back. | a slow arc of the camera, 0.5 = neutral (starts at 0.5) | `onChange({ object, open })` |
| The Looks | a ring of arched panels; drag to spin, it snaps to the nearest | index or id: turns the short way to that item | a small crane move, 0.5 = neutral (starts at 0.5) | `onSelect(index, { index, reason: 'click' \| 'snap', id })` |

Notes for whoever integrates:

- `onSelect` fires with `'snap'` whenever the front item changes (drag, `select()`, a click on a
  side panel, or the slow automatic turn) and with `'click'` when the front panel itself is clicked.
  It does not fire for `select(i)` when `i` is already in front. Pass `autoRotate: false` to
  `mountGallery` to stop the automatic turn (it also waits while the pointer is over the canvas and
  for 5.5 s after any interaction).
- Short lists are repeated round the ring so it is always a full circle (the repeat faces away).
- At most three videos decode at once (the front-most panels); the others show their posters, and
  everything pauses when the scene is off-screen, the tab is hidden, or `pause()` is called.
- Pixel ratio is capped at 1.75 (1.25 when the canvas is under 700 px wide).
- The Kit camera is fitted every frame to all four objects as they currently stand, for the canvas's
  aspect ratio, with a 7% margin, so nothing is cut off in any state; the outer 6% of the canvas
  dissolves to transparent so no shadow or reflection ends in a hard line.
- The Kit opens with the palette open, the compact closed and the lipstick down with the tip
  showing; `mountKit` also accepts `shade` (a colour) for the starting shade, default `#C4677A`.

## Files

- `src/` readable source: `core.js` (renderer, loop, pausing, pointer input, teardown), `env.js`
  (studio lighting made in code), `panels.js` (arched panel, picture shader, video budget, motes),
  `stage.js`, `gallery.js`, `kit.js`, `contact.js` (contact shadows). `geometry.js` belonged to the
  first, code-drawn kit; it is no longer bundled.
- `kit/` what the Kit loads: `kit.glb` (Blender models), `ao.webp` (baked soft shading), `relief.webp`
  (embossing and engraving) and `mirror.webp` (the room its mirrors look out on).
- `blender/` how those are made, with Blender's Python module (`pip install bpy==5.3.1`):

      python model_kit.py <out>            # models, relief map, baked shading, kit.blend
      python mirror_room.py <out>          # the room in the mirrors
      blender/pack.sh <out> <folder with node_modules/@gltf-transform>    # writes kit/
      python render_stills.py <out> rose nude berry red coral compact brush palette

  The last line path-traces the still pictures in `../img/kit/`, shown when 3D is off (reduced motion,
  data saver, no WebGL, no JavaScript). `poses.json` in the out folder holds the camera and object
  positions, copied from the live scene's `_debug.state()`, so stills and live scene match.
- The Kit draws at most about 115 calls and 450,000 triangles a frame, only while something moves.
- `build.sh` rebuilds the bundle:

      THREE=/path/to/three-0.188.0/package ESBUILD=/path/to/node_modules/.bin/esbuild ./build.sh

  which runs `esbuild src/index.js --bundle --format=esm --minify --tree-shaking=true
  --target=es2020 --alias:three=$THREE/build/three.module.js
  --alias:three/addons=$THREE/examples/jsm --outfile=scenes.min.js`.
- `demo.html` mounts all three with the shared assets (not indexed, not linked). Useful switches:
  `?only=kit|stage|gallery`, `?full=1`, `?site=1` (the items the home page uses), `?novideo=1`,
  `?noauto=1`, `?n=3`, `?force=1` (mount even when `supported()` is false).
