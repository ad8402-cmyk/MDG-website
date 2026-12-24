#!/usr/bin/env python3
"""Static site generator for the "Bridal Concierge" version of MDG Makeup & Hair.

Run:  python3 build/build.py     (from versions/concierge/, or anywhere)
Output: seven plain static HTML pages in versions/concierge/ plus a few resized hero/feature
images in versions/concierge/img/. Shared assets are read from ../../assets (never modified).
"""
import json, os, html
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent.parent          # versions/concierge
ASSETS = HERE.parent.parent / "assets"
A = "../../assets/"                                    # assets as seen from the pages
SITE = "https://www.mdgmakeuphairbrisbane.com.au/"
EMAIL = "info@mdgmakeuphairbrisbane.com.au"
TEL_HREF, TEL = "tel:+61410616408", "0410 616 408"
INSTA = "https://www.instagram.com/mdg_makeup_hair"
SUBJECT = "MDG Makeup & Hair | Booking Enquiry"
e = lambda s: html.escape(s, quote=True)

PHOTOS = json.load(open(ASSETS / "data/photos.json"))

# ---------------------------------------------------------------- images
_size = {}
def size(rel):
    if rel not in _size:
        with Image.open(ASSETS / rel) as im: _size[rel] = im.size
    return _size[rel]

def pic(rel, alt, cls="", lazy=True, sizes=None, small=None, hi=False):
    """<picture> with the .webp sibling. `small` = width of a locally generated smaller webp
    (written to img/) that is offered through srcset for faster loading."""
    w, h = size(rel)
    stem, ext = os.path.splitext(rel)
    has_webp = (ASSETS / (stem + ".webp")).exists()
    src = ""
    if has_webp:
        srcset = f"{A}{stem}.webp"
        if small and small < w:
            out = HERE / "img" / f"{Path(stem).name}-{small}.webp"
            if not out.exists():
                with Image.open(ASSETS / rel) as im:
                    im = im.convert("RGB"); im.thumbnail((small, 10_000), Image.LANCZOS)
                    im.save(out, "WEBP", quality=80, method=6)
            srcset = f"img/{out.name} {small}w, {A}{stem}.webp {w}w"
            src = f'<source type="image/webp" srcset="{srcset}" sizes="{sizes or "100vw"}">'
        else:
            src = f'<source type="image/webp" srcset="{srcset}">'
    attrs = 'fetchpriority="high" decoding="async"' if hi else ('loading="lazy" decoding="async"' if lazy else 'decoding="async"')
    c = f' class="{cls}"' if cls else ""
    return f'<picture>{src}<img{c} src="{A}{rel}" alt="{e(alt)}" width="{w}" height="{h}" {attrs}></picture>'

# ---------------------------------------------------------------- pricing data (2027 price list)
WEDDING = [  # key, label, price, kind, unit note, max
    ("bride-hm",   "Bride · hair & makeup",                395, "core",  "", 2),
    ("party-hm",   "Bridal party · hair & makeup",         275, "core",  "per person", 20),
    ("mother-hm",  "Mother · hair & makeup",               260, "core",  "per person", 6),
    ("flower",     "Flower girl",                           95, "core",  "each", 10),
    ("bride-mu",   "Bride · makeup only",                  200, "solo",  "group bookings only", 2),
    ("bride-hair", "Bride · hair only",                    200, "solo",  "group bookings only", 2),
    ("trial",      "Bridal hair & makeup trial",           300, "trial", "on weekdays", 3),
    ("x-long",     "Extra-long / very thick bridal hair",   35, "extra", "add-on", 20),
    ("x-clip",     "Bridal party clip-in placement",        35, "extra", "add-on, per person", 20),
]
FORMAL = [  # key, label, price, kind, unit, max, from
    ("f-mu",   "Makeup",                        170, "core",  "per person", 20, 0),
    ("f-hair", "Hairstyling",                   170, "core",  "per person", 20, 1),
    ("f-hm",   "Hair & makeup",                 340, "core",  "per person", 20, 1),
    ("f-long", "Extra-long / very thick hair",   30, "extra", "add-on", 20, 0),
    ("f-clip", "Clip-in extension placement",    30, "extra", "add-on", 20, 0),
]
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
BRANDS = [("nars","NARS"),("dior","Dior"),("chanel","Chanel"),("charlotte-tilbury","Charlotte Tilbury"),("hourglass","Hourglass"),
          ("makeup-by-mario","Makeup by Mario"),("make-up-for-ever","Make Up For Ever"),("mac","MAC"),("loreal","L'Oréal"),
          ("dyson","Dyson"),("paul-mitchell","Paul Mitchell"),("kyk-hair","KYK Hair")]
TESTIMONIALS = [
 ("sarah","SARAH","MDG Makeup and Hair exceeded my expectations! They created a stunning look that lasted all day and night. Highly recommended."),
 ("emily","EMILY","The team at MDG Makeup and Hair made me feel like a princess on my wedding day. Their attention to detail and professionalism were exceptional."),
 ("jessica","JESSICA","I couldn't have been happier with the results. MDG Makeup and Hair truly made me feel beautiful and confident for my special event."),
 ("olivia","OLIVIA","I was amazed by the talent and creativity of the team. They listened to my ideas and brought them to life, making me feel incredible."),
]

PAGES = {
 "index": dict(path="", nav="Home", title="Mobile Bridal Makeup & Hair Brisbane | MDG Makeup & Hair",
   desc="Mobile makeup and hair team led by Marike de Groot, 26 years' experience. Bridal, formals, events and editorial across Greater Brisbane & surrounds."),
 "about-us": dict(path="about-us", nav="About", title="About Our Brisbane Makeup & Hair Team | MDG Makeup & Hair",
   desc="Meet Marike de Groot and the MDG team: mobile makeup and hair artists for weddings, formals, events and editorial shoots across Greater Brisbane."),
 "our-services": dict(path="our-services", nav="Services", title="Bridal, Formal & Editorial Makeup and Hair | MDG Brisbane",
   desc="Bridal makeup and hair, formals and events, editorial shoots, hairstyling with extensions, and photography. We come to you across Greater Brisbane."),
 "our-pricing": dict(path="our-pricing", nav="Pricing", title="Bridal & Formal Makeup and Hair Prices | MDG Brisbane",
   desc="2027 prices: bride hair & makeup $395, bridal party $275 pp, formals from $170. Mobile across Greater Brisbane & surrounds, travel from $55."),
 "make-up-hair": dict(path="make-up-hair", nav="Portfolio", title="Makeup & Hair Portfolio | MDG Makeup & Hair Brisbane",
   desc="Portfolio of bridal, formal, event and editorial makeup and hair by MDG Makeup & Hair, a mobile team serving Greater Brisbane & surrounds."),
 "photography": dict(path="photography", nav="Photography", title="Portrait & Branding Photography Brisbane | MDG",
   desc="Branding, content, milestone, formal and family photography by Marike de Groot, with makeup and hair as a one-stop shop across Greater Brisbane."),
 "contact": dict(path="contact", nav="Contact", title="Contact & Book | MDG Makeup & Hair, Greater Brisbane",
   desc="Enquire or book MDG Makeup & Hair: call 0410 616 408 or email info@mdgmakeuphairbrisbane.com.au. Mobile across Greater Brisbane & surrounds."),
}
href = lambda k: "./" if k == "index" else PAGES[k]["path"]

# ---------------------------------------------------------------- structured data
def offer(name, price, desc=None):
    o = {"@type": "Offer", "name": name, "price": str(price), "priceCurrency": "AUD",
         "itemOffered": {"@type": "Service", "name": name}}
    if desc: o["description"] = desc
    return o
