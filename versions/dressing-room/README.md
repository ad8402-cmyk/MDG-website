# The Dressing Room

A bridal morning as a film you scroll. One continuous camera move goes past a sheer curtain, along a sunlit wall to a gown, across a dressing table, in over the makeup and up into the mirror, whose reflection opens into the first real photograph. Every inner page is another corner of the same imagined room, with the sun moving as you read.

## Build

    python3 build/build.py                  # writes the seven HTML pages
    python3 build/images.py <renders>       # only after re-rendering or adding photographs

- Facts, prices, questions, page titles and the photo list come from `../shared/mdg.py`. Change them there, then run `build.py`.
- Page wording is in `build/build.py`, one function per page.
- Colours, type and layout are in `css/room.css` (variables at the top).
- `js/room.js` is on every page (header, menu, moving light). `js/film.js` is the home film, `js/viewer.js` the portfolio.
- `js/track.json` and `build/hot.json` say where each object is in each picture. They come from Blender, so links stay on their objects.

## The room (Blender, run with the `bpy` module)

`blender/` holds the scripts: `parts.py` (materials, geometry), `objects.py` (everything in the room), `room.py` (walls, light), `quicken.py` (bakes textures so frames render quickly), `film.py`, `pages.py` (inner pages) and `evening.py` (footer).

    export ROOM_KIT=/path/kit.blend ROOM_FONT=/path/Gloock.ttf ROOM_TMP=/path/tex
    python film.py build film && python film.py track film
    python film.py render wide film 3       # 132 frames, carries on where it stopped
    python film.py render tall film 3       # 84 frames for phones
    python film.py breathe wide film 3      # 15 extra opening frames: the curtain moving in the air
    python pages.py rail,wall,glasses,focus,letter,velvet wide final 7   # inner rooms, 7 steps of light (tall: 5)
    python pages.py linen,items wide final  # single pictures
    python evening.py film final
    # the sharp first picture of each opening (one and a half times the size), shown until someone scrolls
    SCALE=1.5 python film.py stills wide film 0 ; SCALE=1.4 python film.py stills tall film 0
    SCALE=1.5 AT=0 python pages.py rail,wall,glasses,focus,letter wide final     # and tall

`kit.blend` (brushes, lipsticks, bottles) is a copy of the shared kit and is not kept in this folder.

## Behaviour worth knowing

- The first frame is an ordinary image. Other frames arrive a few at a time (every 16th, then 8th, 4th, 2nd, all) and neighbours are blended, so scrubbing works from the start.
- With reduced motion, data saving or no JavaScript, the film becomes a set of full-screen stills with the same words and links.
- On a slow line the page does not wait: if the scripts or the first frames have not arrived after about four or five seconds, it changes itself to those stills and keeps the reader's place. The small script in the page head does this.
- The picture is as tall as the screen with the phone's address bar hidden (`lvh`), the words stay inside the shorter height (`svh`), and turning the phone keeps the same moment of the film.
- Each page opens on a sharp still. The film or moving light takes over when scrolling starts, and `img/grain.webp` lays a trace of film grain over both.
- "Pause motion" stops the curtain and the dust. Scrolling still moves the camera.
- The enquiry form opens the visitor's email app. See the note above the form in `contact.html` to connect a form service.
- Fonts: Gloock and Instrument Sans, both under the SIL Open Font Licence (`fonts/`).

## Not needed on the live site

`blender/`, `build/` and this file. The pages also use `../shared/enquiry.js` (contact form) and the logo, team, testimonial and full-size gallery pictures in `../../assets/`.
