"""The pieces every page is put together from: head, header, pictures, films, shots, footer."""
import hashlib, json, os
from urllib.parse import quote
from PIL import Image
import mdg, places
from mdg import A, e

S = lambda w: f'<span class="script">{w}</span>'
ENQUIRE = f"mailto:{mdg.EMAIL}?subject={quote(mdg.SUBJECT)}"
NAV = [("index", "Home"), ("about-us", "About Us"), ("our-services", "Services"), ("our-pricing", "Pricing"), ("make-up-hair", "Our Work"), ("contact", "Contact Us")]


def there(path):
    """Is this file of the version already made? (3D, films and sounds arrive on their own.)"""
    return os.path.exists(os.path.join(mdg.OUT, path))


def ver(path):
    """A file name that changes when the file changes, so browsers never keep an old one."""
    return f'{path}?v={hashlib.sha1(open(os.path.join(mdg.OUT, path), "rb").read()).hexdigest()[:8]}'


def films():
    p = os.path.join(mdg.OUT, "video", "films.json")
    return {k: v for k, v in json.load(open(p)).items() if there(f'video/{v["file"]}') and there(f'video/{v["poster"]}')} if os.path.exists(p) else {}


FILMS = films()
THE_FILM = all(there(f"video/{f}") for f in ("film.mp4", "film.webp"))

# ------------------------------------------------------------------ head and header
# Runs before anything is painted. "film" = the scrolling picture layout; without it the page is a calm set of full pictures with their words.
START = ('(function(d,w){var c=d.classList,n=navigator.connection,ok=w.CSS&&CSS.supports("height","1svh")&&!w.matchMedia("(prefers-reduced-motion: reduce)").matches&&!(n&&n.saveData);'
         'if(ok){c.add("film");if(!w.scrollY&&!location.hash)c.add("opening");w.__still=function(){if(!w.__film){c.remove("film");c.remove("opening")}};setTimeout(function(){c.remove("opening")},4200);setTimeout(w.__still,7000)}'
         '})(document.documentElement,window)')


def head(key, crumb=None, extra_ld=(), first=None, forms=False):
    fonts = "".join(f'<link rel="preload" href="{A}fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n' for f in ("cinzel-latin-400-normal", "allura-latin-400-normal", "jost-latin-400-normal"))
    up = TALL_DUSK if first == "dusk" else TALL; flat = "(min-aspect-ratio: 1151/1000)" if first == "dusk" else "(min-aspect-ratio: 1151/1000), (min-aspect-ratio: 561/1000) and (min-device-aspect-ratio: 561/1000)"
    shot = f'<link rel="preload" as="image" href="img/still/{first}-wide.webp" media="{flat}" fetchpriority="high">\n<link rel="preload" as="image" href="img/still/{first}-tall.webp" media="{up}" fetchpriority="high">\n' if first else ""
    js = f'<script src="{ver("js/site.js")}" defer onerror="document.documentElement.classList.remove(\'film\',\'opening\')"></script>\n'
    last = ' onload="window.__go&&__go()" onerror="window.__go&&__go()"'
    js += "".join(f'<script src="js/vendor/{f}.min.js" defer{last if f == "lenis" else ""}></script>\n' for f in ("gsap", "ScrollTrigger", "SplitText", "CustomEase", "lenis"))
    if forms: js += '<script src="../shared/enquiry.js" defer></script>\n'
    out = mdg.head(key, crumb, extra_ld, theme="#e9e9e6", assets=f'<script>{START}</script>\n{fonts}{shot}<link rel="stylesheet" href="{ver("css/site.css")}">\n{js}'.rstrip())
    return out.replace("initial-scale=1\"", "initial-scale=1, viewport-fit=cover\"", 1)


PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-pause" d="M8.5 6.5v11M15.5 6.5v11"/><path class="i-play" d="M9 6.2v11.6l9-5.8z"/></svg>'
SOUND = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 9.8v4.4h2.9l4.1 3.3v-11L7.4 9.8z"/><path class="i-on" d="M14.6 9.2a4 4 0 0 1 0 5.6M17 6.9a7.3 7.3 0 0 1 0 10.2"/><path class="i-off" d="m15 9.7 4.6 4.6M19.6 9.7 15 14.3"/></svg>'


def header(key):
    on = lambda k: ' aria-current="page"' if k == key else (' class="is-near"' if key == "photography" and k == "make-up-hair" else "")
    links = "".join(f'<li><a href="{mdg.href(k)}"{on(k)}>{t}</a></li>' for k, t in NAV)
    sound = f'<button type="button" class="ctl" data-sound aria-pressed="false" title="Sound is off">{SOUND}<span class="vh">Sound</span></button>' if there("sound/air.m4a") else ""
    return f'''<body class="p-{key}">
<a class="skip" href="#main">Skip to main content</a>
<header class="bar">
  <div class="bar-in" data-bar>
    <a class="brand" href="./"><picture><source srcset="{A}img/logo.webp" type="image/webp"><img src="{A}img/logo.png" width="600" height="300" alt="MDG Makeup &amp; Hair" decoding="async"></picture></a>
    <nav class="nav" id="nav" aria-label="Main"><ul>{links}</ul><p class="nav-more"><a class="pill pill-blush" href="{ENQUIRE}">Enquire</a><a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a></p></nav>
    <a class="pill pill-ink bar-cta" href="{ENQUIRE}">Enquire</a>
    <div class="ctls" role="group" aria-label="Motion and sound">{sound}<button type="button" class="ctl" data-pause aria-pressed="false" title="Pause motion">{PAUSE}<span class="vh">Pause motion</span></button></div>
    <button type="button" class="burger" aria-expanded="false" aria-controls="nav"><span class="vh">Menu</span><i></i></button>
  </div>
</header>
<canvas id="set" aria-hidden="true"{f' data-src="{ver("js/set.min.js")}"' if there("js/set.min.js") else ""}></canvas>
<noscript><style>.film .still,.step{{opacity:1!important}}</style></noscript>
'''


# ------------------------------------------------------------------ pictures and films
def img(url, alt, lazy=True, extra=""):
    """An <img> from this version's own right-sized pictures."""
    w, h = mdg.size(url); load = ' loading="lazy"' if lazy else ""
    return f'<img src="{url}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"{load}{" " + extra if extra else ""}>'


def film(name, alt, cls="", stand_in=None, doors=False):
    """A photo in an arch that turns into its short film once a real frame has arrived. Poster and words stay underneath."""
    f = FILMS.get(name); leaves = '<i class="leaf leaf-l"></i><i class="leaf leaf-r"></i>' if doors else ""
    if not f: return f'<figure class="arch {cls}">{img(stand_in, alt)}{leaves}</figure>'
    small = f'<source media="(max-width: 700px)" srcset="video/{f["posterSmall"]}">' if there(f'video/{f["posterSmall"]}') else ""
    return (f'<figure class="arch {cls}" data-film="video/{f["file"]}" data-film-small="video/{f["small"]}"><picture>{small}<img src="video/{f["poster"]}" alt="{e(alt)}" width="{f["w"]}" height="{f["h"]}" '
            f'loading="lazy" decoding="async"></picture>{leaves}</figure>')


def sky():
    """The colour at the top of the two dusk stills: the footer goes on in it where it is taller than the picture."""
    out = []
    for shape in ("wide", "tall"):
        with Image.open(os.path.join(mdg.OUT, "img", "still", f"dusk-{shape}.webp")) as im:
            im = im.convert("RGB"); w, h = im.size; out.append("#%02x%02x%02x" % im.crop((0, 0, w, int(h * .04))).resize((1, 1), Image.BOX).getpixel((0, 0)))
    return f"--sky-w:{out[0]};--sky-t:{out[1]}"


