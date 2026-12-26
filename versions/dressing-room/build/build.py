"""Builds the seven Dressing Room pages.   python3 build/build.py
Facts, prices and search text come from ../shared/mdg.py; positions of things in the room come from
track-*.json and hot.json, which Blender exports with the pictures."""
import os, sys, json, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
import mdg
from mdg import e, href, photo, A, EMAIL, PHONE_HREF, PHONE_DISPLAY, INSTA, AREA
mdg.setup(__file__); HERE = os.path.dirname(os.path.abspath(__file__))
TRACK = {k: json.load(open(f"{HERE}/track-{k}.json")) for k in ("wide", "tall")}; HOT = json.load(open(f"{HERE}/hot.json"))
TALL = "(max-aspect-ratio: 4/5)"; SIZE = {"wide": (1408, 792), "tall": (576, 1120)}
has = lambda p: os.path.exists(os.path.join(mdg.OUT, p)); ver = lambda p: f"{p}?v={int(os.path.getmtime(os.path.join(mdg.OUT, p))) % 10**7}"
json.dump({k: dict(n=t["n"], hot={h: [f["hot"][h][:2] for f in t["frames"]] for h in ("mirror", "gown", "palette", "card", "camera", "telephone", "wall_gown", "wall_table", "brushes")}, veil=[f["veil"][0] for f in t["frames"]],
    quad=[[c[:2] for c in f["quad"]] for f in t["frames"]], m=[f["m"] for f in t["frames"]], focus=[f["focus"] for f in t["frames"]]) for k, t in TRACK.items()}, open(os.path.join(mdg.OUT, "js", "track.json"), "w"), separators=(",", ":"))

RAIL = (.236, .442)   # height of the brass rail in the two crops

# ---------------------------------------------------------------- pictures
def scene(wide, tall, alt="", eager=False, cls="", q=""):
    (w, h), (tw, th) = (mdg.size(f"img/{f}.webp") if has(f"img/{f}.webp") else SIZE[k] for f, k in ((wide, "wide"), (tall, "tall")))
    return f'''<picture{f' class="{cls}"' if cls else ""}><source media="{TALL}" srcset="img/{tall}.webp" width="{tw}" height="{th}"><img src="img/{wide}.webp" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"{' fetchpriority="high"' if eager else ' loading="lazy"'}></picture>'''
def large(num, alt=None, group="make-up-hair", cls="", lazy=True, sizes="50vw"):
    p = photo(num, group); u = f"img/large/{group}-{num}"; w, h = mdg.size(u + ".jpg")
    return f'''<picture{f' class="{cls}"' if cls else ""}><source srcset="{u}.webp" type="image/webp"><img src="{u}.jpg" alt="{e(alt if alt is not None else p["alt"])}" width="{w}" height="{h}" decoding="async"{' loading="lazy"' if lazy else ""}></picture>'''
def hung(p, i=0):
    n = os.path.splitext(os.path.basename(p["file"]))[0]; w, h = mdg.size(f"img/photo/{n}.webp"); fw, fh = mdg.size(A + p["file"])
    return f'''<li data-cat="{p["category"]}" style="--r:{w / h:.3f}"><a href="{A}{p["file"]}" data-view data-w="{fw}" data-h="{fh}"><img src="img/photo/{n}.webp" alt="{e(p["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async"></a></li>'''
def pos(name, wide, tall, frame=None):
    """Inline custom properties that sit a link on its object in both crops."""
    a, b = wide, tall; return f"--x:{a[0]:.4f};--y:{a[1]:.4f};--tx:{b[0]:.4f};--ty:{b[1]:.4f}"
def hotspot(key, label, link, p, extra="", cls=""):
    return f'<a class="hot {cls}" data-hot="{key}" href="{link}" style="{p}"{extra}><span class="hot-label">{label}</span></a>'

