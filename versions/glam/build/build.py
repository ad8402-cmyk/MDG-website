#!/usr/bin/env python3
"""Static site generator for the MDG Makeup & Hair "Dark Glam" version.

Run:  python3 build/build.py   (from versions/glam/ or anywhere)
Writes the seven plain-HTML pages next to css/ and js/. No runtime dependencies:
galleries, look data and structured data are all rendered into static HTML here.
"""
import json, os, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ASSETS_DIR = os.path.normpath(os.path.join(OUT, "..", "..", "assets"))
A = "../../assets/"          # path from a page to the shared assets (change to "assets/" when deployed at the root)
SITE = "https://www.mdgmakeuphairbrisbane.com.au/"
EMAIL = "info@mdgmakeuphairbrisbane.com.au"
PHONE_DISPLAY = "0410 616 408"
PHONE_HREF = "tel:+61410616408"
INSTA = "https://www.instagram.com/mdg_makeup_hair"
SUBJECT = "MDG Makeup & Hair | Booking Enquiry"
MAILTO = "mailto:" + EMAIL + "?subject=MDG%20Makeup%20%26%20Hair%20%7C%20Booking%20Enquiry"

PHOTOS = json.load(open(os.path.join(ASSETS_DIR, "data", "photos.json")))
e = lambda s: html.escape(s, quote=True)

_size_cache = {}
def size(rel):
    if rel not in _size_cache:
        with Image.open(os.path.join(ASSETS_DIR, rel)) as im:
            _size_cache[rel] = im.size
    return _size_cache[rel]

def has_webp(rel):
    return os.path.exists(os.path.join(ASSETS_DIR, os.path.splitext(rel)[0] + ".webp"))

def pic(rel, alt, cls="", lazy=True, sizes=None, img_cls="", extra=""):
    """<picture> with the .webp sibling (when present) and the jpg/png as fallback."""
    w, h = size(rel)
    attrs = f'src="{A}{rel}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"'
    attrs += ' loading="lazy"' if lazy else ' fetchpriority="high"'
    if img_cls: attrs += f' class="{img_cls}"'
    if extra: attrs += " " + extra
    src = f'<source srcset="{A}{os.path.splitext(rel)[0]}.webp" type="image/webp">' if has_webp(rel) else ""
    c = f' class="{cls}"' if cls else ""
    return f"<picture{c}>{src}<img {attrs}></picture>"

# ---------------------------------------------------------------- content
PAGES = {
    "index": dict(path="", nav="Home",
        title="Mobile Bridal Makeup & Hair Brisbane | MDG Makeup & Hair",
        desc="Mobile makeup and hair team led by Marike de Groot, 26 years' experience. Bridal, formals, events and editorial across Greater Brisbane & surrounds."),
    "about-us": dict(path="about-us", nav="About",
        title="About Our Brisbane Makeup & Hair Team | MDG Makeup & Hair",
        desc="Meet Marike de Groot and the MDG team: mobile makeup and hair artists for weddings, formals, events and editorial shoots across Greater Brisbane."),
    "our-services": dict(path="our-services", nav="Services",
        title="Bridal, Formal & Editorial Makeup and Hair | MDG Brisbane",
        desc="Bridal makeup and hair, formals and events, editorial shoots, hairstyling with extensions, and photography. We come to you across Greater Brisbane."),
    "our-pricing": dict(path="our-pricing", nav="Pricing",
        title="Bridal & Formal Makeup and Hair Prices | MDG Brisbane",
        desc="2027 prices: bride hair & makeup $395, bridal party $275 pp, formals from $170. Mobile across Greater Brisbane & surrounds, travel from $55."),
    "make-up-hair": dict(path="make-up-hair", nav="Portfolio",
        title="Makeup & Hair Portfolio | MDG Makeup & Hair Brisbane",
        desc="Portfolio of bridal, formal, event and editorial makeup and hair by MDG Makeup & Hair, a mobile team serving Greater Brisbane & surrounds."),
    "photography": dict(path="photography", nav="Photography",
        title="Portrait & Branding Photography Brisbane | MDG",
        desc="Branding, content, milestone, formal and family photography by Marike de Groot, with makeup and hair as a one-stop shop across Greater Brisbane."),
    "contact": dict(path="contact", nav="Contact",
        title="Contact & Book | MDG Makeup & Hair, Greater Brisbane",
        desc="Enquire or book MDG Makeup & Hair: call 0410 616 408 or email info@mdgmakeuphairbrisbane.com.au. Mobile across Greater Brisbane & surrounds."),
}
ORDER = ["index", "about-us", "our-services", "our-pricing", "make-up-hair", "photography", "contact"]
href = lambda key: "./" if key == "index" else PAGES[key]["path"]

LOOKS = [  # key, label, short line, cover file number
    ("bridal", "Bridal", "Wedding-day makeup and hair", "011"),
    ("bridal-party", "Bridal party", "Bridesmaids and mothers", "034"),
    ("formal-event", "Formals & events", "Formals, galas and occasions", "032"),
    ("editorial", "Editorial", "Campaigns and test shoots", "028"),
    ("hair", "Hair", "Waves, updos and extensions", "017"),
]
PORTFOLIO = [p for p in PHOTOS if p["group"] == "make-up-hair"]
PHOTOGRAPHY = [p for p in PHOTOS if p["group"] == "photography"]
STRIP = [p for p in PHOTOS if p["group"] == "home-strip"]
by_cat = lambda c: [p for p in PORTFOLIO if p["category"] == c]

BRIDAL_PRICES = [("Bride · hair & makeup", "$395"), ("Bridal party · hair & makeup", "$275", "per person"),
    ("Mother · hair & makeup", "$260"), ("Bride · makeup only", "$200"), ("Bride · hair only", "$200"),
    ("Bridal hair & makeup trial", "$300")]
FORMAL_PRICES = [("Makeup", "$170"), ("Hairstyling", "$170", "from"), ("Hair & makeup", "$340", "from"),
    ("Extra-long / very thick hair", "+$30"), ("Clip-in extension placement", "+$30")]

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

TESTIMONIALS = [
 ("sarah", "Sarah", "MDG Makeup and Hair exceeded my expectations! They created a stunning look that lasted all day and night. Highly recommended."),
 ("emily", "Emily", "The team at MDG Makeup and Hair made me feel like a princess on my wedding day. Their attention to detail and professionalism were exceptional."),
 ("jessica", "Jessica", "I couldn't have been happier with the results. MDG Makeup and Hair truly made me feel beautiful and confident for my special event."),
 ("olivia", "Olivia", "I was amazed by the talent and creativity of the team. They listened to my ideas and brought them to life, making me feel incredible."),
]