BUSINESS = {
  "@type": ["BeautySalon", "HairSalon"], "@id": SITE + "#business", "name": "MDG Makeup & Hair",
  "description": "Mobile makeup and hair team serving Greater Brisbane and surrounds, led by Marike de Groot. Bridal, formals, events and editorial.",
  "slogan": "Refined beauty. Personalised artistry.",
  "url": SITE, "telephone": "+61 410 616 408", "email": EMAIL,
  "image": SITE + "assets/img/og-image.jpg", "logo": SITE + "assets/img/logo.png", "priceRange": "$$",
  "address": {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"},
  "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}, {"@type": "AdministrativeArea", "name": "Moreton Bay"}, {"@type": "AdministrativeArea", "name": "Logan"}, {"@type": "AdministrativeArea", "name": "Ipswich"}, {"@type": "AdministrativeArea", "name": "Redland City"}],
  "founder": {"@type": "Person", "name": "Marike de Groot", "jobTitle": "Head Make-up Artist and Hair Stylist"},
  "sameAs": [INSTA],
  "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Makeup & hair services", "itemListElement": [
    {"@type": "OfferCatalog", "name": "Bridal", "itemListElement": [
      offer("Bride · hair & makeup", 395), offer("Bridal party · hair & makeup", 275, "Per person"),
      offer("Mother · hair & makeup", 260), offer("Bride · makeup only", 200, "Must form part of a group booking"),
      offer("Bride · hair only", 200, "Must form part of a group booking"), offer("Bridal hair & makeup trial", 300, "Held on weekdays"),
      offer("Flower girl", 95)]},
    {"@type": "OfferCatalog", "name": "Formals & Events", "itemListElement": [
      offer("Makeup", 170), offer("Hairstyling", 170, "From $170"), offer("Hair & makeup", 340, "From $340")]},
    {"@type": "OfferCatalog", "name": "Travel", "itemListElement": [
      offer("Mobile travel", 55, "From $55, quoted by location. Parking and tolls are additional.")]},
  ]},
}
BUSINESS_REF = {k: BUSINESS[k] for k in ("@type", "@id", "name", "url", "telephone", "email", "image", "priceRange", "address", "areaServed", "sameAs")}

def jsonld(key, extra=()):
    p = PAGES[key]
    graph = [BUSINESS if key in ("index", "our-pricing") else BUSINESS_REF]
    if key == "index":
        graph.append({"@type": "WebSite", "@id": SITE + "#website", "name": "MDG Makeup & Hair", "url": SITE, "inLanguage": "en-AU", "publisher": {"@id": SITE + "#business"}})
    else:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": p["nav"], "item": SITE + p["path"]}]})
    graph.extend(extra)
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>"

# ---------------------------------------------------------------- shared fragments
ARROW = '<svg class="i-arrow" viewBox="0 0 28 10" width="28" height="10" aria-hidden="true"><path d="M0 5h26M21.5 1l4.5 4-4.5 4" fill="none" stroke="currentColor" stroke-width="1"/></svg>'
ICON = {
 "pin": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 21s-6.5-6.2-6.5-11.2a6.5 6.5 0 0 1 13 0C18.500 14.800 12 21 12 21z" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="12" cy="9.800" r="2.300" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6.500 3.500h3l1.500 4-2 1.500a11 11 0 0 0 6 6l1.500-2 4 1.500v3a2 2 0 0 1-2.200 2A16.500 16.500 0 0 1 4.500 5.700a2 2 0 0 1 2-2.200z" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3" y="5.500" width="18" height="13" rx="1.500" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M3.500 6.500l8.500 6.500 8.500-6.500" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
 "insta": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3.500" y="3.500" width="17" height="17" rx="4.500" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="17" cy="7" r=".9" fill="currentColor"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="3.500" y="5" width="17" height="15.500" rx="1.500" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M3.500 9.500h17M8 3v4M16 3v4" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
}

def cta(label="Check your date", cls="btn btn-primary", preset="", icon=False):
    """Booking CTA. Without JS it is a normal link to the wizard on the contact page."""
    p = f' data-preset="{preset}"' if preset else ""
    ic = ICON["cal"] if icon else ""
    return f'<a class="{cls}" href="contact#check-your-date" data-open-wizard{p}>{ic}<span>{label}</span></a>'

def header(key):
    items = "".join(f'<li><a href="{href(k)}"{" aria-current=\"page\"" if k == key else ""}>{p["nav"]}</a></li>' for k, p in PAGES.items())
    return f'''<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header" data-header data-sticky-header>
  <div class="header-inner">
    <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair: home">{pic("img/logo.png", "MDG Makeup & Hair", lazy=False)}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main"><ul>{items}</ul></nav>
    <div class="header-actions">
      <a class="header-tel" href="{TEL_HREF}"><span class="sr-only">Call </span>{TEL}</a>
      {cta(cls="btn btn-primary btn-sm header-cta")}
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="sr-only">Menu</span><span class="bars" aria-hidden="true"></span></button>
    </div>
  </div>
</header>'''

def footer():
    names = {"index":"Home","about-us":"About us","our-services":"Our services","our-pricing":"Our pricing","make-up-hair":"Make-up &amp; hair portfolio","photography":"Photography","contact":"Contact us"}
    items = "".join(f'<li><a href="{href(k)}">{names[k]}</a></li>' for k in PAGES)
    svc = "".join(f'<li><a href="{l}">{t}</a></li>' for t, l in [("Bridal makeup &amp; hair", "our-services#bridal"), ("Formals &amp; events", "our-services#formals"), ("Editorial", "our-services#editorial"), ("Hairstyling", "our-services#hairstyling"), ("Photography", "photography"), ("2027 price list", "our-pricing")])
    return f'''<footer class="site-footer">
  <div class="footer-mark" aria-hidden="true"><span class="fm-big" data-reveal="up">MDG</span><span class="fm-script script" data-reveal="fade" data-reveal-delay="350">Makeup &amp; Hair</span></div>
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="footer-logo" href="./" aria-label="MDG Makeup &amp; Hair: home">{pic("img/logo.png", "MDG Makeup & Hair")}</a>
      <p class="footer-tag">Refined beauty. Personalised artistry.</p>
      <p>A mobile makeup and hair team travelling across Greater Brisbane and surrounds.</p>
      {cta(cls="btn btn-blush btn-sm")}
    </div>
    <nav class="footer-nav" aria-label="Footer">
      <p class="footer-h">Explore</p>
      <ul>{items}</ul>
    </nav>
    <nav class="footer-nav" aria-label="Services">
      <p class="footer-h">Services</p>
      <ul>{svc}</ul>
    </nav>
    <div class="footer-contact">
      <p class="footer-h">Enquiries</p>
      <address>
        <p>{ICON["phone"]}<a href="{TEL_HREF}">{TEL}</a></p>
        <p>{ICON["mail"]}<a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p>{ICON["pin"]}<span>Greater Brisbane &amp; surrounds</span></p>
        <p>{ICON["insta"]}<a href="{INSTA}" target="_blank" rel="noopener">@mdg_makeup_hair<span class="sr-only"> on Instagram (opens in a new tab)</span></a></p>
      </address>
    </div>
  </div>
  <div class="wrap footer-base"><p>&copy; 2025 Marike De Groot. All Rights Reserved.</p><p>MDG Makeup &amp; Hair · Mobile makeup &amp; hair, Brisbane</p></div>
</footer>
<div class="mobile-bar" role="group" aria-label="Quick booking">
  <a class="mb-call" href="{TEL_HREF}">{ICON["phone"]}<span>Call</span></a>
  <a class="mb-check" href="contact#check-your-date" data-open-wizard>{ICON["cal"]}<span>Check your date</span></a>
</div>'''

