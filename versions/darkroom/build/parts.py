"""Shared pieces (film frames, prints, header, footer) and the home page of the Darkroom design."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
import mdg; OUT = mdg.setup(__file__)
from mdg import e, A, photo, href, PAGES, EXTRAS
from marks import mark

e_ = e
sz = lambda url: mdg.size(url)

# ---------------------------------------------------------------- pieces
# where to look in a photo when a film frame has to crop it (object-position)
FOCUS = {"make-up-hair-007": "42% 30%", "make-up-hair-021": "66% 50%", "make-up-hair-023": "30% 50%", "make-up-hair-028": "62% 50%", "make-up-hair-048": "62% 40%",
         "make-up-hair-049": "44% 50%", "make-up-hair-121": "42% 50%", "make-up-hair-135": "50% 50%", "make-up-hair-119": "50% 40%", "make-up-hair-020": "70% 50%", "photography-030": "50% 50%"}
SCREENSHOTS = {"photography-023"}  # saved from a phone screen: link to our clean crop instead
name = lambda p: os.path.basename(p["file"]).rsplit(".", 1)[0]
num = lambda p: name(p).rsplit("-", 1)[1].lstrip("0")

def fr(p, marks="", lazy=True, edge=""):
    """One film frame: a link to the full photo, its number printed on the film edge. Portraits are half-frames, landscapes full frames."""
    n = name(p); s = f"img/s/{n}.webp"; l = f"img/l/{n}.webp"; w, h = sz(s); W, H = sz(l); wide = W / H > 1.2
    cls = "fr wide" if wide else "fr"; pos = FOCUS.get(n, "50% 50%" if wide else "50% 22%")
    note = f'<span class="edge" aria-hidden="true"><b>{num(p)}</b>{edge}</span><span class="edge low" aria-hidden="true"><b>{num(p)}A</b></span>'
    return (f'<li class="{cls}" data-c="{p["category"]}" style="--p:{pos}"><a href="{l if n in SCREENSHOTS else A + p["file"]}" data-l="{l}" data-w="{W}" data-h="{H}">'
            f'<img src="{s}" alt="{e(p["alt"])}" width="{w}" height="{h}" decoding="async"{" loading=lazy" if lazy else ""}></a>{note}{marks}</li>')

def ringed(text="", seed=1, wide=False, at="tr"):
    w, h = (330, 236) if wide else (186, 236)
    return mark("ring", w, h, 7, seed, "ring") + (f'<span class="hand note {at}" aria-hidden="true">{text}</span>' if text else "")
def ticked(seed=1): return mark("tick", 74, 66, 9, seed, "tick")

def prnt(key, alt, cls="", sizes="(max-width: 800px) 92vw, 46vw", lazy=True, extra=""):
    """A print from img/p with phone and desktop sizes"""
    j = f"img/p/{key}.jpg"; w, h = sz(j); wb, m = f"img/p/{key}.webp", f"img/p/{key}-m.webp"; mw, _ = sz(m)
    srcset = f"{m} {mw}w, {wb} {w}w" if mw < w else f"{wb} {w}w"
    return (f'<picture class="{cls}"><source srcset="{srcset}" sizes="{sizes}" type="image/webp"><img src="{j}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"'
            f'{" loading=lazy" if lazy else " fetchpriority=high"}{extra}></picture>')

ALT = lambda n, g="make-up-hair": photo(n, g)["alt"]

CORD = '''<button class="cord" type="button" aria-pressed="false" data-cord><span class="cord-line" aria-hidden="true"></span><span class="cord-text">Lights</span></button>'''

def header(key):
    items = "".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in mdg.ORDER if k not in ("index", "contact"))
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="top" data-top>
  <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home"><span></span></a>
  <nav class="nav" aria-label="Main"><ul>{items}</ul></nav>
  <a class="ask" href="contact#enquire">Enquire</a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
</header>
<dialog class="menu" id="menu" aria-label="Menu"><button class="menu-x" type="button">Close</button>
  <ul>{"".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in mdg.ORDER)}</ul>
  <p><a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a></p></dialog>
'''

def footer(key):
    items = "".join(f'<li><a href="{href(k)}">{PAGES[k]["nav"]}</a></li>' for k in mdg.ORDER)
    ask = "" if key == "contact" else '''<p class="last-line"><a href="contact#enquire">Enquire about your date</a></p>'''
    return f'''<footer class="tail">
  <div class="leader" aria-hidden="true"></div>
  <div class="tail-in">
    {ask}
    <div class="tail-cols">
      <address>
        <a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a><br>
        <a href="mailto:{mdg.EMAIL}">{mdg.EMAIL}</a><br>
        <a href="{mdg.INSTA}" rel="noopener">@mdg_makeup_hair</a><br>
        {mdg.AREA}
      </address>
      <nav aria-label="Footer"><ul>{items}</ul></nav>
      <p class="fine">© 2025 Marike De Groot. All Rights Reserved.</p>
    </div>
  </div>
</footer>
<div class="safe-glass" aria-hidden="true"></div>
<dialog class="viewer" aria-label="Photo viewer"><div class="v-stage"><img alt="" width="3" height="4"></div>
  <p class="v-cap"></p><p class="v-n" aria-live="polite"></p>
  <button class="v-x" type="button">Close</button><button class="v-prev" type="button" aria-label="Previous photo"><svg viewBox="0 0 40 24" aria-hidden="true"><path d="M39 12H3M13 2 3 12l10 10"/></svg></button><button class="v-next" type="button" aria-label="Next photo"><svg viewBox="0 0 40 24" aria-hidden="true"><path d="M1 12h36M27 2l10 10-10 10"/></svg></button></dialog>
'''

def page(key, body, cls="", crumb=None, extra_ld=(), scripts=(), preload="", theme="#f1f4f5"):
    assets = f'''<link rel="preload" href="fonts/sofia-xcond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/sofia-semi.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="css/site.css">
<script src="js/site.js" defer></script>''' + "".join(f'\n<script src="{s}" defer></script>' for s in scripts)
    return (mdg.head(key, crumb, extra_ld, theme=theme, scheme="light", assets=assets)
            + f'<body class="p-{key} {cls}">\n{header(key)}<main id="main">\n{body}\n</main>\n{footer(key)}</body>\n</html>\n')

# the red pencil notes say only what the picture shows
N = lambda n: photo(n)
def strip(frames, cat="", label=""):
    return f'<ul class="strip" data-cat="{cat}"{f" aria-label={chr(34)}{label}{chr(34)}" if label else ""}>{"".join(frames)}</ul>'

def table(strips, id_, intro=""):
    return f'''<div class="table" id="{id_}" data-table>
  <div class="sheet">{"".join(strips)}</div>
</div>'''

# ---------------------------------------------------------------- home
SERVICES = [  # name, anchor, line, price, photo group/number, focus
    ("Bridal", "bridal", "Brides, bridal party and mothers, with weekday trials.", "Bride hair & makeup $395", "p011", ALT("011", "photography"), "50% 22%"),
    ("Formals & events", "formals", "Formals, galas, conferences and birthdays.", "Makeup $170, hair & makeup from $340", "m095", ALT("095"), "60% 34%"),
    ("Editorial", "editorial", "Campaigns, fashion editorials and test shoots.", "Quoted for each shoot", "m028", ALT("028"), "50% 42%"),
    ("Hairstyling", "hairstyling", "Long, short and fine hair, extensions and padding.", "From $170", "m046", ALT("046"), "50% 36%"),
    ("Photography", "photography", "Portraits, branding and milestones, by Marike.", "Can be combined with makeup & hair", "p013", ALT("013", "photography"), "50% 60%"),
]

def gate():
    fs = ""
    for i, (n, a, line, price, key, alt, pos) in enumerate(SERVICES):
        im = prnt(key, alt, sizes="(max-width: 800px) 90vw, 80vh", extra=f' style="object-position:{pos}"')
        neg = prnt(key, "", sizes="(max-width: 800px) 90vw, 80vh", extra=f' style="object-position:{pos}"')
        fs += f'''<li class="neg"><div class="neg-film"><div class="neg-pic"><div class="neg-n" aria-hidden="true">{neg}</div><div class="neg-p">{im}</div></div></div>
  <div class="neg-t"><h3><a href="our-services#{a}">{e(n)}</a></h3><p>{line}<br>{e(price)}</p></div></li>'''
    return f'''<section class="gate" data-gate aria-labelledby="gate-h"><div class="gate-pin"><div class="gate-track">
  <div class="gate-first"><h2 id="gate-h">Makeup, hair and photography</h2><p>We come to you, wherever you are getting ready. Each of these has its own page of detail and prices.</p></div>
  <ul class="gate-film">{fs}</ul></div></div></section>'''

def home():
    P = lambda *a: [fr(N(x)) if isinstance(x, str) else fr(N(x[0]), x[1]) for x in a]
    strips = [
        strip(P("009", "076", ("047", ringed("Red lip", 3)), "014", "098", "103", ("075", ticked(4)), "056", "109", "140"), "bridal", "Bridal"),
        strip(P(("041", ringed("Hair up", 5)), "017", "046", "062", ("135", ringed("Fresh flowers", 9)), "067", "124", "106", ("061", ticked(8)), "130", "043"), "hair", "Hair"),
        strip(P("033", ("079", ringed("Bridal party", 12, True)), "008", "101", "138", "069", ("068", ticked(2)), "037"), "bridal-party", "Bridal party"),
        strip(P("032", "095", ("091", ringed("Formal", 21)), "050", "118", "073", "120", ("082", ringed("Short hair", 33)), "123", "125", "039"), "formal-event", "Formals and events"),
        strip(P("114", "027", ("028", ticked(6)), "113", "117", "024", ("132", ringed("Braid", 41)), "025", "112", "107"), "editorial", "Editorial"),
    ]
    hero = f'''<section class="hero" data-hero aria-labelledby="h1">
  <div class="hero-pin">
    <div class="hero-pic" aria-hidden="true"><picture>
      <source media="(max-aspect-ratio: 21/20)" srcset="img/tray-tall.webp" type="image/webp"><source srcset="img/tray-wide.webp" type="image/webp"><img src="img/tray-wide.jpg" alt="" width="1600" height="1000" fetchpriority="high" decoding="async"></picture></div>
    <canvas class="hero-gl" aria-hidden="true"></canvas>
    {CORD}
    <div class="hero-text">
      <h1 id="h1"><span>Mobile</span> <span>bridal hair</span> <span>&amp; makeup,</span> <span class="ul">Brisbane{mark("line", 460, 26, 11, 5, "under")}</span></h1>
      <p>Marike de Groot has 26 years in makeup and hair. She and her team come to you, across Greater Brisbane &amp; surrounds.</p>
      <p class="go"><a href="contact#enquire">Enquire about your date</a> <a href="our-pricing">See the prices</a></p>
    </div>
    <button class="still" type="button" aria-pressed="false" hidden>Still the water</button>
  </div>
</section>'''
    tests = "".join(f'''<li><div class="band" style="--i:{i}">{prnt(k, alt, sizes="(max-width: 800px) 100vw, 25vw")}<i aria-hidden="true"></i></div><blockquote><p>{e(q)}</p><footer>{n}</footer></blockquote></li>''' for i, (k, n, q, alt) in enumerate(mdg.TESTIMONIALS))
    pr = [("Bride, hair & makeup", "$395"), ("Bridal party, hair & makeup", "$275 each"), ("Mother, hair & makeup", "$260"), ("Bridal trial", "$300"), ("Formal makeup", "$170"), ("Formal hair & makeup", "from $340")]
    body = f'''{hero}
<section class="light" aria-labelledby="light-h">
  <div class="light-head"><h2 id="light-h">Bridal hair and makeup, frame by frame</h2>
  <p class="how"><span class="how-m">Drag the film around the lightbox. Press a frame to open it.</span><span class="how-t">Swipe a strip and tap a frame to open it. Press and hold for the loupe.</span><span class="how-p">Open any frame to see it full size.</span></p></div>
  {table(strips, "home-table")}
  <p class="after"><a class="big-link" href="make-up-hair">See all {len(mdg.PORTFOLIO)} frames</a></p>
</section>
<section class="who" aria-labelledby="who-h">
  <figure class="print who-print" data-test>{prnt("marike", mdg.TEAM[0][4], sizes="(max-width: 800px) 74vw, 34vw")}</figure>
  <div class="who-text"><h2 id="who-h">An artist who also works behind the camera</h2>
  <p>Marike has worked in South Africa, Melbourne and now Brisbane. She also spent four years at a photo studio in South Africa, and has worked on advertising and fashion campaigns.</p>
  <p>Her signature is soft glam, beautiful skin and hair that feels effortless, tailored to the woman wearing it. Alyssa, Darlene and Emma work alongside her.</p>
  <p class="go"><a href="about-us">Meet the team</a></p></div>
</section>
{gate()}
<section class="cost" aria-labelledby="cost-h">
  <div class="cost-l"><h2 id="cost-h">What it costs</h2><p>Straight from our 2027 price list. Travel starts from $55 and is quoted by location.</p><p class="go"><a href="our-pricing">Tick what you need and see an estimate</a></p></div>
  <dl class="cost-r">{"".join(f"<div><dt>{e(a)}</dt><dd>{b}</dd></div>" for a, b in pr)}</dl>
</section>
<section class="said" aria-labelledby="said-h"><h2 id="said-h">In their words</h2><ul class="bands" data-bands>{tests}</ul></section>
<section class="reel" aria-labelledby="reel-h" data-reel><div class="reel-film"><video muted loop playsinline preload="none" poster="img/reel.webp" width="1536" height="910" aria-label="Showreel: three clients with finished makeup and hair"><source src="{A}video/hero.mp4" type="video/mp4"></video></div>
  <div class="reel-foot"><h2 id="reel-h">Recent makeup and hair, moving</h2><button type="button" class="reel-btn">Play</button></div></section>'''
    preload = '''<link rel="preload" as="image" href="img/tray-wide.webp" type="image/webp" media="(min-aspect-ratio: 21/20)" fetchpriority="high">
<link rel="preload" as="image" href="img/tray-tall.webp" type="image/webp" media="(max-aspect-ratio: 21/20)" fetchpriority="high">
'''
    return page("index", body, "has-hero", scripts=("js/table.js", "js/home.js"), preload=preload, theme="#0b0204")
