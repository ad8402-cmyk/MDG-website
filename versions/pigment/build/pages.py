import os, hashlib, json
import mdg, palette
from mdg import e, href, PAGES, ORDER, A, V
SHADES = palette.SHADES

def ver(f):
    p = os.path.join(mdg.OUT, f)
    return f + "?v=" + hashlib.md5(open(p, "rb").read()).hexdigest()[:8] if os.path.exists(p) else f

def assets(js=(), preload=()):
    g = "".join(f'<script src="{V}{x}.min.js" defer></script>\n' for x in js if not x.endswith(".js"))
    own = "".join(f'<script src="{ver(x)}" defer></script>\n' for x in js if x.endswith(".js"))
    return ('<script>try{var s=localStorage.getItem("mdg-shade");if(s)document.documentElement.dataset.shade=s}catch(e){}</script>\n'
        '<link rel="preload" href="fonts/darker-grotesque-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
        '<link rel="preload" href="fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>\n'
        + "".join(preload) + f'<link rel="stylesheet" href="{ver("css/shades.css")}">\n<link rel="stylesheet" href="{ver("css/style.css")}">\n{g}{own}')

def img(name, alt, sizes="100vw", cls="", lazy=True, pos=None):
    """A photo from our own img/ folder, cut to several widths by photos.py."""
    ws = sorted(int(f[len(name) + 1:-5]) for f in os.listdir(os.path.join(mdg.OUT, "img")) if f.startswith(name + "-") and f.endswith(".webp") and f[len(name) + 1:-5].isdigit())
    big = f"img/{name}-{ws[-1]}.jpg"; w, h = mdg.size(big)
    s = lambda x: ", ".join(f"img/{name}-{i}.{x} {i}w" for i in ws)
    st = f' style="object-position:{pos}"' if pos else ""
    return (f'<picture><source type="image/webp" srcset="{s("webp")}" sizes="{sizes}"><img src="{big}" srcset="{s("jpg")}" sizes="{sizes}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"'
        + (' loading="lazy"' if lazy else ' fetchpriority="high"') + (f' class="{cls}"' if cls else "") + st + "></picture>")


FORMS = ("petal", "mark", "weave")
def pans(cls="", legend="Pick your shade", extra=""):
    items = "".join(f'<label class="pan s-{k}"><input type="radio" name="shade" value="{k}"{" checked" if k == "coral" else ""}><span class="tin"><span class="mat pan-{FORMS[i % 3]}"></span></span><span class="pan-name">{n}</span></label>' for i, (k, (n, _)) in enumerate(SHADES.items()))
    return f'<fieldset class="pans {cls}" data-shades><legend>{legend}</legend><div class="pan-row">{items}{extra}</div></fieldset>'

def header(key):
    links = "".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in ORDER if k not in ("index", "contact"))
    strips = "".join(f'<li><a class="f{i % 5 + 1}" href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for i, k in enumerate(ORDER))
    return f"""<body class="page-{key}">
<a class="skip" href="#main">Skip to content</a>
<header class="top" data-top>
  <a class="brand" href="./" aria-label="MDG Makeup &amp; Hair, home"><img src="{A}img/logo.png" alt="" width="600" height="300"></a>
  <nav class="top-nav" aria-label="Main"><ul>{links}</ul></nav>
  <a class="top-menu" href="#foot-nav" data-menu>Menu</a>
  <a class="top-ask" href="contact#enquire">Enquire</a>
</header>
<dialog class="menu" data-menu-panel aria-label="Menu"><button class="menu-shut" type="button" data-menu-shut>Close</button><nav aria-label="Menu"><ul>{strips}</ul></nav></dialog>
"""

def footer(key):
    links = "".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in ORDER)
    shade = "" if key == "index" else pans("pans-foot", "Change the shade of this site")
    return f"""<footer class="foot">
  {shade}
  <div class="foot-in">
    <address><a class="foot-tel" href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a>
      <a href="mailto:{mdg.EMAIL}">{mdg.EMAIL}</a>
      <a href="{mdg.INSTA}" rel="noopener">@mdg_makeup_hair on Instagram</a>
      <span>Mobile across {mdg.AREA}</span></address>
    <nav id="foot-nav" aria-label="Footer"><ul>{links}</ul></nav>
  </div>
  <p class="foot-end">© 2025 Marike De Groot. All Rights Reserved.</p>
</footer>
</body>
</html>
"""