def floor(shot):
    """The colour of the ground at the foot of a tall still, so words can go on below the picture on small screens without motion."""
    with Image.open(os.path.join(mdg.OUT, "img", "still", f"{shot}-tall.webp")) as im:
        im = im.convert("RGB"); w, h = im.size; r, g, b = im.crop((0, int(h * .9), w, h)).resize((1, 1), Image.BOX).getpixel((0, 0))
    return f"#{r:02x}{g:02x}{b:02x}", (r * .3 + g * .59 + b * .11)


TALL = "(max-aspect-ratio: 56/100), (max-aspect-ratio: 115/100) and (max-device-aspect-ratio: 56/100)"     # long phones; short phones and tablets use the wide picture, see css
TALL_DUSK = "(max-aspect-ratio: 115/100)"                                                   # the letters fit the upright picture on tablets too


def foot(shot):
    """The colour along the lower edge of a wide still: on upright tablets the ground goes on in it below the picture."""
    with Image.open(os.path.join(mdg.OUT, "img", "still", f"{shot}-wide.webp")) as im:
        im = im.convert("RGB"); w, h = im.size; c = im.crop((int(w * .2), int(h * .95), int(w * .8), h)).resize((1, 1), Image.BOX).getpixel((0, 0))
    if shot == "forecourt":                                                                  # its lower edge lies behind the satin; the upright picture shows the stone
        with Image.open(os.path.join(mdg.OUT, "img", "still", "forecourt-tall.webp")) as im: w, h = im.size; c = im.convert("RGB").crop((int(w * .1), int(h * .6), int(w * .9), int(h * .72))).resize((1, 1), Image.BOX).getpixel((0, 0))
    lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    while shot.split("-")[0] in ("forecourt", "arcade", "founder", "water") and .2126 * lin(c[0] / 255) + .7152 * lin(c[1] / 255) + .0722 * lin(c[2] / 255) < .42: c = tuple(min(255, round(v + (255 - v) * .06)) for v in c)     # light enough for dark words
    return "#%02x%02x%02x" % c


def tones(shot):
    """The first picture in a handful of flat colours, top to bottom, so the very first paint already has its composition."""
    out = []
    for shape in ("wide", "tall"):
        with Image.open(os.path.join(mdg.OUT, "img", "still", f"{shot}-{shape}.webp")) as im:
            im = im.convert("RGB"); w, h = im.size; col = im.crop((0, 0, int(w * .2), h)).resize((1, 24), Image.BOX); px = ["#%02x%02x%02x" % col.getpixel((0, y)) for y in range(24)]
        out.append(",".join(f"{c} {round((y + .5) / .24)}%" for y, c in enumerate(px) if y % 2 == 0 or y == 23))
    return f";--tw:linear-gradient({out[0]});--tt:linear-gradient({out[1]})"


checked = set()
def reel(shot):
    """The film that plays in this still where the live picture cannot run, and where its arches are (left, top, width, height as parts of the still).
    A still shows the first frame of its film in exactly that place. Is a still new and the arch no longer there, it is looked for and written down;
    if it cannot be found, the still stays a plain picture and says so here."""
    p = places.PLACES.get(shot); f = p and FILMS.get(p["film"])
    if not f: return ""
    if shot not in checked:
        moved = False
        for shape in ("wide", "tall"):
            pic = places.open_still(shot, shape); n = len(p[shape])
            for i, box in enumerate(p[shape]):
                film = places.frame(f["poster"], i, n)
                if places.alike(pic, box, film) >= places.GOOD: continue
                new, same = places.find(pic, film)
                if same < places.GOOD: print(f"note: {f['file']} is not to be found in the still {shot}-{shape} (likeness {same:.2f}); this still stays a picture"); return ""
                p[shape][i] = new; moved = True; print(f"{shot}-{shape} is new: the place of {f['file']} was measured again" + ("; please look at tall-cut in build/places.json" if "tall-cut" in p else ""))
        if moved: places.save()
        checked.add(shot)
    at = lambda shape: ";".join(" ".join(f"{v:g}" for v in q) for q in p[shape]); cut = f' data-cut="{" ".join(map(str, p["tall-cut"]))}"' if "tall-cut" in p else ""        # an object that stands in front of the arch
    return f' data-reel="video/{f["file"]}" data-reel-small="video/{f["small"]}" data-wide="{at("wide")}" data-tall="{at("tall")}"{cut}'