TEAM = [
 ("marike", "Marike", "Head Make-up Artist and Hair Stylist", "Marike de Groot",
  "Marike de Groot, head makeup artist and hair stylist at MDG, holding a palette beside a client",
  ["With 26 years in makeup and hair, working in South Africa, Melbourne, and now Brisbane, Marike brings an editorial eye and calm, personal approach to every booking.",
   "Her signature is soft glam, beautiful skin, and hair that feels effortless, with each look tailored to the woman wearing it. From bridal mornings to events and shoots, she still loves seeing a beautiful vision come together."]),
 ("alyssa", "Alyssa", "Senior Make-up & Hair", "Alyssa",
  "Alyssa, senior makeup and hair artist at MDG, applying makeup to a seated client",
  ["Alyssa has worked alongside her mum, Marike, since she was 16, developing a keen eye for colour matching, detail and beautiful skin, while keeping up with all the trends.",
   "Now taking on a growing role within MDG, she brings a fresh perspective and an easygoing presence to bridal and event bookings. Her relaxed, fun nature helps clients feel at ease and enjoy their time in the chair."]),
 ("darlene", "Darlene", "Makeup & Hair Assistant", "Darlene",
  "Darlene, makeup and hair assistant at MDG, smiling in a black and white portrait",
  ["Originally from Melbourne, Darlene is the newest addition to MDG. A talented artist with a love of drawing, she brings an eye for detail and beautiful blending to her makeup work.",
   "Having already assisted Marike and Alyssa on several weddings, she's eager to keep learning and develop her skills."]),
 ("emma", "Emma", "Makeup & Hair Assistant", "Emma",
  "Emma, makeup and hair assistant at MDG, applying makeup to a bride in a robe",
  ["Originally from New Zealand, Emma loves makeup and experimenting on different looks. She's worked alongside Marike on weddings, from 3am wake-up calls to perfecting the final touches.",
   "Her gentle manner brings a reassuring presence to the chair, helping clients feel comfortable and cared for."]),
]

BRANDS = [("nars", "NARS"), ("paul-mitchell", "Paul Mitchell"), ("make-up-for-ever", "Make Up For Ever"),
    ("makeup-by-mario", "Makeup by Mario"), ("mac", "MAC"), ("kyk-hair", "KYK Hair"), ("loreal", "L'Oréal"),
    ("hourglass", "Hourglass"), ("dior", "Dior"), ("charlotte-tilbury", "Charlotte Tilbury"), ("dyson", "Dyson"), ("chanel", "Chanel")]

# ---------------------------------------------------------------- icons
ICON = dict(
 arrow='<svg class="i" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
 prev='<svg class="i" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
 next='<svg class="i" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
 close='<svg class="i" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
 pause='<svg class="i i-pause" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5v14M16 5v14" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
 play='<svg class="i i-play" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5l11 7-11 7z" fill="currentColor"/></svg>',
 plus='<svg class="i i-plus" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
 insta='<svg class="i" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="17" cy="7" r="1" fill="currentColor"/></svg>',
 phone='<svg class="i" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 3h3l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v3a3 3 0 0 1-3 3A15 15 0 0 1 3 6a3 3 0 0 1 3-3z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>',
 mail='<svg class="i" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="3" y="5.5" width="18" height="13" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M3.5 6.5l8.500 6.500 8.500-6.500" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>',
 pin='<svg class="i" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 21s7-6.2 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="12" cy="9.500" r="2.500" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>',
)

# ---------------------------------------------------------------- structured data
BIZ_ID = SITE + "#business"
def offer(name, price, desc=None):
    o = {"@type": "Offer", "price": price, "priceCurrency": "AUD", "itemOffered": {"@type": "Service", "name": name}}
    if desc: o["description"] = desc
    return o

def business_full():
    return {
        "@type": ["BeautySalon", "HairSalon"], "@id": BIZ_ID, "name": "MDG Makeup & Hair", "url": SITE,
        "description": "Mobile makeup and hair team serving Greater Brisbane and surrounds, led by Marike de Groot. Bridal, formals, events and editorial.",
        "slogan": "Refined beauty. Personalised artistry.",
        "telephone": "+61 410 616 408", "email": EMAIL,
        "image": SITE + "assets/img/og-image.jpg", "logo": SITE + "assets/img/logo.png", "priceRange": "$$",
        "address": {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"},
        "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}, {"@type": "AdministrativeArea", "name": "Moreton Bay"}, {"@type": "AdministrativeArea", "name": "Logan"}, {"@type": "AdministrativeArea", "name": "Ipswich"}, {"@type": "AdministrativeArea", "name": "Redland City"}],
        "founder": {"@type": "Person", "name": "Marike de Groot", "jobTitle": "Head Make-up Artist and Hair Stylist"},
        "sameAs": [INSTA],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Makeup and hair services", "itemListElement": [
            {"@type": "OfferCatalog", "name": "Bridal", "itemListElement": [
                offer("Bride hair & makeup", "395"), offer("Bridal party hair & makeup", "275", "Per person"),
                offer("Mother hair & makeup", "260"), offer("Bride makeup only", "200", "Must form part of a group booking"),
                offer("Bride hair only", "200", "Must form part of a group booking"), offer("Bridal hair & makeup trial", "300"),
                offer("Flower girl", "95")]},
            {"@type": "OfferCatalog", "name": "Formals & events", "itemListElement": [
                offer("Makeup", "170"), offer("Hairstyling", "170", "From $170"), offer("Hair & makeup", "340", "From $340")]},
            {"@type": "OfferCatalog", "name": "Travel", "itemListElement": [
                offer("Mobile travel", "55", "From $55, quoted by location. Parking and tolls are additional.")]},
        ]},
    }