strokes = lambda n: "".join(f'<i class="mat stroke-{i % 3 + 1}"></i>' for i in range(n))
def cover(section, nxt):
    """The section stays put while thick strokes of the next colour are laid over it."""
    return f'<div class="cover {nxt}" data-cover><div class="cover-in">{section}<div class="paint {nxt}" aria-hidden="true">{strokes(5)}<b></b></div></div></div>'
def edge(cls):
    """Two strokes of the coming colour painted over the join between sections."""
    return f'<div class="edge {cls}" aria-hidden="true">{strokes(2)}</div>'
def ask(cls, title="Tell us the date", text=None, photo=None):
    text = text or f"Send us your date, where you will be and who is getting ready, or call Marike on {mdg.PHONE_DISPLAY}."
    ph = img(*photo) if photo else ""
    return f"""<section class="ask {cls}">
  <div class="ask-say"><h2 class="huge">{title}</h2><p class="lead">{text}</p>
  <p class="acts"><a class="block" href="contact#enquire">Enquire</a><a class="line" href="{mdg.PHONE_HREF}">Call {mdg.PHONE_DISPLAY}</a></p></div>
  <div class="ask-photo">{ph}</div>
</section>"""
P = lambda n, g="make-up-hair": mdg.photo(n, g)["alt"]

SERVICES = [  # anchor, texture, name, one line, price line
    ("bridal", "cream", "Bridal", "Brides, bridal parties and mothers, plus trials beforehand.", "Bride hair &amp; makeup $395"),
    ("formals", "shimmer", "Formals &amp; events", "Formals, galas, end-of-year functions, birthdays and glam bars.", "Makeup $170, hair &amp; makeup from $340"),
    ("editorial", "gloss", "Editorial", "Fashion editorials, campaigns, test shoots and branding shoots.", "Quoted individually"),
    ("hairstyling", "powder", "Hairstyling", "Long and shorter styles, extensions, padding and fine hair.", "From $170"),
    ("photography", "matte", "Photography", "Branding, milestone birthdays, formals, family and small weddings.", "Quoted individually"),
]
FIELD = {"bridal": "f4", "formals": "f5", "editorial": "f1", "hairstyling": "f3", "photography": "f2"}