# ---------------------------------------------------------------- shared furniture
GO = '''<script>(function(d,n,w){var c=d.classList,k=n.connection||{},r=matchMedia("(prefers-reduced-motion: reduce)").matches;if(r||k.saveData||/2g/.test(k.effectiveType)||!(w.CSS&&CSS.supports("width:1cqw"))){c.add("still");return}c.add("moving");
/* if the scripts or the film are too slow, show the stills instead and keep the reader's place */
w.goStill=function(){if(!c.contains("moving"))return;var q=document,f=q.getElementById("film"),y=w.scrollY,h=innerHeight,p=f?(y-f.offsetTop)/(f.offsetHeight-h):2,e=y>4&&p>=1?q.elementFromPoint(innerWidth/2,h/2):null,t=e?e.getBoundingClientRect().top:0;c.replace("moving","still");if(e)scrollBy(0,e.getBoundingClientRect().top-t);else if(f&&y>4)scrollBy(0,f.querySelectorAll(".beat,.land")[p<.13?0:p<.325?1:p<.485?2:p<.75?3:4].getBoundingClientRect().top)};
setTimeout(function(){if(!w.Room||document.getElementById("film")&&!(w.Film&&Film.ready))goStill()},4000);
["pageswap","pagereveal"].forEach(function(t){w.addEventListener(t,function(e){var v=e.viewTransition,q=function(){};if(v){v.ready.catch(q);v.finished.catch(q)}})})})(document.documentElement,navigator,window)</script>
'''
def head(key, crumb=None, extra=(), js=()):
    pre = f'<link rel="preload" href="fonts/gloock.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="fonts/instrument-sans.woff2" as="font" type="font/woff2" crossorigin>\n'
    pre += GO
    pre += f'<link rel="stylesheet" href="{ver("css/room.css")}">\n' + "".join(f'<script src="{s}" defer></script>\n' for s in (ver("js/room.js"), *js))
    return mdg.head(key, crumb, extra, theme="#ebe7df", assets=pre)
NAV = [("our-services", "Services"), ("our-pricing", "Pricing"), ("make-up-hair", "Portfolio"), ("photography", "Photography"), ("about-us", "About")]
def header(key):
    li = "".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{l}</a></li>' for k, l in NAV)
    return f'''<body class="p-{key}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home"><img src="{A}img/logo.png" alt="" width="600" height="300"></a>
<nav class="nav" aria-label="Main"><ul>{li}</ul></nav><a class="ask" href="contact#enquire">Enquire</a>
<a class="menu-open" href="#pages">Menu</a></header>
<dialog class="menu" aria-label="Menu"><button class="menu-close" type="button">Close</button><nav aria-label="Menu"><ul><li><a href="./">Home</a></li>{li}<li><a href="contact">Contact</a></li></ul></nav>
<p><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></dialog>
'''
def footer(key):
    return f'''<footer class="last">
<div class="last-room" aria-hidden="true"><picture><source media="{TALL}" srcset="img/room/evening-tall.webp" width="720" height="1040"><img src="img/room/evening-wide.webp" alt="" width="1600" height="760" loading="lazy" decoding="async"></picture></div>
<div class="last-text"><h2>{'Tell us the date' if key != 'contact' else 'We come to you'}</h2>
<p class="last-ways"><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a><a href="mailto:{EMAIL}">{EMAIL.replace("@", "@<wbr>")}</a><a href="{INSTA}" rel="noopener">@mdg_makeup_hair</a></p>
<p>{'We come to you' if key != 'contact' else 'Mobile'} across {AREA}.</p></div>
<nav class="last-nav" id="pages" aria-label="Footer"><ul>{"".join(f'<li><a href="{href(k)}">{mdg.PAGES[k]["nav"]}</a></li>' for k in mdg.ORDER)}</ul><small>© 2025 Marike De Groot. All Rights Reserved.</small></nav>
</footer>
'''
VIEWER = '''<dialog class="viewer" aria-label="Photograph"><button class="v-close" type="button">Close</button><button class="v-prev" type="button" aria-label="Previous photograph"><svg viewBox="0 0 24 40" aria-hidden="true"><path d="M20 3 4 20l16 17"/></svg></button><figure><img alt="" width="4" height="5"><figcaption aria-live="polite"></figcaption></figure><button class="v-next" type="button" aria-label="Next photograph"><svg viewBox="0 0 24 40" aria-hidden="true"><path d="m4 3 16 17L4 37"/></svg></button></dialog>
'''
def lit(name):
    """Attributes for a band whose light moves while it crosses the screen."""
    n = lambda k: len(glob.glob(os.path.join(mdg.OUT, f"img/room/{name}-{k}-[0-9][0-9].webp"))); return f'data-reel="room/{name}" data-span="view" data-wide="{n("wide")}" data-tall="{n("tall")}"'
