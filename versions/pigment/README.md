# Pigment

Colour as physical matter. Every screen is one flat field of real cosmetic colour, and everything on it is made of makeup: loose powder around the headline, lipstick wiping one section over the next, swatches holding the services, a pressed palette holding the prices and a compact of cream holding the enquiry form.

## Pages

`index`, `about-us`, `our-services`, `our-pricing`, `make-up-hair`, `photography`, `contact`. All text is in the HTML; scripts only add to it.

## Building

    python3 build/build.py        # writes the seven pages and css/shades.css
    ESBUILD=/path/to/esbuild sh src/build.sh   # only after changing src/*.js (bundles js/hero.js)
    python3 build/photos.py       # only after changing photographs (cuts sizes, works out accent colours)
    python3 build/relief.py       # only after changing a texture (smears, strokes, pans, slabs, cream)

`build.py` needs only Python 3. `photos.py` and `relief.py` also need numpy and Pillow.

## Changing things

- **Words, prices, phone, team, testimonials:** edit `../shared/mdg.py`, then build. Page copy that belongs only to this design is in `build/pages.py`.
- **Shades:** `build/palette.py` holds the nine shades and the five fields each theme uses. The build tests every ink and ground pair and stops if one falls below AA.
- **Photographs shown large:** the `CUT` table in `build/photos.py`.
- **Portfolio colours:** `build/accents.json`, one accent per photograph, written by `photos.py`. The wall and the lipstick spectrum are ordered by it.
- **Powder:** `src/powder.js` is the simulation and its light; `src/hero.js` lays it around the headline and turns the pointer into a brush.
- **Layout:** `css/style.css`.

## How the makeup is coloured

Each texture is one grey relief image. CSS lays it over any background colour and uses it as its own mask, so a single file gives every shade.

## Quieter versions

- Reduced motion: the powder is laid out once and stays still, wipes become fixed strokes, the video waits to be played.
- No WebGL 2 or data saver: a still drift of powder in the chosen shade replaces the simulation.
- No scripts: all pages, prices and photographs are there; the portfolio is in colour order and photographs open as files.

## Storage

The chosen shade and how worn each pan is are kept in `localStorage` (`mdg-shade`, `mdg-worn`). The price list made on the palette is kept in `sessionStorage` until the browser tab closes.

Fonts: Darker Grotesque and Hanken Grotesk, both under the SIL Open Font License (texts in `fonts/`).