def home():
    hero = f"""<section class="hero f1" data-powder data-strokes=".12,.19 .42,.12 .84,.22 .55,.34 .2,.36 .5,.47 .86,.44|.2,.86 .42,.8 .72,.7 .74,.8 .4,.92 .6,.9">
  <h1 class="hero-type"><span class="big" data-letter>Bridal</span> <span class="big" data-letter>makeup</span> <span class="big" data-letter>&amp; hair</span><span class="vh">,</span> <span class="mid" data-letter>mobile in Brisbane</span></h1>
  <div class="hero-photo" data-powder-photo>{img("hero", P("089"), "(min-width: 900px) 49vw, 100vw", lazy=False, pos="60% 78%")}<span class="mat drift" aria-hidden="true"></span></div>
  <div class="hero-say" data-clear><p>A mobile team led by Marike de Groot. We come to you, across {mdg.AREA}.</p><p class="acts"><a class="block" href="contact#enquire">Enquire</a><a class="line" href="our-pricing">See prices</a></p></div>
  <canvas aria-hidden="true"></canvas>
</section>
<div class="tray">{pans(extra='<button class="pan pan-again" type="button" data-dust><span class="tin"><svg viewBox="0 0 40 40" width="40" height="40" aria-hidden="true"><path d="M32 20a12 12 0 1 1-4-9M32 5v8h-8" fill="none" stroke="currentColor" stroke-width="3"/></svg></span><span class="pan-name">Dust again</span></button>')}</div>"""
    sw = "".join(f"""<li class="sw {FIELD[a]}"><a class="sw-a" href="our-services#{a}"><span class="sw-run"><span class="mat smear-{t}"></span><span class="sw-name">{n}</span></span></a><p class="sw-note">{l} <b>{pr}</b></p></li>""" for a, t, n, l, pr in SERVICES)
    says = "".join(f'<figure class="say {c}"><blockquote><p>{e(q)}</p></blockquote><figcaption>{n}</figcaption></figure>' for (_, n, q, _), c in zip(mdg.TESTIMONIALS, ("f4", "f3", "f1", "f2")))
    skin = f"""<section class="split f2 skin">
  <div class="split-photo">{img("skin", P("044"), "(min-width: 900px) 46vw, 100vw")}</div>
  <div class="split-say"><h2 class="huge">Skin that still looks like skin</h2>
  <p class="lead">We create beautiful makeup and hair that suits your features, your style and the occasion, and that lasts. A carefully chosen luxury kit and a calm, friendly approach come to your door, so you can relax and enjoy getting ready.</p>
  <p class="acts"><a class="block" href="about-us">Meet the team</a></p></div>
</section>"""
    marike = f"""<section class="split flip f3 marike">
  <div class="split-photo">{img("marike", mdg.TEAM[0][4], "(min-width: 900px) 46vw, 100vw", pos="60% 20%")}</div>
  <div class="split-say"><h2 class="huge">Marike de Groot</h2>
  <blockquote class="lead"><p>I’ve built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions.</p></blockquote>
  <p>Marike founded MDG after working in South Africa and Melbourne, and has 26 years in makeup and hair. Alyssa, Darlene and Emma work alongside her, whether it is one client or a whole bridal party.</p>
  <p class="acts"><a class="block" href="about-us">Our story</a></p></div>
</section>"""
    return mdg.head("index", theme=SHADES["coral"][1], assets=assets(("gsap", "ScrollTrigger", "js/site.js", "js/hero.js"))) + header("index") + f"""<main id="main">
{cover(hero, "f2")}
{skin}
<section class="swatches paper" id="services">
  <h2 class="huge">What we do</h2>
  <ul>{sw}</ul>
</section>
{edge("f3")}
{marike}
{edge("f1")}
<section class="reel f1">
  <h2 class="huge">See it move</h2>
  <div class="reel-smear"><video src="{A}video/hero.mp4" poster="{A}img/hero-poster.webp" width="1536" height="910" muted loop playsinline preload="none" data-reel aria-label="Three clients turning to show finished makeup and hair"></video></div>
  <p class="acts"><button class="block" type="button" data-reel-toggle hidden>Pause</button><a class="line" href="make-up-hair">See the portfolio</a></p>
</section>
<section class="three f5">
  <h2 class="huge">Prices, plainly</h2>
  <ul class="slabs three-slabs">
    <li><a class="slab s-raspberry" href="our-pricing#bridal"><span class="mat slab-0"></span><span class="slab-name">Bride, hair &amp; makeup</span><span class="slab-price">$395</span></a></li>
    <li><a class="slab s-peach" href="our-pricing#formals"><span class="mat slab-1"></span><span class="slab-name">Formal makeup</span><span class="slab-price">$170</span></a></li>
    <li><a class="slab s-oxblood" href="our-pricing#travel"><span class="mat slab-2"></span><span class="slab-name">Travel to you, from</span><span class="slab-price">$55</span></a></li>
  </ul>
  <p class="acts"><a class="block" href="our-pricing">Open the full price list</a></p>
</section>
<section class="says" aria-labelledby="says-h"><h2 id="says-h" class="vh">What clients say</h2>{says}</section>
{ask("f4", photo=("veil", P("056"), "(min-width: 900px) 46vw, 100vw"))}
</main>
""" + footer("index")