def opening(name, inner, tail="", steps=None, alt="", cls=""):
    """An inner page's first view: a still of the room in which the sun moves as you scroll."""
    n = len(glob.glob(os.path.join(mdg.OUT, f"img/room/{name}-wide-[0-9][0-9].webp"))); nt = len(glob.glob(os.path.join(mdg.OUT, f"img/room/{name}-tall-[0-9][0-9].webp")))   # the numbered pictures are the moving light; the plain name is the sharp first one
    return f'''<section class="open o-{name} {cls}" data-reel="room/{name}" data-wide="{n}" data-tall="{nt}"{" data-lit" if n > 1 else ""}><div class="stage"><div class="frame">{scene(f"room/{name}-wide", f"room/{name}-tall", alt, True)}<canvas aria-hidden="true"></canvas>{inner}</div>{tail}</div></section>
'''
price = lambda p: f'<i class="plus">+</i>{p[1:]}' if p[0] == "+" else p
money = lambda r: f'<li><span>{e(r[0])}</span><b>{f"<i>{r[2]}</i> " if len(r) > 2 and r[2] == "from" else ""}{price(r[1])}{f" <i>{r[2]}</i>" if len(r) > 2 and r[2] != "from" else ""}</b></li>'
SUN = '<div class="sunlight" aria-hidden="true"><i></i><i></i></div>'

