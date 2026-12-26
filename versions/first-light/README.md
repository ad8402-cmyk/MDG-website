# First Light

The whole site lives inside one day of Queensland light. Scrolling the home page moves the sun from before dawn to a night of string lights, and the hour sets everything else: the sky, the page colour, the ink, the shadows thrown by the type and the photographs, the river and the trees. Each inner page keeps its own hour. On Contact, visitors move the sun themselves.

The view looks north across an imagined river, so the sun rises on the right and sets on the left, as it does in Queensland. It is not a real place and carries no landmark.

## Build

    src/build.sh              # bundles src/*.js into js/first-light.min.js (needs esbuild; set ESBUILD=/path/to/esbuild)
    python3 build/build.py    # writes the seven pages, css/hours.css and any missing photo sizes (needs Pillow and Node)

Open the pages through a web server, not from the file system.

## Changing things

- Prices, contact details, services, team, questions, page titles: `../shared/mdg.py`, then run `build/build.py`.
- Words and layout of a page: `build/pages.py`. Styles: `css/first-light.css`.
- The colour of an hour: the `DAY` table in `src/palette.js` (run both build steps). Text ink is worked out from it.
- What the light does as a section scrolls by: the list in each `sec(...)` in `build/pages.py`. Each step is `[scroll point, hour, tilt, wall, veil, pan, petals]`. Scroll points are in screen heights from the section's top, or `"e-0.6"` from its end. Tilt 0 shows the river, 1.1 only sky. Wall 1 is a sunlit wall with leaf shadows.
- Trees and grasses: `src/landscape/trees.py` (Blender's `bpy` module) renders how each plant catches the sun from three sides; `build/pack.py <folder>` packs the renders into `img/land/`. The browser relights them for any hour.

## When things are switched off

With reduced motion, data saver, no WebGL2 or no JavaScript, every section keeps the colours of its hour from `css/hours.css` and uses the still pictures in `img/still/`. The small sun button, bottom right, pauses all movement. On phones the picture only moves while the river is in view. Slow devices draw fewer pixels, then stop the idle movement.

The sky is drawn as soon as the page opens; the trees, river and grass fade in once their pictures have arrived, and the page still reads if they never do. If a device takes the graphics away part way through a visit, the page goes back to the still pictures.

Lettering: Ysabeau, SIL Open Font Licence, see `fonts/OFL-Ysabeau.txt`.
