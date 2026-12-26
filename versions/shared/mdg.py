"""Shared facts, structured data and helpers for the second collection of MDG design versions.

Every version's build/build.py imports this, so prices, FAQs, testimonials and search metadata can
never drift apart. Change a price here, re-run each build script, and every design is up to date.

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
    import mdg; mdg.setup(__file__)
"""
import json, os, html
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ASSETS_DIR = os.path.join(ROOT, "assets")
OUT = None                   # the version folder, set by setup()
A = "../../assets/"          # path from a page to the shared assets (change to "assets/" when deployed at the root)
V = "../shared/vendor/"      # path from a page to the shared animation libraries

def setup(build_file):
    """Call once with __file__ of <version>/build/build.py."""
    global OUT
    OUT = os.path.dirname(os.path.dirname(os.path.abspath(build_file)))
    return OUT

SITE = "https://www.mdgmakeuphairbrisbane.com.au/"
EMAIL = "info@mdgmakeuphairbrisbane.com.au"
PHONE_DISPLAY = "0410 616 408"
PHONE_HREF = "tel:+61410616408"
INSTA = "https://www.instagram.com/mdg_makeup_hair"
SUBJECT = "MDG Makeup & Hair | Booking Enquiry"
AREA = "Greater Brisbane &amp; surrounds"

e = lambda s: html.escape(s, quote=True)
PHOTOS = json.load(open(os.path.join(ASSETS_DIR, "data", "photos.json")))
for _p in PHOTOS:  # this one was saved from a phone screen; use only the photograph inside it
    if _p["file"] == "gallery/photography-023.png": _p.update(file="gallery/clean/photography-023.jpg", thumb="gallery/clean/thumbs/photography-023.jpg")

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


EXTRAS = dict(
    bridal_includes=["Luxury skin prep", "Premium lashes", "Hair padding", "Veil & clip-in placement", "Body glow", "Touch-up kit"],
    bridal_minimum="Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).",
    bridal_trials="Trials are held on weekdays. Mobile trials are available with travel added.",
    formal_includes=["Luxury skin prep", "Long-wearing makeup", "Custom lashes", "Personalised styling", "Face-framing trimming if needed", "Touch-up kit"],
    travel=[("Mobile travel, quoted by location", "$55", "from")], travel_note="Parking and tolls are additional.",
    bridal_extras=[("Extra-long / very thick bridal hair", "+$35"), ("Bridal party clip-in placement", "+$35"), ("Flower girl", "$95")],
    early=[("Before 6:00 am", "+$100", "per artist"), ("Public holidays", "+15%")],
    deposit="A 50% deposit secures your booking. The wedding balance is due one week prior.")

def photo(num, group="make-up-hair"):
    """The photos.json record for e.g. photo("076") or photo("016", "photography")."""
    return next(p for p in PHOTOS if p["group"] == group and os.path.splitext(p["file"])[0].endswith("-" + num))

def faq_ld():
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

def people_ld():
    return [{"@type": "Person", "name": full, "jobTitle": role, "worksFor": {"@id": BIZ_ID}} for _, _, role, full, _, _ in TEAM]

def head(key, crumb=None, extra_ld=(), theme="#ffffff", scheme="light", assets=""):
    """Everything from <!DOCTYPE> to </head>. `assets` is your own block: font preloads, stylesheets, scripts (defer / type=module)."""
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
<meta name="theme-color" content="{theme}">
<meta name="color-scheme" content="{scheme}">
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
<script>document.documentElement.classList.add("js")</script>
{assets}
{ld(key, crumb, extra_ld)}
</head>
'''

SERVICES_FORM = ["Bridal", "Trial", "Formal or event", "Editorial", "Hairstyling", "Photography"]
def form(button="Send enquiry", btn_class="btn"):
    """The enquiry form. Style it with your own CSS; include ../shared/enquiry.js (defer) to make it work."""
    f = lambda i, l, extra, req=False: f'<div class="field"><label for="f-{i}">{l}{" <span class=req aria-hidden=true>*</span>" if req else ""}</label><input id="f-{i}" {extra}{" required" if req else ""}></div>'
    checks = "".join(f'<label class="check"><input type="checkbox" name="Services" value="{s}"><span>{s}</span></label>' for s in SERVICES_FORM)
    return f'''<!-- FORM SERVICE: there is no backend yet, so shared/enquiry.js opens the visitor's email app on submit.
     To use a form service (e.g. Formspree), set action="https://formspree.io/f/XXXXXXXX" and remove data-mailto. -->
<form class="form" id="enquiry-form" data-mailto="{e(SUBJECT)}" action="mailto:{EMAIL}" method="post" enctype="text/plain" novalidate>
  <div class="form-grid">
    {f("first", "First name", 'name="First name" type="text" autocomplete="given-name"', True)}
    {f("last", "Last name", 'name="Last name" type="text" autocomplete="family-name"')}
    {f("email", "Email", 'name="Email" type="email" autocomplete="email"', True)}
    {f("phone", "Phone", 'name="Phone" type="tel" autocomplete="tel" inputmode="tel"')}
    <fieldset class="field field-wide checks"><legend>What are you interested in?</legend>{checks}</fieldset>
    {f("date", "Event date", 'name="Event date" type="date"')}
    {f("where", "Where will we be coming to?", 'name="Location" type="text" placeholder="Area or venue"')}
    <div class="field field-wide"><label for="f-msg">Message</label><textarea id="f-msg" name="Message" rows="5" placeholder="Tell us about your day and who we are looking after"></textarea></div>
  </div>
  <div class="form-foot"><button class="{btn_class}" type="submit">{button}</button>
  <p class="form-note">* Required. Sending opens your email app with your details filled in, addressed to {EMAIL}.</p></div>
  <p class="form-status" role="status" aria-live="polite"></p>
</form>'''

def write(builders):
    """builders: {"index": fn, "about-us": fn, ...}; each returns the full page HTML."""
    for key, fn in builders.items():
        out = fn(); assert "Albany" not in out and "4035" not in out, key
        with open(os.path.join(OUT, key + ".html"), "w") as fh: fh.write(out)
        print(f"{key}: {len(out) // 1024} KB")
