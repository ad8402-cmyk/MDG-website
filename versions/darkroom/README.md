# Darkroom

MDG Makeup & Hair as a photographer's working table. The home page opens under red safelight with a
print coming up in a tray of developer. Scroll, or pull the light cord, and the room cuts to a white
lightbox covered in strips of film. Every other page is one more thing from the same room.

| Page | What it is |
| --- | --- |
| `index.html` | Developer tray, then the lightbox with loupe, services on film, prices, testimonials, reel |
| `about-us.html` | The team as prints on a drying line; the prints swing and can be pulled |
| `our-services.html` | Five strips of negatives that turn positive as they pass |
| `our-pricing.html` | A lab envelope: tick what you need, get an estimate, send it with an enquiry |
| `make-up-hair.html` | The whole portfolio on the lightbox, with category filters |
| `photography.html` | An enlarger with a focus knob and a negative, then prints with black borders |
| `contact.html` | The back of a print, stamped, with the enquiry form |

## Build

The pages are plain static files. Python 3 writes the HTML; esbuild bundles the scripts.

    python3 build/build.py        # HTML, from ../shared/mdg.py
    sh src/build.sh               # src/*.js to js/*.js (needs esbuild; set ESBUILD=/path/to/esbuild)
    python3 build/photos.py       # only when photos are added or changed (needs Pillow)
    python3 build/marks.py        # only to remake the grease pencil texture

## Changing things

- **Prices, team, contact details, form, photos**: `../shared/mdg.py`. Never type a fact into a page; rebuild.
- **Page wording and order**: `build/pages.py`; the home page, header and footer are in `build/parts.py`.
- **Which frames are ringed or annotated**: the `ringed("Hair up")` and `ticked()` calls next to each strip.
  Keep notes short and true: they describe what is in the picture.
- **How a photo sits in a film frame**: `FOCUS` in `build/parts.py`.
- **Colours and type**: the variables at the top of `css/site.css`. Four colours only: film black,
  lightbox white, safelight red, negative orange. The handwriting is for grease pencil only.
- **The picture in the tray**: the last lines of `build/photos.py`. After changing it, also replace the
  still versions `img/tray-*.webp` and `img/tray-wide.jpg` (screenshots of the scene: start, developed, lights on).
- **How fast the print develops, how strong the ripples are**: `src/home.js`; the water and light are in `src/tray.js`.

## Without motion, WebGL or scripts

Reduced motion, data saving and browsers without WebGL 2 get the developed print as a still picture and the cord
still switches the light. Without JavaScript the film is laid out flat, every frame links to its full photo,
negatives are shown as positives and the price list is a plain list.

## Fonts

Sofia Sans Extra Condensed and Semi Condensed, and Reenie Beanie (SIL Open Font License, see `fonts/`).