# ---------------------------------------------------------------- home
def index():
    W, T = TRACK["wide"], TRACK["tall"]; at = lambda t, k: round(t * (TRACK[k]["n"] - 1)); fr = lambda t, k: f"film/{k}/{at(t, k):03d}"
    P = lambda key, t: pos(key, W["frames"][at(t, "wide")]["hot"][key], T["frames"][at(t, "tall")]["hot"][key]); still = lambda t, alt="": scene(fr(t, "wide"), fr(t, "tall"), alt, cls="beat-still")
    B = .44; svc = [("bridal", "Bridal", "our-services#bridal"), ("formals", "Formals", "our-services#formals"), ("editorial", "Editorial", "our-services#editorial"), ("hairstyling", "Hair", "our-services#hairstyling"), ("photography", "Photography", "our-services#photography")]
    rail = "".join(hotspot(k, l, u, pos(k, (HOT["rail-wide"][k][0], RAIL[0]), (HOT["rail-tall"][k][0], RAIL[1])), cls=f"h-{k}") for k, l, u in svc)
    quotes = "".join(f'<figure class="q q-{s}"><blockquote><p>{e(t)}</p></blockquote><figcaption><img src="{A}img/testimonial-{s}.webp" alt="{e(a)}" width="{mdg.size(A + f"img/testimonial-{s}.jpg")[0]}" height="{mdg.size(A + f"img/testimonial-{s}.jpg")[1]}" loading="lazy" decoding="async">{n}</figcaption></figure>' for s, n, t, a in mdg.TESTIMONIALS)
    brands = ", ".join(f"<span>{e(b)}</span>" for _, b in mdg.BRANDS[:-1]) + f" and <span>{e(mdg.BRANDS[-1][1])}</span>"
    wall = "".join(f'<li class="w{i}"><a href="make-up-hair#{c}">{large(n)}<span>{mdg.CAT[c][0]}</span></a></li>' for i, (n, c) in enumerate((("076", "bridal"), ("069", "bridal-party"), ("073", "formal-event"), ("132", "editorial"), ("041", "hair"))))
    return head("index", js=(ver("js/film.js"),)) + header("index") + f'''<main id="main">
<section class="film" id="film"><div class="stage">
<div class="frame reel">{scene("room/home-wide", "room/home-tall", "A sunlit dressing room seen past a sheer curtain: a timber table laid with makeup, a brass mirror and a raspberry velvet stool", True)}<canvas aria-hidden="true"></canvas></div>
<div class="beat b-veil" data-from="-1" data-to=".115" data-at="0"><div class="frame">{scene("room/home-wide", "room/home-tall", "", cls="beat-still")}{hotspot("telephone", "Contact", "contact", P("telephone", 0), ' data-to=".16"')}</div><div class="say">
<h1>Mobile bridal makeup <span class="amp">&amp;</span> hair in Brisbane</h1>
<p>Marike de Groot and her team come to your room, wherever you are getting ready.</p>
<p class="ways"><a class="go" href="contact#enquire">Ask about your date</a> <a href="our-pricing">See the prices</a></p></div>
<p class="cue">Scroll to draw the curtain</p></div>
<div class="beat b-gown" data-from=".19" data-to=".37" data-at=".29" data-anchor="wall_gown"><div class="frame">{still(.29, "An ivory gown on a timber hanger in morning sun, its shadow on the plaster wall")}{hotspot("gown", "Bridal", "our-services#bridal", P("gown", .29), ' data-at=".27"')}</div><div class="say">
<h2>Made to last all day and all night</h2>
<p>Bridal makeup and hair that suits your features and your style. We look after your bridal party and the mothers too.</p>
<p class="ways"><a href="our-services#bridal">Bridal makeup and hair</a></p></div></div>
<div class="beat b-table" data-from=".405" data-to=".53" data-at="{B}" data-anchor="wall_table"><div class="frame">{still(B, "A timber dressing table with a camera, brushes, palette, price card, flowers and a green telephone beneath a brass mirror")}
<nav class="things" aria-label="On the dressing table">{hotspot("mirror", "Portfolio", "make-up-hair", P("mirror", B), cls="in")}{hotspot("camera", "Photography", "photography", P("camera", B))}{hotspot("palette", "Services", "our-services", P("palette", B), cls="down")}{hotspot("card", "Price list", "our-pricing", P("card", B))}</nav></div><div class="say">
<h2>The whole kit comes to you</h2>
<p>We are a mobile team, travelling across {AREA}. Choose something from the table.</p></div></div>
<div class="beat b-kit" data-from=".625" data-to=".80" data-at=".66" data-anchor="brushes" data-hold><div class="frame">{still(.66, "Close view of a palette, compact and two lipsticks on washed linen")}</div><div class="say">
<h2>Skin that looks and feels like skin</h2>
<p>Thoughtful prep first, then long-lasting makeup from a professional kit, chosen for your skin, your age and your hair.</p></div></div>
<div class="land"><div class="land-say"><h2><span>The room is imagined.</span> <span>The work is real.</span></h2>
<p>From here on, every photograph shows our own makeup and hair: brides, bridal parties, formals and shoots.</p>
<p class="ways"><a class="go" href="make-up-hair">Open the portfolio</a></p></div>
<div class="slot"></div><a class="match" href="make-up-hair#bridal" aria-label="Bridal portfolio">{large("072", sizes="100vw")}</a></div>
<button class="hush" type="button" aria-pressed="false">Pause motion</button>
</div></section>

<section class="wall" aria-labelledby="wall-h">{SUN}<h2 id="wall-h">Hung on the wall</h2><ul class="wall-hang">{wall}</ul></section>

<section class="rail" aria-labelledby="rail-h"><div class="frame-hold" {lit("rail")}><div class="frame">{scene("room/rail-wide", "room/rail-tall", "A brass rail holding an ivory gown, a raspberry dress, a green sequinned dress, a hair extension and a camera")}<canvas aria-hidden="true"></canvas><nav class="things" aria-label="Services">{rail}</nav></div>
<div class="rail-say"><h2 id="rail-h">Five things we do, all on one rail</h2><p>Book hair, makeup or both, or bring Marike’s camera along as well.</p><p class="ways"><a href="our-services">All services</a></p></div></div></section>

<section class="marike" aria-labelledby="marike-h">{SUN}<div class="marike-pic">{mdg.apic("img/team-marike.jpg", mdg.TEAM[0][4])}</div><div class="marike-say"><h2 id="marike-h">Twenty-six years of looking closely</h2>
<p class="big">{e(mdg.TEAM[0][5][0])}</p><p>Beside her are Alyssa, Darlene and Emma, whether we are getting one client ready or looking after a whole bridal party.</p><p class="ways"><a href="about-us">Meet the team</a></p></div></section>

<section class="velvet" aria-labelledby="kit-h"><div class="velvet-cloth" aria-hidden="true" {lit("velvet")}>{scene("room/velvet-wide", "room/velvet-tall")}<canvas></canvas></div><div class="velvet-say"><h2 id="kit-h">In the kit</h2><p>{brands}.</p></div></section>

<section class="words" aria-labelledby="words-h">{SUN}<h2 id="words-h">Afterwards, they wrote</h2><div class="quotes">{quotes}</div></section>

<section class="linen teaser" aria-labelledby="price-h"><div class="linen-cloth" aria-hidden="true">{scene("room/linen-wide", "room/linen-tall")}</div><div class="paper"><h2 id="price-h">Prices, in plain sight</h2><ul class="money">{"".join(map(money, [mdg.BRIDAL_PRICES[0], mdg.BRIDAL_PRICES[1], mdg.BRIDAL_PRICES[5], ("Formals and events · hair & makeup", "$340", "from")]))}</ul><p class="ways"><a class="go" href="our-pricing">The full 2027 price list</a></p></div></section>
</main>
''' + footer("index") + "</body></html>"

