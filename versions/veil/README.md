# Veil

White on white. One length of bridal tulle is the whole interface: it hangs over the portrait on arrival, lifts as you scroll, crosses the page to drape the next photograph, and falls as the curtain behind the menu. Photographs elsewhere come up through the same net. Lines, borders and flowers are sewn stitch by stitch.

## How it is made

| Part | File |
| --- | --- |
| Words, photographs and page structure | `build/build.py` (facts come from `versions/shared/mdg.py`) |
| Look | `css/veil.css` |
| Cloth: physics, where it hangs, how it is drawn | `src/cloth.js`, `src/stations.js`, `src/render.js`, `src/veil.js` |
| Embroidery and lace | `src/embroidery.js` |
| The five service fabrics | `src/fabric.js`, `src/lengths.js` |
| Menu, viewer, filter, pause switch | `src/site.js` |

## Rebuild

```
python3 build/build.py                          # the seven pages and right-sized photographs
ESBUILD=/path/to/esbuild ./build/build.sh       # js/ from src/
```

Only when the cloth, lace or hero photograph changes (needs Playwright):

```
python3 build/scene.py                          # hero photograph with its wall extended
node build/bake.mjs                             # the resting pose of the veil
node build/stills.mjs                           # still pictures of the same veil, net and fabrics
python3 build/paper.py                          # embossed invitation
```

## Change something

- Words and photo choices: `build/build.py`, then run it.
- Move the veil: a section carries `data-veil="worn | cover | swag | gather"`; the attributes beside it set where it is pinned.
- Weight, wind and lift: `TRAIN` in `src/stations.js`; stiffness and drag in `src/cloth.js`.
- Colours and type: the variables at the top of `css/veil.css`.

## Still versions

Reduced motion, data saver, no WebGL2 and no JavaScript all get finished pages using still pictures of the same veil. The pearl button at the lower right pauses everything that moves by itself.

Fonts: Imbue and Figtree, both under the Open Font Licence (`fonts/`).