def qty_row(key, label, price, kind, unit, mx, frm=0):
    pl = ("from " if frm else "") + ("+" if kind == "extra" else "") + f"${price}"
    return f'''<div class="qty-row" data-key="{key}" data-label="{e(label)}" data-price="{price}" data-kind="{kind}" data-from="{frm}">
        <label class="qty-label" for="wz-{key}"><span class="qty-name">{e(label)}</span><span class="qty-unit">{e(unit)}</span></label>
        <span class="qty-price">{pl}</span>
        <span class="qty-ctl"><button type="button" class="qty-btn" data-d="-1" aria-label="Remove one: {e(label)}">&minus;</button><input id="wz-{key}" name="{key}" type="number" inputmode="numeric" min="0" max="{mx}" step="1" value="0"><button type="button" class="qty-btn" data-d="1" aria-label="Add one: {e(label)}">+</button></span>
      </div>'''

def wizard():
    w = lambda ks: "".join(qty_row(*r) for r in WEDDING if r[3] in ks)
    f = lambda ks: "".join(qty_row(*r) for r in FORMAL if r[3] in ks)
    steps = ["Occasion", "Date", "Services", "Location", "Your details", "Estimate"]
    prog = "".join(f'<li><span class="n" aria-hidden="true">{i+1}</span><span class="l">{s}</span></li>' for i, s in enumerate(steps))
    return f'''<div class="wz" data-wizard>
  <div class="wz-head">
    <p class="eyebrow">Check your date</p>
    <h2 id="wz-title" class="wz-title">Enquire &amp; see your estimate</h2>
    <ol class="wz-progress">{prog}</ol>
    <p class="wz-count" aria-live="polite">Step 1 of 6: Occasion</p>
  </div>
  <!-- FORM SERVICE: there is no backend yet, so submitting opens the visitor's email app (mailto).
       To use a form service instead (e.g. Formspree), set action="https://formspree.io/f/XXXXXXXX" method="POST"
       on this form and replace the mailto hand-off in js/site.js (search "FORM SERVICE") with a fetch() POST. -->
  <form class="wz-form" novalidate data-subject="{e(SUBJECT)}" data-email="{EMAIL}">
    <section class="wz-step" data-step="occasion" data-title="Occasion">
      <h3 tabindex="-1">What are we getting you ready for?</h3>
      <fieldset class="choice-set">
        <legend class="sr-only">Occasion</legend>
        <label class="choice"><input type="radio" name="occasion" value="wedding"><span class="choice-body"><span class="choice-t">Wedding</span><span class="choice-d">Bride, bridal party, mothers and trials</span></span></label>
        <label class="choice"><input type="radio" name="occasion" value="formal"><span class="choice-body"><span class="choice-t">Formal or event</span><span class="choice-d">Formals, semi-formals, galas, corporate and special occasions</span></span></label>
        <label class="choice"><input type="radio" name="occasion" value="editorial"><span class="choice-body"><span class="choice-t">Editorial or photography shoot</span><span class="choice-d">Editorials, campaigns, branding and content shoots</span></span></label>
      </fieldset>
    </section>

    <section class="wz-step" data-step="date" data-title="Date" hidden>
      <h3 tabindex="-1">When is it?</h3>
      <div class="field-grid">
        <div class="field"><label for="wz-date">Date <span class="req">(required)</span></label><input id="wz-date" name="date" type="date" required></div>
        <div class="field"><label for="wz-time">Start time for hair &amp; makeup <span class="opt">(if known)</span></label><input id="wz-time" name="time" type="time" aria-describedby="wz-time-hint"></div>
      </div>
      <p class="hint" id="wz-time-hint">Starts before 6:00 am add $100 per artist.</p>
      <p class="wz-flag" data-early hidden>This is an early start: $100 per artist will be added to your quote.</p>
      <label class="check"><input type="checkbox" name="holiday"><span>My date is a public holiday <span class="opt">(adds 15%)</span></span></label>
    </section>

    <section class="wz-step" data-step="services" data-title="Services" hidden>
      <h3 tabindex="-1">Who needs hair &amp; makeup?</h3>
      <div class="wz-services" data-for="wedding">
        <p class="wz-sub">On the day</p>
        {w(("core",))}
        <p class="wz-sub">Single services <span>(as part of a group booking)</span></p>
        {w(("solo",))}
        <p class="wz-rule" data-group-rule>Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p>
        <p class="wz-sub">Trial &amp; extras</p>
        {w(("trial", "extra"))}
        <p class="hint">Trials are held on weekdays. Mobile trials are available with travel added.</p>
      </div>
      <div class="wz-services" data-for="formal" hidden>
        <p class="wz-sub">Services</p>
        {f(("core",))}
        <p class="wz-sub">Extras</p>
        {f(("extra",))}
      </div>
      <div class="wz-services" data-for="editorial" hidden>
        <p class="wz-quoted">Editorial and photography work is <strong>quoted individually</strong>. Tell us a little about the shoot and Marike will be in touch.</p>
        <div class="field-grid">
          <div class="field"><label for="wz-people">Number of people <span class="opt">(optional)</span></label><input id="wz-people" name="people" type="number" inputmode="numeric" min="1" max="50"></div>
          <div class="field"><label for="wz-shoot">Type of shoot <span class="opt">(optional)</span></label><select id="wz-shoot" name="shoot"><option value="">Please choose</option><option>Fashion editorial or campaign</option><option>Modelling test shoot</option><option>Branding or content shoot</option><option>Photography with makeup &amp; hair</option><option>Something else</option></select></div>
        </div>
        <div class="field"><label for="wz-brief">About the shoot <span class="opt">(optional)</span></label><textarea id="wz-brief" name="brief" rows="3"></textarea></div>
      </div>
      <p class="wz-running" aria-live="polite" data-running></p>
    </section>

    <section class="wz-step" data-step="location" data-title="Location" hidden>
      <h3 tabindex="-1">Where will you be getting ready?</h3>
      <div class="field"><label for="wz-suburb">Suburb or venue <span class="req">(required)</span></label><input id="wz-suburb" name="suburb" type="text" autocomplete="address-level2" required aria-describedby="wz-travel-hint"></div>
      <p class="wz-note" id="wz-travel-hint"><strong>Mobile travel from $55</strong>, quoted by location. Parking and tolls are additional.</p>
      <p class="hint">We are a mobile team travelling across Greater Brisbane and surrounds.</p>
    </section>

    <section class="wz-step" data-step="details" data-title="Your details" hidden>
      <h3 tabindex="-1">Where can we reach you?</h3>
      <div class="field-grid">
        <div class="field"><label for="wz-first">First name <span class="req">(required)</span></label><input id="wz-first" name="first" type="text" autocomplete="given-name" required></div>
        <div class="field"><label for="wz-last">Last name <span class="opt">(optional)</span></label><input id="wz-last" name="last" type="text" autocomplete="family-name"></div>
        <div class="field"><label for="wz-email">Email <span class="req">(required)</span></label><input id="wz-email" name="email" type="email" autocomplete="email" required></div>
        <div class="field"><label for="wz-phone">Phone <span class="opt">(optional)</span></label><input id="wz-phone" name="phone" type="tel" autocomplete="tel"></div>
      </div>
      <div class="field"><label for="wz-notes">Anything else we should know? <span class="opt">(optional)</span></label><textarea id="wz-notes" name="notes" rows="3"></textarea></div>
    </section>

    <section class="wz-step" data-step="estimate" data-title="Estimate" hidden>
      <h3 tabindex="-1">Your estimate</h3>
      <div data-estimate></div>
      <p class="wz-disclaimer"><strong>This is an estimate only.</strong> Your final quote, travel and availability are confirmed by MDG. A 50% deposit secures your booking; the wedding balance is due one week prior.</p>
      <p class="wz-sent" role="status" data-sent></p>
    </section>

    <p class="wz-error" role="alert" data-error></p>
    <div class="wz-nav">
      <button type="button" class="btn btn-ghost" data-wz-back hidden>Back</button>
      <button type="button" class="btn btn-primary" data-wz-next><span>Next</span>{ARROW}</button>
      <button type="submit" class="btn btn-primary" data-wz-send hidden><span>Send enquiry</span>{ARROW}</button>
    </div>
  </form>
</div>'''