# ---------------------------------------------------------------- services
def services():
    X = mdg.EXTRAS; g = lambda *n: "".join(f"<li>{large(k, group=gr)}</li>" for k, gr in n); M = "make-up-hair"; F = "photography"
    items = [
     ("bridal", "Bridal makeup and hair", ["Beautifully applied makeup that lasts all day and night, suited to your features and style. We look after brides, bridal parties and mothers, and trials are held on weekdays."],
      "Your bridal appointment includes", X["bridal_includes"], [("Bride · hair & makeup", "$395"), ("Bridal party · hair & makeup", "$275", "per person")], [("our-pricing#bridal", "Bridal prices"), ("make-up-hair#bridal", "Bridal portfolio")], (("102", M), ("129", M))),
     ("formals", "Formals, galas and corporate", ["Polished, long-lasting looks for formals and semi-formals, end-of-year functions, conferences, glam bars, birthdays and special occasions, tailored to you."],
      "Your appointment includes", X["formal_includes"], [("Makeup", "$170"), ("Hair & makeup", "$340", "from")], [("our-pricing#formals", "Formal and event prices"), ("make-up-hair#formal-event", "Formals portfolio")], (("091", M), ("050", M))),
     ("editorial", "Editorial makeup and hair", ["For fashion editorials, campaigns, modelling test shoots and branding shoots. Marike brings an editorial eye from years of working across South Africa, Melbourne and Brisbane."],
      None, (), [], [("make-up-hair#editorial", "Editorial portfolio"), ("contact#enquire", "Talk to us about a shoot")], (("117", M), ("132", M))),
     ("hairstyling", "Hairstyling", ["Advanced styling for long and shorter hair. We specialise in extensions, padding and styling fine hair."],
      None, (), [("Hairstyling", "$170", "from"), ("Clip-in extension placement", "+$30")], [("our-pricing#formals", "Hair prices"), ("make-up-hair#hair", "Hair portfolio")], (("137", M), ("041", M))),
     ("photography", "Photography by Marike", ["Branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots. Makeup, hair and creative direction can come with it, as a one-stop shop."],
      None, (), [], [("photography", "See the photographs"), ("contact#enquire", "Plan a shoot")], (("048", F), ("016", F)))]
    rail = "".join(hotspot(k, l, "#" + k, pos(k, (HOT["rail-wide"][k][0], RAIL[0]), (HOT["rail-tall"][k][0], RAIL[1])), cls=f"h-{k}") for k, l in (("bridal", "Bridal"), ("formals", "Formals"), ("editorial", "Editorial"), ("hairstyling", "Hair"), ("photography", "Photography")))
    out = ""
    for k, t, ps, inc, li, pr, links, ph in items:
        out += f'''<section class="svc s-{k}" id="{k}" aria-labelledby="{k}-h"><div class="svc-hang" aria-hidden="true"><img src="img/room/items-wide-{k}.webp" alt="" width="720" height="960" loading="lazy" decoding="async"></div>
<div class="svc-say"><h2 id="{k}-h">{t}</h2>{"".join(f'<p class="big">{x}</p>' for x in ps)}{f'<p class="inc"><b>{inc}</b> {", ".join(x[0].lower() + x[1:] for x in li[:-1])} and {li[-1][0].lower() + li[-1][1:]}.</p>' if inc else ""}{f'<ul class="money">{"".join(map(money, pr))}</ul>' if pr else ""}
<p class="ways">{" ".join(f'<a href="{u}">{l}</a>' for u, l in links)}</p></div><ul class="svc-pics">{g(*ph)}</ul></section>
'''
    return head("our-services", "Services") + header("our-services") + '<main id="main">\n' + opening("rail", f'<nav class="things" aria-label="Services on this page">{rail}</nav>', '<div class="open-say"><h1>Makeup &amp; hair services in Brisbane</h1><p>For one person or a whole bridal party.</p></div>', alt="A brass rail holding an ivory gown, a raspberry dress, a green sequinned dress, a hair extension and a camera") + f'<div class="svcs">{SUN}{out}</div></main>\n' + footer("our-services") + "</body></html>"

