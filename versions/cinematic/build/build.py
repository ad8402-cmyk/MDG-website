#!/usr/bin/env python3
"""Static site generator for the MDG Makeup & Hair "Cinematic" version.

Run:  python3 build/build.py      (from anywhere)
Writes the seven plain-HTML pages next to css/ and js/.
Video slots come from build/reels.json (see README.md). The 3D scenes module (scenes/scenes.min.js)
is switched on automatically when that file exists at build time.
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
AREA = "Greater Brisbane &amp; surrounds"
CSS_V = "1"

e = lambda s: html.escape(s, quote=True)
PHOTOS = json.load(open(os.path.join(ASSETS_DIR, "data", "photos.json")))
REELS = {k: v for k, v in json.load(open(os.path.join(HERE, "reels.json"))).items() if not k.startswith("_")}
HAS_SCENES = os.path.exists(os.path.join(OUT, "scenes", "scenes.min.js"))

# ---------------------------------------------------------------- images
_size_cache = {}
def fs(url):
    """Filesystem path for a URL written relative to the version folder."""
    return os.path.normpath(os.path.join(OUT, url))

def size(url):
    if url not in _size_cache:
        with Image.open(fs(url)) as im:
            _size_cache[url] = im.size
    return _size_cache[url]

def webp(url):
    w = os.path.splitext(url)[0] + ".webp"
    return w if os.path.exists(fs(w)) else None

def pic(url, alt, cls="", lazy=True, img_cls="", sizes=None, extra=""):
    """<picture> with the .webp sibling when present. `url` is relative to the version folder."""
    w, h = size(url)
    attrs = f'src="{url}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async"'
    attrs += ' loading="lazy"' if lazy else ' fetchpriority="high"'
    if img_cls: attrs += f' class="{img_cls}"'
    if extra: attrs += " " + extra
    wp = webp(url)
    src = f'<source srcset="{wp}" type="image/webp">' if wp else ""
    c = f' class="{cls}"' if cls else ""
    return f"<picture{c}>{src}<img {attrs}></picture>"

def apic(rel, alt, **k):
    return pic(A + rel, alt, **k)

def clip(slot, cls="", lazy=True, alt=None, wait_scene=False, caption=False):
    """One video slot: still poster first (real <img>), the video is attached by js/cinematic.js
    only when it is near the viewport and motion is allowed."""
    r = REELS[slot]
    ws = ' data-wait-scene' if wait_scene else ""
    cap = f'<p class="clip-cap" aria-hidden="true">{e(r["caption"])}</p>' if caption else ""
    return (f'<div class="clip {cls}" data-clip data-slot="{slot}"{ws}>'
            f'{pic(r["poster"], r["alt"] if alt is None else alt, lazy=lazy)}'
            f'<video class="clip-v" muted playsinline loop preload="none" data-src="{e(r["video"])}" tabindex="-1" aria-hidden="true" disablepictureinpicture disableremoteplayback></video>'
            f'{cap}</div>')

def poster_url(slot):
    r = REELS[slot]
    return webp(r["poster"]) or r["poster"]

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

CATS = [  # key, label, short line
    ("bridal", "Bridal", "Wedding-day makeup and hair"),
    ("bridal-party", "Bridal party", "Bridesmaids and mothers"),
    ("formal-event", "Formals & events", "Formals, galas and special occasions"),
    ("editorial", "Editorial", "Campaigns, editorials and test shoots"),
    ("hair", "Hair", "Waves, updos and extensions"),
]
CAT = {k: (l, s) for k, l, s in CATS}
# The Looks: photo number, category, crop focus (x, y)
LOOK_PHOTOS = [("011", "bridal", (0.5, 0.2)), ("068", "bridal-party", (0.5, 0.3)), ("032", "formal-event", (0.5, 0.25)),
               ("132", "editorial", (0.5, 0.4)), ("017", "hair", (0.5, 0.35)), ("010", "bridal", (0.5, 0.3)),
               ("138", "bridal-party", (0.5, 0.3)), ("059", "formal-event", (0.5, 0.25)), ("027", "editorial", (0.5, 0.3)),
               ("046", "hair", (0.5, 0.45))]

PORTFOLIO = [p for p in PHOTOS if p["group"] == "make-up-hair"]
PHOTOGRAPHY = [p for p in PHOTOS if p["group"] == "photography"]
by_cat = lambda c: [p for p in PORTFOLIO if p["category"] == c]
P_ALT = {p["file"][-7:-4]: p["alt"] for p in PORTFOLIO}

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
 ("sarah", "Sarah", "MDG Makeup and Hair exceeded my expectations! They created a stunning look that lasted all day and night. Highly recommended.",
  "Client with soft glam makeup and loose waves"),
 ("emily", "Emily", "The team at MDG Makeup and Hair made me feel like a princess on my wedding day. Their attention to detail and professionalism were exceptional.",
  "Bride with finished wedding makeup and styled hair"),
 ("jessica", "Jessica", "I couldn't have been happier with the results. MDG Makeup and Hair truly made me feel beautiful and confident for my special event.",
  "Client with event makeup and styled hair"),
 ("olivia", "Olivia", "I was amazed by the talent and creativity of the team. They listened to my ideas and brought them to life, making me feel incredible.",
  "Client with creative makeup and styled hair"),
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
def svg(d, cls="i", w=18, fill=False):
    style = 'fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="1.4"'
    return f'<svg class="{cls}" viewBox="0 0 24 24" width="{w}" height="{w}" aria-hidden="true"><path d="{d}" {style}/></svg>'
ICON = dict(
 arrow=svg("M4 12h15M13 6l6 6-6 6"),
 prev=svg("M15 5l-7 7 7 7", w=22), next=svg("M9 5l7 7-7 7", w=22),
 close=svg("M5 5l14 14M19 5L5 19", w=22),
 pause=svg("M8 5v14M16 5v14", cls="i i-pause"), play=svg("M8 5l11 7-11 7z", cls="i i-play", fill=True),
 plus=svg("M12 5v14M5 12h14", cls="i i-plus"),
 down=svg("M12 4v15M6 13l6 6 6-6"),
 insta='<svg class="i" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="4.5" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="17" cy="7" r="1" fill="currentColor"/></svg>',
)

# ---------------------------------------------------------------- structured data
BIZ_ID = SITE + "#business"
ADDRESS = {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"}
def offer(name, price, desc=None):
    o = {"@type": "Offer", "price": price, "priceCurrency": "AUD", "itemOffered": {"@type": "Service", "name": name}}
    if desc: o["description"] = desc
    return o

def business_full():
    return {
        "@type": ["BeautySalon", "HairSalon"], "@id": BIZ_ID, "name": "MDG Makeup & Hair", "url": SITE,
        "description": "Mobile makeup and hair team led by Marike de Groot, travelling across Greater Brisbane and surrounds. Bridal, formals, events and editorial.",
        "slogan": "Refined beauty. Personalised artistry.",
        "telephone": "+61 410 616 408", "email": EMAIL,
        "image": SITE + "assets/img/og-image.jpg", "logo": SITE + "assets/img/logo.png", "priceRange": "$$",
        "address": ADDRESS,
        "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}] +
                      [{"@type": "AdministrativeArea", "name": n} for n in ("Moreton Bay", "Logan", "Ipswich", "Redland City")],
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
            "telephone": "+61 410 616 408", "email": EMAIL, "address": ADDRESS}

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
def head(key, crumb=None, extra_ld=(), data=None):
    p = PAGES[key]; url = SITE + p["path"]
    blob = ""
    if data is not None:
        blob = '<script type="application/json" id="cine-data">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    scenes_attr = ' data-scenes="scenes/scenes.min.js"' if HAS_SCENES else ""
    return f'''<!DOCTYPE html>
<html lang="en-AU"{scenes_attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- DRAFT: remove this robots tag when the site goes live on the real domain -->
<meta name="robots" content="noindex, nofollow">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#121317">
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
<link rel="stylesheet" href="css/cinematic.css?v={CSS_V}">
<script>document.documentElement.classList.add("js")</script>
<script src="{A}motion/motion.js" defer></script>
<script src="js/cinematic.js?v={CSS_V}" defer></script>
{blob}{ld(key, crumb, extra_ld)}
</head>
<body class="page-{key}">
<a class="skip-link" href="#main">Skip to main content</a>
{header(key)}
<main id="main">
'''

def header(key):
    items = "".join(
        f'<li><a href="{href(k)}"{" aria-current=\"page\"" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in ORDER)
    logo = apic("img/logo.png", "MDG Makeup & Hair").replace(' loading="lazy"', "")
    return f'''<header class="site-header" data-sticky-header>
  <div class="header-inner">
    <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair: home">{logo}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nav-bars" aria-hidden="true"></span><span class="vh">Menu</span></button>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul>{items}</ul>
      <a class="btn btn-solid btn-small nav-cta" href="contact#enquire">Enquire</a>
    </nav>
  </div>
</header>'''

LIGHTBOX = f'''<dialog class="lightbox" id="lightbox" aria-label="Photo viewer">
  <button type="button" class="icon-btn lb-close" data-lb-close aria-label="Close photo viewer">{ICON["close"]}</button>
  <button type="button" class="icon-btn lb-prev" data-lb-prev aria-label="Previous photo">{ICON["prev"]}</button>
  <figure class="lb-fig"><div class="lb-img" data-lb-img></div><figcaption><span data-lb-cap></span><span class="lb-count" data-lb-count></span></figcaption></figure>
  <button type="button" class="icon-btn lb-next" data-lb-next aria-label="Next photo">{ICON["next"]}</button>
</dialog>'''

def footer(key):
    links = "".join(f'<li><a href="{href(k)}">{PAGES[k]["nav"]}</a></li>' for k in ORDER)
    work = "".join(f'<li><a href="{u}">{n}</a></li>' for u, n in [("make-up-hair#bridal", "Bridal looks"),
        ("make-up-hair#bridal-party", "Bridal party"), ("make-up-hair#formal-event", "Formals &amp; events"),
        ("make-up-hair#editorial", "Editorial"), ("make-up-hair#hair", "Hair"), ("photography", "Photography")])
    return f"""</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <p class="footer-tag">Refined beauty.<br>Personalised <span class="script">artistry.</span></p>
      <a class="btn btn-solid" href="contact#enquire">Enquire about your date</a>
    </div>
    <nav class="footer-nav" aria-label="Footer">
      <p class="footer-title">The film</p>
      <ul>{links}</ul>
    </nav>
    <nav class="footer-nav" aria-label="Portfolio">
      <p class="footer-title">The looks</p>
      <ul>{work}</ul>
    </nav>
    <div class="footer-contact">
      <p class="footer-title">Enquiries</p>
      <address>
        <p><strong>MDG Makeup &amp; Hair</strong><br>Mobile across {AREA}</p>
        <p><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p><a class="insta" href="{INSTA}" rel="noopener">{ICON["insta"]}<span>@mdg_makeup_hair</span></a></p>
      </address>
    </div>
  </div>
  <div class="wordmark" aria-hidden="true"><span class="wordmark-big">MDG</span><span class="script wordmark-script">Makeup &amp; Hair</span></div>
  <div class="wrap footer-base">
    <p>&copy; 2025 Marike De Groot. All Rights Reserved.</p>
    <p>MDG Makeup &amp; Hair &middot; {AREA}</p>
  </div>
