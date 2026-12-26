# Strand

One length of hair runs through the whole site. It arrives loose at the top of the home page and is brushed, waved, plaited and pinned as you scroll, so the page itself is being styled. Every other page holds one style: three locks that become a plait (About), a fall sectioned by five clips (Services), hair combed straight and parted into columns (Pricing), a wave the photographs hang from (Portfolio), one inked hair that frames the portraits (Photography) and a loose bun (Contact).

Visitors can choose the hair colour. The palette follows, and the choice is remembered from page to page. Photographs of real people are never recoloured or altered.

## Build

    sh src/build.sh            # bundles src/main.js into js/strand.js (needs esbuild; set ESBUILD=/path/to/esbuild)
    python3 build/build.py     # writes the seven HTML pages and any missing images (needs Pillow)

Open the pages through any static web server. Nothing is loaded from another site.

## Where things are

| To change | Edit |
| --- | --- |
| Business facts, prices, testimonials, photo list | `../shared/mdg.py`, then rebuild |
| Page text and layout | `build/pages.py` (home), `build/inner.py` (the rest) |
| Header, footer, picture helpers | `build/build.py` |
| Hair colours and the palette that goes with each | `src/shades.json`, and the matching colour block at the top of `css/site.css` |
| Where the hair goes and how it is worn on each page | `src/routes.js`: points placed on page elements, with width, wave, twist, plait and so on. Settings are explained at the top of `src/path.js` |
| How the hair is lit and drawn | `src/hair.js` |
| Portfolio filter, photo viewer, ink line | `src/pages.js` |

## When the hair doesn't run

Without WebGL 2 or JavaScript, with reduced motion, or with data saving on, each section shows a still picture of the same hair (`img/hair/<section>-d.webp`, `-t.webp` for tablets and `-m.webp` for phones), rendered from the live scene. If you move the hair in `src/routes.js`, make those pictures again: open a page with `?gl=1&hold=1` and call `strand.capture('#hero', 2)` in the console, which returns a PNG of that section's hair.

Useful while working: `?still` shows the still pictures, `?gl=1` runs the hair even on a software renderer.

## Fonts

Rufina and Karla, both under the SIL Open Font License. The licences are in `fonts/`.