# ---------------------------------------------------------------- services
def services():
    falls = "".join(f"""<li class="{FIELD[a]}" style="--len:{ln}"><a href="#{a}"><span class="fall-run"><span class="fall-turn"><span class="mat smear-{t}"></span><span class="fall-name">{n}</span></span></span></a></li>"""
        for (a, t, n, _, _), ln in zip(SERVICES, ("82%", "95%", "76%", "92%", "99%")))
    def block(i, a, field, stroke, photo, body):
        t, n = SERVICES[i][1], SERVICES[i][2]
        return f"""<section class="serv {field}{" flip" if i % 2 else ""}" id="{a}">
  <div class="serv-photo">{photo}</div>
  <div class="serv-say"><div class="swipe {stroke}"><span class="mat smear-{t}"></span><h2>{n}</h2></div>{body}</div>
</section>"""
    li = lambda xs: '<ul class="plain">' + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    big = "(min-width: 900px) 46vw, 100vw"
    return mdg.head("our-services", "Services", theme=SHADES["coral"][1], assets=assets(("gsap", "ScrollTrigger", "js/site.js"))) + header("our-services") + f"""<main id="main">
<section class="fall paper">
  <h1 class="huge">Makeup &amp; hair services in&nbsp;Brisbane</h1>
  <ul>{falls}</ul>
</section>
{block(0, "bridal", "f2", "f4", img("bridal", P("109"), big, pos="50% 30%"), f"""
  <p class="lead">Bridal makeup and hair that lasts all day and night, applied to suit your features and your style. We look after brides, bridal parties and mothers, and travel to wherever you are getting ready.</p>
  {li(mdg.EXTRAS["bridal_includes"])}
  <p>Bride hair &amp; makeup is $395 and bridal party is $275 per person. {mdg.EXTRAS["bridal_trials"]}</p>
  <p class="acts"><a class="block" href="our-pricing#bridal">Bridal prices</a><a class="line" href="make-up-hair#bridal">Bridal portfolio</a></p>""")}
{block(1, "formals", "f3", "f5", img("formals", P("123"), big, pos="50% 20%"), f"""
  <p class="lead">Polished, long-lasting looks for school formals and semi-formals, galas, end-of-year functions, conferences and birthdays. We also run glam bars.</p>
  {li(mdg.EXTRAS["formal_includes"])}
  <p>Makeup is $170, hairstyling is from $170, and both together are from $340.</p>
  <p class="acts"><a class="block" href="our-pricing#formals">Formal prices</a><a class="line" href="make-up-hair#formal-event">Formals portfolio</a></p>""")}
{block(2, "editorial", "f4", "f1", img("editorial", P("132"), big, pos="60% 40%"), f"""
  <p class="lead">Makeup and hair for fashion editorials, campaigns, modelling test shoots and branding shoots, from an artist who has also worked behind the camera.</p>
  {li(["Fashion editorials", "Campaigns", "Modelling test shoots", "Branding shoots"])}
  <p>Every shoot is different, so each one is quoted individually.</p>
  <p class="acts"><a class="block" href="contact#enquire">Ask for a quote</a><a class="line" href="make-up-hair#editorial">Editorial portfolio</a></p>""")}
{block(3, "hairstyling", "f1", "f3", img("hair", P("040"), big, pos="60% 35%"), f"""
  <p class="lead">Advanced hairstyling for long and shorter styles. Extensions, padding and fine hair are our specialities.</p>
  {li(["Long styles", "Shorter styles", "Clip-in extensions", "Padding", "Fine hair", "Veil placement"])}
  <p>Styling for formals and events starts from $170, with clip-in placement +$30 and extra-long or very thick hair +$30.</p>
  <p class="acts"><a class="block" href="our-pricing#formals">Hair prices</a><a class="line" href="make-up-hair#hair">Hair portfolio</a></p>""")}
{block(4, "photography", "f5", "f2", img("photography", P("021", "photography"), big, pos="50% 15%"), f"""
  <p class="lead">Marike also photographs. Bring makeup, hair and creative direction to the same shoot and it becomes a one-stop shop.</p>
  {li(["Branding and content", "Milestone birthdays", "Formals", "Family", "Boudoir", "Small weddings"])}
  <p>Photography is quoted individually.</p>
  <p class="acts"><a class="block" href="photography">See the photography</a><a class="line" href="contact#enquire">Enquire</a></p>""")}
{ask("f2", "Which one is yours?", photo=("peony", P("103"), "(min-width: 900px) 46vw, 100vw", "", True, "50% 70%"))}
</main>
""" + footer("our-services")