def business_ref():
    return {"@type": ["BeautySalon", "HairSalon"], "@id": BIZ_ID, "name": "MDG Makeup & Hair", "url": SITE,
            "telephone": "+61 410 616 408", "email": EMAIL,
            "address": {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"}}

def ld(key, crumb=None, extra=()):
    graph = []
    if key == "index":
        graph += [business_full(), {"@type": "WebSite", "@id": SITE + "#website", "name": "MDG Makeup & Hair", "url": SITE, "inLanguage": "en-AU", "publisher": {"@id": BIZ_ID}}]
    else:
        graph += [business_ref(), {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": SITE + PAGES[key]["path"]}]}]
    graph += list(extra)
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'<script type="application/ld+json">\n{data}\n</script>'

# ---------------------------------------------------------------- shared chrome
def head(key, crumb=None, extra_ld=()):
    p = PAGES[key]; url = SITE + p["path"]
    return f'''<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- DRAFT: remove this robots tag when the site goes live on the real domain -->
<meta name="robots" content="noindex, nofollow">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1E2026">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MDG Makeup &amp; Hair">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(p["title"])}">
<meta name="twitter:description" content="{e(p["desc"])}">
<meta name="twitter:image" content="{SITE}assets/img/og-image.jpg">
<link rel="icon" href="{A}img/logo.png">
<link rel="preload" href="{A}fonts/cinzel-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/jost-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/allura-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}motion/motion.css">
<link rel="stylesheet" href="css/style.css">
<script>document.documentElement.classList.add("js")</script>
<script src="{A}motion/motion.js" defer></script>
<script src="js/main.js" defer></script>
{ld(key, crumb, extra_ld)}
</head>
<body class="page-{key}">
<a class="skip-link" href="#main">Skip to main content</a>
{header(key)}
<main id="main">
'''

def header(key):
    items = "".join(
        f'<li><a href="{href(k)}"{" aria-current=\"page\"" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in ORDER)
    return f'''<header class="site-header" data-header data-sticky-header>
  <div class="header-inner">
    <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair: home">{pic("img/logo.png", "MDG Makeup & Hair", lazy=False, extra='fetchpriority="low"').replace(' fetchpriority="high"', "")}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nav-toggle-bars" aria-hidden="true"></span><span class="visually-hidden">Menu</span></button>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul>{items}</ul>
      <a class="btn btn-primary btn-small nav-cta" href="contact#enquire"><span>Enquire</span></a>
    </nav>
  </div>
</header>'''

def footer(key):
    explore = "".join(f'<li><a href="{href(k)}">{n}</a></li>' for k, n in [("index", "Home"), ("about-us", "About us"),
        ("our-services", "Services"), ("our-pricing", "Pricing"), ("contact", "Contact")])
    work = "".join(f'<li><a href="{u}">{n}</a></li>' for u, n in [("make-up-hair", "Make-up &amp; hair portfolio"),
        ("make-up-hair#bridal", "Bridal looks"), ("make-up-hair#formal-event", "Formals &amp; events"),
        ("make-up-hair#editorial", "Editorial"), ("photography", "Photography")])
    return f"""</main>
<footer class="site-footer">
  <div class="wrap footer-top" data-reveal="up">
    <p class="serif-accent">Refined beauty. Personalised artistry.</p>
    <a class="btn btn-primary" href="contact#enquire"><span>Enquire about your date</span></a>
  </div>
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair: home">{pic("img/logo.png", "MDG Makeup & Hair")}</a>
      <p class="footer-note">A mobile makeup and hair team travelling across Greater Brisbane and surrounds.</p>
      <a class="insta" href="{INSTA}" rel="noopener">{ICON["insta"]}<span>@mdg_makeup_hair</span></a>
    </div>
    <nav class="footer-nav" aria-label="Footer">
      <p class="footer-title">Quick links</p>
      <ul>{explore}</ul>
    </nav>
    <nav class="footer-nav" aria-label="Portfolio">
      <p class="footer-title">The work</p>
      <ul>{work}</ul>
    </nav>
    <div class="footer-contact">
      <p class="footer-title">Enquiries</p>
      <address>
        <p><strong>MDG Makeup &amp; Hair</strong><br>Greater Brisbane &amp; surrounds</p>
        <p><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </address>
    </div>
  </div>
  <div class="wordmark" aria-hidden="true"><span class="wordmark-big">MDG</span><span class="script wordmark-script">Makeup &amp; Hair</span></div>
  <div class="wrap footer-base">
    <p>&copy; 2025 Marike De Groot. All Rights Reserved.</p>
    <p>MDG Makeup &amp; Hair &middot; Mobile across Brisbane &amp; beyond</p>
  </div>
</footer>
{DIALOGS.get(key, "")}
</body>
</html>
"""

def eyebrow(t): return f'<p class="eyebrow">{t}</p>'

def page_hero(key, crumb, h1, lead, img, alt, pos="50% 30%"):
    return f'''<section class="page-hero">
  <div class="page-hero-media" aria-hidden="true" data-hero-media>{pic(img, "", lazy=False, extra=f'style="object-position:{pos}"')}</div>
  <div class="wrap page-hero-inner" data-hero-inner>
    <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">{crumb}</li></ol></nav>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
  </div>
</section>
'''

def cta_band(title='Ready to feel <span class="script">beautiful</span> on your day?', text="Tell us about your wedding, formal, event or shoot and we will reply with availability and a personalised quote.",
             img="img/service-bridal.jpg", alt="Bride with a soft veil and natural glam makeup holding her bouquet", pos="50% 18%", primary=("Enquire now", "contact#enquire")):
    return f"""<section class="cta-band">
  <div class="wrap cta-grid">
    <div class="cta-inner" data-reveal="up">
      {eyebrow("Enquire")}
      <h2 class="display">{title}</h2>
      <p>{text}</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{primary[1]}"><span>{primary[0]}</span></a>
        <a class="btn btn-ghost" href="{PHONE_HREF}"><span>Call {PHONE_DISPLAY}</span></a>
      </div>
    </div>
    <div class="cta-media" data-reveal="zoom">
      <div class="arch"><div class="arch-img" data-parallax="0.08">{pic(img, alt, extra=f'style="object-position:{pos}"')}</div></div>
    </div>
  </div>
</section>
"""

def ticker(cls=""):
    words = [("Bridal", "makeup"), ("Hair", "styling"), ("Formals", "&amp; events"), ("Editorial", ""), ("Photography", ""), ("Brisbane", "&amp; beyond")]
    items = "".join(f'<span class="tick">{a}{f" <span class=\"script\">{b}</span>" if b else ""}</span><span class="tick-sep" aria-hidden="true"></span>' for a, b in words)
    return f"""<div class="ticker{" " + cls if cls else ""}">
  <div class="mq" data-marquee data-speed="55"><div class="mq__track"><div class="mq__group">{items}</div></div></div>
</div>
"""

def counters():
    rows = [(26, "Years in makeup &amp; hair"), (4, "Artists in the team"), (12, "Luxury kit brands")]
    items = "".join(f'<li data-reveal="up"><strong class="count-num" data-count-to="{n}">{n}</strong><span class="count-label">{l}</span></li>' for n, l in rows)
    return f"""<section class="counters" aria-label="MDG in numbers">
  <ul class="wrap counters-row" role="list" data-reveal-stagger="0.14">{items}</ul>
</section>
"""

# ---------------------------------------------------------------- components
def looks_section(heading_tag="h2", intro=True):
    cards = []
    for i, (cat, label, line, cover) in enumerate(LOOKS):
        items = by_cat(cat)
        cov = next(p for p in items if p["file"].endswith(f"-{cover}.jpg"))
        cards.append(f'''<li class="look" data-reveal="up">
        <button type="button" class="look-card" data-look="{cat}" aria-haspopup="dialog" aria-label="Play the {e(label)} look: {len(items)} photos">
          <span class="look-bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>
          {pic(cov["thumb"], "", cls="look-cover")}
          <span class="look-play" aria-hidden="true">{ICON["play"]}</span>
          <span class="look-meta" aria-hidden="true"><span class="look-name">{e(label)}</span><span class="look-line">{e(line)}</span><span class="look-count">{len(items)} photos</span></span>
        </button>
        <a class="text-link look-link" href="make-up-hair#{cat}">{e(label)} portfolio {ICON["arrow"]}</a>
      </li>''')
    data = {cat: {"label": label, "items": [[p["file"], p["alt"]] for p in by_cat(cat)]} for cat, label, _, _ in LOOKS}
    head_html = f'''<div class="section-head" data-reveal="up">
      {eyebrow("The lookbook")}
      <{heading_tag} class="display">The <span class="script">Looks</span></{heading_tag}>
      <p>Five stories from our chair. Tap a look to play it, hold to pause, swipe or use the arrow keys to move through.</p>
    </div>''' if intro else ""
    return f'''<section class="section looks" id="looks" aria-label="The Looks lookbook">
  <div class="wrap">
    {head_html}
    <ul class="looks-rail" role="list" data-reveal-stagger="0.1">
      {"".join(cards)}
    </ul>
  </div>
  <script type="application/json" id="looks-data">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>
</section>
'''

STORY_DIALOG = f'''<dialog class="story" id="story" aria-labelledby="story-title">
  <div class="story-bg" aria-hidden="true"></div>
  <div class="story-stage">
    <img class="story-img" src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="" width="1350" height="1800" decoding="async">
    <div class="story-tap" data-story-tap></div>
    <div class="story-top">
      <div class="story-bars" aria-hidden="true"></div>
      <div class="story-head">
        <div class="story-id"><h2 id="story-title">The Looks</h2><p class="story-count" aria-live="off"></p></div>
        <button type="button" class="icon-btn story-pause" aria-pressed="false" aria-label="Pause story">{ICON["pause"]}{ICON["play"]}</button>
        <button type="button" class="icon-btn story-close" aria-label="Close story viewer">{ICON["close"]}</button>
      </div>
    </div>
    <div class="story-bottom">
      <p class="story-caption" aria-live="polite"></p>
      <a class="text-link story-link" href="make-up-hair">View the portfolio {ICON["arrow"]}</a>
    </div>
  </div>
  <button type="button" class="icon-btn story-nav story-prev" aria-label="Previous photo">{ICON["prev"]}</button>
  <button type="button" class="icon-btn story-nav story-next" aria-label="Next photo">{ICON["next"]}</button>
</dialog>'''

LIGHTBOX_DIALOG = f'''<dialog class="lightbox" id="lightbox" aria-label="Photo viewer">
  <figure class="lb-figure">
    <img class="lb-img" src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==" alt="" width="1350" height="1800" decoding="async">
    <figcaption><span class="lb-caption" aria-live="polite"></span><span class="lb-count"></span></figcaption>
  </figure>
  <button type="button" class="icon-btn lb-close" aria-label="Close photo viewer">{ICON["close"]}</button>
  <button type="button" class="icon-btn lb-prev" aria-label="Previous photo">{ICON["prev"]}</button>
  <button type="button" class="icon-btn lb-next" aria-label="Next photo">{ICON["next"]}</button>
</dialog>'''

DIALOGS = {"index": STORY_DIALOG + "\n" + LIGHTBOX_DIALOG, "make-up-hair": STORY_DIALOG + "\n" + LIGHTBOX_DIALOG, "photography": LIGHTBOX_DIALOG}

def gallery(photos, label, eager=0):
    out = []
    for i, p in enumerate(photos):
        out.append(f'<li class="pf-item" data-cat="{p["category"]}"><a href="{A}{p["file"]}" data-lb aria-label="View larger: {e(p["alt"])}">{pic(p["thumb"], p["alt"], lazy=i >= eager).replace(" fetchpriority=\"high\"", "")}</a></li>')
    return f'<ul class="pf-grid" role="list" data-gallery aria-label="{e(label)}">\n' + "\n".join(out) + "\n</ul>"

T_HEADS = {"sarah": "Lasted all day and night", "emily": "Like a princess", "jessica": "Beautiful and confident", "olivia": "Brought my ideas to life"}

def testimonials(grid=False):
    """Spotlight slider. With grid=True the same slides sit side by side as a card grid on wide screens
    (the slider behaviour and its controls only apply below 1000px)."""
    slides = []
    for i, (slug, name, quote) in enumerate(TESTIMONIALS):
        slides.append(f"""<li class="t-slide{" is-active" if i == 0 else ""}" data-slide>
        <figure>
          {pic(f"img/testimonial-{slug}.jpg", "", cls="t-photo")}
          <h3 class="t-head">{T_HEADS[slug]}</h3>
          <blockquote><p>&ldquo;{e(quote)}&rdquo;</p></blockquote>
          <figcaption>{name}</figcaption>
        </figure>
      </li>""")
    return f"""<section class="section spotlight{" spotlight-grid" if grid else ""}" aria-labelledby="exp-title">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("Kind words")}
      <h2 class="display" id="exp-title">Your <span class="script">Experience</span></h2>
    </div>
    <div class="t-slider" data-reveal="up" data-slider{' data-slider-grid="(min-width: 1000px)"' if grid else ""} role="group" aria-roledescription="carousel" aria-label="Client testimonials">
      <ul class="t-track" role="list">
      {"".join(slides)}
      </ul>
      <div class="t-controls">
        <button type="button" class="icon-btn" data-prev aria-label="Previous testimonial">{ICON["prev"]}</button>
        <p class="t-count" data-count aria-live="polite">1 / {len(TESTIMONIALS)}</p>
        <button type="button" class="icon-btn" data-next aria-label="Next testimonial">{ICON["next"]}</button>
        <button type="button" class="icon-btn t-pause" data-pause aria-pressed="false" aria-label="Pause testimonials">{ICON["pause"]}{ICON["play"]}</button>
      </div>
    </div>
  </div>
</section>
"""

def brands():
    items = "".join(f'<span class="brand">{pic(f"img/brand-{s}.png", n)}</span>' for s, n in BRANDS)
    return f"""<section class="section brands" aria-labelledby="kit-title">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("The kit")}
      <h2 class="display" id="kit-title">A carefully chosen luxury <span class="script">kit</span></h2>
      <p>Professional products we trust for skin that looks like skin and looks that last.</p>
    </div>
  </div>
  <div class="mq brand-mq" data-marquee data-speed="45" data-reveal="fade"><div class="mq__track"><div class="mq__group">{items}</div></div></div>
</section>
"""

def quote_form(fid="quote", title="Request a Quote", contact=False):
    services = "" if contact else '''
        <fieldset class="field field-wide checks">
          <legend>What services are you interested in?</legend>
          <label class="check"><input type="checkbox" name="Services" value="Consultation"><span>Consultation</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Trial session"><span>Trial session</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Hairstyling"><span>Hairstyling</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Makeup"><span>Makeup</span></label>
        </fieldset>
        <div class="field"><label for="{0}-date">Event date</label><input id="{0}-date" name="Event date" type="date"></div>
        <div class="field"><label for="{0}-where">Where will we be doing your service(s)?</label><input id="{0}-where" name="Location" type="text" autocomplete="address-level2" placeholder="Suburb or venue"></div>'''.format(fid)
    req = " required" if contact else ""
    star = ' <span class="req" aria-hidden="true">*</span>' if contact else ""
    phone_req = "" if contact else " required"
    phone_star = "" if contact else ' <span class="req" aria-hidden="true">*</span>'
    msg_label = "Message" if contact else "Anything else you would like to share or ask?"
    return f'''<!-- FORM SERVICE: there is no backend yet, so js/main.js builds a mailto: link on submit.
         To use a form service (e.g. Formspree), set action="https://formspree.io/f/XXXXXXXX" method="POST"
         on this form and remove the data-mailto attribute. -->
    <form class="form" id="{fid}-form" data-mailto="{e(SUBJECT)}" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate aria-labelledby="{fid}-title">
      <div class="form-grid">
        <div class="field"><label for="{fid}-first">First name{star}</label><input id="{fid}-first" name="First name" type="text" autocomplete="given-name"{req}></div>
        <div class="field"><label for="{fid}-last">Last name{star}</label><input id="{fid}-last" name="Last name" type="text" autocomplete="family-name"{req}></div>
        <div class="field"><label for="{fid}-email">Email <span class="req" aria-hidden="true">*</span></label><input id="{fid}-email" name="Email" type="email" autocomplete="email" required></div>
        <div class="field"><label for="{fid}-phone">Phone{phone_star}</label><input id="{fid}-phone" name="Phone" type="tel" autocomplete="tel" inputmode="tel"{phone_req}></div>{services}
        <div class="field field-wide"><label for="{fid}-msg">{msg_label}</label><textarea id="{fid}-msg" name="Message" rows="5" placeholder="Leave us a message..."></textarea></div>
      </div>
      <div class="form-foot">
        <button class="btn btn-primary" type="submit"><span>{"Send message" if contact else "Request my quote"}</span></button>
        <p class="form-note"><span class="req" aria-hidden="true">*</span> Required. Sending opens your email app with your details filled in, addressed to {EMAIL}.</p>
      </div>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>'''

def quote_section(fid="quote"):
    return f'''<section class="section quote" id="quote" aria-labelledby="{fid}-title">
  <div class="wrap quote-grid">
    <div class="quote-intro" data-reveal="up">
      {eyebrow("Bookings")}
      <h2 class="display" id="{fid}-title">Request a <span class="script">Quote</span></h2>
      <p>Please take a moment to fill out the form. Tell us the date, the location and who we are looking after, and we will come back to you with a personalised quote.</p>
      <ul class="contact-list" role="list">
        <li>{ICON["phone"]}<a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></li>
        <li>{ICON["mail"]}<a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li>{ICON["pin"]}<span>Greater Brisbane &amp; surrounds</span></li>
      </ul>
      <p class="fineprint">A 50% deposit secures your booking. See the <a href="our-pricing">price list</a> for travel and booking details.</p>
    </div>
    <div class="form-card" data-reveal="up">
    {quote_form(fid)}
    </div>
  </div>
</section>
'''

def menu(rows):
    out = []
    for r in rows:
        name, price = r[0], r[1]
        note = r[2] if len(r) > 2 else ""
        pre = f'<span class="menu-note">{note}</span> ' if note == "from" else ""
        post = f' <span class="menu-note">{note}</span>' if note and note != "from" else ""
        out.append(f'<div class="menu-row"><dt>{e(name)}</dt><dd>{pre}<span class="price">{price}</span>{post}</dd></div>')
    return '<dl class="menu-list">' + "".join(out) + "</dl>"

# ---------------------------------------------------------------- pages
FLIPS = [  # image, alt, name (front), kicker, back line, price, links
    ("img/service-bridal.jpg", "Bride with a soft veil and natural glam makeup holding her bouquet", "Bridal", "Makeup &amp; hair",
     "For brides, the bridal party and mothers, with trials available. Makeup that lasts all day and night.",
     "Bride from $395 &middot; bridal party $275 pp", [("Bridal prices", "our-pricing#bridal"), ("Enquire", "contact#enquire")]),
    ("img/service-events.jpg", "Formal makeup with winged liner and red lips on a client with a sleek dark ponytail", "Formals &amp; events", "Galas &amp; corporate",
     "Formals, galas, conferences and special occasions: polished, long-lasting looks tailored to you.",
     "From $170", [("Formal prices", "our-pricing#formals"), ("Enquire", "contact#enquire")]),
    ("img/service-editorial.jpg", "Editorial shoot of a model in a red dress posing among tropical palms", "Editorial", "Campaigns &amp; shoots",
     "Fashion editorials, campaigns, modelling test shoots and branding shoots.",
     "Quoted individually", [("Editorial portfolio", "make-up-hair#editorial"), ("Enquire", "contact#enquire")]),
    ("img/service-hair.jpg", "Half-up bridal hairstyle with soft blonde waves and a floral hair piece, seen from behind", "Hairstyling", "Waves, updos &amp; extensions",
     "Long and shorter styles. Extensions, padding and fine-hair styling specialists.",
     "From $170", [("Hair prices", "our-pricing#formals"), ("Hair portfolio", "make-up-hair#hair")]),
    ("img/galleries-tile.jpg", "Portrait of a woman with smoky eye makeup and gold earrings at golden hour", "Photography", "By Marike",
     "Branding, milestone, formal and family shoots, with makeup and hair as a one-stop shop.",
     "Quoted individually", [("Photography portfolio", "photography"), ("Enquire", "contact#enquire")]),
]

def flip_cards():
    out = []
    for i, (img, alt, name, kicker, line, price, links) in enumerate(FLIPS):
        out.append(f"""<li data-reveal="up">
        <article class="flip svc-flip" tabindex="0" aria-label="{name.replace("&amp;", "and")}: service details">
          <div class="flip__inner">
            <div class="flip__front">
              {pic(img, alt, cls="svc-flip-img")}
              <div class="svc-flip-cap">
                <p class="svc-num" aria-hidden="true">0{i+1}</p>
                <h3>{name}</h3>
                <p class="svc-kicker">{kicker}</p>
              </div>
              <span class="svc-flip-hint" aria-hidden="true">{ICON["plus"]}</span>
            </div>
            <div class="flip__back">
              <p class="svc-num" aria-hidden="true">0{i+1}</p>
              <p class="svc-back-name">{name}</p>
              <p class="svc-back-line">{line}</p>
              <p class="svc-back-price">{price}</p>
              <p class="svc-links">{" ".join(f'<a class="text-link" href="{u}">{n} {ICON["arrow"]}</a>' for n, u in links)}</p>
            </div>
          </div>
        </article>
      </li>""")
    return f'<ul class="flip-grid" role="list" data-reveal-stagger="0.1">\n      {"".join(out)}\n    </ul>'

def page_index():
    strip = "".join(f'<li><a href="{A}{p["file"]}" data-lb aria-label="View larger: {e(p["alt"])}">{pic(p["thumb"], p["alt"])}</a></li>' for p in STRIP)
    return head("index") + f"""<section class="hero" aria-label="Introduction">
  <div class="hero-media" data-hero-media>
    {pic("img/hero-poster.jpg", "", lazy=False, cls="hero-poster")}
    <video class="hero-video" autoplay muted loop playsinline preload="metadata" poster="{A}img/hero-poster.webp" aria-hidden="true" tabindex="-1" disablepictureinpicture>
      <source src="{A}video/hero.mp4" type="video/mp4">
    </video>
  </div>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap hero-inner" data-hero-inner>
    <p class="eyebrow">MDG Makeup &amp; Hair &middot; Greater Brisbane</p>
    <h1><span class="h1-small">Mobile</span> <span class="h1-line">Bridal <span class="script">Makeup</span></span> <span class="h1-line"><span class="amp">&amp;</span> Hair</span> <span class="h1-small">in Brisbane</span></h1>
    <p class="hero-lead serif-accent">Refined beauty. Personalised artistry.</p>
    <p class="hero-sub">Weddings, formals, galas, events and editorial shoots: a calm, experienced team that comes to you.</p>
    <div class="btn-row">
      <a class="btn btn-primary" href="contact#enquire"><span>Enquire</span></a>
      <a class="btn btn-ghost" href="#looks"><span>View the looks</span></a>
    </div>
  </div>
  <button type="button" class="icon-btn hero-pause" data-hero-pause aria-pressed="false" aria-label="Pause background video">{ICON["pause"]}{ICON["play"]}</button>
  <a class="hero-scroll" href="#intro" aria-label="Scroll to introduction"><span aria-hidden="true"></span></a>
</section>

{ticker()}
<section class="section intro" id="intro" aria-labelledby="intro-title">
  <div class="wrap intro-grid">
    <div class="intro-media" data-reveal="zoom">
      <div class="frame sweep" data-parallax="0.07">{pic("img/about-story.jpg", "Marike styling a bride in a full tulle gown on location, in black and white")}</div>
    </div>
    <div class="intro-copy" data-reveal="up">
      {eyebrow("Mobile makeup artist &amp; hair stylist, Brisbane")}
      <h2 class="display" id="intro-title">Refined beauty. Personalised <span class="script">artistry.</span></h2>
      <p>MDG Makeup &amp; Hair is a mobile team based in Brisbane, Australia, led by Marike de Groot, with 26 years' experience in the industry. From weddings and formals to corporate events, special occasions and editorial shoots.</p>
      <p>We create beautiful makeup and hair that suits your features, your style and the occasion, and that lasts.</p>
      <p>Polished looks with skin that looks and feels like skin, and elevated makeup and hair. With a carefully chosen luxury kit and a calm, friendly approach, we bring the expertise to you, so you can relax and enjoy the experience.</p>
      <div class="btn-row">
        <a class="btn btn-ghost" href="about-us"><span>Our story</span></a>
        <a class="text-link" href="our-pricing">See the price list {ICON["arrow"]}</a>
      </div>
    </div>
  </div>
</section>

{counters()}
{looks_section()}
<section class="section services" aria-labelledby="svc-title">
  <div class="wrap">
    <div class="section-head section-head-wide" data-reveal="up">
      {eyebrow("What we do")}
      <h2 class="display" id="svc-title">Wedding hair and makeup in Brisbane, and every <span class="script">occasion</span> after</h2>
      <p>Book us for hair, makeup or both. We travel to your location across Brisbane &amp; beyond.</p>
      <p class="hint js-only">Hover, focus or tap a card to turn it over.</p>
    </div>
    {flip_cards()}
    <p class="center" data-reveal="up"><a class="btn btn-ghost" href="our-services"><span>All services</span></a></p>
  </div>
</section>

<section class="section founder" aria-labelledby="founder-title">
  <div class="wrap founder-grid">
    <div class="founder-media" data-reveal="zoom">
      <div class="arch"><div class="arch-img" data-parallax="0.08">{pic("img/team-marike.jpg", "Marike de Groot, head makeup artist and hair stylist at MDG, holding a palette beside a client", extra='style="object-position:50% 20%"')}</div></div>
      <p class="founder-tag" aria-hidden="true"><span class="script">Marike</span><span>Founder &amp; head artist</span></p>
    </div>
    <div class="founder-copy" data-reveal="up">
      {eyebrow("Meet the founder")}
      <h2 class="display display-xl" id="founder-title">I'm <span class="script">Marike</span></h2>
      <p class="serif-accent">Founder of MDG Makeup &amp; Hair, head make-up artist and hair stylist.</p>
      <p>With 26 years in the industry, I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions.</p>
      <p>My signature is soft glam, beautiful skin, and hair that feels effortless, with each look tailored to the woman wearing it.</p>
      <div class="btn-row">
        <a class="btn btn-ghost" href="about-us"><span>About Marike &amp; the team</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section filmstrip" aria-labelledby="strip-title">
  <div class="wrap section-head" data-reveal="up">
    {eyebrow("From the chair")}
    <h2 class="display" id="strip-title">Recent <span class="script">looks</span></h2>
  </div>
  <ul class="strip" role="list" tabindex="0" aria-label="Recent looks, scrollable" data-gallery-plain data-reveal="fade">
    {strip}
  </ul>
  <p class="center" data-reveal="up"><a class="text-link" href="make-up-hair">See the full makeup &amp; hair portfolio {ICON["arrow"]}</a></p>
</section>

{testimonials(grid=True)}
{brands()}
{cta_band(primary=("Request a quote", "#quote"))}
{quote_section()}""" + footer("index")

def page_about():
    cards = []
    for slug, name, role, full, alt, bio in TEAM:
        cards.append(f'''<li data-reveal="up">
        <article class="member" data-member>
          {pic(f"img/team-{slug}.jpg", alt, cls="member-photo")}
          <div class="member-panel">
            <div class="member-head">
              <div><h3>{name}</h3><p class="member-role">{e(role)}</p></div>
              <button type="button" class="icon-btn member-toggle" aria-expanded="false" aria-controls="bio-{slug}" aria-label="{name}'s bio">{ICON["plus"]}</button>
            </div>
            <div class="member-bio" id="bio-{slug}"><div class="member-bio-inner">{"".join(f"<p>{e(b)}</p>" for b in bio)}</div></div>
          </div>
        </article>
      </li>''')
    people = [{"@type": "Person", "name": full, "jobTitle": role, "worksFor": {"@id": BIZ_ID}} for _, _, role, full, _, _ in TEAM]
    return head("about-us", "About us", people) + page_hero("about-us", "About us", 'Our MDG <span class="script">Story</span>',
        "Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.",
        "img/slide-10.jpg", "", "50% 25%") + f'''<section class="section story-copy" aria-labelledby="story-h">
  <div class="wrap intro-grid">
    <div class="intro-media" data-reveal="zoom">
      <div class="frame sweep" data-parallax="0.07">{pic("img/about-story.jpg", "Marike styling a bride in a full tulle gown on location, in black and white")}</div>
    </div>
    <div class="intro-copy" data-reveal="up">
      {eyebrow("Makeup artist &amp; hair stylist, Brisbane")}
      <h2 class="display" id="story-h">Built on <span class="script">trust,</span> long before there were followers</h2>
      <p>I'm Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
      <p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots.</p>
      <p>Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we're getting one client ready, or looking after a whole bridal party.</p>
    </div>
  </div>
</section>

{counters()}
<section class="section signature" aria-labelledby="sig-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("Our signature")}
      <h2 class="display" id="sig-h">Refined beauty with an <span class="script">editorial</span> influence</h2>
    </div>
    <ul class="pillars" role="list" data-reveal-stagger="0.12">
      <li data-reveal="up"><h3>Skin &amp; makeup</h3><p>Thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p></li>
      <li data-reveal="up"><h3>An experienced eye</h3><p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p></li>
      <li data-reveal="up"><h3>We come to you</h3><p>Book us for hair, makeup or both. We'll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready.</p></li>
    </ul>
    <p class="center" data-reveal="up"><a class="text-link" href="our-services">Explore our services {ICON["arrow"]}</a> <a class="text-link" href="make-up-hair">View the portfolio {ICON["arrow"]}</a></p>
  </div>
</section>

<section class="section team" id="team" aria-labelledby="team-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("The artists")}
      <h2 class="display" id="team-h">Meet the <span class="script">Team</span></h2>
      <p>Your dedicated MDG make-up &amp; hair styling team. We travel to your location for convenience.</p>
      <p class="hint js-only">Hover, focus or tap a card to read each bio.</p>
    </div>
    <ul class="team-grid" role="list" data-reveal-stagger="0.1">
      {"".join(cards)}
    </ul>
  </div>
</section>
''' + ticker() + testimonials() + cta_band('Meet us in the <span class="script">chair</span>', "Whether it is one client or a whole bridal party, we would love to hear about your day.", img="img/slide-5.jpg", alt="Soft glam makeup with pink lips and loose brunette waves on a client in a white robe", pos="50% 25%") + footer("about-us")

def page_services():
    rows = [
     ("bridal", "img/service-bridal.jpg", "Bride with a soft veil and natural glam makeup holding her bouquet", "Bridal makeup &amp; hair",
      ["For brides, the bridal party and mothers, with trials before the day. Beautifully applied makeup to last all day and night, suiting your features and style.",
       "The bridal appointment includes luxury skin prep, premium lashes, hair padding, veil and clip-in placement, body glow and a touch-up kit."],
      "Bride hair &amp; makeup $395", [("Bridal prices", "our-pricing#bridal"), ("Bridal portfolio", "make-up-hair#bridal")]),
     ("formals", "img/service-formals.jpg", "Soft glam event makeup with glossy lips and loose waves on a client at home", "Formals, galas &amp; corporate",
      ["Professional, high-end makeup and hair for formals, semi-formals, end-of-year functions, conferences, glam bars, special occasions and birthdays.",
       "Polished, long-lasting looks tailored to you, with luxury skin prep, long-wearing makeup, custom lashes and a touch-up kit."],
      "Formal makeup $170 &middot; hair &amp; makeup from $340", [("Formal prices", "our-pricing#formals"), ("Formals &amp; events portfolio", "make-up-hair#formal-event")]),
     ("editorial", "img/service-editorial.jpg", "Editorial shoot of a model in a red dress posing among tropical palms", "Editorial makeup &amp; hair",
      ["Fashion editorials, campaigns, modelling test shoots and branding shoots.",
       "Refined beauty with an editorial influence, informed by Marike's years on advertising and fashion campaigns."],
      "Quoted to your brief", [("Editorial portfolio", "make-up-hair#editorial"), ("Enquire", "contact#enquire")]),
     ("hairstyling", "img/service-hair-2.jpg", "Textured low bridal updo with soft face-framing pieces, seen from behind", "Hairstyling",
      ["Advanced hairstyling for long and shorter styles, from soft waves to detailed updos.",
       "We are extensions, padding and fine-hair styling specialists, working with different hair types."],
      "Event hairstyling from $170", [("Hair portfolio", "make-up-hair#hair"), ("Prices", "our-pricing")]),
     ("photography", "img/galleries-tile.jpg", "Portrait of a woman with smoky eye makeup and gold earrings at golden hour", "Photography",
      ["By Marike: branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots.",
       "Combine your shoot with makeup, hair and creative direction as a one-stop shop."],
      "Quoted to your shoot", [("Photography portfolio", "photography"), ("Enquire", "contact#enquire")]),
    ]
    body = "".join(f'''<article class="feature" data-reveal="up" id="{sid}">
      <div class="feature-media"><div class="frame sweep">{pic(img, alt)}</div></div>
      <div class="feature-body">
        <p class="svc-num" aria-hidden="true">0{i+1}</p>
        <h2>{t}</h2>
        {"".join(f"<p>{p}</p>" for p in ps)}
        <p class="feature-price">{price}</p>
        <p class="svc-links">{" ".join(f'<a class="text-link" href="{u}">{n} {ICON["arrow"]}</a>' for n, u in links)}</p>
      </div>
    </article>''' for i, (sid, img, alt, t, ps, price, links) in enumerate(rows))
    return head("our-services", "Services") + page_hero("our-services", "Services", 'Makeup &amp; Hair <span class="script">Services</span> in Brisbane',
        "Wedding makeup, formal hair and makeup, editorial work, hairstyling and photography. A mobile team that travels to you across Greater Brisbane.",
        "img/service-bridal.jpg", "", "50% 22%") + f'''<section class="section features">
  <div class="wrap">
    {body}
  </div>
</section>
{ticker()}{quote_section()}''' + footer("our-services")

def page_pricing():
    faq_html = "".join(f'''<details class="faq-item" name="faq">
        <summary><h3>{e(q)}</h3>{ICON["plus"]}</summary>
        <div class="faq-a"><p>{e(a)}</p></div>
      </details>''' for q, a in FAQ)
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return head("our-pricing", "Pricing", [faq_ld]) + page_hero("our-pricing", "Pricing", 'Our Price <span class="script">List</span>',
        "2027 bridal makeup prices and formal hair and makeup prices for Brisbane &amp; beyond. Every booking is quoted personally.",
        "img/banner-kit.jpg", "", "50% 50%") + f'''<section class="section menus" aria-label="Price list">
  <div class="wrap menus-grid" data-reveal-stagger="0.12">
    <article class="menu-card" data-reveal="up" id="bridal" aria-labelledby="m-bridal">
      <header><p class="eyebrow">2027 &middot; Brisbane &amp; beyond</p><h2 id="m-bridal">Bridal</h2><p class="serif-accent">Hair &amp; makeup for your wedding day.</p></header>
      {menu(BRIDAL_PRICES)}
      <div class="menu-incl"><h3>The bridal appointment includes</h3>
        <ul class="chips" role="list"><li>Luxury skin prep</li><li>Premium lashes</li><li>Hair padding</li><li>Veil &amp; clip-in placement</li><li>Body glow</li><li>Touch-up kit</li></ul></div>
      <div class="menu-notes">
        <p><strong>Minimum booking required.</strong> Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p>
        <p>Trials are held on weekdays. Mobile trials are available with travel added.</p>
      </div>
      <p class="menu-links"><a class="text-link" href="make-up-hair#bridal">Bridal portfolio {ICON["arrow"]}</a></p>
    </article>

    <article class="menu-card" data-reveal="up" id="formals" aria-labelledby="m-formals">
      <header><p class="eyebrow">2027 &middot; Brisbane &amp; beyond</p><h2 id="m-formals">Formals &amp; Events</h2><p class="serif-accent">Semi-formals, formals &amp; special occasions.</p></header>
      {menu(FORMAL_PRICES)}
      <div class="menu-incl"><h3>Your appointment includes</h3>
        <ul class="chips" role="list"><li>Luxury skin prep</li><li>Long-wearing makeup</li><li>Custom lashes</li><li>Personalised styling</li><li>Face-framing trimming if needed</li><li>Touch-up kit</li></ul></div>
      <p class="menu-links"><a class="text-link" href="make-up-hair#formal-event">Formals &amp; events portfolio {ICON["arrow"]}</a></p>
    </article>

    <article class="menu-card menu-wide" data-reveal="up" id="travel" aria-labelledby="m-travel">
      <header><p class="eyebrow">Good to know</p><h2 id="m-travel">Travel &amp; Booking Details</h2></header>
      <div class="detail-grid">
        <div><h3>Mobile travel</h3><dl class="menu-list"><div class="menu-row"><dt>Travel, quoted by location</dt><dd><span class="menu-note">from</span> <span class="price">$55</span></dd></div></dl><p>Parking and tolls are additional.</p></div>
        <div><h3>Bridal extras</h3>{menu([("Extra-long / very thick bridal hair", "+$35"), ("Bridal party clip-in placement", "+$35"), ("Flower girl", "$95")])}</div>
        <div><h3>Early starts &amp; public holidays</h3>{menu([("Before 6:00 am", "+$100", "per artist"), ("Public holidays", "+15%")])}</div>
        <div><h3>Securing your date</h3><p>A <strong>50% deposit</strong> secures your booking. The wedding balance is due one week prior.</p><p><a class="btn btn-primary btn-small" href="contact#enquire"><span>Check your date</span></a></p></div>
      </div>
    </article>
  </div>
</section>

<section class="section faq" aria-labelledby="faq-h">
  <div class="wrap faq-wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("Questions")}
      <h2 class="display" id="faq-h">Frequently asked <span class="script">questions</span></h2>
      <p>Wedding hair and makeup costs, trials, travel and booking, answered.</p>
    </div>
    <div class="faq-list" data-reveal="up">
      {faq_html}
    </div>
  </div>
</section>
''' + cta_band('Ready for a personalised <span class="script">quote?</span>', img="img/service-formals.jpg", alt="Soft glam event makeup with glossy lips and loose waves on a client at home", pos="50% 20%", text= "Send us your date, location and the number of people, and we will confirm availability and pricing.") + footer("our-pricing")

def page_portfolio():
    chips = '<button type="button" class="chip is-active" data-filter="all" aria-pressed="true">All <span>' + str(len(PORTFOLIO)) + '</span></button>' + "".join(
        f'<button type="button" class="chip" data-filter="{c}" aria-pressed="false">{e(l)} <span>{len(by_cat(c))}</span></button>' for c, l, _, _ in LOOKS)
    return head("make-up-hair", "Make-up & hair portfolio") + page_hero("make-up-hair", "Portfolio", 'Make-up &amp; Hair <span class="script">Portfolio</span>',
        "Bridal makeup, wedding hair, formal and event glam and editorial work from our Brisbane chair.",
        "img/slide-9.jpg", "", "50% 25%") + looks_section() + f'''<section class="section portfolio" id="gallery" aria-labelledby="pf-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("The full collection")}
      <h2 class="display" id="pf-h">Bridal, formal, event &amp; editorial <span class="script">work</span></h2>
    </div>
    <div class="filters js-only" role="group" aria-label="Filter the portfolio by category">{chips}</div>
    <p class="pf-status" data-status role="status" aria-live="polite"></p>
    {gallery(PORTFOLIO, "Makeup and hair portfolio")}
    <p class="center"><button type="button" class="btn btn-ghost" data-more hidden><span>Load more</span></button></p>
  </div>
</section>
''' + cta_band('Love a <span class="script">look?</span>', img="img/slide-14.jpg", alt="Close-up of winged liner and soft bronze eye makeup on a client with blonde waves, in profile", pos="50% 30%", text= "Tell us which looks caught your eye and we will tailor one to your features, your style and the occasion.") + footer("make-up-hair")

def page_photography():
    return head("photography", "Photography") + page_hero("photography", "Photography", '<span class="script">Photography</span>',
        "Portrait and branding photography in Brisbane by Marike de Groot, with makeup and hair as a one-stop shop.",
        "img/galleries-tile.jpg", "", "50% 28%") + f'''<section class="section photo-intro" aria-labelledby="ph-h">
  <div class="wrap narrow">
    <div data-reveal="up">
      {eyebrow("Behind the lens")}
      <h2 class="display" id="ph-h">An eye for <span class="script">striking,</span> impactful images</h2>
      <p>Being surrounded by photographers, working at a photo studio in South Africa for 4 years, and on various advertising and fashion campaigns, as well as having a stint in marketing, assisting clients with their brand aesthetic, I started developing a keen eye for capturing striking, impactful images.</p>
      <p>This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew to modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.</p>
      <p>If you are interested in having your photos taken, and making it a one-stop shop including make-up, hair and creative assistance, for something personal or for your brand, please reach out for a chat, and we can make it happen.</p>
      <ul class="chips" role="list"><li>Branding &amp; content</li><li>Milestone birthdays</li><li>Formals</li><li>Family</li><li>Boudoir</li><li>Small weddings</li><li>Modelling test shoots</li></ul>
      <div class="btn-row"><a class="btn btn-primary" href="contact#enquire"><span>Reach out for a chat</span></a><a class="text-link" href="make-up-hair">Makeup &amp; hair portfolio {ICON["arrow"]}</a></div>
    </div>
  </div>
</section>

<section class="section portfolio" id="gallery" aria-labelledby="pg-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {eyebrow("Portfolio")}
      <h2 class="display" id="pg-h">Portraits, branding &amp; editorial <span class="script">photography</span></h2>
    </div>
    <p class="pf-status" data-status role="status" aria-live="polite"></p>
    {gallery(PHOTOGRAPHY, "Photography portfolio")}
    <p class="center"><button type="button" class="btn btn-ghost" data-more hidden><span>Load more</span></button></p>
  </div>
</section>
''' + cta_band('One shoot, one <span class="script">team</span>', img="img/galleries-tile.jpg", alt="Portrait of a woman with smoky eye makeup and gold earrings at golden hour", pos="50% 25%", text= "Photography, makeup, hair and creative direction together, for something personal or for your brand.") + footer("photography")

def page_contact():
    return head("contact", "Contact") + page_hero("contact", "Contact", 'Contact <span class="script">Us</span>',
        "Book a makeup artist and hair stylist in Brisbane. Feel free to call, email or send us a message below.",
        "img/service-hair.jpg", "", "50% 30%") + f'''<section class="section quote contact-section" id="enquire" aria-labelledby="contact-title">
  <div class="wrap quote-grid">
    <div class="quote-intro" data-reveal="up">
      {eyebrow("Enquiries &amp; bookings")}
      <h2 class="display" id="contact-title">Send us a <span class="script">message</span></h2>
      <p>Tell us about your wedding, formal, event or shoot: the date, the location and who we are looking after. We are a mobile team, so we come to you.</p>
      <ul class="contact-cards" role="list">
        <li><a href="{PHONE_HREF}">{ICON["phone"]}<span><small>Call</small>{PHONE_DISPLAY}</span></a></li>
        <li><a href="mailto:{EMAIL}">{ICON["mail"]}<span><small>Email</small>{EMAIL}</span></a></li>
        <li><div>{ICON["pin"]}<span><small>Serving</small>Greater Brisbane &amp; surrounds</span></div></li>
        <li><a href="{INSTA}" rel="noopener">{ICON["insta"]}<span><small>Instagram</small>@mdg_makeup_hair</span></a></li>
      </ul>
      <p class="fineprint">Looking for prices first? See the <a href="our-pricing">price list and FAQs</a>, or browse <a href="make-up-hair">the portfolio</a>.</p>
    </div>
    <div class="form-card" data-reveal="up">
    {quote_form("contact", contact=True)}
    </div>
  </div>
</section>
''' + footer("contact")

BUILDERS = {"index": page_index, "about-us": page_about, "our-services": page_services, "our-pricing": page_pricing,
            "make-up-hair": page_portfolio, "photography": page_photography, "contact": page_contact}

if __name__ == "__main__":
    for key, fn in BUILDERS.items():
        path = os.path.join(OUT, key + ".html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(fn())
        print("wrote", os.path.relpath(path, OUT), os.path.getsize(path))