def wizard_dialog():
    return f'''<dialog class="wz-dialog" id="wizard-dialog" aria-labelledby="wz-title">
  <button type="button" class="dialog-close" data-close-dialog aria-label="Close enquiry form"><span aria-hidden="true">&times;</span></button>
  {wizard()}
</dialog>'''

def trust(brands=True):
    facts = [('<span class="t-big" data-count-to="26">26</span>', "years in makeup &amp; hair"),
             ('<span class="t-big" data-count-to="4">4</span>', "artists in the team"),
             ('<span class="t-big" data-count-to="12">12</span>', "luxury kit brands"),
             ('<span class="t-big t-word script">Mobile</span>', "across Brisbane &amp; beyond")]
    f = "".join(f'<li data-reveal="up">{a}<span class="t-small">{b}</span></li>' for a, b in facts)
    b = ""
    if brands:
        logos = "".join(f'<span class="brand">{pic(f"img/brand-{s}.png", n)}</span>' for s, n in BRANDS)
        b = f'''<div class="brands"><p class="brands-label">In our kit</p>
      <div class="mq brand-mq" data-marquee data-speed="34"><div class="mq__track"><div class="mq__group">{logos}</div></div></div></div>'''
    return f'<section class="trust" aria-label="About MDG at a glance"><div class="wrap"><ul class="trust-facts" data-reveal-stagger="0.1">{f}</ul></div>{b}</section>'

def ticker(dark=False):
    """Full-width band of MDG's own service words, alternating display caps and script."""
    words = [("Bridal makeup", 0), ("Hair styling", 1), ("Formals &amp; events", 0), ("Editorial", 1), ("Photography", 0), ("Brisbane &amp; beyond", 1)]
    items = "".join(f'<span class="tk-word{" script" if sc else ""}">{w}</span><span class="tk-sep" aria-hidden="true"></span>' for w, sc in words)
    return f'''<div class="ticker{" ticker-dark" if dark else ""}">
  <div class="mq" data-marquee data-speed="55"><div class="mq__track"><div class="mq__group">{items}</div></div></div>
</div>'''