# ---------------------------------------------------------------- pricing
def money(p): return int(p.replace("$", "").replace("+", ""))
def pricing():
    B, F, X = mdg.BRIDAL_PRICES, mdg.FORMAL_PRICES, mdg.EXTRAS
    short = lambda n: e(n.replace(" · ", ", "))
    pans_ = [  # css width, shade, plain name for the running list, label, price, unit, single service?
        ("w5", "raspberry", "bride", B[0]), ("w4", "peach", "bridal party", B[1]), ("", "oxblood", "mother", B[2]),
        ("w4", "tangerine", "trial", B[5]), ("", "nude", "flower girl", ("Flower girl", X["bridal_extras"][2][1])),
        ("", "brick", "bride makeup only", B[3]), ("", "coral", "bride hair only", B[4]),
        ("", "plum", "formal makeup", ("Formals · makeup", *F[0][1:])), ("", "bronze", "formal hairstyling", ("Formals · hairstyling", *F[1][1:])),
        ("w6", "peach", "formal hair & makeup", ("Formals · hair & makeup", *F[2][1:]))]
    def slab(w, sh, plain, row):
        n, p, u = (*row, "")[:3]; pre = '<small class="slab-unit">from</small> ' if u == "from" else ""; post = f'<small class="slab-unit post">{u}</small>' if u and u != "from" else ""
        return f"""<li class="{w}"><button class="slab s-{sh}" type="button" data-price="{money(p)}" data-name="{e(plain)}"{" data-from" if u == "from" else ""}{" data-single" if "only" in plain else ""}><span class="mat slab-0"></span><span class="slab-name">{short(n)}</span><span class="slab-price">{pre}{p}{post}</span></button></li>"""
    case = "".join(slab(*x) for x in pans_) + f"""<li class="w6"><a class="slab s-raspberry" href="#travel"><span class="mat slab-0"></span><span class="slab-name">Travel to you, quoted by location</span><span class="slab-price"><small class="slab-unit">from</small> $55</span></a></li>"""
    def table(cap, rows):
        tr = "".join(f'<tr><th scope="row">{short(r[0])}</th><td>{"<small>" + r[2] + "</small>" if len(r) > 2 else ""}{r[1]}</td></tr>' for r in rows)
        return f'<table><caption class="vh">{cap}</caption><tbody>{tr}</tbody></table>'
    inc = lambda xs: ", ".join(x[0].lower() + x[1:] for x in xs[:-1]) + " and " + xs[-1][0].lower() + xs[-1][1:]
    faq = "".join(f"<div><dt>{e(q)}</dt><dd>{e(a)}</dd></div>" for q, a in mdg.FAQ)
    return mdg.head("our-pricing", "Pricing", extra_ld=[mdg.faq_ld()], theme=SHADES["coral"][1], assets=assets(("gsap", "ScrollTrigger", "js/site.js", "js/prices.js"))) + header("our-pricing") + f"""<main id="main">
<section class="price-top f1">
  <h1 class="huge">Our price list</h1>
  <p class="lead">2027 prices for Greater Brisbane &amp; surrounds.<span class="js-only"> Press a pan for each person getting ready and the palette adds them up.</span></p>
  <ul class="slabs case" data-case>{case}</ul>
  <div class="sum" data-sum><div aria-live="polite"><p class="sum-total" data-total>$0</p><p data-list>Nothing pressed yet.</p></div>
    <p class="acts"><a class="block" href="contact#enquire" data-take>Enquire with this list</a><button class="line plainb" type="button" data-clear-all>Start again</button></p></div>
</section>
<section class="rates f2" id="bridal">
  <div><h2 class="huge">Bridal</h2><div class="rates-notes"><p class="lead">Hair &amp; makeup for your wedding day.</p><p>Your appointment includes {inc(X["bridal_includes"])}.</p><p>{X["bridal_minimum"]}</p><p>{X["bridal_trials"]}</p></div></div>
  {table("Bridal prices", list(B) + list(X["bridal_extras"]))}
</section>
<section class="rates f3" id="formals">
  <div><h2 class="huge">Formals &amp; events</h2><div class="rates-notes"><p class="lead">Semi-formals, formals &amp; special occasions.</p><p>Your appointment includes {inc(X["formal_includes"])}.</p></div></div>
  {table("Formals and events prices", F)}
</section>
<section class="rates f4" id="travel">
  <div><h2 class="huge">Travel &amp; booking</h2><div class="rates-notes"><p>{X["travel_note"]}</p><p>{X["deposit"]}</p><p class="acts"><a class="block" href="contact#enquire">Check your date</a></p></div></div>
  {table("Travel and booking prices", list(X["travel"]) + list(X["early"]))}
</section>
<section class="faq paper" id="faq"><h2 class="huge">Good to know</h2><dl>{faq}</dl></section>
{ask("f5", photo=("veil", P("056"), "(min-width: 900px) 46vw, 100vw"))}
</main>
""" + footer("our-pricing")

