# Director's Cut

Today's MDG website, built as a place. The parts people know (the light bar, the three portraits, the blush strip, the charcoal panels, the giant MDG) stand as walls, arches and a pool in late Queensland sun. On the home page the visitor walks through them by scrolling. The portraits in the arches are short films. Everything that has to be read or filled in sits on solid plaster that slides in over the picture.

Seven pages: `index`, `about-us`, `our-services`, `our-pricing`, `make-up-hair`, `photography`, `contact`. Words, order and prices are those of the current website.

## Build

    python3 build/build.py

This writes the seven pages and any picture that is missing or out of date. It needs Python 3 with Pillow and NumPy. Open the pages through a web server, not from the file system. Run it again after changing anything below: it also gives changed files a new address, so browsers never keep an old copy.

## Changing things

| What | Where |
|---|---|
| Prices, phone, email, service area, questions and answers, team, testimonials, page titles, the photo list | `../shared/mdg.py` (shared by all versions) |
| All other words, page by page, in reading order | `build/pages.py`, one function per page |
| Header, footer, buttons, the "Ready to feel beautiful" block | `build/parts.py` |
| Colours, type sizes, spacing | the first lines of `css/site.css` (variables), then one block per section |
| How a photo is cropped | `build/pictures.py`: the two numbers after the size are the point that must stay in the picture (0 to 1, from the left and from the top) |
| Which photos hang at double size on the photo walls | the list `BIG` in `build/pages.py` |
| The five services on the home page (words, prices, film, link) | the list `SERVICES` in `build/pages.py` |

To replace a photo, put the new file in `../../assets/` under the same name, then build. Its smaller copies are made again by themselves.

## The films

`video/films.json` lists the short silent films: `bridal`, `formals`, `editorial`, `hair`, `photography`, `marike`, `corridor`, `tile-services`, `tile-galleries` and `showreel` (the three doors at the start). Each has four files: the film and its first picture, both in a large and a small size (`-s`, for phones).

To put in your own clip, for example a reel from a shoot, export it without sound in the same shape (the services are 720 x 1120, upright), save its first frame as a WebP picture, and replace the four files under the same names. Nothing else needs to change.

- A film loads only when it is near the window, plays only while it can be seen, and never more than two play at once.
- The picture shows first. The film takes over once it is really running, so there is never a black hole. If it cannot play, the picture stays.
- On devices that cannot show the live picture the films play all the same, laid exactly into the arches of the stills. `build/places.json` holds where those arches are. When a still or a film is new, the build looks for the place again and writes it down; it prints a line when it does, and a note when it cannot find it.
- "Watch the film" (beside the first buttons and near the end of the pages) appears by itself as soon as `video/film.mp4` and `video/film.webp` exist, with `film-tall.mp4` and `film-tall.webp` for phones held upright. That one has sound, because the visitor asked for it.

## How a page fits together

- Every full-screen picture is a `.shot`. It holds a still from `img/still/` for each stop and the words for that stop. How long it lasts is the number after its name in `build/pages.py`, in hundredths of the window height.
- `js/site.js` works out how far each shot has been scrolled, shows the words of the current stop and tells the live picture where to stand. It also runs the menu, the photo viewer, the film player, the filters, the forms' long jumps, the pause button and the sound button.
- `js/set.min.js` is the live picture (source in `src/`, models and light in `set/`, made by the scripts in `blender/`). It loads after the page is complete. Until then, and on devices that cannot show it, the stills are used in the same places.
- `.ground` is solid plaster. It slides in over the last picture with a straight or an arched edge.
- The enquiry forms open the visitor's email app (`../shared/enquiry.js`). The note above each form shows what to change for a form service.

## When things are switched off

- **Reduced motion or data saver:** no walk, no films, no live picture. Each stop is a full picture with its words, one below the other.
- **Very low windows** (a phone on its side with all its bars, strong zoom) and very wide ones (more than 2.9 times their height): the words would not fit beside the picture, so the page takes the same one-below-the-other form, with the films playing. It changes back by itself, and the visitor keeps the place in the page when a phone is turned.
- **No JavaScript:** the same as with reduced motion, with the menu written out in the header. All 140 and all 62 photos are ordinary links.
- **Slow line:** the words are there from the first moment. If the script has not arrived after seven seconds the page changes itself to the still layout.
- **Pause motion** (header) stops the films, the satin, the water and the leaves. Scrolling still moves the picture. The choice is kept until the browser is closed.
- **Sound** is off until it is asked for, and nothing is loaded before that. The files and their licence are in `sound/`; `build/sounds.py` made them.

## Checking a single picture

Add to the address of the home page: `?still` never starts the live picture, `?gl=1` starts it on computers without a graphics chip, `?shot=arcade&p=0.3` goes straight to one place (the names are in `data-shot`).

## Before going live

- Remove the robots line that keeps the draft out of search engines: it is written by `head()` in `../shared/mdg.py`.
- Change the path to the shared `assets/` folder, in the same file, to wherever it sits on the real host.
- `blender/`, `src/`, `build/` and this file are not needed on the live site. The pages do need `../shared/enquiry.js` and `../../assets/` (logo, fonts, full-size photos).

Lettering: Cinzel, Allura and Jost, all under the SIL Open Font Licence.