def how():
    steps = [
     ("Enquire", "Tell us your date, your location and who needs hair and makeup. You will see an instant estimate, and we reply with your final quote."),
     ("Trial", "Bridal hair &amp; makeup trials are held on weekdays. Mobile trials are available with travel added."),
     ("Secure your date", "A 50% deposit secures your booking."),
     ("Your day", "We come to you with a luxury professional kit, so you can relax and enjoy getting ready. The wedding balance is due one week prior."),
    ]
    li = "".join(f'<li class="how-step" data-reveal="up"><span class="how-n" aria-hidden="true">{i+1:02d}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    return f'''<section class="how band-grey" aria-labelledby="how-h">
  <div class="wrap">
    <div class="sec-head" data-reveal="up"><p class="eyebrow">From enquiry to aisle</p><h2 id="how-h">How it <span class="script">works</span></h2></div>
    <ol class="how-list" data-reveal-stagger="0.1">{li}</ol>
    <p class="center">{cta()}</p>
  </div>
</section>'''

def closing(h='Is your date <span class="script">available?</span>', p="Tell us about your day and see an instant estimate. We will confirm availability and your final quote.", preset="", img="img/slide-5.jpg"):
    alt = next(x["alt"] for x in PHOTOS if x["file"] == img)
    return f'''<section class="closing" aria-labelledby="closing-h">
  <div class="wrap closing-grid">
    <div class="closing-copy">
      <p class="eyebrow" data-reveal="up">Enquire</p>
      <h2 id="closing-h" data-reveal="up" data-reveal-delay="80">{h}</h2>
      <p data-reveal="up" data-reveal-delay="160">{p}</p>
      <p class="btn-row" data-reveal="up" data-reveal-delay="240">{cta(preset=preset)}<a class="btn btn-ghost" href="{TEL_HREF}">Call {TEL}</a></p>
    </div>
    <div class="closing-art" data-parallax="0.07"><div class="arch" data-reveal="zoom">{pic(img, alt, small=800, sizes="(min-width: 1000px) 420px, 70vw")}</div></div>
  </div>
</section>'''

def page_head(key, h1, lead="", eyebrow=""):
    ey = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    return f'''<section class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">{PAGES[key]["nav"]}</li></ol></nav>
    {ey}<h1>{h1}</h1>{ld}
  </div>
</section>'''

def gallery(group, initial=24):
    cat_names = {"bridal": "Bridal", "bridal-party": "Bridal party", "formal-event": "Formal & event", "editorial": "Editorial", "hair": "Hair", "portrait": "Portrait"}
    items = []
    for i, p in enumerate([p for p in PHOTOS if p["group"] == group]):
        w, h = size(p["thumb"])
        stem = os.path.splitext(p["thumb"])[0]
        items.append(f'<li class="g-cell" data-cat="{p["category"]}"><a class="g-item" href="{A}{p["file"]}" data-cat-name="{e(cat_names[p["category"]])}">'
                     f'<picture><source type="image/webp" srcset="{A}{stem}.webp"><img src="{A}{p["thumb"]}" alt="{e(p["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture></a></li>')
    return f'<ul class="g-grid" data-gallery data-initial="{initial}">{"".join(items)}</ul>\n<p class="g-status sr-only" role="status" data-g-status></p>\n<p class="center g-more-wrap"><button type="button" class="btn btn-ghost" data-g-more hidden>Load more</button></p>'

def testimonials():
    heads = {"sarah": "Lasted all day and night", "emily": "Like a princess", "jessica": "Beautiful and confident", "olivia": "Brought my ideas to life"}
    cards = ""
    for s, name, q in TESTIMONIALS:
        cards += f'''<li class="tm-card" data-reveal="up"><figure>
        <div class="arch tm-photo">{pic(f"img/testimonial-{s}.jpg", f"{name.title()}, an MDG client", small=480, sizes="(min-width: 800px) 170px, 40vw")}</div>
        <div class="tm-text"><p class="tm-head">{heads[s]}</p><blockquote><p>&ldquo;{e(q)}&rdquo;</p></blockquote><figcaption>{name}</figcaption></div>
      </figure></li>'''
    return f'''<section class="tm" aria-labelledby="tm-h">
  <div class="wrap">
    <div class="sec-head" data-reveal="up"><p class="eyebrow">Kind words</p><h2 id="tm-h">Your <span class="script">experience</span></h2></div>
    <ul class="tm-grid" data-reveal-stagger="0.1">{cards}</ul>
  </div>
</section>'''

# ---------------------------------------------------------------- page bodies
def flip_cards():
    """Service flip cards: front = photo + name, back = description, price and booking links."""
    cards = [
      ("Bridal", "Bridal makeup &amp; hair", "img/service-bridal.jpg", "Bride with blonde hair looking up beneath a sheer veil in a lace gown",
       "For brides, the bridal party and mothers. Makeup that lasts all day and night, suited to your features and style.",
       "Bride from $395 · bridal party $275 pp", "wedding", "Check your date", "our-pricing#bridal", "Bridal prices"),
      ("Formals &amp; events", "Formals, galas &amp; corporate", "img/service-formals.jpg", "Client with soft bronze makeup, a glossy lip and loose honey-brown waves",
       "Formals, galas, corporate events and special occasions: polished, long-lasting looks tailored to you.",
       "From $170", "formal", "Check your date", "our-pricing#formals", "Formal prices"),
      ("Editorial", "Editorial makeup &amp; hair", "img/service-editorial.jpg", "Model in a red patterned dress posing among tropical palms",
       "Fashion editorials, campaigns, modelling test shoots and branding shoots.",
       "Quoted individually", "editorial", "Check your date", "our-services#editorial", "About editorial"),
      ("Hairstyling", "Hairstyling", "img/service-hair-2.jpg", "Textured low blonde updo seen from behind, above a pink satin robe",
       "Long and shorter styles. Extensions, padding and fine-hair styling specialists.",
       "From $170", "", "Check your date", "our-pricing#formals", "Hair prices"),
      ("Photography", "Photography by Marike", "img/galleries-tile.jpg", "Portrait of a woman in a black knit top with a gold earring, one hand in her hair",
       "Branding and content shoots, milestone birthdays, formals and family, with makeup and hair as a one-stop shop.",
       "Quoted individually", "editorial", "Check your date", "photography", "See the gallery"),
    ]
    out = ""
    for n, (short, full, img, alt, d, price, preset, label, link, ltxt) in enumerate(cards):
        out += f'''<li class="fc" data-reveal="up"><article class="flip" aria-label="{full}">
      <div class="flip__inner">
        <div class="flip__front">
          {pic(img, alt, small=640, sizes="(min-width: 1100px) 230px, (min-width: 700px) 30vw, 74vw")}
          <div class="fc-name"><span class="fc-n" aria-hidden="true">{n+1:02d}</span><h3>{short}</h3><span class="fc-hint" aria-hidden="true">Details &amp; prices</span></div>
        </div>
        <div class="flip__back">
          <p class="fc-title">{full}</p>
          <p class="fc-desc">{d}</p>
          <p class="fc-price">{price}</p>
          {cta(label, "btn btn-blush btn-sm", preset)}
          <a class="text-link fc-link" href="{link}">{ltxt}{ARROW}</a>
        </div>
      </div>
    </article></li>'''
    return out

def home():
    strip = ""
    slides = sorted([p for p in PHOTOS if p["group"] == "home-strip"], key=lambda p: int(p["file"].split("-")[1].split(".")[0]))
    for p in slides:
        w, h = size(p["thumb"]); stem = os.path.splitext(p["thumb"])[0]
        strip += f'<li><a class="g-item strip-item" href="{A}{p["file"]}"><picture><source type="image/webp" srcset="{A}{stem}.webp"><img src="{A}{p["thumb"]}" alt="{e(p["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async"></picture></a></li>'
    return f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">Refined beauty. Personalised artistry.</p>
      <h1>Mobile Bridal <span class="script">Makeup</span> <span class="amp">&amp;</span> Hair in Brisbane</h1>
      <p class="hero-lead">A mobile makeup and hair team led by Marike de Groot, with 26 years&rsquo; experience. For weddings, formals, events and editorial shoots, we bring the expertise to you, so you can relax and enjoy the experience.</p>
      <p class="btn-row">{cta(preset="wedding")}<a class="btn btn-ghost" href="our-pricing">View the price list</a></p>
      <p class="hero-note"><span>Bride hair &amp; makeup $395</span> <span aria-hidden="true">·</span> <span>Bridal party $275 pp</span> <span aria-hidden="true">·</span> <span>Trials on weekdays</span></p>
    </div>
    <div class="hero-art">
      <div class="arch hero-main">{pic("img/service-bridal.jpg", "Bride with blonde hair looking up beneath a sheer veil in a lace gown, with a bouquet", lazy=False, hi=True, small=900, sizes="(min-width: 1000px) 440px, 78vw")}</div>
      <div class="hero-side" data-parallax="0.1"><div class="arch">{pic("img/service-hair.jpg", "Half-up bridal hairstyle with long blonde waves and a floral hair comb, seen from behind", lazy=False, small=640, sizes="(min-width: 1000px) 210px, 36vw")}</div></div>
      <p class="hero-badge" aria-hidden="true"><span>26</span>years of<br>artistry</p>
    </div>
  </div>
</section>
{ticker()}
{trust()}
<section class="intro" aria-labelledby="intro-h">
  <div class="wrap intro-grid">
    <div class="intro-media" data-reveal="up">
      <div class="video-frame" data-video>
        <video muted loop playsinline preload="metadata" poster="{A}img/hero-poster.jpg" width="1536" height="910" aria-label="Showreel of finished makeup and hair looks by MDG" data-src="{A}video/hero.mp4"></video>
        <button type="button" class="video-toggle" data-video-toggle aria-pressed="false" hidden>Pause video</button>
      </div>
    </div>
    <div class="intro-copy" data-reveal="up" data-reveal-delay="120">
      <p class="eyebrow">Makeup artist &amp; hair stylist, Brisbane</p>
      <h2 id="intro-h">Beautiful makeup and hair that <span class="script">suits you,</span> and lasts</h2>
      <p>MDG Makeup &amp; Hair is a mobile team based in Brisbane, led by Marike de Groot. From weddings and formals to corporate events, special occasions and editorial shoots, we create makeup and hair that suits your features, your style and the occasion.</p>
      <p>Polished looks with skin that looks and feels like skin. With a carefully chosen luxury kit and a calm, friendly approach, we come to you.</p>
      <p><a class="text-link" href="our-services">Explore our services{ARROW}</a></p>
    </div>
  </div>
</section>
<section class="svc" aria-labelledby="svc-h">
  <div class="wrap">
    <div class="sec-head" data-reveal="up"><p class="eyebrow">What we do</p><h2 id="svc-h">Wedding, formal &amp; editorial <span class="script">makeup</span> and hair</h2><p class="lead">Turn a card over for prices, then check your date in a minute.</p></div>
  </div>
  <ul class="fc-grid" data-reveal-stagger="0.09" aria-label="Services">{flip_cards()}</ul>
</section>
<section class="founder" aria-labelledby="founder-h">
  <div class="wrap founder-grid">
    <div class="founder-art" data-parallax="0.07"><div class="arch" data-reveal="zoom">{pic("img/team-marike.jpg", "Marike de Groot holding a makeup palette beside a seated client", small=640, sizes="(min-width: 1000px) 400px, 76vw")}</div></div>
    <div class="founder-copy">
      <p class="eyebrow" data-reveal="up">Founder &amp; head artist</p>
      <h2 id="founder-h" data-reveal="up" data-reveal-delay="80">I&rsquo;m <span class="script">Marike</span></h2>
      <p data-reveal="up" data-reveal-delay="160">With 26 years in makeup and hair, working in South Africa, Melbourne and now Brisbane, I bring an editorial eye and a calm, personal approach to every booking.</p>
      <p data-reveal="up" data-reveal-delay="220">Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything. Alongside me are Alyssa, Darlene and Emma, each bringing their own skills and care to the experience.</p>
      <p class="btn-row" data-reveal="up" data-reveal-delay="280"><a class="btn btn-ghost" href="about-us"><span>Meet Marike &amp; the team</span>{ARROW}</a></p>
    </div>
  </div>
</section>
{how()}
<section class="work" aria-labelledby="work-h">
  <div class="wrap work-head" data-reveal="up">
    <div class="sec-head left"><p class="eyebrow">Portfolio</p><h2 id="work-h">Recent bridal &amp; event <span class="script">looks</span></h2></div>
    <div class="strip-ctl"><button type="button" class="round-btn" data-strip-prev aria-label="Scroll photos back"><svg viewBox="0 0 28 10" width="28" height="10" aria-hidden="true"><path d="M28 5H2M6.500 1L2 5l4.500 4" fill="none" stroke="currentColor"/></svg></button><button type="button" class="round-btn" data-strip-next aria-label="Scroll photos forward">{ARROW}</button></div>
  </div>
  <ul class="strip" data-gallery data-strip tabindex="0" aria-label="Recent looks, scrollable" data-reveal="fade">{strip}</ul>
  <p class="center"><a class="btn btn-ghost" href="make-up-hair">View the full portfolio</a></p>
</section>
{testimonials()}
<section class="teaser band-dark" aria-labelledby="teaser-h">
  <div class="wrap teaser-grid">
    <div data-reveal="up">
      <p class="eyebrow">2027 price list</p>
      <h2 id="teaser-h">Bridal makeup &amp; hair <span class="script">prices,</span> clearly set out</h2>
      <p>The bridal appointment includes luxury skin prep, premium lashes, hair padding, veil &amp; clip-in placement, body glow and a touch-up kit.</p>
      <p class="btn-row">{cta("Estimate my booking", "btn btn-blush", "wedding")}<a class="btn btn-ghost-light" href="our-pricing">Full price list</a></p>
    </div>
    <dl class="teaser-prices" data-reveal="up" data-reveal-delay="140">
      <div><dt>Bride · hair &amp; makeup</dt><dd>$395</dd></div>
      <div><dt>Bridal party · hair &amp; makeup</dt><dd>$275 <small>pp</small></dd></div>
      <div><dt>Mother · hair &amp; makeup</dt><dd>$260</dd></div>
      <div><dt>Bridal hair &amp; makeup trial</dt><dd>$300</dd></div>
      <div><dt>Mobile travel</dt><dd><small>from</small> $55</dd></div>
    </dl>
  </div>
</section>
{closing('Ready to feel <span class="script">beautiful</span> on your day?', "Tell us about your day and see an instant estimate. We will confirm availability and your final quote.", "wedding", img="img/slide-10.jpg")}'''

def about():
    team = [
     ("Marike", "Head Make-up Artist and Hair Stylist", "img/team-marike.jpg", "Marike de Groot holding a makeup palette beside a seated client",
      ["With 26 years in makeup and hair, working in South Africa, Melbourne and now Brisbane, Marike brings an editorial eye and a calm, personal approach to every booking.",
       "Her signature is soft glam, beautiful skin and hair that feels effortless, with each look tailored to the woman wearing it.",
       "From bridal mornings to events and shoots, she still loves seeing a beautiful vision come together."]),
     ("Alyssa", "Senior Make-up &amp; Hair", "img/team-alyssa.jpg", "Alyssa applying makeup to a client seated in front of a round mirror, in black and white",
      ["Alyssa has worked alongside her mum, Marike, since she was 16, developing a keen eye for colour matching, detail and beautiful skin, while keeping up with all the trends.",
       "Now taking on a growing role within MDG, she brings a fresh perspective and an easygoing presence to bridal and event bookings. Her relaxed, fun nature helps clients feel at ease and enjoy their time in the chair."]),
     ("Darlene", "Makeup &amp; Hair Assistant", "img/team-darlene.jpg", "Darlene smiling in a black and white portrait",
      ["Originally from Melbourne, Darlene is the newest addition to MDG. A talented artist with a love of drawing, she brings an eye for detail and beautiful blending to her makeup work.",
       "Having already assisted Marike and Alyssa on several weddings, she&rsquo;s eager to keep learning and develop her skills."]),
     ("Emma", "Makeup &amp; Hair Assistant", "img/team-emma.jpg", "Emma applying makeup with a brush to a seated bride, in black and white",
      ["Originally from New Zealand, Emma loves makeup and experimenting with different looks.",
       "She&rsquo;s worked alongside Marike on weddings, from 3am wake-up calls to perfecting the final touches.",
       "Her gentle manner brings a reassuring presence to the chair, helping clients feel comfortable and cared for."]),
    ]
    cards = "".join(f'''<li class="member" data-reveal="up"><div class="arch">{pic(img, alt, small=640, sizes="(min-width: 1000px) 270px, (min-width: 600px) 44vw, 80vw")}</div><h3>{n}</h3><p class="role">{r}</p>{"".join(f"<p>{x}</p>" for x in ps)}</li>''' for n, r, img, alt, ps in team)
    return f'''{page_head("about-us", 'Our MDG <span class="script">Story</span>', "Beautiful hair and makeup starts with understanding the person in the chair: your style, your features, how you want to feel.", "Makeup artists &amp; hair stylists, Brisbane")}
<section class="story">
  <div class="wrap story-grid">
    <div class="story-art"><div class="arch">{pic("img/about-story.jpg", "Marike styling a bride's hair behind the scenes on a shoot, in black and white", lazy=False, hi=True, small=800, sizes="(min-width: 1000px) 460px, 80vw")}</div></div>
    <div class="story-copy">
      <h2>26 years of <span class="script">trust,</span> built one client at a time</h2>
      <p>I&rsquo;m Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I&rsquo;ve built my career through personal connections, word-of-mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
      <p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots.</p>
      <p>Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we&rsquo;re getting one client ready or looking after a whole bridal party.</p>
      <p>Our signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, and beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p>
      <p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p>
      <p>Book us for hair, makeup or both. We&rsquo;ll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready.</p>
      <p class="signature">Marike de Groot<span>Founder &amp; head artist</span></p>
      <p class="btn-row">{cta()}<a class="btn btn-ghost" href="our-services">Our services</a></p>
    </div>
  </div>
</section>
{trust(brands=False)}
{ticker()}
<section class="team" aria-labelledby="team-h">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">Your makeup &amp; hair styling team</p><h2 id="team-h">Meet the <span class="script">team</span></h2><p class="lead">Four artists, one calm presence on the day. We travel to your location for convenience.</p></div>
    <ul class="team-grid" data-reveal-stagger="0.1">{cards}</ul>
  </div>
</section>
{closing('Let us look after <span class="script">your day</span>', "Tell us your date and who needs hair and makeup. You will see an instant estimate, and we will confirm availability and your final quote.", img="img/slide-9.jpg")}'''

def services():
    rows = [
     ("bridal", "Weddings", "Bridal makeup &amp; hair", "img/service-bridal.jpg", "Bride with blonde hair looking up beneath a sheer veil in a lace gown",
      ["For brides, the bridal party and mothers, with trials available. Beautifully applied makeup that lasts all day and night, suited to your features and style, with beautifully styled hair.",
       "The bridal appointment includes luxury skin prep, premium lashes, hair padding, veil &amp; clip-in placement, body glow and a touch-up kit."],
      [("Bride · hair &amp; makeup", "$395"), ("Bridal party · hair &amp; makeup", "$275 pp"), ("Bridal hair &amp; makeup trial", "$300")],
      f'{cta(preset="wedding")}<a class="text-link" href="our-pricing#bridal">Bridal prices{ARROW}</a><a class="text-link" href="make-up-hair">Bridal portfolio{ARROW}</a>'),
     ("formals", "Formals &amp; events", "Formals, galas &amp; corporate", "img/service-formals.jpg", "Client with soft bronze makeup, a glossy lip and loose honey-brown waves",
      ["Professional, high-end makeup and hair for formals, semi-formals, end-of-year functions, conferences, glam bars, special occasions and birthdays: polished, long-lasting looks tailored to you.",
       "Your appointment includes luxury skin prep, long-wearing makeup and custom lashes; personalised styling, face-framing trimming if needed, and a touch-up kit."],
      [("Makeup", "$170"), ("Hairstyling", "from $170"), ("Hair &amp; makeup", "from $340")],
      f'{cta(preset="formal")}<a class="text-link" href="our-pricing#formals">Formal &amp; event prices{ARROW}</a><a class="text-link" href="make-up-hair">Event portfolio{ARROW}</a>'),
     ("editorial", "Shoots &amp; campaigns", "Editorial makeup &amp; hair", "img/service-editorial.jpg", "Model in a red patterned dress posing among tropical palms",
      ["Fashion editorials, campaigns, modelling test shoots and branding shoots.",
       "Our signature is refined beauty with an editorial influence: thoughtfully prepared skin that looks and feels like skin, long-lasting makeup and beautifully styled hair."],
      [("Editorial &amp; shoot work", "quoted individually")],
      f'{cta("Enquire about a shoot", preset="editorial")}<a class="text-link" href="make-up-hair">Editorial portfolio{ARROW}</a>'),
     ("hairstyling", "Hair", "Hairstyling", "img/service-hair-2.jpg", "Textured low blonde updo seen from behind, above a pink satin robe",
      ["Advanced hairstyling for long and shorter styles. We are extensions, padding and fine-hair styling specialists, working with different hair types."],
      [("Hairstyling · formals &amp; events", "from $170"), ("Clip-in placement · formals &amp; events", "+$30"), ("Clip-in placement · bridal party", "+$35 pp")],
      f'{cta()}<a class="text-link" href="our-pricing">Full price list{ARROW}</a><a class="text-link" href="make-up-hair">Hair portfolio{ARROW}</a>'),
     ("photography", "By Marike", "Photography", "img/galleries-tile.jpg", "Portrait of a woman in a black knit top with a gold earring, one hand in her hair",
      ["Branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots.",
       "Combine your shoot with makeup, hair and creative direction as a one-stop shop."],
      [("Photography", "quoted individually")],
      f'{cta("Enquire about a shoot", preset="editorial")}<a class="text-link" href="photography">Photography gallery{ARROW}</a>'),
    ]
    out = ""
    for i, (id_, ey, t, img, alt, ps, prices, links) in enumerate(rows):
        pl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in prices)
        out += f'''<section class="srow{' srow-alt' if i % 2 else ''}" id="{id_}" aria-labelledby="{id_}-h">
  <div class="wrap srow-grid">
    <div class="srow-art" data-parallax="0.06"><div class="arch" data-reveal="zoom">{pic(img, alt, lazy=i > 0, small=800, sizes="(min-width: 1000px) 420px, 80vw")}</div></div>
    <div class="srow-copy" data-reveal="up" data-reveal-delay="120">
      <p class="eyebrow">{ey}</p>
      <h2 id="{id_}-h">{t}</h2>
      {"".join(f"<p>{x}</p>" for x in ps)}
      <dl class="mini-prices">{pl}</dl>
      <p class="srow-links">{links}</p>
    </div>
  </div>
</section>'''
    return f'''{page_head("our-services", 'Makeup &amp; Hair <span class="script">Services</span> in Brisbane', "Wedding makeup and hair, formal hair and makeup, editorial work, hairstyling and photography. We are a mobile team, and we come to you across Greater Brisbane.", "What we do")}
{out}
{ticker()}
{how()}
{closing()}'''