</footer>
<button type="button" class="motion-toggle" data-motion-toggle aria-pressed="false" hidden>{ICON["pause"]}{ICON["play"]}<span data-motion-label>Pause motion</span></button>
{LIGHTBOX if key in ("make-up-hair", "photography") else ""}
</body>
</html>
"""

def slate(n, t):
    return f'<p class="slate"><span class="slate-n">{n}</span><span class="slate-t">{t}</span></p>'

def title_card(key, crumb, n, label, h1, lead, media, still_bg):
    """Inner-page opening: a film title card with an arched clip or still."""
    return f'''<section class="title-card lb" data-chapter>
  <div class="tc-bg" aria-hidden="true">{still_bg}</div>
  <div class="wrap tc-grid">
    <div class="tc-copy">
      <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">{crumb}</li></ol></nav>
      {slate(n, label)}
      <h1 class="title">{h1}</h1>
      <p class="lead">{lead}</p>
    </div>
    <div class="tc-media arch">{media}</div>
  </div>
</section>
'''

def bg_of(url):
    """Blurred backdrop that reuses an image already on the page (no extra download)."""
    w, h = size(url)
    wp = webp(url)
    src = f'<source srcset="{wp}" type="image/webp">' if wp else ""
    return f'<picture>{src}<img src="{url}" alt="" width="{w}" height="{h}" decoding="async"></picture>'

def cta(title, text, n="Fin"):
    return f'''<section class="cta lb" data-chapter aria-labelledby="cta-h">
  <div class="wrap cta-inner" data-reveal="up">
    {slate(n, "Your date")}
    <h2 class="title" id="cta-h">{title}</h2>
    <p class="lead">{text}</p>
    <div class="btn-row"><a class="btn btn-solid" href="contact#enquire">Enquire about your date</a><a class="btn btn-ghost" href="{PHONE_HREF}">Call {PHONE_DISPLAY}</a></div>
  </div>
</section>
'''

def ticker(words, cls=""):
    items = "".join(f'<span class="tick">{w}</span><span class="tick-dot" aria-hidden="true">✦</span>' for w in words)
    return f'''<div class="mq ticker {cls}" data-marquee data-speed="46"><div class="mq__track"><div class="mq__group">{items}</div></div></div>
'''
SERVICE_WORDS = ["Bridal", "Bridal party", "Formals", "Galas &amp; corporate", "Editorial", "Hairstyling", "Extensions", "Photography"]

def counters():
    return f'''<ul class="counters" role="list" data-reveal-stagger="0.12">
      <li data-reveal="up"><span class="count" data-count-to="26">26</span><span class="count-l">years in makeup &amp; hair</span></li>
      <li data-reveal="up"><span class="count" data-count-to="4">4</span><span class="count-l">artists on the team</span></li>
      <li data-reveal="up"><span class="count" data-count-to="12">12</span><span class="count-l">professional kit brands</span></li>
    </ul>'''

def brands():
    items = "".join(f'<span class="brand{" brand-neg" if s == "makeup-by-mario" else ""}">{apic(f"img/brand-{s}.png", n)}</span>' for s, n in BRANDS)
    return f'''<div class="mq brand-mq" data-marquee data-speed="38"><div class="mq__track"><div class="mq__group">{items}</div></div></div>'''

def menu(rows):
    out = []
    for r in rows:
        note = f'<span class="menu-note">{r[2]}</span> ' if len(r) > 2 and r[2] == "from" else ""
        after = f' <span class="menu-note">{r[2]}</span>' if len(r) > 2 and r[2] != "from" else ""
        out.append(f'<div class="menu-row"><dt>{e(r[0])}</dt><dd>{note}<span class="price">{r[1]}</span>{after}</dd></div>')
    return '<dl class="menu-list">' + "".join(out) + "</dl>"

def testimonials_section(n="07"):
    slides = "".join(f'''<li class="sub{' is-active' if i == 0 else ''}" data-sub>
        <div class="sub-bg" aria-hidden="true">{bg_of(A + f"img/testimonial-{s}.jpg").replace('decoding="async"', 'decoding="async" loading="lazy"')}</div>
        <div class="sub-still arch">{apic(f"img/testimonial-{s}.jpg", alt)}</div>
        <figure class="sub-line">
          <blockquote><p>&ldquo;{e(q)}&rdquo;</p></blockquote>
          <figcaption>{name.upper()}</figcaption>
        </figure>
      </li>''' for i, (s, name, q, alt) in enumerate(TESTIMONIALS))
    return f'''<section class="subs" data-subs aria-labelledby="subs-h">
  <div class="subs-pin lb" data-chapter>
    <div class="subs-head">{slate(n, "In their words")}<h2 class="vh" id="subs-h">What our clients say</h2></div>
    <ul class="subs-list" role="list">{slides}</ul>
    <p class="subs-count" aria-hidden="true"><span data-subs-n>1</span> / 4</p>
  </div>
</section>
'''

# ---------------------------------------------------------------- The Kit (still fallback is an inline drawing)
KIT_SVG = '''<svg class="kit-art" viewBox="50 100 720 370" role="img" aria-label="Line drawing of a lipstick, a powder compact, a makeup brush and an arched eyeshadow palette">
  <defs>
    <linearGradient id="kg-metal" x1="0" x2="1"><stop offset="0" stop-color="#8f7a58"/><stop offset=".35" stop-color="#f1dfbd"/><stop offset=".6" stop-color="#b79c70"/><stop offset="1" stop-color="#6f5d42"/></linearGradient>
    <linearGradient id="kg-lacq" x1="0" x2="1"><stop offset="0" stop-color="#17181c"/><stop offset=".3" stop-color="#3a3d46"/><stop offset=".5" stop-color="#22242a"/><stop offset="1" stop-color="#0d0e11"/></linearGradient>
    <linearGradient id="kg-mirror" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5a5f6b"/><stop offset=".45" stop-color="#22252c"/><stop offset=".55" stop-color="#3b3f49"/><stop offset="1" stop-color="#15171b"/></linearGradient>
    <radialGradient id="kg-glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FCBCB2" stop-opacity=".22"/><stop offset="1" stop-color="#FCBCB2" stop-opacity="0"/></radialGradient>
    <linearGradient id="kg-hair" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#3a2a22"/><stop offset=".7" stop-color="#a98570"/><stop offset="1" stop-color="#f3d9cc"/></linearGradient>
  </defs>
  <ellipse cx="400" cy="440" rx="380" ry="46" fill="url(#kg-glow)"/>
  <g class="kit-o" data-obj="lipstick">
    <ellipse cx="150" cy="442" rx="46" ry="8" fill="#000" opacity=".45"/>
    <path class="kit-shade" d="M130 262V196q0-18 40-44v110z"/>
    <path d="M130 262V196q0-18 40-44v110z" fill="none" stroke="#f1dfbd" stroke-opacity=".35"/>
    <rect x="122" y="258" width="56" height="52" rx="3" fill="url(#kg-metal)"/>
    <rect x="112" y="308" width="76" height="132" rx="6" fill="url(#kg-lacq)" stroke="#d9be94" stroke-opacity=".5"/>
    <rect x="112" y="322" width="76" height="5" fill="url(#kg-metal)" opacity=".8"/>
  </g>
  <g class="kit-o" data-obj="compact">
    <ellipse cx="330" cy="446" rx="96" ry="10" fill="#000" opacity=".45"/>
    <ellipse cx="330" cy="318" rx="84" ry="92" fill="url(#kg-lacq)" stroke="#d9be94" stroke-opacity=".6"/>
    <ellipse cx="330" cy="318" rx="70" ry="78" fill="url(#kg-mirror)" stroke="url(#kg-metal)" stroke-width="2"/>
    <path d="M286 280q20-36 60-40" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="3" stroke-linecap="round"/>
    <ellipse cx="330" cy="424" rx="88" ry="22" fill="url(#kg-lacq)" stroke="#d9be94" stroke-opacity=".6"/>
    <ellipse cx="330" cy="421" rx="68" ry="15" class="kit-pan"/>
    <ellipse cx="330" cy="421" rx="68" ry="15" fill="none" stroke="url(#kg-metal)" stroke-width="2"/>
  </g>
  <g class="kit-o" data-obj="brush">
    <ellipse cx="520" cy="444" rx="34" ry="6" fill="#000" opacity=".45"/>
    <path d="M512 440l-4-150h24l-4 150q-8 6-16 0z" fill="url(#kg-lacq)" stroke="#d9be94" stroke-opacity=".5"/>
    <path d="M506 292l-6-46h40l-6 46z" fill="url(#kg-metal)"/>
    <path d="M500 246q-22-60 20-122q42 62 20 122z" fill="url(#kg-hair)"/>
    <path d="M512 244q-8-56 8-104M528 244q8-56-8-104M520 244v-112" fill="none" stroke="#fff" stroke-opacity=".16"/>
  </g>
  <g class="kit-o" data-obj="palette">
    <ellipse cx="680" cy="446" rx="78" ry="8" fill="#000" opacity=".45"/>
    <path d="M612 440V268a68 68 0 0 1 136 0v172z" fill="url(#kg-lacq)" stroke="#d9be94" stroke-opacity=".7"/>
    <path d="M624 428V270a56 56 0 0 1 112 0v158z" fill="none" stroke="url(#kg-metal)" stroke-width="1.5"/>
    <circle cx="680" cy="262" r="30" class="kit-pan"/>
    <rect x="636" y="308" width="40" height="34" rx="4" fill="#e9c7b4"/><rect x="684" y="308" width="40" height="34" rx="4" fill="#c99a82"/>
    <rect x="636" y="350" width="40" height="34" rx="4" fill="#a87461"/><rect x="684" y="350" width="40" height="34" rx="4" fill="#7c5147"/>
    <rect x="636" y="392" width="40" height="26" rx="4" fill="#d9be94"/><rect x="684" y="392" width="40" height="26" rx="4" fill="#4a3431"/>
  </g>
</svg>'''
KIT = [  # key, button label, heading, factual line
    ("lipstick", "Lipstick", "Made to last", "Long-wearing makeup, applied to last all day and night and suited to your features and style."),
    ("compact", "Compact", "For later", "Bridal, formal and event appointments include a touch-up kit."),
    ("brush", "Brush", "Skin first", "Every appointment begins with luxury skin prep, for thoughtfully prepared skin that looks and feels like skin."),
    ("palette", "Palette", "The finish", "Premium lashes for brides, custom lashes for formals and events, with each look personalised to you."),
]
SHADES = [("rose", "#C4677A"), ("nude", "#C89C8A"), ("berry", "#8A2C4F"), ("classic red", "#B4202E"), ("coral", "#F0705A")]

# ---------------------------------------------------------------- pages
REEL_CARDS = [  # slot, name, line, price, link text, href
    ("reel-bridal", "Bridal", "Makeup that lasts all day and night, suited to your features and style.", "Bride hair &amp; makeup $395", "Bridal prices", "our-pricing#bridal"),
    ("reel-bridal-party", "Bridal party", "Hair and makeup for bridesmaids and mothers.", "$275 per person &middot; mothers $260", "Bridal party looks", "make-up-hair#bridal-party"),
    ("reel-formals", "Formals &amp; events", "Polished, long-lasting looks for formals, galas and special occasions.", "Makeup $170 &middot; hair &amp; makeup from $340", "Formal prices", "our-pricing#formals"),
    ("reel-editorial", "Editorial", "Fashion editorials, campaigns, modelling test shoots and branding shoots.", "Quoted to your brief", "Editorial looks", "make-up-hair#editorial"),
    ("reel-hair", "Hairstyling", "Long and shorter styles. Extensions, padding and fine-hair specialists.", "Hairstyling from $170", "Hairstyling", "our-services#hairstyling"),
    ("reel-photography", "Photography", "By Marike: branding and content, milestones, family and small weddings.", "Quoted to your shoot", "Photography", "photography"),
]

def look_items():
    items = []
    for num, cat, _ in LOOK_PHOTOS:
        u = f"img/looks/look-{num}.jpg"
        items.append(dict(id=num, cat=cat, label=CAT[cat][0], line=CAT[cat][1], poster=webp(u) or u, jpg=u, href=f"make-up-hair#{cat}", alt=P_ALT[num]))
    return items

def page_index():
    looks = look_items()
    stage_slots = ["reel-bridal", "reel-formals", "reel-editorial", "reel-bridal-party", "reel-hair"]   # centre panel first
    data = {
        "stage": [dict(id=s, label=REELS[s]["caption"], poster=poster_url(s), video=REELS[s]["video"]) for s in stage_slots],
        "looks": [dict(id=l["id"], label=l["label"], poster=l["poster"], href=l["href"]) for l in looks],
    }
    reel_cards = "".join(f'''<li class="reel" data-reveal="up">
        <a class="reel-link" href="{u}" aria-label="{name}: {lt}">
          {clip(slot, "reel-clip arch")}
          <span class="reel-n" aria-hidden="true">{i + 1:02d}</span>
        </a>
        <div class="reel-body">
          <h3>{name}</h3>
          <p>{line}</p>
          <p class="reel-price">{price}</p>
          <a class="text-link" href="{u}">{lt} {ICON["arrow"]}</a>
        </div>
      </li>''' for i, (slot, name, line, price, lt, u) in enumerate(REEL_CARDS))
    look_slides = "".join(f'''<li class="look" data-look="{i}" data-label="{e(l["label"])}" data-line="{e(l["line"])}" data-href="{l["href"]}">
          <a href="{l["href"]}" class="look-a arch" tabindex="-1" aria-hidden="true">{pic(l["jpg"], "")}</a>
          <p class="look-cap"><a href="{l["href"]}">{e(l["label"])}</a></p>
        </li>''' for i, l in enumerate(looks))
    look_alts = "; ".join(l["alt"] for l in looks[:5])
    kit_tabs = "".join(f'<button type="button" class="kit-tab{" is-active" if i == 0 else ""}" data-kit="{k}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>' for i, (k, lab, _, _) in enumerate(KIT))
    kit_notes = "".join(f'<li class="kit-note{" is-active" if i == 0 else ""}" data-kit-note="{k}"><h3>{h}</h3><p>{t}</p></li>' for i, (k, _, h, t) in enumerate(KIT))
    swatches = "".join(f'<button type="button" class="swatch{" is-active" if i == 0 else ""}" data-shade="{hx}" style="--c:{hx}" aria-pressed="{"true" if i == 0 else "false"}" title="{n.capitalize()}"><span class="vh">{n.capitalize()}</span></button>' for i, (n, hx) in enumerate(SHADES))
    return head("index", data=data) + f'''<section class="hero" data-hero aria-labelledby="hero-h">
  <div class="hero-pin lb" data-chapter>
    <div class="hero-media">
      {clip("hero", "hero-clip", lazy=False, wait_scene=True)}
      <div class="scene scene-stage" data-scene="stage" aria-hidden="true"></div>
    </div>
    <div class="hero-shade" aria-hidden="true"></div>
    <div class="hero-copy wrap">
      <p class="eyebrow">MDG Makeup &amp; Hair presents</p>
      <h1 class="title hero-title" id="hero-h">Mobile Bridal <span class="script">Makeup</span> &amp; Hair <span class="hero-sub">in Greater Brisbane</span></h1>
      <p class="lead hero-lead">Refined beauty. Personalised artistry. A mobile team led by Marike de Groot, who come to you.</p>
      <div class="btn-row"><a class="btn btn-solid" href="contact#enquire">Enquire about your date</a><a class="btn btn-ghost" href="our-pricing">See the price list</a></div>
    </div>
    <a class="scroll-cue" href="#showreel"><span>Scroll</span>{ICON["down"]}</a>
  </div>
</section>

<section class="showreel" id="showreel" data-showreel aria-labelledby="showreel-h">
  <div class="showreel-pin">
    <div class="showreel-frame">{clip("showreel", "showreel-clip")}<div class="showreel-shade" aria-hidden="true"></div></div>
    <div class="showreel-copy">
      {slate("02", "The showreel")}
      <h2 class="title" id="showreel-h">Skin that looks and feels like <span class="script">skin.</span></h2>
      <p class="lead">Long-lasting makeup and beautifully styled hair, with an editorial influence.</p>
    </div>
  </div>
</section>

{ticker(SERVICE_WORDS)}
<section class="section reels" id="reels" aria-labelledby="reels-h">
  <div class="wrap section-head" data-reveal="up">
    {slate("03", "The reels")}
    <h2 class="title" id="reels-h">Six ways we get you <span class="script">ready</span></h2>
    <p class="lead">Bridal makeup and wedding hair, formals and events, editorial work, hairstyling and photography across {AREA}.</p>
    <div class="strip-nav js-only" aria-label="Scroll the reels"><button type="button" class="icon-btn" data-strip-prev aria-label="Previous reels">{ICON["prev"]}</button><button type="button" class="icon-btn" data-strip-next aria-label="Next reels">{ICON["next"]}</button></div>
  </div>
  <ul class="strip" role="list" data-strip tabindex="0" aria-label="Services, scroll sideways">
    {reel_cards}
  </ul>
  <p class="wrap strip-foot"><a class="text-link" href="our-services">All services in detail {ICON["arrow"]}</a></p>
</section>

<section class="section looks" id="looks" data-looks aria-labelledby="looks-h">
  <div class="wrap section-head" data-reveal="up">
    {slate("04", "The looks")}
    <h2 class="title" id="looks-h">A turn through the <span class="script">portfolio</span></h2>
    <p class="lead js-only looks-hint">Drag to turn, or use the arrows.</p>
  </div>
  <div class="looks-stage">
    <ul class="looks-track" role="list" data-looks-track aria-label="Portfolio highlights: {e(look_alts)}">
        {look_slides}
    </ul>
    <div class="scene scene-gallery" data-scene="gallery" aria-hidden="true"></div>
  </div>
  <div class="wrap looks-bar">
    <button type="button" class="icon-btn js-only" data-looks-prev aria-label="Previous look">{ICON["prev"]}</button>
    <div class="looks-caption" aria-live="polite">
      <p class="looks-cat" data-looks-label>{e(looks[0]["label"])}</p>
      <p class="looks-line" data-looks-line>{e(looks[0]["line"])}</p>
      <a class="text-link" data-looks-link href="{looks[0]["href"]}"><span data-looks-linktext>View {e(looks[0]["label"].lower())} looks</span> {ICON["arrow"]}</a>
    </div>
    <button type="button" class="icon-btn js-only" data-looks-next aria-label="Next look">{ICON["next"]}</button>
  </div>
  <p class="wrap looks-all"><a class="btn btn-ghost" href="make-up-hair">Open the full portfolio</a></p>
</section>

<section class="section kit" id="kit" data-kit-chapter aria-labelledby="kit-h">
  <div class="wrap kit-grid">
    <div class="kit-copy" data-reveal="up">
      {slate("05", "The kit")}
      <h2 class="title" id="kit-h">A closer look at the <span class="script">craft</span></h2>
      <p class="lead">A playful still life of the tools of the trade. Turn it, open it, change the shade.</p>
      <div class="kit-tabs js-only" role="group" aria-label="Choose an object">{kit_tabs}</div>
      <ul class="kit-notes" role="list">{kit_notes}</ul>
      <div class="kit-shades js-only" role="group" aria-label="Lipstick shade"><span class="kit-shades-l">Shade</span>{swatches}<span class="kit-shade-name" data-shade-name aria-live="polite">Rose</span></div>
      <p class="fineprint">An illustration only. We bring a luxury professional kit to every appointment; the objects here are not for sale.</p>
    </div>
    <div class="kit-stage" data-kit-stage>
      <div class="kit-still">{KIT_SVG}</div>
      <div class="scene scene-kit" data-scene="kit" aria-hidden="true"></div>
    </div>
  </div>
  <div class="kit-brands">
    <p class="wrap brands-l">In our professional kit</p>
    {brands()}
  </div>
</section>

<section class="section founder lb" id="marike" data-chapter aria-labelledby="founder-h">
  <div class="wrap founder-grid">
    <div class="founder-media" data-reveal="zoom"><div data-parallax="0.06">{apic("img/team-marike.jpg", "Marike de Groot, founder of MDG Makeup & Hair, holding a palette beside a client", cls="arch founder-clip")}</div></div>
    <div class="founder-copy" data-reveal="up">
      {slate("06", "The artist")}
      <h2 class="title" id="founder-h">I'm <span class="script">Marike</span></h2>
      <p class="lead">Founder of MDG Makeup &amp; Hair, with 26 years in the industry across South Africa, Melbourne and now Brisbane.</p>
      <p>I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
      <p>Alongside me are Alyssa, Darlene and Emma, each bringing their own skills and care, whether we're getting one client ready or looking after a whole bridal party.</p>
      <p><a class="text-link" href="about-us">Our story and the team {ICON["arrow"]}</a></p>
    </div>
  </div>
  <div class="wrap">{counters()}</div>
</section>

{testimonials_section()}
<section class="section prices" id="prices" aria-labelledby="prices-h">
  <div class="wrap prices-grid">
    <div data-reveal="up">
      {slate("08", "The price list")}
      <h2 class="title" id="prices-h">Clear prices, quoted <span class="script">personally</span></h2>
      <p class="lead">2027 prices for bridal makeup and hair, formals and events. A 50% deposit secures your date.</p>
      <p><a class="btn btn-ghost" href="our-pricing">Full price list &amp; FAQs</a></p>
    </div>
    <div data-reveal="up">
      {menu([("Bride · hair & makeup", "$395"), ("Bridal party · hair & makeup", "$275", "per person"), ("Bridal hair & makeup trial", "$300"), ("Formal or event makeup", "$170"), ("Formal hair & makeup", "$340", "from"), ("Mobile travel, quoted by location", "$55", "from")])}
    </div>
  </div>
</section>

{cta('Ready for your <span class="script">close-up?</span>', "Tell us about your wedding, formal, event or shoot and we will reply with availability and a personalised quote.")}
<section class="insta-block" aria-labelledby="insta-h">
  <div class="wrap" data-reveal="up">
    <h2 class="eyebrow" id="insta-h">More of our work on Instagram</h2>
    <a class="insta-handle" href="{INSTA}" rel="noopener">{ICON["insta"]}<span>@mdg_makeup_hair</span></a>
  </div>
</section>
''' + footer("index")

def page_about():
    cards = "".join(f'''<li class="member" data-reveal="up">
        <div class="member-photo arch">{apic(f"img/team-{slug}.jpg", alt)}</div>
        <div class="member-body">
          <p class="member-role">{e(role)}</p>
          <h3>{name}</h3>
          {"".join(f"<p>{e(b)}</p>" for b in bio)}
        </div>
      </li>''' for slug, name, role, full, alt, bio in TEAM)
    people = [{"@type": "Person", "name": full, "jobTitle": role, "worksFor": {"@id": BIZ_ID}} for _, _, role, full, _, _ in TEAM]
    r = REELS["reel-artist"]
    return head("about-us", "About us", people) + title_card("about-us", "About us", "01", "The story", 'Our MDG <span class="script">Story</span>',
        "Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.",
        clip("reel-artist", "", lazy=False), bg_of(r["poster"])) + f'''<section class="section story" aria-labelledby="story-h">
  <div class="wrap two-col">
    <div class="two-media" data-reveal="zoom"><div class="frame" data-parallax="0.06">{apic("img/about-story.jpg", "Marike styling a bride in a full tulle gown on location, in black and white")}</div></div>
    <div class="two-copy" data-reveal="up">
      {slate("02", "The founder")}
      <h2 class="title" id="story-h">Built on <span class="script">trust,</span> long before there were followers</h2>
      <p>I'm Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
      <p>Today, MDG is a mobile hair and makeup team working across {AREA}: bridal, formals, special occasions, corporate events and editorial shoots.</p>
      <p>Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we're getting one client ready, or looking after a whole bridal party.</p>
    </div>
  </div>
  <div class="wrap">{counters()}</div>
</section>

<section class="section signature" aria-labelledby="sig-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {slate("03", "The signature")}
      <h2 class="title" id="sig-h">Refined beauty with an <span class="script">editorial</span> influence</h2>
    </div>
    <ul class="pillars" role="list" data-reveal-stagger="0.12">
      <li data-reveal="up"><h3>Skin &amp; makeup</h3><p>Thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p></li>
      <li data-reveal="up"><h3>An experienced eye</h3><p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p></li>
      <li data-reveal="up"><h3>We come to you</h3><p>Book us for hair, makeup or both. We'll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready.</p></li>
    </ul>
    <p class="btn-row center"><a class="text-link" href="our-services">Explore our services {ICON["arrow"]}</a><a class="text-link" href="make-up-hair">View the portfolio {ICON["arrow"]}</a></p>
  </div>
</section>

<section class="section team" id="team" aria-labelledby="team-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {slate("04", "The cast")}
      <h2 class="title" id="team-h">Meet the <span class="script">Team</span></h2>
      <p class="lead">Your dedicated MDG make-up &amp; hair styling team. We travel to your location for convenience.</p>
    </div>
    <ul class="team-list" role="list">
      {cards}
    </ul>
  </div>
</section>
{ticker(SERVICE_WORDS)}''' + testimonials_section("05") + cta('Meet us in the <span class="script">chair</span>', "Whether it is one client or a whole bridal party, we would love to hear about your day.") + footer("about-us")

def page_services():
    rows = [
     ("bridal", "reel-bridal", "Bridal makeup &amp; hair",
      ["For brides, the bridal party and mothers, with trials before the day. Beautifully applied makeup to last all day and night, suiting your features and style.",
       "The bridal appointment includes luxury skin prep, premium lashes, hair padding, veil and clip-in placement, body glow and a touch-up kit."],
      "Bride hair &amp; makeup $395 &middot; bridal party $275 per person", [("Bridal prices", "our-pricing#bridal"), ("Bridal portfolio", "make-up-hair#bridal")]),
     ("formals", "reel-formals", "Formals, galas &amp; corporate",
      ["Makeup and hair for formals, semi-formals, end-of-year functions, conferences, glam bars, special occasions and birthdays.",
       "Polished, long-lasting looks tailored to you, with luxury skin prep, long-wearing makeup, custom lashes and a touch-up kit."],
      "Formal makeup $170 &middot; hair &amp; makeup from $340", [("Formal prices", "our-pricing#formals"), ("Formals &amp; events portfolio", "make-up-hair#formal-event")]),
     ("editorial", "reel-editorial", "Editorial makeup &amp; hair",
      ["Fashion editorials, campaigns, modelling test shoots and branding shoots.",
       "Refined beauty with an editorial influence, informed by Marike's work on advertising and fashion campaigns."],
      "Quoted to your brief", [("Editorial portfolio", "make-up-hair#editorial"), ("Enquire", "contact#enquire")]),
     ("hairstyling", "reel-hair", "Hairstyling",
      ["Advanced hairstyling for long and shorter styles.",
       "We are extensions, padding and fine-hair styling specialists, working with different hair types."],
      "Event hairstyling from $170", [("Hair portfolio", "make-up-hair#hair"), ("Prices", "our-pricing")]),
     ("photography", "reel-photography", "Photography",
      ["By Marike: branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots.",
       "Combine your shoot with makeup, hair and creative direction as a one-stop shop."],
      "Quoted to your shoot", [("Photography portfolio", "photography"), ("Enquire", "contact#enquire")]),
    ]
    body = "".join(f'''<article class="chapter{" chapter-flip" if i % 2 else ""}" id="{sid}" aria-labelledby="{sid}-h">
      <div class="chapter-media" data-reveal="zoom"><div data-parallax="0.05">{clip(slot, "arch", caption=False)}</div></div>
      <div class="chapter-body" data-reveal="up">
        {slate(f"{i + 1:02d}", "Chapter")}
        <h2 class="title" id="{sid}-h">{t}</h2>
        {"".join(f"<p>{p}</p>" for p in ps)}
        <p class="chapter-price">{price}</p>
        <p class="btn-row">{"".join(f'<a class="text-link" href="{u}">{n} {ICON["arrow"]}</a>' for n, u in links)}</p>
      </div>
    </article>''' for i, (sid, slot, t, ps, price, links) in enumerate(rows))
    r = REELS["reel-makeup"]
    return head("our-services", "Services") + title_card("our-services", "Services", "00", "Five chapters", 'Makeup &amp; Hair <span class="script">Services</span> in Brisbane',
        f"Wedding makeup, formal hair and makeup, editorial work, hairstyling and photography. A mobile team that travels to you across {AREA}.",
        clip("reel-makeup", "", lazy=False), bg_of(r["poster"])) + f'''<section class="section chapters">
  <div class="wrap">
    {body}
  </div>
</section>
{ticker(SERVICE_WORDS)}''' + cta('Which chapter is <span class="script">yours?</span>', "Send us your date, location and the number of people, and we will confirm availability and pricing.") + footer("our-services")

def page_pricing():
    faq_html = "".join(f'''<details class="faq-item" name="faq">
        <summary><h3>{e(q)}</h3>{ICON["plus"]}</summary>
        <div class="faq-a"><p>{e(a)}</p></div>
      </details>''' for q, a in FAQ)
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    still = "img/looks/look-011.jpg"
    chips = lambda xs: '<ul class="chips" role="list">' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    return head("our-pricing", "Pricing", [faq_ld]) + title_card("our-pricing", "Pricing", "2027", "Brisbane &amp; beyond", 'Our Price <span class="script">List</span>',
        f"2027 bridal makeup prices and formal hair and makeup prices across {AREA}. Every booking is quoted personally.",
        pic(still, P_ALT["011"], lazy=False), bg_of(still)) + f'''<section class="section menus" aria-label="Price list">
  <div class="wrap menus-grid" data-reveal-stagger="0.12">
    <article class="menu-card" data-reveal="up" id="bridal" aria-labelledby="m-bridal">
      <header>{slate("01", "Bridal")}<h2 class="title" id="m-bridal">Bridal</h2><p class="menu-sub">Hair &amp; makeup for your wedding day.</p></header>
      {menu(BRIDAL_PRICES)}
      <div class="menu-incl"><h3>The bridal appointment includes</h3>
        {chips(["Luxury skin prep", "Premium lashes", "Hair padding", "Veil &amp; clip-in placement", "Body glow", "Touch-up kit"])}</div>
      <div class="menu-notes">
        <p><strong>Minimum booking required.</strong> Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p>
        <p>Trials are held on weekdays. Mobile trials are available with travel added.</p>
      </div>
      <p><a class="text-link" href="make-up-hair#bridal">Bridal portfolio {ICON["arrow"]}</a></p>
    </article>

    <article class="menu-card" data-reveal="up" id="formals" aria-labelledby="m-formals">
      <header>{slate("02", "Formals &amp; events")}<h2 class="title" id="m-formals">Formals &amp; Events</h2><p class="menu-sub">Semi-formals, formals &amp; special occasions.</p></header>
      {menu(FORMAL_PRICES)}
      <div class="menu-incl"><h3>Your appointment includes</h3>
        {chips(["Luxury skin prep", "Long-wearing makeup", "Custom lashes", "Personalised styling", "Face-framing trimming if needed", "Touch-up kit"])}</div>
      <p><a class="text-link" href="make-up-hair#formal-event">Formals &amp; events portfolio {ICON["arrow"]}</a></p>
    </article>

    <article class="menu-card menu-wide" data-reveal="up" id="travel" aria-labelledby="m-travel">
      <header>{slate("03", "Good to know")}<h2 class="title" id="m-travel">Travel &amp; Booking Details</h2></header>
      <div class="detail-grid">
        <div><h3>Mobile travel</h3>{menu([("Travel, quoted by location", "$55", "from")])}<p>Parking and tolls are additional.</p></div>
        <div><h3>Bridal extras</h3>{menu([("Extra-long / very thick bridal hair", "+$35"), ("Bridal party clip-in placement", "+$35"), ("Flower girl", "$95")])}</div>
        <div><h3>Early starts &amp; public holidays</h3>{menu([("Before 6:00 am", "+$100", "per artist"), ("Public holidays", "+15%")])}</div>
        <div><h3>Securing your date</h3><p>A <strong>50% deposit</strong> secures your booking. The wedding balance is due one week prior.</p><p><a class="btn btn-solid btn-small" href="contact#enquire">Check your date</a></p></div>
      </div>
    </article>
  </div>
</section>

<section class="section faq" aria-labelledby="faq-h">
  <div class="wrap faq-wrap">
    <div class="section-head" data-reveal="up">
      {slate("04", "Questions")}
      <h2 class="title" id="faq-h">Frequently asked <span class="script">questions</span></h2>
      <p class="lead">Wedding hair and makeup costs, trials, travel and booking, answered.</p>
    </div>
    <div class="faq-list" data-reveal="up">
      {faq_html}
    </div>
  </div>
</section>
''' + cta('Ready for a personalised <span class="script">quote?</span>', "Send us your date, location and the number of people, and we will confirm availability and pricing.") + footer("our-pricing")

def gallery(photos, label, eager=0):
    items = "".join(f'''<li data-cat="{p["category"]}"><a href="{A}{p["file"]}" data-lb aria-label="Open photo: {e(p["alt"])}">{apic(p["thumb"], p["alt"], lazy=i >= eager).replace(' fetchpriority="high"', "")}</a></li>''' for i, p in enumerate(photos))
    return f'<ul class="grid" role="list" data-gallery aria-label="{label}">{items}</ul>'

def page_portfolio():
    chips = f'<button type="button" class="chip is-active" data-filter="all" aria-pressed="true">All <span>{len(PORTFOLIO)}</span></button>' + "".join(
        f'<button type="button" class="chip" data-filter="{c}" aria-pressed="false">{e(l)} <span>{len(by_cat(c))}</span></button>' for c, l, _ in CATS)
    r = REELS["reel-editorial"]
    return head("make-up-hair", "Make-up & hair portfolio") + title_card("make-up-hair", "Portfolio", "140", "Frames", 'Make-up &amp; Hair <span class="script">Portfolio</span>',
        "Bridal makeup, wedding hair, formal and event glam and editorial work from our chair.",
        clip("reel-editorial", "", lazy=False), bg_of(r["poster"])) + f'''<section class="section portfolio" id="gallery" aria-labelledby="pf-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {slate("01", "The full collection")}
      <h2 class="title" id="pf-h">Bridal, formal, event &amp; editorial <span class="script">work</span></h2>
    </div>
    <div class="filters js-only" role="group" aria-label="Filter the portfolio by category">{chips}</div>
    <p class="pf-status" data-status role="status" aria-live="polite"></p>
    {gallery(PORTFOLIO, "Makeup and hair portfolio")}
    <p class="center"><button type="button" class="btn btn-ghost" data-more hidden>Load more</button></p>
  </div>
</section>
''' + cta('Love a <span class="script">look?</span>', "Tell us which looks caught your eye and we will tailor one to your features, your style and the occasion.") + footer("make-up-hair")

def page_photography():
    r = REELS["reel-photography"]
    return head("photography", "Photography") + title_card("photography", "Photography", "62", "Frames", '<span class="script">Photography</span>',
        f"Portrait and branding photography by Marike de Groot, with makeup and hair as a one-stop shop across {AREA}.",
        clip("reel-photography", "", lazy=False), bg_of(r["poster"])) + f'''<section class="section photo-intro" aria-labelledby="ph-h">
  <div class="wrap narrow" data-reveal="up">
      {slate("01", "Behind the lens")}
      <h2 class="title" id="ph-h">An eye for <span class="script">striking,</span> impactful images</h2>
      <p>Being surrounded by photographers, working at a photo studio in South Africa for 4 years, and on various advertising and fashion campaigns, as well as having a stint in marketing, assisting clients with their brand aesthetic, I started developing a keen eye for capturing striking, impactful images.</p>
      <p>This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew to modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.</p>
      <p>If you are interested in having your photos taken, and making it a one-stop shop including make-up, hair and creative assistance, for something personal or for your brand, please reach out for a chat, and we can make it happen.</p>
      <ul class="chips" role="list"><li>Branding &amp; content</li><li>Milestone birthdays</li><li>Formals</li><li>Family</li><li>Boudoir</li><li>Small weddings</li><li>Modelling test shoots</li></ul>
      <div class="btn-row"><a class="btn btn-solid" href="contact#enquire">Reach out for a chat</a><a class="text-link" href="make-up-hair">Makeup &amp; hair portfolio {ICON["arrow"]}</a></div>
  </div>
</section>

<section class="section portfolio" id="gallery" aria-labelledby="pg-h">
  <div class="wrap">
    <div class="section-head" data-reveal="up">
      {slate("02", "The frames")}
      <h2 class="title" id="pg-h">Portraits, branding &amp; editorial <span class="script">photography</span></h2>
    </div>
    <p class="pf-status" data-status role="status" aria-live="polite"></p>
    {gallery(PHOTOGRAPHY, "Photography portfolio")}
    <p class="center"><button type="button" class="btn btn-ghost" data-more hidden>Load more</button></p>
  </div>
</section>
''' + cta('One shoot, one <span class="script">team</span>', "Photography, makeup, hair and creative direction together, for something personal or for your brand.") + footer("photography")

def form():
    return f'''<!-- FORM SERVICE: there is no backend yet, so js/cinematic.js builds a mailto: link on submit.
         To use a form service (e.g. Formspree), set action="https://formspree.io/f/XXXXXXXX" method="POST"
         on this form and remove the data-mailto attribute. -->
    <form class="form" id="enquiry-form" data-mailto="{e(SUBJECT)}" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate aria-labelledby="contact-title">
      <div class="form-grid">
        <div class="field"><label for="f-first">First name <span class="req" aria-hidden="true">*</span></label><input id="f-first" name="First name" type="text" autocomplete="given-name" required></div>
        <div class="field"><label for="f-last">Last name</label><input id="f-last" name="Last name" type="text" autocomplete="family-name"></div>
        <div class="field"><label for="f-email">Email <span class="req" aria-hidden="true">*</span></label><input id="f-email" name="Email" type="email" autocomplete="email" required></div>
        <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="Phone" type="tel" autocomplete="tel" inputmode="tel"></div>
        <fieldset class="field field-wide checks">
          <legend>What are you interested in?</legend>
          <label class="check"><input type="checkbox" name="Services" value="Bridal"><span>Bridal</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Trial"><span>Trial</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Formal or event"><span>Formal or event</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Editorial"><span>Editorial</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Hairstyling"><span>Hairstyling</span></label>
          <label class="check"><input type="checkbox" name="Services" value="Photography"><span>Photography</span></label>
        </fieldset>
        <div class="field"><label for="f-date">Event date</label><input id="f-date" name="Event date" type="date"></div>
        <div class="field"><label for="f-where">Where will we be coming to?</label><input id="f-where" name="Location" type="text" placeholder="Area or venue"></div>
        <div class="field field-wide"><label for="f-msg">Message</label><textarea id="f-msg" name="Message" rows="5" placeholder="Tell us about your day and who we are looking after"></textarea></div>
      </div>
      <div class="form-foot">
        <button class="btn btn-solid" type="submit">Send enquiry</button>
        <p class="form-note"><span class="req" aria-hidden="true">*</span> Required. Sending opens your email app with your details filled in, addressed to {EMAIL}.</p>
      </div>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>'''

def page_contact():
    still = "img/looks/look-059.jpg"
    return head("contact", "Contact") + title_card("contact", "Contact", "Fin", "Your date", 'Contact <span class="script">Us</span>',
        f"Book a makeup artist and hair stylist across {AREA}. Feel free to call, email or send us a message below.",
        pic(still, P_ALT["059"], lazy=False), bg_of(still)) + f'''<section class="section contact" id="enquire" aria-labelledby="contact-title">
  <div class="wrap contact-grid">
    <div class="contact-intro" data-reveal="up">
      {slate("01", "Enquiries &amp; bookings")}
      <h2 class="title" id="contact-title">Send us a <span class="script">message</span></h2>
      <p>Tell us about your wedding, formal, event or shoot: the date, the location and who we are looking after. We are a mobile team, so we come to you.</p>
      <dl class="contact-list">
        <div><dt>Call</dt><dd><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></dd></div>
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt>Where</dt><dd>Mobile across {AREA}</dd></div>
        <div><dt>Instagram</dt><dd><a href="{INSTA}" rel="noopener">@mdg_makeup_hair</a></dd></div>
      </dl>
      <p class="fineprint">Looking for prices first? See the <a href="our-pricing">price list and FAQs</a>, or browse <a href="make-up-hair">the portfolio</a>.</p>
    </div>
    <div class="form-card" data-reveal="up">
    {form()}
    </div>
  </div>
</section>
''' + footer("contact")

BUILDERS = {"index": page_index, "about-us": page_about, "our-services": page_services, "our-pricing": page_pricing,
            "make-up-hair": page_portfolio, "photography": page_photography, "contact": page_contact}

if __name__ == "__main__":
    for key, fn in BUILDERS.items():
        out = fn()
        assert "Albany" not in out and "4035" not in out
        with open(os.path.join(OUT, ("index" if key == "index" else PAGES[key]["path"]) + ".html"), "w") as f:
            f.write(out)
        print(f"{key}: {len(out) // 1024} KB")
    print("3D scenes:", "on" if HAS_SCENES else "off (scenes/scenes.min.js not found)")