# ---------------------------------------------------------------- portfolio and photography
ACC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "accents.json")))
def by_hue(ps): return sorted(ps, key=lambda p: (1, -ACC[p["file"]][1]) if ACC[p["file"]][2] < .045 else (0, (ACC[p["file"]][3] - 330) % 360))
def wall(ps, cls="", bigs=(), eager=6):
    out = []
    order = {p["file"]: i for i, p in enumerate(ps)}
    for i, p in enumerate(ps):
        c = ACC[p["file"]][0]; n = os.path.splitext(os.path.basename(p["file"]))[0]; g = i in bigs; t = "gallery/thumbs/" + n + ".jpg"
        w, h = mdg.size(A + t)
        im = f'<picture><source type="image/webp" srcset="{A}gallery/thumbs/{n}.webp"><img src="{A}{t}" alt="{e(p["alt"])}" width="{w}" height="{h}" decoding="async" loading="lazy"></picture>'
        out.append(f'<a class="shot{" big" if g else ""}" href="{A}{p["file"]}" data-cat="{p["category"]}" data-n="{i}" style="--c:{c};--i:{palette.ink(c)}">{im}</a>')
    return f'<div class="wall {cls}" data-wall>{"".join(out)}</div>'
VIEW = """<dialog class="view" data-view aria-label="Photo viewer"><button class="view-shut" type="button" data-shut>Close</button><div class="view-in"><figure><div class="view-img"><img alt="" width="1200" height="1800" src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="></div><figcaption aria-live="polite"></figcaption></figure><div class="view-nav"><button type="button" data-prev aria-label="Previous photo">Back</button><button type="button" data-next aria-label="Next photo">Next</button></div></div></dialog>"""