# ---------------------------------------------------------------- pricing
def pricing():
    X = mdg.EXTRAS; inc = lambda l: "<ul class=inc-list>" + "".join(f"<li>{e(i)}</li>" for i in l) + "</ul>"
    faq = "".join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for q, a in mdg.FAQ)
    return head("our-pricing", "Pricing", (mdg.faq_ld(),)) + header("our-pricing") + f'''<main id="main">
<div class="table-top"><div class="linen-cloth">{scene("room/linen-wide", "room/linen-tall", "", True)}</div>
<div class="pr-title"><h1>Our <span>price list</span></h1><p>For 2027, across Brisbane and beyond.</p><ul class="jump"><li><a href="#bridal">Bridal</a></li><li><a href="#formals">Formals</a></li><li><a href="#travel">Travel</a></li><li><a href="#faq">Questions</a></li></ul></div>
<section class="paper card-bridal" id="bridal" aria-labelledby="pb"><h2 id="pb">Bridal</h2><p class="lede">Hair &amp; makeup for your wedding day.</p><ul class="money">{"".join(map(money, mdg.BRIDAL_PRICES))}</ul>
<h3>Every bridal appointment includes</h3>{inc(X["bridal_includes"])}<p>{e(X["bridal_minimum"])}</p><p>{X["bridal_trials"]}</p><h3>Bridal extras</h3><ul class="money small">{"".join(map(money, X["bridal_extras"]))}</ul></section>
<section class="paper card-formals" id="formals" aria-labelledby="pf"><h2 id="pf">Formals &amp; events</h2><p class="lede">Semi-formals, formals &amp; special occasions.</p><ul class="money">{"".join(map(money, mdg.FORMAL_PRICES))}</ul><h3>Your appointment includes</h3>{inc(X["formal_includes"])}</section>
<section class="paper card-travel" id="travel" aria-labelledby="pt"><h2 id="pt">Travel &amp; booking</h2><ul class="money">{"".join(map(money, X["travel"]))}{"".join(map(money, X["early"]))}</ul><p>{X["travel_note"]}</p><p class="deposit">{X["deposit"]}</p><p class="ways"><a class="go" href="contact#enquire">Ask about your date</a></p></section></div>
<section class="faq" id="faq" aria-labelledby="faq-h">{SUN}<h2 id="faq-h">Questions people ask</h2><div>{faq}</div></section>
</main>
''' + footer("our-pricing") + "</body></html>"