def menu_table(rows):
    return "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)

def pricing():
    faq = "".join(f'<details class="faq-item"><summary><h3>{e(q)}</h3><span class="faq-icon" aria-hidden="true"></span></summary><div class="faq-a"><p>{e(a)}</p></div></details>' for q, a in FAQ)
    return f'''{page_head("our-pricing", 'Our <span class="script">Price</span> List', "Bridal makeup and hair prices, formal and event prices, travel and booking details for Brisbane &amp; beyond.", "2027 price list")}
<section class="menus">
  <div class="wrap">
    <div class="menu-grid">
      <article class="menu" data-reveal="up" id="bridal" aria-labelledby="bridal-h">
        <p class="eyebrow">Hair &amp; makeup for your wedding day</p>
        <h2 id="bridal-h">Bridal</h2>
        <table class="menu-table"><caption class="sr-only">Bridal hair and makeup prices</caption><thead class="sr-only"><tr><th scope="col">Service</th><th scope="col">Price</th></tr></thead><tbody>
        {menu_table([("Bride · hair &amp; makeup", "$395"), ("Bridal party · hair &amp; makeup", "$275 <small>per person</small>"), ("Mother · hair &amp; makeup", "$260"), ("Bride · makeup only", "$200"), ("Bride · hair only", "$200"), ("Bridal hair &amp; makeup trial", "$300")])}
        </tbody></table>
        <p class="menu-inc"><strong>The bridal appointment includes</strong> luxury skin prep, premium lashes, hair padding, veil &amp; clip-in placement, body glow and a touch-up kit.</p>
        <p class="menu-note"><strong>Minimum booking required.</strong> Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p>
        <p class="menu-note">Trials are held on weekdays. Mobile trials are available with travel added.</p>
      </article>
      <article class="menu" data-reveal="up" id="formals" aria-labelledby="formals-h">
        <p class="eyebrow">Semi-formals, formals &amp; special occasions</p>
        <h2 id="formals-h">Formals &amp; Events</h2>
        <table class="menu-table"><caption class="sr-only">Formal and event hair and makeup prices</caption><thead class="sr-only"><tr><th scope="col">Service</th><th scope="col">Price</th></tr></thead><tbody>
        {menu_table([("Makeup", "$170"), ("Hairstyling", "<small>from</small> $170"), ("Hair &amp; makeup", "<small>from</small> $340"), ("Extra-long / very thick hair", "+$30"), ("Clip-in extension placement", "+$30")])}
        </tbody></table>
        <p class="menu-inc"><strong>Your appointment includes</strong> luxury skin prep, long-wearing makeup and custom lashes; personalised styling, face-framing trimming if needed, and a touch-up kit.</p>
        <div class="menu-art"><div class="arch">{pic("img/service-events.jpg", "Client with winged liner, a red lip and dark hair tucked behind one ear", small=640, sizes="220px")}</div></div>
      </article>
    </div>
    <article class="menu menu-wide" data-reveal="up" id="travel" aria-labelledby="travel-h">
      <p class="eyebrow">Brisbane &amp; beyond</p>
      <h2 id="travel-h">Travel &amp; booking details</h2>
      <div class="detail-grid">
        <div><h3>Mobile travel</h3><table class="menu-table"><tbody>{menu_table([("Mobile travel", "<small>from</small> $55")])}</tbody></table><p>Parking and tolls are additional. Travel is quoted by location.</p></div>
        <div><h3>Bridal extras</h3><table class="menu-table"><tbody>{menu_table([("Extra-long / very thick bridal hair", "+$35"), ("Bridal party clip-in placement", "+$35"), ("Flower girl", "$95")])}</tbody></table></div>
        <div><h3>Early starts &amp; public holidays</h3><table class="menu-table"><tbody>{menu_table([("Before 6:00 am", "+$100 <small>per artist</small>"), ("Public holidays", "+15%")])}</tbody></table></div>
        <div><h3>Securing your date</h3><p>A 50% deposit secures your booking. The wedding balance is due one week prior.</p></div>
      </div>
    </article>
  </div>
</section>
<section class="estimate-cta band-dark" aria-labelledby="est-h">
  <div class="wrap estimate-inner">
    <div><p class="eyebrow">Instant estimate</p><h2 id="est-h">See what your <span class="script">booking</span> would cost</h2><p>Choose your services, date and location and see an itemised estimate in under a minute. MDG confirms your final quote.</p></div>
    <p class="btn-row">{cta("Estimate my booking", "btn btn-blush")}<a class="btn btn-ghost-light" href="{TEL_HREF}">Call {TEL}</a></p>
  </div>
</section>
<section class="faq" aria-labelledby="faq-h">
  <div class="wrap faq-wrap">
    <div class="sec-head"><p class="eyebrow">Good to know</p><h2 id="faq-h">Frequently asked <span class="script">questions</span></h2></div>
    <div class="faq-list">{faq}</div>
  </div>
</section>
{closing()}'''

