#!/usr/bin/env python3
"""Static site generator for the MDG "Soft Minimal" version.

Run:  python3 build/build.py          (from versions/minimal/, or anywhere)
Writes the 7 HTML pages next to this folder and resized images into img/.
Shared source assets are read from ../../assets (never modified).
"""
import html, json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ASSETS = os.path.normpath(os.path.join(OUT, "..", "..", "assets"))
A = "../../assets"                      # assets as seen from the pages
SITE = "https://www.mdgmakeuphairbrisbane.com.au/"
EMAIL = "info@mdgmakeuphairbrisbane.com.au"
TEL_HREF, TEL = "tel:+61410616408", "0410 616 408"
INSTA = "https://www.instagram.com/mdg_makeup_hair"
BOOK = "mailto:" + EMAIL + "?subject=MDG%20Makeup%20%26%20Hair%20%7C%20Booking%20Enquiry"
e = html.escape
def S(w):
    """Handwritten accent word (shared motion kit: Allura)."""
    return f'<span class="script">{w}</span>'

PHOTOS = json.load(open(os.path.join(ASSETS, "data", "photos.json")))

# ------------------------------------------------------------------ images
def derive(src_rel, w, fmt):
    """Resize assets/<src_rel> to width w, save into img/, return (rel path, w, h)."""
    src = os.path.join(ASSETS, src_rel)
    base = os.path.splitext(os.path.basename(src_rel))[0]
    im = Image.open(src)
    w = min(w, im.width)
    h = round(im.height * w / im.width)
    name = f"{base}-{w}.{fmt}"
    dst = os.path.join(OUT, "img", name)
    if not os.path.exists(dst):
        r = im.resize((w, h), Image.LANCZOS)
        if fmt == "webp":
            r.save(dst, "WEBP", quality=76, method=6)
        elif fmt == "png":
            r.save(dst, "PNG", optimize=True)
        else:
            r.convert("RGB").save(dst, "JPEG", quality=80, optimize=True, progressive=True)
    return "img/" + name, w, h

def pic(src_rel, alt, widths, sizes, cls="", lazy=True, hi=False):
    """<picture> with resized webp srcset + jpg/png fallback, explicit size."""
    fb_fmt = "png" if src_rel.endswith(".png") and "logo" in src_rel else "jpg"
    webps = [derive(src_rel, w, "webp") for w in widths]
    seen, srcset = set(), []
    for p, w, h in webps:
        if w not in seen:
            seen.add(w); srcset.append(f"{p} {w}w")
    fb, fw, fh = derive(src_rel, widths[min(1, len(widths) - 1)], fb_fmt)
    attrs = 'fetchpriority="high"' if hi else ('loading="lazy"' if lazy else "")
    c = f' class="{cls}"' if cls else ""
    return (f'<picture><source type="image/webp" srcset="{", ".join(srcset)}" sizes="{sizes}">'
            f'<img{c} src="{fb}" alt="{e(alt)}" width="{fw}" height="{fh}" {attrs} decoding="async"></picture>')

def thumb(p, size, sizes, lazy=True):
    t = p["thumb"]; webp = os.path.splitext(t)[0] + ".webp"
    lz = ' loading="lazy"' if lazy else ""
    return (f'<picture><source type="image/webp" srcset="{A}/{webp}">'
            f'<img src="{A}/{t}" alt="{e(p["alt"])}" width="{size[0]}" height="{size[1]}"{lz} decoding="async"></picture>')

def preload_webp(src_rel, widths, sizes):
    ss = ", ".join(f"{p} {w}w" for p, w, h in (derive(src_rel, w, "webp") for w in widths))
    return f'<link rel="preload" as="image" type="image/webp" imagesrcset="{ss}" imagesizes="{sizes}" fetchpriority="high">'

# ------------------------------------------------------------------ schema
def offer(name, price, desc=None, frm=False):
    o = {"@type": "Offer", "name": name, "price": str(price), "priceCurrency": "AUD",
         "itemOffered": {"@type": "Service", "name": name}}
    if frm:
        o["priceSpecification"] = {"@type": "PriceSpecification", "minPrice": str(price), "priceCurrency": "AUD"}
    if desc: o["description"] = desc
    return o