def still(shot, step=1, alt="", first=False):
    load = ' fetchpriority="high"' if first else ' loading="lazy"'
    return (f'<picture class="still{" on" if first else ""}" data-step="{step}"{reel(shot)} style="--fw:{foot(shot)}{tones(shot) if first else ""}"><source media="{TALL_DUSK if shot == "dusk" else TALL}" srcset="img/still/{shot}-tall.webp" width="860" height="1864">'
            f'<img src="img/still/{shot}-wide.webp" width="1920" height="1080" alt="{e(alt)}" decoding="async"{load}></picture>')


def step(n, words, a, b, tone="light", shot=None, cls="", more="", first=False):
    """Words that belong to one stop of the camera. a..b = the part of the shot in which they can be read."""
    ground = f' style="--floor:{floor(shot)[0]}"' if shot else ""
    return f'<article class="step on-{tone}{" " + cls if cls else ""}{" on" if first else ""}" data-step="{n}" data-from="{a}" data-to="{b}"{ground}{more}><div class="lay">\n{words}\n</div></article>'


def shot(id_, name, length, inside, tall=None, label=None, cls="", more="", first=False, under=False):
    """One section of the film. under = solid ground follows: the picture stays pinned while the ground slides over it."""
    lt = f";--lt:{tall}" if tall else ""; cls += " under" if under else ""
    return f'<section class="shot s-{name}{" " + cls if cls else ""}{" near" if first else ""}" id="{id_}" data-shot="{name}" style="--len:{length}{lt}"{" " + label if label else ""}{more}>\n<div class="stage">\n{inside}\n</div>\n</section>'


def look(full, rect, group, alt):
    """Opens a 3D picture large. In the live picture it lies over the arch itself; otherwise it is a small round button beside the words."""
    return f'<a class="hit" href="{full}" data-view="{group}" data-rect="{rect}" aria-label="Open the photo: {e(alt)}"><i aria-hidden="true"></i></a>'


def watch(cls=""):
    """The button for the film with sound. It only exists once the film does."""
    if not THE_FILM: return ""
    tall = ' data-tall="video/film-tall.mp4" data-tall-poster="video/film-tall.webp"' if there("video/film-tall.mp4") and there("video/film-tall.webp") else ""
    return f'<a class="watch {cls}" href="video/film.mp4" data-watch data-poster="video/film.webp"{tall}><i aria-hidden="true"></i><span>Watch the film</span></a>'


def ground(inside, colour="cream", cls="", more="", tag="section", edge=True):
    return f'<{tag} class="ground g-{colour}{" " + cls if cls else ""}{" has-edge" if edge else ""}"{" " + more if more else ""}><i class="sun" aria-hidden="true"><b></b></i>\n{inside}\n</{tag}>'


STATS = [("26", "years in makeup &amp; hair"), ("4", "artists in the team"), ("12", "luxury kit brands")]
def stats(cls=""):
    return f'<ul class="stats {cls}">' + "".join(f"<li><strong>{n}</strong> <span>{t}</span></li>" for n, t in STATS) + "</ul>"


READY = f'Ready to feel <br>{S("beautiful")} <br class="t">on your day?'
def ready(button=True, h=2):
    """Ready to feel beautiful on your day?"""
    acts = f'<p class="acts"><a class="pill pill-ink" href="contact">Enquire</a>{watch()}</p>' if button else ""
    return f'<p class="eyebrow">Bookings &amp; enquiries</p>\n<h{h} class="h-1" data-rise>{READY}</h{h}>\n{acts}'