def portfolio():
    cats = [("all", "All"), ("bridal", "Bridal"), ("bridal-party", "Bridal party"), ("formal-event", "Formal &amp; event"), ("editorial", "Editorial"), ("hair", "Hair")]
    chips = "".join(f'<button type="button" class="chip" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{n}</button>' for k, n in cats)
    return f'''{page_head("make-up-hair", 'Make-up &amp; Hair <span class="script">Portfolio</span>', "Bridal makeup, wedding hair, formal and event looks and editorial work by the MDG team in Brisbane.", "Our work")}
<section class="gal">
  <div class="wrap">
    <div class="chips" role="group" aria-label="Filter the portfolio">{chips}</div>
    {gallery("make-up-hair")}
  </div>
</section>
{closing('Love what you <span class="script">see?</span>', "Tell us your date and the looks you have in mind. You will see an instant estimate, and we will confirm availability and your final quote.")}'''

def photography():
    return f'''{page_head("photography", "Photography", "Portrait, branding and content photography by Marike de Groot, with makeup, hair and creative direction as a one-stop shop.", "By Marike de Groot")}
<section class="photo-intro">
  <div class="wrap photo-grid">
    <div class="photo-art"><div class="arch">{pic("img/galleries-tile.jpg", "Portrait of a woman in a black knit top with a gold earring, one hand in her hair", lazy=False, hi=True)}</div></div>
    <div class="photo-copy">
      <h2>A keen eye for <span class="script">striking,</span> impactful images</h2>
      <p>Being surrounded by photographers, working at a photo studio in South Africa for 4 years and on various advertising and fashion campaigns, as well as having a stint in marketing assisting clients with their brand aesthetic, I started developing a keen eye for capturing striking, impactful images.</p>
      <p>This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew to modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.</p>
      <p>If you are interested in having your photos taken, and making it a one-stop shop including make-up, hair and creative assistance, for something personal or for your brand, please reach out for a chat, and we can make it happen.</p>
      <p class="btn-row">{cta("Enquire about a shoot", preset="editorial")}<a class="btn btn-ghost" href="our-services#photography">Photography services</a></p>
    </div>
  </div>
</section>
<section class="gal">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">Gallery</p><h2>Portrait &amp; branding <span class="script">photography</span></h2></div>
    {gallery("photography")}
  </div>
</section>
{closing('Planning a <span class="script">shoot?</span>', "Photography is quoted individually. Tell us about your shoot and Marike will be in touch.", "editorial", img="img/slide-12.jpg")}'''