# ---------------------------------------------------------------- portfolio and photography
def gallery(items): return '<ul class="hang">' + "".join(hung(p, i) for i, p in enumerate(items)) + "</ul>"
FR = {"bridal": "076", "bridal-party": "101", "formal-event": "118", "editorial": "117", "hair": "001"}
def portfolio():
    fr = ""
    for c, n in FR.items():
        r = lambda k: (lambda a, b: (a[0], a[1], b[0] - a[0], b[1] - a[1]))(HOT[f"wall-{k}"][c + "_a"], HOT[f"wall-{k}"][c + "_b"]); a, b = r("wide"), r("tall")
        fr += f'<a class="framed" href="#{c}" style="--x:{a[0]:.4f};--y:{a[1]:.4f};--w:{a[2]:.4f};--h:{a[3]:.4f};--tx:{b[0]:.4f};--ty:{b[1]:.4f};--tw:{b[2]:.4f};--th:{b[3]:.4f}">{large(n, lazy=False)}<span>{mdg.CAT[c][0].replace("&amp; ", "&amp;&nbsp;").replace("& ", "&amp;&nbsp;")}</span></a>'
    secs = "".join(f'<section class="cat" id="{c}" data-cat="{c}" aria-labelledby="{c}-h"><header><h2 id="{c}-h">{l}</h2><p>{s}</p></header>{gallery(mdg.by_cat(c))}</section>\n' for c, l, s in mdg.CATS)
    btn = '<a href="#all" data-filter="all">Everything</a>' + "".join(f'<a href="#{c}" data-filter="{c}">{l}</a>' for c, l, _ in mdg.CATS)
    return head("make-up-hair", "Portfolio", js=(ver("js/viewer.js"),)) + header("make-up-hair") + '<main id="main">\n' + opening("wall", f'<nav class="frames" aria-label="Portfolio categories">{fr}</nav>', '<div class="open-say"><h1>Make-up &amp; hair portfolio</h1></div>', alt="") + f'<div class="gal" id="all">{SUN}<div class="filter" role="group" aria-label="Show">{btn}</div><p class="sr" role="status" aria-live="polite"></p>{secs}</div></main>\n' + VIEWER + footer("make-up-hair") + "</body></html>"
def photog():
    order = ["048", "016", "033", "057", "020", "004", "021", "025", "028", "017", "054", "026"]; first = [photo(n, "photography") for n in order if any(p["file"].endswith(n + ".jpg") for p in mdg.PHOTOGRAPHY)]; rest = [p for p in mdg.PHOTOGRAPHY if p not in first]
    kinds = ["branding and content shoots", "milestone birthdays", "formals", "family", "boudoir", "small weddings", "modelling test shoots"]
    return head("photography", "Photography", js=(ver("js/viewer.js"),)) + header("photography") + '<main id="main">\n' + opening("focus", "", '<div class="open-say"><h1>Photography</h1><p>By Marike de Groot</p></div>', cls="o-seat", alt="A camera on a linen window seat beside raspberry and green cushions, with sheer curtains and gum leaves outside") + f'''<section class="ph-story">{SUN}<p class="huge">Marike photographs {", ".join(kinds[:-1])} and {kinds[-1]}.</p>
<div class="ph-cols"><p>Four years at a photo studio in South Africa, then advertising and fashion campaigns, gave her a keen eye for striking images. When she moved to the small coastal town of St Francis Bay to raise her daughter, she began photographing her own makeup and hair work, which grew into shoots of every kind on that list.</p><p>A shoot can include makeup, hair and creative direction, for something personal or for your brand.</p></div><p class="ways"><a class="go" href="contact#enquire">Plan a shoot</a></p></section>
<section class="gal" aria-labelledby="ph-h"><h2 id="ph-h">Through Marike’s lens</h2>{gallery(first + rest)}</section></main>
''' + VIEWER + footer("photography") + "</body></html>"