def portfolio():
    ps = by_hue(mdg.PORTFOLIO); n = len(ps)
    def lip(i, p):
        c, L, ch, hu = ACC[p["file"]]; hgt = 34 + min(ch, .22) / .22 * 58
        return f'<i style="--c:{c};--h:{hgt:.0f}%;--cut:{14 + (i * 7) % 11}px" data-n="{i}" data-cat="{p["category"]}"></i>'
    cats = "".join(f'<button type="button" aria-pressed="false" data-filter="{k}">{l}</button>' for k, l, _ in mdg.CATS)
    anchors = "".join(f'<span id="{k}" class="vh"></span>' for k, _, _ in mdg.CATS)
    bigs = set(range(4, n, 13))
    return mdg.head("make-up-hair", "Portfolio", theme=SHADES["coral"][1], assets=assets(("gsap", "ScrollTrigger", "Flip", "js/site.js", "js/wall.js"))) + header("make-up-hair") + f"""<main id="main">
<section class="folio-top f1">
  <h1 class="huge"><span class="nb">Make-up</span> &amp; hair portfolio</h1>
  <div class="lips" data-lips aria-hidden="true">{"".join(lip(i, p) for i, p in enumerate(ps))}</div>
</section>
<div class="wall-wrap">{anchors}
<div class="bar" role="group" aria-label="Filter and sort the photos" data-bar><button type="button" aria-pressed="true" data-filter="all">All work</button>{cats}<span class="bar-sort"><button type="button" aria-pressed="true" data-sort="hue">By colour</button><button type="button" aria-pressed="false" data-sort="look">By look</button></span></div>
<p class="vh" role="status" data-count></p>
<h2 class="vh">All photos</h2>
{wall(ps, bigs=bigs)}
</div>
{ask("f4", "Found your colour?", "Tell us which photo caught your eye when you enquire. It is the quickest way to show us what you like.", photo=("formals", P("123"), "(min-width: 900px) 46vw, 100vw", "", True, "50% 20%"))}
</main>
{VIEW}
""" + footer("make-up-hair")

def photography():
    ps = mdg.PHOTOGRAPHY; ps = sorted(ps, key=lambda p: -ACC[p["file"]][1])
    bigs = set(range(3, len(ps), 9))
    return mdg.head("photography", "Photography", theme="#26262a", scheme="dark", assets=assets(("gsap", "ScrollTrigger", "js/site.js", "js/hero.js", "js/wall.js"))) + header("photography") + f"""<main id="main">
<section class="hero f1" data-powder="graphite" data-strokes=".12,.16 .5,.10 .88,.26 .5,.34 .16,.30 .5,.44 .84,.5|.3,.62 .62,.58 .8,.66">
  <h1 class="hero-type"><span class="big" data-letter>Photo</span><span class="big" data-letter>graphy</span></h1>
  <div class="hero-photo" data-powder-photo>{img("studio", P("020", "photography"), "(min-width: 900px) 47vw, 100vw", lazy=False, pos="50% 12%")}<span class="mat drift" aria-hidden="true"></span></div>
  <div class="hero-say" data-clear><p>Marike’s eye was trained at a photo studio in South Africa, where she spent four years, and on advertising and fashion campaigns. In the small coastal town of St Francis Bay she began photographing her own makeup and hair work, which grew into test shoots, birthdays, formals, families and small weddings.</p><p class="acts"><a class="block" href="contact#enquire">Plan a shoot</a></p></div>
  <canvas aria-hidden="true"></canvas>
</section>
{edge("f2")}
<section class="split f2">
  <div class="split-say wide-say"><h2 class="huge">Branding, birthdays, formals, family</h2>
  <p class="lead">Modelling test shoots, milestone birthdays, formals, family, boudoir, small weddings and branding photography. Make it a one-stop shop with makeup, hair and creative direction on the same day.</p>
  <p>Photography is quoted individually, so tell us what you have in mind, whether it is something personal or for your brand.</p></div>
</section>
<div class="wall-wrap"><div class="bar" role="group" aria-label="Show the photos in graphite or in colour" data-tone><button type="button" aria-pressed="true" data-grey>Graphite</button><button type="button" aria-pressed="false" data-colour>Colour</button></div>
<h2 class="vh">Photographs</h2>
{wall(ps, "grey", bigs)}
</div>
{ask("f1", "Sit for Marike", "For a portrait, a milestone or your brand. Call, or send a few lines about the shoot you have in mind.", photo=("portrait", P("029", "photography"), "(min-width: 900px) 46vw, 100vw", "", True, "40% 25%"))}
</main>
{VIEW}
""" + footer("photography")