def cta():
    return ground(f'<div class="wrap">{ready()}</div>', "blush", "cta")


# ------------------------------------------------------------------ forms
FORM_NOTE = '''<!-- FORM SERVICE: there is no backend yet, so shared/enquiry.js opens the visitor's email app on submit.
     To use a form service (e.g. Formspree), set action="https://formspree.io/f/XXXXXXXX" and remove data-mailto. -->'''
def field(i, label, extra, req=False, cls=""):
    return f'<div class="field{" " + cls if cls else ""}"><label for="{i}">{label}{" <span aria-hidden=true>*</span>" if req else ""}</label><input id="{i}" {extra}{" required" if req else ""}></div>'


def form(subject, inside, button, cls=""):
    return f'''{FORM_NOTE}
<form class="form {cls}" data-mailto="{e(subject)}" action="mailto:{mdg.EMAIL}" method="post" enctype="text/plain" novalidate>
{inside}
<div class="form-end"><button class="pill pill-ink" type="submit">{button}</button></div>
<p class="form-status" role="status" aria-live="polite"></p>
</form>'''


# ------------------------------------------------------------------ footer
ICON = dict(
    pin='<path d="M12 21s6.5-6.6 6.5-11.5a6.5 6.5 0 0 0-13 0C5.5 14.4 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.2"/>',
    tel='<path d="M7.2 4.5H5A1.5 1.5 0 0 0 3.5 6c0 8 6.5 14.5 14.5 14.5a1.5 1.5 0 0 0 1.5-1.5v-2.3l-4.2-1.5-1.8 1.8a12 12 0 0 1-5.5-5.5l1.8-1.8z"/>',
    mail='<path d="M3.5 6h17v12h-17z"/><path d="m3.5 7 8.5 6 8.5-6"/>',
    insta='<rect x="4" y="4" width="16" height="16" rx="4.5"/><circle cx="12" cy="12" r="3.7"/><path d="M16.6 7.4h.01"/>')
icon = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'


def footer(live=False):
    li = lambda keys: "".join(f'<li><a href="{mdg.href(k)}">{t}</a></li>' for k, t in keys)
    return f'''<footer class="foot"{' data-foot="dusk"' if live else ""} style="{sky()}">
  <div class="foot-pic" aria-hidden="true"><picture><source media="(max-aspect-ratio: 115/100)" srcset="img/still/dusk-tall.webp" width="860" height="1864"><img src="img/still/dusk-wide.webp" width="1920" height="1080" alt="" loading="lazy" decoding="async"></picture></div>
  <div class="foot-in">
    <nav class="foot-nav" aria-label="Footer">
      <div><p class="label">Quick links</p><ul>{li([("index", "Home"), ("about-us", "About Us"), ("our-services", "Our Services"), ("our-pricing", "Our Pricing")])}</ul></div>
      <div><p class="label">Our work</p><ul>{li([("make-up-hair", "Make-up &amp; Hair"), ("photography", "Photography"), ("contact", "Contact Us")])}</ul></div>
    </nav>
    <div class="foot-touch"><p class="label">Get in touch</p>
      <ul>
        <li>{icon("pin")}<span>{mdg.AREA}</span></li>
        <li>{icon("tel")}<a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a></li>
        <li>{icon("mail")}<a href="mailto:{mdg.EMAIL}">{mdg.EMAIL}</a></li>
        <li class="follow"><span>Please follow us:</span><a href="{mdg.INSTA}" target="_blank" rel="noopener" aria-label="Instagram, @mdg_makeup_hair (opens in a new tab)">{icon("insta")}</a></li>
      </ul>
    </div>
  </div>
  <p class="foot-end">&copy; 2025 Marike De Groot. All Rights Reserved.</p>
</footer>
</body>
</html>
'''