# ---------------------------------------------------------------- about and contact
def about():
    names = [t[0] for t in mdg.TEAM]; ob = {"marike": "The fullest glass, with the palette open beside it.", "alyssa": "Foundation bottles in a row, for an eye that loves colour matching.", "darlene": "Pencils among the brushes and a sketchbook underneath: she loves drawing.", "emma": "An alarm clock, for the 3am wake-up calls."}
    tall = {n: HOT["glasses-tall" if n in ("marike", "alyssa") else "glasses-tallb"][n] for n in names}
    hots = "".join(hotspot(k, n, "#" + k, pos(k, HOT["glasses-wide"][k], tall[k]), cls="down" + (" far" if k in ("darlene", "emma") else "")) for k, n, *_ in mdg.TEAM)
    half = '<div class="half"><div class="frame"><img src="img/room/glasses-tallb.webp" alt="" width="576" height="1120" loading="lazy" decoding="async">' + "".join(hotspot(k, n, "#" + k, pos(k, (.5, .5), tall[k]), cls="down") for k, n, *_ in mdg.TEAM[2:]) + "</div></div>"
    people = "".join(f'''<article class="who who-{k}" id="{k}"><div class="who-pic">{mdg.apic(f"img/team-{k}.jpg", alt)}</div><div class="who-say"><h3>{n}</h3><p class="role">{e(role)}</p>{"".join(f"<p>{e(p)}</p>" for p in ps)}<p class="glass">On the table: {ob[k][0].lower() + ob[k][1:]}</p></div></article>''' for k, n, role, full, alt, ps in mdg.TEAM)
    return head("about-us", "About", mdg.people_ld()) + header("about-us") + '<main id="main">\n' + opening("glasses", f'<nav class="things" aria-label="The team">{hots}</nav>', '<div class="open-say"><h1>Our MDG story</h1><p>Four people, four glasses of brushes.</p></div>', alt="Four glasses of brushes along a linen-covered table, each with something of its owner’s beside it") + half + f'''<section class="story">{SUN}<p class="huge">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p>
<div class="story-cols"><p>I’m Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I’ve built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
<p>Our signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p>
<p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types. Book us for hair, makeup or both. We’ll come to you, so you can settle into the chair and enjoy getting ready.</p></div>
<figure class="story-pic">{large("129")}</figure></section>
<section class="team" aria-labelledby="team-h"><h2 id="team-h">Meet the team</h2>{people}</section></main>
''' + footer("about-us") + "</body></html>"
def contact():
    h = HOT; hots = hotspot("telephone", PHONE_DISPLAY, PHONE_HREF, pos("telephone", h["letter-wide"]["telephone"], h["letter-tall"]["telephone"])) + hotspot("letter", "Write to us", "#enquire", pos("letter", h["letter-wide"]["letter"], h["letter-tall"]["letter"]), cls="down")
    return head("contact", "Contact", js=("../shared/enquiry.js",)) + header("contact") + '<main id="main">\n' + opening("letter", f'<nav class="things" aria-label="Ways to reach us">{hots}</nav>', f'<div class="open-say"><h1>Contact us</h1><p>Ring us, or write a few lines about your day.</p></div>', alt="A green telephone, an envelope sealed in raspberry wax and a pen on a timber table in late sun") + f'''<section class="letter" id="enquire" aria-labelledby="enq-h">{SUN}<div class="paper"><h2 id="enq-h">Tell us about your day</h2><p class="lede">The date, the place and who we are looking after is a good start.</p>{mdg.form("Send enquiry", "go-btn")}</div>
<aside class="reach"><h2>Or simply</h2><p class="big"><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></p><p class="big"><a href="mailto:{EMAIL}">{EMAIL.replace("@", "@<wbr>")}</a></p><p class="big"><a href="{INSTA}" rel="noopener">@mdg_makeup_hair</a></p>
<p>We are mobile and come to you across {AREA}. Travel is from $55, quoted by location.</p><p>{mdg.EXTRAS["deposit"]}</p><p class="ways"><a href="our-pricing">Price list</a> <a href="our-pricing#faq">Common questions</a></p></aside></section></main>
''' + footer("contact") + "</body></html>"
if __name__ == "__main__":
    mdg.write({"index": index, "about-us": about, "our-services": services, "our-pricing": pricing, "make-up-hair": portfolio, "photography": photog, "contact": contact})