def contact():
    return f'''{page_head("contact", 'Contact <span class="script">Us</span>', "Check your date and see an instant estimate, or get in touch directly. We are a mobile team travelling across Greater Brisbane and surrounds.", "Enquire &amp; book")}
<section class="contact">
  <div class="wrap contact-grid">
    <aside class="contact-side" aria-label="Contact details">
      <h2>Talk to us</h2>
      <address>
        <p>{ICON["phone"]}<span><span class="k">Call</span><a href="{TEL_HREF}">{TEL}</a></span></p>
        <p>{ICON["mail"]}<span><span class="k">Email</span><a href="mailto:{EMAIL}">{EMAIL}</a></span></p>
        <p>{ICON["pin"]}<span><span class="k">Serving</span>Greater Brisbane &amp; surrounds</span></p>
        <p>{ICON["insta"]}<span><span class="k">Follow</span><a href="{INSTA}" target="_blank" rel="noopener">@mdg_makeup_hair<span class="sr-only"> (opens in a new tab)</span></a></span></p>
      </address>
      <ul class="side-facts">
        <li>We come to you: mobile travel from $55, quoted by location.</li>
        <li>Trials are held on weekdays.</li>
        <li>A 50% deposit secures your booking.</li>
      </ul>
      <div class="arch side-art">{pic("img/service-hair.jpg", "Half-up bridal hairstyle with long blonde waves and a floral hair comb, seen from behind", small=640, sizes="(min-width: 1000px) 300px, 60vw")}</div>
    </aside>
    <div class="contact-main" id="check-your-date">
      {wizard()}
    </div>
  </div>
</section>
<section class="msg band-grey" aria-labelledby="msg-h">
  <div class="wrap msg-wrap">
    <div class="sec-head"><p class="eyebrow">Just a quick question?</p><h2 id="msg-h">Send us a <span class="script">message</span></h2></div>
    <!-- FORM SERVICE: mailto hand-off for now. To use a form service (e.g. Formspree) set
         action="https://formspree.io/f/XXXXXXXX" method="POST" and remove data-mailto. -->
    <form class="msg-form" novalidate data-mailto="MDG Makeup &amp; Hair | Website Message" data-email="{EMAIL}">
      <div class="field-grid">
        <div class="field"><label for="m-name">Name <span class="req">(required)</span></label><input id="m-name" name="Name" type="text" autocomplete="name" required></div>
        <div class="field"><label for="m-email">Email <span class="req">(required)</span></label><input id="m-email" name="Email" type="email" autocomplete="email" required></div>
      </div>
      <div class="field"><label for="m-phone">Phone <span class="opt">(optional)</span></label><input id="m-phone" name="Phone" type="tel" autocomplete="tel"></div>
      <div class="field"><label for="m-msg">Message <span class="req">(required)</span></label><textarea id="m-msg" name="Message" rows="5" required></textarea></div>
      <p class="wz-error" role="alert" data-error></p>
      <p><button type="submit" class="btn btn-primary"><span>Send message</span>{ARROW}</button></p>
      <p class="wz-sent" role="status" data-sent></p>
    </form>
  </div>
</section>'''

# ---------------------------------------------------------------- assemble
def render(key, body, extra_ld=()):
    p = PAGES[key]; url = SITE + p["path"]
    dialog = "" if key == "contact" else wizard_dialog()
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
<meta name="theme-color" content="#FFFBF3">
<link rel="icon" href="{A}img/logo.png">
<link rel="preload" href="{A}fonts/cinzel-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}fonts/jost-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}motion/motion.css">
<link rel="stylesheet" href="css/site.css">
<script>document.documentElement.className='js'</script>
<script src="{A}motion/motion.js" defer></script>
<script src="js/site.js" defer></script>
{jsonld(key, extra_ld)}
</head>
<body class="page-{key}">
{header(key)}
<main id="main">
{body}
</main>
{footer()}
{dialog}
</body>
</html>
'''

def main():
    faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    team_ld = [{"@type": "Person", "name": n, "jobTitle": j, "worksFor": {"@id": SITE + "#business"}} for n, j in
               [("Marike de Groot", "Head Make-up Artist and Hair Stylist"), ("Alyssa", "Senior Make-up & Hair"), ("Darlene", "Makeup & Hair Assistant"), ("Emma", "Makeup & Hair Assistant")]]
    out = {
      "index": render("index", home()),
      "about-us": render("about-us", about(), team_ld),
      "our-services": render("our-services", services()),
      "our-pricing": render("our-pricing", pricing(), [faq_ld]),
      "make-up-hair": render("make-up-hair", portfolio()),
      "photography": render("photography", photography()),
      "contact": render("contact", contact()),
    }
    for k, v in out.items():
        (HERE / f"{k}.html").write_text(v, encoding="utf-8")
        print(f"wrote {k}.html ({len(v)//1024} KB)")

if __name__ == "__main__":
    main()