# ---------------------------------------------------------------- about and contact
def about():
    ppl = ""
    for (k, n, role, _, alt, text), c, i in zip(mdg.TEAM, ("f3", "f1", "f4", "f2"), range(4)):
        ph = img(k, alt, "(min-width: 900px) 50vw, 100vw", pos={"marike": "60% 20%", "alyssa": "50% 40%", "darlene": "50% 20%", "emma": "50% 50%"}[k])
        ppl += f"""<article class="person {c}{" flip" if i % 2 else ""}"><div class="person-photo{"" if k == "marike" else " tone"}">{ph}</div><div class="person-say"><h3>{n}</h3><p class="role">{e(role)}</p>{"".join(f"<p>{e(t)}</p>" for t in text)}</div></article>"""
    kit = "".join(f"<li>{e(n)}</li>" for _, n in mdg.BRANDS)
    return mdg.head("about-us", "About", extra_ld=mdg.people_ld(), theme=SHADES["coral"][1], assets=assets(("gsap", "ScrollTrigger", "js/site.js"))) + header("about-us") + f"""<main id="main">
<section class="tale-top f1">
  <div class="tale-say"><h1 class="huge"><span>Our</span> <span>MDG</span> <span>story</span></h1><p class="lead">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p></div>
  <div class="tale-photo tone">{img("story", "The MDG team preparing a model in a feathered bridal gown on a fashion shoot, in black and white", "(min-width: 900px) 42vw, 100vw", lazy=False, pos="50% 40%")}</div>
</section>
{edge("f2")}
<section class="tale f2">
  <h2 class="huge">Before followers, there were clients</h2>
  <p>I’m Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I’ve built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
  <p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots. Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience.</p>
  <p>Our signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p>
  <p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types. Book us for hair, makeup or both. We’ll come to you.</p>
</section>
<section class="meet f3"><h2 class="huge">Meet the team</h2><p class="lead">Your MDG makeup and hair styling team. We travel to your location for convenience.</p></section>
{ppl}
<section class="kit paper"><h2 class="huge">In the kit</h2><ul>{kit}</ul></section>
{ask("f5", photo=("bridal", P("109"), "(min-width: 900px) 46vw, 100vw", "", True, "50% 30%"))}
</main>
""" + footer("about-us")

def contact():
    return mdg.head("contact", "Contact", theme=SHADES["coral"][1], assets=assets(("js/site.js", "../shared/enquiry.js"))) + header("contact") + f"""<main id="main">
<section class="call f1"><h1 class="huge">Contact us</h1></section>
<section class="compact-bay f1" id="enquire" aria-label="Enquiry form">
  <div class="compact">
    <div class="shell lid"><div class="glass">{img("mirror", P("051"), "(min-width: 900px) 36vw, 100vw", lazy=False, pos="38% 50%")}<div class="glass-say f2"><a class="tel" href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a><a href="mailto:{mdg.EMAIL}">{mdg.EMAIL}</a><a href="{mdg.INSTA}" rel="noopener">@mdg_makeup_hair</a><span>We travel across {mdg.AREA}</span></div></div><span class="hinge"></span><span class="hinge"></span></div>
    <div class="shell well"><div class="pressed"><span class="mat cream"></span><h2>Tell us about your day</h2>{mdg.form("Send enquiry", "block")}</div></div>
  </div>
</section>
</main>
""" + footer("contact")

def main():
    mdg.write({"index": home, "about-us": about, "our-services": services, "our-pricing": pricing, "make-up-hair": portfolio, "photography": photography, "contact": contact})