BUSINESS = {
    "@type": ["BeautySalon", "HairSalon"],
    "@id": SITE + "#business",
    "name": "MDG Makeup & Hair",
    "slogan": "Refined beauty. Personalised artistry.",
    "description": "Mobile makeup and hair team serving Greater Brisbane and surrounds, led by Marike de Groot. Bridal, formals, events and editorial.",
    "url": SITE,
    "telephone": "+61 410 616 408",
    "email": EMAIL,
    "image": SITE + "assets/img/og-image.jpg",
    "logo": SITE + "assets/img/logo.png",
    "priceRange": "$$",
    "address": {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"},
    "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}, {"@type": "AdministrativeArea", "name": "Moreton Bay"}, {"@type": "AdministrativeArea", "name": "Logan"}, {"@type": "AdministrativeArea", "name": "Ipswich"}, {"@type": "AdministrativeArea", "name": "Redland City"}],
    "founder": {"@type": "Person", "name": "Marike de Groot", "jobTitle": "Head Make-up Artist and Hair Stylist"},
    "sameAs": [INSTA],
    "hasOfferCatalog": {
        "@type": "OfferCatalog", "name": "Makeup and hair services",
        "itemListElement": [
            {"@type": "OfferCatalog", "name": "Bridal makeup and hair", "itemListElement": [
                offer("Bride: hair & makeup", 395),
                offer("Bridal party: hair & makeup (per person)", 275),
                offer("Mother: hair & makeup", 260),
                offer("Bride: makeup only", 200, "Must form part of a group booking."),
                offer("Bride: hair only", 200, "Must form part of a group booking."),
                offer("Bridal hair & makeup trial", 300, "Held on weekdays. Mobile trials available with travel added."),
                offer("Flower girl", 95)]},
            {"@type": "OfferCatalog", "name": "Formals and events makeup and hair", "itemListElement": [
                offer("Formal or event makeup", 170),
                offer("Formal or event hairstyling", 170, frm=True),
                offer("Formal or event hair & makeup", 340, frm=True)]},
            {"@type": "OfferCatalog", "name": "Travel", "itemListElement": [
                offer("Mobile travel", 55, "Quoted by location. Parking and tolls are additional.", frm=True)]},
        ]},
}
BUSINESS_REF = {"@type": ["BeautySalon", "HairSalon"], "@id": SITE + "#business", "name": "MDG Makeup & Hair",
                "url": SITE, "telephone": "+61 410 616 408"}

def ld(graph):
    return ('<script type="application/ld+json">' +
            json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")) +
            "</script>")

# ------------------------------------------------------------------ chrome
NAV = [("./", "Home"), ("about-us", "About Us"), ("our-services", "Services"), ("our-pricing", "Pricing"),
       ("make-up-hair", "Our Work"), ("photography", "Photography"), ("contact", "Contact Us")]

ICON = {
    "phone": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M5 4h3.5l1.6 4.2-2.2 1.5a12 12 0 0 0 6.4 6.4l1.5-2.2L20 15.5V19a1.5 1.5 0 0 1-1.5 1.5C10.5 20.5 3.5 13.500 3.500 5.500A1.500 1.500 0 0 1 5 4z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M3.500 6h17v12h-17zM3.500 6.500l8.500 6.500 8.500-6.500" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 21s6.500-6.200 6.500-11a6.500 6.500 0 0 0-13 0c0 4.800 6.500 11 6.500 11z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="10" r="2.200" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    "insta": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><rect x="3.700" y="3.700" width="16.600" height="16.600" rx="4.500" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="12" r="3.800" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="17" cy="7" r="1" fill="currentColor"/></svg>',
    "arrow": '<svg viewBox="0 0 28 12" width="28" height="12" aria-hidden="true"><path d="M0 6h26M21 1l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
    "arrowl": '<svg viewBox="0 0 28 12" width="28" height="12" aria-hidden="true"><path d="M28 6H2M7 1L2 6l5 5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
}

def logo(lazy=False):
    return pic("img/logo.png", "MDG Makeup & Hair", [160, 320], "(min-width:1100px) 150px, 104px", lazy=lazy)

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a></li>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to main content</a>
<header class="hdr" data-sticky-header>
<div class="hdr-in">
<a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home">{logo()}</a>
<nav class="nav" id="nav" aria-label="Main">
<ul>{items}</ul>
<p class="nav-meta"><a href="{TEL_HREF}">{TEL}</a><a href="mailto:{EMAIL}">{EMAIL}</a><span>Greater Brisbane &amp; surrounds: we come to you</span></p>
</nav>
<div class="hdr-act">
<a class="btn btn-line btn-sm call" href="{TEL_HREF}" aria-label="Call MDG Makeup &amp; Hair on {TEL}">{ICON["phone"]}<span>Call</span></a>
<a class="btn btn-sm" href="contact">Enquire</a>
<button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span></button>
</div>
</div>
</header>'''

def footer():
    col = lambda links: "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
    return f'''<footer class="ftr">
<div class="wrap">
<div class="wm-wrap" data-reveal="fade"><a class="wordmark" href="./" aria-label="MDG Makeup &amp; Hair, home"><span class="wm-big">MDG</span>{S("Makeup &amp; Hair")}</a></div>
<div class="ftr-grid">
<div class="ftr-brand">
<p>Refined beauty. Personalised artistry.<br>A mobile makeup and hair team for Brisbane &amp; beyond.</p>
<p><a class="btn btn-cream" href="contact">Enquire now</a></p>
</div>
<nav class="ftr-nav" aria-label="Footer">
<div><p class="ftr-h">Quick links</p><ul>{col([("./", "Home"), ("about-us", "About Us"), ("our-services", "Our Services"), ("our-pricing", "Our Pricing")])}</ul></div>
<div><p class="ftr-h">Our work</p><ul>{col([("make-up-hair", "Make-up &amp; Hair"), ("photography", "Photography"), ("contact", "Contact Us")])}</ul></div>
</nav>
<address class="ftr-contact">
<p class="ftr-h">Contact</p>
<p>{ICON["pin"]}<span>Greater Brisbane &amp; surrounds</span></p>
<p>{ICON["phone"]}<a href="{TEL_HREF}">{TEL}</a></p>
<p>{ICON["mail"]}<a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>{ICON["insta"]}<a href="{INSTA}" target="_blank" rel="noopener">Follow us on Instagram</a></p>
</address>
</div>
</div>
<p class="copy">&copy; 2025 Marike De Groot. All Rights Reserved.</p>
</footer>'''

def page(fn, title, desc, body, graph, cur, head_extra=""):
    path = "" if fn == "index" else fn
    canon = SITE + path
    if fn != "index":
        h1 = title.split(" | ")[0]
        graph = [BUSINESS_REF, {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": CRUMB[fn], "item": canon}]}] + graph
    doc = f'''<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- DRAFT: remove this robots tag when the site goes live on the real domain -->
<meta name="robots" content="noindex, nofollow">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MDG Makeup &amp; Hair">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#E9E9E6">
<link rel="icon" href="{A}/img/logo.png">
<link rel="preload" href="{A}/fonts/cinzel-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}/fonts/jost-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
{head_extra}
<script>document.documentElement.className="js"</script>
<link rel="preload" href="{A}/fonts/allura-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}/motion/motion.css">
<link rel="stylesheet" href="css/style.css">
<script src="{A}/motion/motion.js" defer></script>
<script src="js/main.js" defer></script>
{ld(graph)}
</head>
<body>
{header("./" if fn == "index" else fn)}
<main id="main">
{body}
</main>
{footer()}
</body>
</html>
'''
    open(os.path.join(OUT, fn + ".html"), "w").write(doc)

CRUMB = {"about-us": "About Us", "our-services": "Services", "our-pricing": "Pricing", "make-up-hair": "Make-up & Hair Portfolio",
         "photography": "Photography", "contact": "Contact"}

BANNER_SIZES = "100vw"
def banner(h1, lead="", crumb=""):
    l = f'<p class="lead">{lead}</p>' if lead else ""
    return f'''<section class="banner">
{pic("img/banner-kit.jpg", "", [640, 1100, 1800], BANNER_SIZES, lazy=False, hi=True)}
<div class="wrap banner-in">
<nav class="crumb" aria-label="Breadcrumb"><a href="./">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>
<h1>{h1}</h1>{l}
</div>
</section>'''
BANNER_PRELOAD = lambda: preload_webp("img/banner-kit.jpg", [640, 1100, 1800], BANNER_SIZES)

def field(pfx, name, label, typ="text", req=False, full=False, ac="", extra=""):
    i = f"{pfx}-{name}"
    star = ' <span aria-hidden="true">*</span>' if req else ""
    r = " required" if req else ""
    a = f' autocomplete="{ac}"' if ac else ""
    cls = "field full" if full else "field"
    if typ == "textarea":
        ctl = f'<textarea id="{i}" name="{name}" rows="4"{r}></textarea>'
    elif typ == "select":
        ctl = f'<select id="{i}" name="{name}"{r}>{extra}</select>'
    else:
        ctl = f'<input id="{i}" name="{name}" type="{typ}"{r}{a}>'
    return f'<div class="{cls}"><label for="{i}">{label}{star}</label>{ctl}</div>'

FORM_NOTE = '''<!-- FORM SERVICE: there is no backend yet, so js/main.js turns this form into a pre-filled email (mailto).
     To use a form service (e.g. Formspree) set action="https://formspree.io/f/XXXXXXXX" method="post" on the <form>
     and remove the data-mailto attribute; the script then leaves the submission to the browser. -->'''

def cta(h2=f"Ready to book your {S('date')}?", p="Tell us your date, location and the services you have in mind, and we will come back to you with a quote."):
    return f'''<section class="cta-band">
<div class="wrap narrow center" data-reveal>
<h2 class="h-xl">{h2}</h2>
<p>{p}</p>
<p class="actions"><a class="btn" href="contact">Enquire now</a><a class="btn btn-line" href="{TEL_HREF}">Call {TEL}</a></p>
</div>
</section>'''

def counters():
    """Facts only: the HTML already holds the final numbers; the motion kit counts up to them."""
    items = [("26", "Years in makeup &amp; hair"), ("4", "Artists in the team"), ("12", "Luxury kit brands")]
    return ('<ul class="counts" data-reveal-stagger="0.15">' + "".join(
        f'<li data-reveal><span class="num" data-count-to="{n}">{n}</span><span class="lbl">{l}</span></li>' for n, l in items) + "</ul>")

BRANDS = [("nars", "NARS"), ("paul-mitchell", "Paul Mitchell"), ("make-up-for-ever", "Make Up For Ever"), ("makeup-by-mario", "Makeup by Mario"),
          ("mac", "MAC"), ("kyk-hair", "KYK Hair"), ("loreal", "L'Oréal"), ("hourglass", "Hourglass"), ("dior", "Dior"),
          ("charlotte-tilbury", "Charlotte Tilbury"), ("dyson", "Dyson"), ("chanel", "Chanel")]

# ------------------------------------------------------------------ home
def home():
    strip = [p for p in PHOTOS if p["group"] == "home-strip"]
    strip.sort(key=lambda p: int(p["file"].split("-")[-1].split(".")[0]))
    strip_html = "".join(
        f'<li><a class="g" href="{A}/{p["file"]}">{thumb(p, (402, 472), "", True)}</a></li>' for p in strip)
    hero_sizes = "(min-width:1400px) 1320px, 94vw"
    hero_w = [640, 1024, 1536]
    # flip cards: (id, image, alt, name, plain name, one-liner, price, links)
    svc = [
        ("bridal", "img/service-bridal.jpg", "Bride beneath a sheer veil holding a white bouquet", "Bridal", "Bridal makeup and hair",
         "Makeup and hair that lasts all day and night, suited to your features and style.", "Bride $395 &middot; Bridal party $275 pp", "our-pricing#bridal"),
        ("formals", "img/service-formals.jpg", "Formal makeup with winged liner, pink blush and a red lip", "Formals &amp; Events", "Formals and events",
         "Polished, long-lasting looks for formals, galas, corporate events and special occasions.", "From $170", "our-pricing#formals"),
        ("editorial", "img/service-editorial.jpg", "Editorial makeup: model in a red dress against tropical leaves", "Editorial", "Editorial makeup and hair",
         "Fashion editorials, campaigns, modelling test shoots and branding shoots.", "Quoted individually", ""),
        ("hairstyling", "img/service-hair.jpg", "Soft textured bridal updo seen from behind", "Hairstyling", "Hairstyling",
         "Long and shorter styles. Extensions, padding and fine-hair styling specialists.", "From $170", "our-pricing#formals"),
        ("photography", "gallery/photography-006.jpg", "Black-and-white portrait with soft natural makeup and long waves, photographed by Marike de Groot", "Photography", "Photography",
         "Branding, content, milestone and family shoots by Marike, with makeup and hair if you like.", "Quoted individually", ""),
    ]
    cards = "".join(f'''<li class="flip svc-card" data-reveal>
<div class="flip__inner">
<div class="flip__front"><div class="arch">{pic(img, alt, [360, 720], "(min-width:1100px) 230px, (min-width:700px) 30vw, 70vw")}</div>
<h3>{name}</h3>
<button class="flip__toggle" type="button" aria-expanded="false" aria-label="{plain}: show details"><span>Details</span><i class="pm" aria-hidden="true"></i></button></div>
<div class="flip__back"><p class="eyebrow">{name}</p><p>{desc}</p><p class="price">{price}</p>
<p class="fb-links"><a class="btn btn-sm" href="contact">Enquire</a>{f'<a class="tlink" href="{pl}">Prices</a>' if pl else ""}<a class="tlink" href="our-services#{sid}" aria-label="{plain}: more about this service">More</a></p></div>
</div></li>''' for sid, img, alt, name, plain, desc, price, pl in svc)
    T = [("sarah", "Lasted all day and night", "MDG Makeup and Hair exceeded my expectations! They created a stunning look that lasted all day and night. Highly recommended."),
         ("emily", "Like a princess", "The team at MDG Makeup and Hair made me feel like a princess on my wedding day. Their attention to detail and professionalism were exceptional."),
         ("jessica", "Beautiful and confident", "I couldn't have been happier with the results. MDG Makeup and Hair truly made me feel beautiful and confident for my special event."),
         ("olivia", "Brought my ideas to life", "I was amazed by the talent and creativity of the team. They listened to my ideas and brought them to life, making me feel incredible.")]
    slides = "".join(f'''<figure class="t-slide{" is-active" if i == 0 else ""}" role="group" aria-label="{n.title()}: testimonial {i + 1} of 4">
<div class="arch">{pic(f"img/testimonial-{n}.jpg", f"{n.title()}, an MDG client", [280, 560], "(min-width:1000px) 270px, (min-width:760px) 42vw, 150px")}</div>
<div class="t-text"><h3>{e(h)}</h3><blockquote><p>&ldquo;{e(q)}&rdquo;</p></blockquote><figcaption>{n.upper()}</figcaption></div>
</figure>''' for i, (n, h, q) in enumerate(T))
    brand_html = "".join(f'<li><picture><source type="image/webp" srcset="{A}/img/brand-{s}.webp"><img src="{A}/img/brand-{s}.png" alt="{e(n)}" width="350" height="200" loading="lazy" decoding="async"></picture></li>' for s, n in BRANDS)
    words = ["Bridal makeup", "Hair styling", "Formals &amp; events", "Editorial", "Photography"]
    tick = lambda dup: "".join(f'<li{" class=\"dup\" aria-hidden=\"true\"" if dup else ""}>{w}</li><li class="sep{" dup" if dup else ""}" aria-hidden="true">/</li>' for w in words)
    ticker = tick(0) + tick(1)   # said twice so the band never runs dry on very wide screens
    opts = '<option value="">Please choose</option>' + "".join(f"<option>{o}</option>" for o in ["Consultation", "Trial Session", "Hairstyling", "Makeup"])
    body = f'''<section class="hero">
<div class="wrap hero-copy">
<p class="eyebrow">MDG Makeup &amp; Hair &middot; Greater Brisbane</p>
<h1>Mobile Bridal {S("Makeup")} <span class="l2">&amp; Hair in Brisbane</span></h1>
<p class="lead">Refined beauty and personalised artistry for weddings, formals, events and editorial shoots. We come to you.</p>
<p class="actions"><a class="btn" href="#quote">Request a quote</a><a class="btn btn-line" href="our-pricing">View prices</a></p>
</div>
<div class="hero-media">
{pic("img/hero-poster.jpg", "Three clients with finished makeup and hair by MDG", hero_w, hero_sizes, lazy=False, hi=True)}
<video muted loop playsinline preload="metadata" data-src="{A}/video/hero.mp4" aria-hidden="true" tabindex="-1"></video>
<button class="v-toggle" type="button" hidden aria-label="Pause video"><span aria-hidden="true"></span></button>
</div>
</section>

<div class="mq ticker" data-marquee data-speed="34"><div class="mq__track"><ul class="mq__group">{ticker}</ul></div></div>

<section class="sec intro">
<div class="wrap narrow center" data-reveal>
<p class="eyebrow">Brisbane &amp; beyond</p>
<h2>Refined beauty. Personalised {S("artistry")}.</h2>
<p>MDG Makeup &amp; Hair is a mobile team based in Brisbane, Australia, led by Marike de Groot, with 26 years' experience in the industry. From weddings and formals to corporate events, special occasions and editorial shoots.</p>
<p>We create beautiful makeup and hair that suits your features, your style and the occasion, and that lasts.</p>
<p>Polished looks with skin that looks and feels like skin, and elevated makeup and hair. With a carefully chosen luxury kit and a calm, friendly approach, we bring the expertise to you, so you can relax and enjoy the experience.</p>
</div>
<div class="wrap">{counters()}</div>
</section>

<section class="sec strip-sec" aria-labelledby="strip-h">
<div class="wrap strip-head">
<div data-reveal><p class="eyebrow">Recent work</p><h2 id="strip-h">Wedding, formal and event looks</h2></div>
<div class="strip-nav"><button type="button" class="rnd" data-strip="-1" aria-label="Scroll photos back">{ICON["arrowl"]}</button><button type="button" class="rnd" data-strip="1" aria-label="Scroll photos forward">{ICON["arrow"]}</button></div>
</div>
<ul class="strip" data-lb tabindex="0" aria-label="Gallery highlights: 14 photos">{strip_html}</ul>
<p class="center strip-more"><a class="tlink" href="make-up-hair">See the full portfolio {ICON["arrow"]}</a></p>
</section>

<section class="sec services" aria-labelledby="svc-h">
<div class="wrap">
<div class="sec-head center" data-reveal><p class="eyebrow">What we do</p><h2 id="svc-h" class="h-xl">Our {S("Services")}</h2>
<p>Bridal makeup and hair, formals and events, editorial shoots, hairstyling and photography, brought to you anywhere in Brisbane and beyond.</p></div>
</div>
<ul class="flips" data-reveal-stagger="0.1">{cards}</ul>
<p class="center flips-more"><a class="tlink" href="our-services">Explore all services {ICON["arrow"]}</a></p>
</section>

<section class="sec founder" aria-labelledby="f-h">
<div class="wrap founder-grid">
<div class="founder-img" data-parallax="0.06"><div class="arch" data-reveal="fade">{pic("img/team-marike.jpg", "Marike de Groot, head make-up artist and hair stylist, with a client", [360, 668], "(min-width:900px) 420px, 80vw")}</div></div>
<div class="founder-text" data-reveal>
<p class="eyebrow">Founder &amp; head artist</p>
<h2 id="f-h" class="h-xl">I'm {S("Marike")}</h2>
<p class="lead">With 26 years in makeup and hair, working in South Africa, Melbourne, and now Brisbane, I bring an editorial eye and a calm, personal approach to every booking.</p>
<p>My signature is soft glam, beautiful skin, and hair that feels effortless, with each look tailored to the woman wearing it. Alongside me are Alyssa, Darlene and Emma, each bringing their own skills and care to the experience.</p>
<p class="actions"><a class="btn btn-line" href="about-us">Meet the team</a></p>
</div>
</div>
</section>

<section class="sec testimonials" aria-labelledby="t-h">
<div class="wrap">
<div class="sec-head center" data-reveal><p class="eyebrow">Kind words</p><h2 id="t-h" class="h-xl">Your {S("Experience")}</h2></div>
<div class="t-show" data-slides data-reveal aria-label="Client testimonials">
<div class="t-stage">{slides}</div>
<div class="t-ctrl">
<button type="button" class="rnd" data-t="-1" aria-label="Previous testimonial">{ICON["arrowl"]}</button>
<span class="t-count" aria-hidden="true">1 / 4</span>
<button type="button" class="rnd" data-t="1" aria-label="Next testimonial">{ICON["arrow"]}</button>
<button type="button" class="t-pause" hidden>Pause</button>
</div>
</div>
</div>
</section>

<section class="brands" aria-labelledby="b-h">
<p class="eyebrow center" id="b-h">A carefully chosen luxury kit</p>
<div class="mq brand-mq" data-marquee data-speed="30"><div class="mq__track"><ul class="mq__group" aria-label="Brands in our kit">{brand_html}</ul></div></div>
</section>

<section class="cta-band cta-img" aria-labelledby="cta-h">
<div class="wrap cta-grid">
<div class="cta-copy" data-reveal>
<p class="eyebrow">Weddings, formals, events &amp; shoots</p>
<h2 id="cta-h" class="h-xl">Ready to feel {S("beautiful")} on your day?</h2>
<p>Tell us your date, location and the services you have in mind, and we will come back to you with a quote.</p>
<p class="actions"><a class="btn" href="#quote">Request a quote</a><a class="btn btn-line" href="{TEL_HREF}">Call {TEL}</a></p>
</div>
<div class="cta-media" data-parallax="0.06"><div class="arch" data-reveal="fade">{pic("img/galleries-tile.jpg", "Editorial portrait with smoky eyes and gold disc earrings", [480, 638], "(min-width:900px) 440px, 70vw")}</div></div>
</div>
</section>

<section class="sec quote" id="quote" aria-labelledby="q-h">
<div class="wrap quote-grid">
<div class="quote-media arch" data-reveal="fade">{pic("img/quote-collage.jpg", "Collage of MDG bridal, formal and editorial makeup and hair looks", [420, 840], "(min-width:900px) 380px, 0px")}</div>
<div class="quote-form">
<h2 id="q-h">Request a {S("Quote")}</h2>
<p class="lead">Please take a moment to fill out the form. Tell us your date and location and we will be in touch about your makeup and hair in Brisbane.</p>
{FORM_NOTE}
<form class="form" data-mailto="MDG Makeup &amp; Hair | Quote Request" novalidate>
{field("q", "first", "First Name", ac="given-name")}
{field("q", "last", "Last Name", ac="family-name")}
{field("q", "email", "Email", "email", True, ac="email")}
{field("q", "phone", "Phone", "tel", True, ac="tel")}
{field("q", "date", "Event Date", "date")}
{field("q", "service", "What services are you interested in?", "select", extra=opts)}
{field("q", "where", "Where will we be doing your service(s)?")}
{field("q", "other", "Anything else you would like to share or ask?")}
{field("q", "message", "Leave us a message", "textarea", full=True)}
<div class="form-end"><button class="btn" type="submit">Submit</button><p class="form-status" role="status"></p></div>
</form>
</div>
</div>
</section>'''
    graph = [BUSINESS, {"@type": "WebSite", "@id": SITE + "#website", "name": "MDG Makeup & Hair", "url": SITE,
                        "inLanguage": "en-AU", "publisher": {"@id": SITE + "#business"}}]
    page("index", "Mobile Bridal Makeup & Hair Brisbane | MDG Makeup & Hair",
         "Mobile makeup and hair team led by Marike de Groot, 26 years' experience. Bridal, formals, events and editorial across Greater Brisbane & surrounds.",
         body, graph, "./", preload_webp("img/hero-poster.jpg", hero_w, hero_sizes))

# ------------------------------------------------------------------ about
def about():
    team = [
        ("marike", "Marike", "Head Make-up Artist and Hair Stylist", "Marike de Groot, head make-up artist and hair stylist, with a client",
         ["With 26 years in makeup and hair, working in South Africa, Melbourne, and now Brisbane, Marike brings an editorial eye and calm, personal approach to every booking.",
          "Her signature is soft glam, beautiful skin, and hair that feels effortless, with each look tailored to the woman wearing it.",
          "From bridal mornings to events and shoots, she still loves seeing a beautiful vision come together."]),
        ("alyssa", "Alyssa", "Senior Make-up &amp; Hair", "Alyssa applying makeup to a client on location",
         ["Alyssa has worked alongside her mum, Marike, since she was 16, developing a keen eye for colour matching, detail and beautiful skin, while keeping up with all the trends.",
          "Now taking on a growing role within MDG, she brings a fresh perspective and an easygoing presence to bridal and event bookings. Her relaxed, fun nature helps clients feel at ease and enjoy their time in the chair."]),
        ("darlene", "Darlene", "Makeup &amp; Hair Assistant", "Darlene, makeup and hair assistant at MDG",
         ["Originally from Melbourne, Darlene is the newest addition to MDG. A talented artist with a love of drawing, she brings an eye for detail and beautiful blending to her makeup work.",
          "Having already assisted Marike and Alyssa on several weddings, she's eager to keep learning and develop her skills."]),
        ("emma", "Emma", "Makeup &amp; Hair Assistant", "Emma applying makeup to a bride on her wedding morning",
         ["Originally from New Zealand, Emma loves makeup and experimenting on different looks.",
          "She's worked alongside Marike on weddings, from 3am wake-up calls to perfecting the final touches.",
          "Her gentle manner brings a reassuring presence to the chair, helping clients feel comfortable and cared for."]),
    ]
    cards = "".join(f'''<li class="member" data-reveal><div class="arch">{pic(f"img/team-{s}.jpg", alt, [360, 720], "(min-width:900px) 290px, (min-width:560px) 44vw, 78vw")}</div>
<h3>{n}</h3><p class="role">{r}</p>{"".join(f"<p>{e(x)}</p>" for x in ps)}</li>''' for s, n, r, alt, ps in team)
    body = banner(f"Our MDG {S('Story')}", "Brisbane makeup artists and hair stylists, led by Marike de Groot.", "About Us") + f'''
<section class="sec story">
<div class="wrap story-grid">
<div class="prose">
<h2>Mobile makeup artist and hair stylist in Brisbane</h2>
<p class="lead">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p>
<p>I'm Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
<p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across <a href="our-services#bridal">bridal</a>, <a href="our-services#formals">formals, special occasions, corporate events</a> and <a href="our-services#editorial">editorial shoots</a>.</p>
<p>Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we're getting one client ready, or looking after a whole bridal party.</p>
<p>Our signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p>
<p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p>
<p>Book us for hair, makeup or both. We'll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready.</p>
<p class="actions"><a class="btn" href="contact">Enquire</a><a class="btn btn-line" href="our-pricing">See our prices</a></p>
</div>
<div class="story-img arch" data-reveal="fade">{pic("img/about-story.jpg", "Marike styling a bride's hair behind the scenes on a shoot", [480, 960], "(min-width:900px) 460px, 92vw")}</div>
</div>
</section>

<section class="facts-strip" aria-label="MDG in numbers">
<div class="wrap">{counters()}</div>
</section>

<section class="sec team" aria-labelledby="team-h">
<div class="wrap">
<div class="sec-head center" data-reveal><p class="eyebrow">Marike, Alyssa, Darlene &amp; Emma</p><h2 id="team-h" class="h-xl">Meet the {S("Team")}</h2>
<p>Your dedicated MDG make-up and hair styling team. We travel to your location for convenience.</p></div>
<ul class="cards team-cards" data-reveal-stagger="0.1">{cards}</ul>
</div>
</section>
''' + cta(f"Let us come to {S('you')}", "From one client to a whole bridal party, tell us about your day and we will put together a quote.")
    people = [{"@type": "Person", "name": n2, "jobTitle": j, "worksFor": {"@id": SITE + "#business"}} for n2, j in
              [("Marike de Groot", "Head Make-up Artist and Hair Stylist"), ("Alyssa", "Senior Make-up & Hair"),
               ("Darlene", "Makeup & Hair Assistant"), ("Emma", "Makeup & Hair Assistant")]]
    page("about-us", "About Our Brisbane Makeup & Hair Team | MDG Makeup & Hair",
         "Meet Marike de Groot and the MDG team: mobile makeup and hair artists for weddings, formals, events and editorial shoots across Greater Brisbane.",
         body, people, "about-us", BANNER_PRELOAD())

# ------------------------------------------------------------------ services
def services():
    def block(i, sid, img, alt, kicker, h2, paras, inc_title, inc, facts, links):
        li = "".join(f"<li>{x}</li>" for x in inc)
        fx = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts)
        lk = "".join(f'<a class="{"btn" if j == 0 else "tlink"}" href="{h}">{t}{"" if j == 0 else " " + ICON["arrow"]}</a>' for j, (h, t) in enumerate(links))
        return f'''<section class="svc{" rev" if i % 2 else ""}" id="{sid}" aria-labelledby="{sid}-h">
<div class="wrap svc-grid">
<div class="svc-img arch" data-reveal="fade">{pic(img, alt, [420, 840], "(min-width:900px) 400px, 80vw")}</div>
<div class="svc-text" data-reveal>
<p class="eyebrow">{kicker}</p>
<h2 id="{sid}-h">{h2}</h2>
{"".join(f"<p>{p}</p>" for p in paras)}
<h3>{inc_title}</h3>
<ul class="ticks">{li}</ul>
<dl class="facts">{fx}</dl>
<p class="actions">{lk}</p>
</div>
</div>
</section>'''
    blocks = [
        ("bridal", "img/service-bridal.jpg", "Bride beneath a sheer veil holding a white bouquet", "Weddings",
         "Bridal makeup and hair, Brisbane",
         ["Beautifully applied makeup to last all day and night, suiting your features and your style. We look after brides, the bridal party and mothers, and we come to you on the morning of your wedding.",
          "A bridal hair and makeup trial is held on weekdays; mobile trials are available with travel added."],
         "The bridal appointment includes", ["Luxury skin prep", "Premium lashes", "Hair padding", "Veil and clip-in placement", "Body glow", "A touch-up kit"],
         [("Bride, hair &amp; makeup", "$395"), ("Bridal party, hair &amp; makeup", "$275 per person"), ("Trial", "$300")],
         [("contact", "Enquire about your date"), ("our-pricing#bridal", "Bridal prices"), ("make-up-hair", "Bridal portfolio")]),
        ("formals", "img/service-formals.jpg", "Formal makeup with winged liner, pink blush and a red lip", "Formals, galas &amp; corporate",
         "Formal and event hair and makeup",
         ["Professional, high-end makeup and hair for formals, semi-formals, end-of-year functions, conferences, glam bars, birthdays and special occasions.",
          "Polished, long-lasting looks tailored to you, wherever in Brisbane you are getting ready."],
         "Your appointment includes", ["Luxury skin prep", "Long-wearing makeup and custom lashes", "Personalised hair styling", "Face-framing trimming if needed", "A touch-up kit"],
         [("Makeup", "$170"), ("Hairstyling", "from $170"), ("Hair &amp; makeup", "from $340")],
         [("contact", "Book your formal or event"), ("our-pricing#formals", "Formal &amp; event prices"), ("make-up-hair", "See recent looks")]),
        ("editorial", "img/service-editorial.jpg", "Editorial makeup: model in a red dress against tropical leaves", "Shoots &amp; campaigns",
         "Editorial makeup and hair",
         ["Makeup and hair for fashion editorials, campaigns, modelling test shoots and branding shoots.",
          "Our signature is refined beauty with an editorial influence: thoughtfully prepared skin that looks and feels like skin, and hair styled to suit the brief."],
         "What we bring", ["A carefully chosen luxury professional kit", "Experience across different skin textures, ages and hair types", "A calm, friendly presence on set", "Photography by Marike, if you would like a one-stop shop"],
         [("Led by", "Marike de Groot"), ("Experience", "26 years")],
         [("contact", "Talk to us about your shoot"), ("make-up-hair", "Editorial portfolio"), ("photography", "Photography")]),
        ("hairstyling", "img/service-hair-2.jpg", "Half-up style with long blonde waves and a floral hair piece", "Hair",
         "Hairstyling, extensions and padding",
         ["Advanced hairstyling for long and shorter styles. We are extensions, padding and fine-hair styling specialists, so your style has the shape you want and holds.",
          "Book hair on its own for a formal or event, or together with makeup."],
         "Good to know", ["Personalised styling, with face-framing trimming if needed", "Clip-in extension placement: +$30 for formals and events", "Extra-long or very thick hair: +$30", "Hair padding is included in the bridal appointment"],
         [("Hairstyling", "from $170"), ("Hair &amp; makeup", "from $340")],
         [("contact", "Enquire about hairstyling"), ("our-pricing#formals", "Hair prices"), ("make-up-hair", "Hair portfolio")]),
        ("photography", "gallery/photography-006.jpg", "Black-and-white portrait with soft natural makeup and long waves, photographed by Marike de Groot", "By Marike",
         "Portrait and branding photography",
         ["Marike photographs branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots.",
          "Combine your shoot with makeup, hair and creative direction and make it a one-stop shop, for something personal or for your brand."],
         "Shoots we photograph", ["Branding and content shoots", "Milestone birthdays and formals", "Family and boudoir", "Small weddings", "Modelling test shoots"],
         [("Photographer", "Marike de Groot"), ("Add", "Makeup, hair &amp; creative direction")],
         [("contact", "Reach out for a chat"), ("photography", "Photography gallery")]),
    ]
    jump = "".join(f'<li><a href="#{b[0]}">{t}</a></li>' for b, t in zip(blocks, ["Bridal", "Formals &amp; events", "Editorial", "Hairstyling", "Photography"]))
    body = banner(f"Makeup &amp; Hair {S('Services')} in Brisbane", "Wedding makeup, formal hair and makeup, editorial work, hairstyling and photography. A mobile team across Greater Brisbane: we come to you.", "Services") + f'''
<nav class="jump" aria-label="Services on this page"><ul class="wrap">{jump}</ul></nav>
''' + "".join(block(i, *b) for i, b in enumerate(blocks)) + f'''
<section class="sec quote-strip" aria-labelledby="gq-h">
<div class="wrap narrow center" data-reveal>
<h2 id="gq-h" class="h-xl">Get a {S("Quote")}</h2>
<p class="lead">Please take a moment to fill out the form and we will be in touch.</p>
{FORM_NOTE}
<form class="form form-inline" data-mailto="MDG Makeup &amp; Hair | Quote Request" novalidate>
{field("s", "first", "First Name", ac="given-name")}
{field("s", "last", "Last Name", ac="family-name")}
{field("s", "email", "Email", "email", True, ac="email")}
<div class="form-end"><button class="btn" type="submit">Send</button><p class="form-status" role="status"></p></div>
</form>
</div>
</section>'''
    svc_ld = [{"@type": "Service", "name": n, "serviceType": n, "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}, {"@type": "AdministrativeArea", "name": "Moreton Bay"}, {"@type": "AdministrativeArea", "name": "Logan"}, {"@type": "AdministrativeArea", "name": "Ipswich"}, {"@type": "AdministrativeArea", "name": "Redland City"}],
               "provider": {"@id": SITE + "#business"}, "url": SITE + "our-services#" + i}
              for i, n in [("bridal", "Bridal makeup and hair"), ("formals", "Formal and event makeup and hair"),
                           ("editorial", "Editorial makeup and hair"), ("hairstyling", "Hairstyling with extensions and padding"),
                           ("photography", "Portrait and branding photography")]]
    page("our-services", "Bridal, Formal & Editorial Makeup and Hair | MDG Brisbane",
         "Bridal makeup and hair, formals and events, editorial shoots, hairstyling with extensions, and photography. We come to you across Greater Brisbane.",
         body, svc_ld, "our-services", BANNER_PRELOAD())

# ------------------------------------------------------------------ pricing
FAQ = [
    ("Do you come to me?", "Yes: we are a mobile team travelling across Greater Brisbane and surrounds. Travel starts from $55, is quoted by location, and parking and tolls are additional."),
    ("How much is bridal hair and makeup in Brisbane?", "Bride hair & makeup is $395; bridal party hair & makeup is $275 per person; mother of the bride/groom hair & makeup is $260."),
    ("Do you offer bridal trials?", "Yes: a bridal hair & makeup trial is $300, held on weekdays. Mobile trials are available with travel added."),
    ("Can I book only hair or only makeup for my wedding day?", "Hair-only and makeup-only wedding-day services must form part of a group booking; single-service bookings aren't available."),
    ("How do I secure my wedding date?", "A 50% deposit secures your booking, and the wedding balance is due one week before."),
    ("Is there a charge for early starts or public holidays?", "Starts before 6:00 am are +$100 per artist; public holidays are +15%."),
    ("Do you work with hair extensions?", "Yes: we specialise in extensions, padding and fine hair. Clip-in extension placement is +$30 for formals and events, and +$35 per person for the bridal party."),
    ("What's included in a formal or event appointment?", "Luxury skin prep, long-wearing makeup and custom lashes, personalised hair styling with face-framing trimming if needed, and a touch-up kit."),
    ("Do you also offer photography?", "Yes: Marike photographs branding and content shoots, milestone birthdays, formals, family and small weddings, and can combine the shoot with makeup and hair."),
]

def pricing():
    def table(cap, rows):
        r = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
        return f'<table class="prices"><caption class="sr">{cap}</caption><thead class="sr"><tr><th scope="col">Service</th><th scope="col">Price</th></tr></thead><tbody>{r}</tbody></table>'
    faq = "".join(f'<details class="faq"><summary><h3>{e(q)}</h3><span class="pm" aria-hidden="true"></span></summary><div class="faq-a"><p>{e(a)}</p></div></details>' for q, a in FAQ)
    body = banner(f"Our {S('Price')} List", "2027 bridal, formal and event makeup and hair prices for Brisbane &amp; beyond.", "Pricing") + f'''
<nav class="jump" aria-label="Price list sections"><ul class="wrap"><li><a href="#bridal">Bridal</a></li><li><a href="#formals">Formals &amp; events</a></li><li><a href="#travel">Travel &amp; booking</a></li><li><a href="#faq">FAQ</a></li></ul></nav>

<section class="sec price-sec" id="bridal" aria-labelledby="bridal-h">
<div class="wrap price-grid">
<div class="price-head" data-reveal>
<p class="eyebrow">Bridal</p>
<h2 id="bridal-h">Bridal hair and makeup prices</h2>
<p>Hair &amp; makeup for your wedding day.</p>
<p><a class="tlink" href="our-services#bridal">About our bridal service {ICON["arrow"]}</a></p>
</div>
<div class="price-body" data-reveal>
{table("Bridal hair and makeup prices", [("Bride &middot; hair &amp; makeup", "$395"), ("Bridal party &middot; hair &amp; makeup", "$275 <small>per person</small>"), ("Mother &middot; hair &amp; makeup", "$260"), ("Bride &middot; makeup only", "$200"), ("Bride &middot; hair only", "$200"), ("Bridal hair &amp; makeup trial", "$300")])}
<div class="notes">
<div><h3>The bridal appointment includes</h3><p>Luxury skin prep, premium lashes, hair padding, veil &amp; clip-in placement, body glow and a touch-up kit.</p></div>
<div><h3>Minimum booking</h3><p>Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p></div>
<div><h3>Trials</h3><p>Trials are held on weekdays. Mobile trials are available with travel added.</p></div>
</div>
</div>
</div>
</section>

<section class="sec price-sec alt" id="formals" aria-labelledby="formals-h">
<div class="wrap price-grid">
<div class="price-head" data-reveal>
<p class="eyebrow">Formals &amp; events</p>
<h2 id="formals-h">Formal and event makeup and hair prices</h2>
<p>Semi-formals, formals &amp; special occasions.</p>
<p><a class="tlink" href="our-services#formals">About formals &amp; events {ICON["arrow"]}</a></p>
</div>
<div class="price-body" data-reveal>
{table("Formal and event makeup and hair prices", [("Makeup", "$170"), ("Hairstyling", "<small>from</small> $170"), ("Hair &amp; makeup", "<small>from</small> $340"), ("Extra-long / very thick hair", "+$30"), ("Clip-in extension placement", "+$30")])}
<div class="notes">
<div><h3>Your appointment includes</h3><p>Luxury skin prep, long-wearing makeup and custom lashes; personalised styling, face-framing trimming if needed, and a touch-up kit.</p></div>
</div>
</div>
</div>
</section>

<section class="sec price-sec" id="travel" aria-labelledby="travel-h">
<div class="wrap price-grid">
<div class="price-head" data-reveal>
<p class="eyebrow">Brisbane &amp; beyond</p>
<h2 id="travel-h">Travel &amp; booking details</h2>
<p>We are a mobile team, and we travel to you across Greater Brisbane and surrounds.</p>
</div>
<div class="price-body" data-reveal>
{table("Travel, extras and surcharges", [("Mobile travel <small>quoted by location; parking and tolls additional</small>", "<small>from</small> $55"), ("Extra-long / very thick bridal hair", "+$35"), ("Bridal party clip-in placement", "+$35"), ("Flower girl", "$95"), ("Early starts <small>before 6:00 am, per artist</small>", "+$100"), ("Public holidays", "+15%")])}
<div class="notes">
<div><h3>Securing your date</h3><p>A 50% deposit secures your booking; the wedding balance is due one week prior.</p></div>
</div>
</div>
</div>
</section>

<section class="sec faq-sec alt" id="faq" aria-labelledby="faq-h">
<div class="wrap narrow">
<div class="sec-head center" data-reveal><h2 id="faq-h">Frequently asked questions</h2>
<p>Bridal makeup prices, trials, travel and booking with MDG in Brisbane.</p></div>
<div class="faqs">{faq}</div>
</div>
</section>
''' + cta(f"Ready for a {S('quote')}?", "Send us your date, location and numbers and we will confirm availability and travel.")
    faq_ld = [{"@type": "FAQPage", "@id": SITE + "our-pricing#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    page("our-pricing", "Bridal & Formal Makeup and Hair Prices | MDG Brisbane",
         "2027 prices: bride hair & makeup $395, bridal party $275 pp, formals from $170. Mobile across Greater Brisbane & surrounds, travel from $55.",
         body, faq_ld, "our-pricing", BANNER_PRELOAD())

# ------------------------------------------------------------------ galleries
def gallery(group, first):
    ps = [p for p in PHOTOS if p["group"] == group]
    items = "".join(
        f'<li{"" if i < first else " class=\"more-item\""}><a class="g" href="{A}/{p["file"]}">{thumb(p, (520, 520), "", i >= 4)}</a></li>'
        for i, p in enumerate(ps))
    n = len(ps)
    return f'''<ul class="grid" id="{group}-grid" data-lb data-page="{first}">{items}</ul>
<div class="grid-more center"><p class="grid-status" role="status" aria-live="polite"></p>
<button class="btn btn-line" type="button" data-more="{group}-grid" hidden>Load more</button></div>''', n, ps

def work():
    g, n, ps = gallery("make-up-hair", 24)
    body = banner(f"Make-up &amp; Hair {S('Portfolio')}", "Bridal, formal, event and editorial makeup and hair by our mobile Brisbane team.", "Our Work") + f'''
<section class="sec gallery-sec" aria-labelledby="g-h">
<div class="wrap">
<div class="sec-head center" data-reveal><h2 id="g-h">Bridal makeup and wedding hair, formals and editorial</h2>
<p>{n} looks from our chair: brides and bridal parties, formals and events, editorial shoots and hairstyling. Select a photo to view it full size.</p>
<p class="links"><a class="tlink" href="our-services">Our services {ICON["arrow"]}</a><a class="tlink" href="our-pricing">Prices {ICON["arrow"]}</a><a class="tlink" href="photography">Photography {ICON["arrow"]}</a></p></div>
{g}
</div>
</section>
''' + cta(f"Love a {S('look')}?", "Tell us which styles caught your eye, and your date and location, and we will put together a quote.")
    img_ld = [{"@type": "ImageGallery", "name": "Make-up & Hair Portfolio", "url": SITE + "make-up-hair",
               "about": {"@id": SITE + "#business"}}]
    page("make-up-hair", "Makeup & Hair Portfolio | MDG Makeup & Hair Brisbane",
         "Portfolio of bridal, formal, event and editorial makeup and hair by MDG Makeup & Hair, a mobile team serving Greater Brisbane & surrounds.",
         body, img_ld, "make-up-hair", BANNER_PRELOAD())

def photography():
    g, n, ps = gallery("photography", 24)
    body = banner(S("Photography"), "Portrait, branding and content photography in Brisbane by Marike de Groot.", "Photography") + f'''
<section class="sec photo-intro">
<div class="wrap narrow prose" data-reveal>
<h2>Branding, portrait and milestone photography</h2>
<p>Being surrounded by photographers, working at a photo studio in South Africa for 4 years, and various advertising and fashion campaigns, as well as having a stint in marketing, assisting clients with their brand aesthetic, I started developing a keen eye capturing striking, impactful images.</p>
<p>This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew to modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.</p>
<p>If you are interested in having your photos taken, and making it a one-stop shop including <a href="our-services">make-up, hair</a> and creative assistance, for something personal or for your brand, please <a href="contact">reach out for a chat</a>, and we can make it happen.</p>
</div>
</section>
<section class="sec gallery-sec flush" aria-labelledby="g-h">
<div class="wrap">
<h2 id="g-h" class="sr">Photography gallery</h2>
{g}
</div>
</section>
''' + cta(f"Planning a {S('shoot')}?", "Branding, content, a milestone birthday or family: reach out for a chat and we can make it happen, with makeup and hair included if you like.")
    img_ld = [{"@type": "ImageGallery", "name": "Photography by Marike de Groot", "url": SITE + "photography",
               "about": {"@id": SITE + "#business"}}]
    page("photography", "Portrait & Branding Photography Brisbane | MDG",
         "Branding, content, milestone, formal and family photography by Marike de Groot, with makeup and hair as a one-stop shop across Greater Brisbane.",
         body, img_ld, "photography", BANNER_PRELOAD())

# ------------------------------------------------------------------ contact
def contact():
    body = banner(f"Contact {S('Us')}", "Enquire or book your makeup artist in Brisbane. We are mobile and come to you.", "Contact") + f'''
<section class="sec contact">
<div class="wrap contact-grid">
<div class="contact-info" data-reveal>
<h2>Book your makeup and hair</h2>
<p>Feel free to contact us by email or phone. Tell us your date, your location and what you have in mind.</p>
<ul class="contact-list">
<li>{ICON["mail"]}<div><span class="lbl">Email</span><a href="{BOOK}">{EMAIL}</a></div></li>
<li>{ICON["phone"]}<div><span class="lbl">Phone</span><a href="{TEL_HREF}">{TEL}</a></div></li>
<li>{ICON["pin"]}<div><span class="lbl">Serving</span>Greater Brisbane &amp; surrounds<br><small>A mobile service: we come to you</small></div></li>
<li>{ICON["insta"]}<div><span class="lbl">Instagram</span><a href="{INSTA}" target="_blank" rel="noopener">@mdg_makeup_hair</a></div></li>
</ul>
<p class="links"><a class="tlink" href="our-pricing">Price list {ICON["arrow"]}</a><a class="tlink" href="our-pricing#faq">FAQs {ICON["arrow"]}</a></p>
</div>
<div class="contact-form" data-reveal>
<h2>Send us a message</h2>
<p>You can also send us a message using the contact form below.</p>
{FORM_NOTE}
<form class="form" data-mailto="MDG Makeup &amp; Hair | Website Message" novalidate>
{field("c", "first", "First Name", req=True, ac="given-name")}
{field("c", "last", "Last Name", req=True, ac="family-name")}
{field("c", "email", "Your Email", "email", True, ac="email")}
{field("c", "phone", "Phone No.", "tel", ac="tel")}
{field("c", "message", "Message", "textarea", full=True)}
<div class="form-end"><button class="btn" type="submit">Submit</button><p class="form-status" role="status"></p></div>
</form>
</div>
</div>
</section>'''
    c_ld = [{"@type": "ContactPage", "name": "Contact MDG Makeup & Hair", "url": SITE + "contact", "about": {"@id": SITE + "#business"}}]
    page("contact", "Contact & Book | MDG Makeup & Hair, Greater Brisbane",
         "Enquire or book MDG Makeup & Hair: call 0410 616 408 or email info@mdgmakeuphairbrisbane.com.au. Mobile across Greater Brisbane & surrounds.",
         body, c_ld, "contact", BANNER_PRELOAD())

if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    home(); about(); services(); pricing(); work(); photography(); contact()
    print("built 7 pages")
