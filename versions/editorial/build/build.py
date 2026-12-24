#!/usr/bin/env python3
"""Static site generator for the "Editorial Luxe" version of MDG Makeup & Hair.

Run from anywhere:  python3 build/build.py
Writes the 7 pages as plain static HTML into the version folder (the parent of build/).
Gallery markup comes from ../../assets/data/photos.json; nothing is rendered at runtime.
"""
import json, os, sys
from html import escape
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.normpath(os.path.join(ROOT, '..', '..', 'assets'))
A = '../../assets/'          # shared assets as seen from the pages
sys.path.insert(0, HERE)
from curation import SELECTED, INSTAGRAM

SITE = 'https://www.mdgmakeuphairbrisbane.com.au/'
BIZ_ID = SITE + '#business'
EMAIL = 'info@mdgmakeuphairbrisbane.com.au'
TEL_HREF = 'tel:+61410616408'
TEL = '0410 616 408'
INSTA = 'https://www.instagram.com/mdg_makeup_hair'
ENQUIRE_MAILTO = 'mailto:' + EMAIL + '?subject=MDG%20Makeup%20%26%20Hair%20%7C%20Booking%20Enquiry'

PHOTOS = json.load(open(os.path.join(ASSETS, 'data', 'photos.json')))
BY_NAME = {os.path.splitext(os.path.basename(p['file']))[0]: p for p in PHOTOS}

CATS = [('bridal', 'Bridal'), ('bridal-party', 'Bridal party'), ('formal-event', 'Formal &amp; events'),
        ('editorial', 'Editorial'), ('hair', 'Hair')]
CAT_SLUG = {'bridal': 'bridal', 'bridal-party': 'bridal-party', 'formal-event': 'formals-events',
            'editorial': 'editorial', 'hair': 'hair', 'portrait': 'portrait'}
CAT_LABEL = {'bridal': 'Bridal', 'bridal-party': 'Bridal party', 'formal-event': 'Formal &amp; events',
             'editorial': 'Editorial', 'hair': 'Hair', 'portrait': 'Portrait'}

META = {
    'index': ('Mobile Bridal Makeup & Hair Brisbane | MDG Makeup & Hair',
              "Mobile makeup and hair team led by Marike de Groot, 26 years' experience. Bridal, formals, events and editorial across Greater Brisbane & surrounds."),
    'about-us': ('About Our Brisbane Makeup & Hair Team | MDG Makeup & Hair',
                 'Meet Marike de Groot and the MDG team: mobile makeup and hair artists for weddings, formals, events and editorial shoots across Greater Brisbane.'),
    'our-services': ('Bridal, Formal & Editorial Makeup and Hair | MDG Brisbane',
                     'Bridal makeup and hair, formals and events, editorial shoots, hairstyling with extensions, and photography. We come to you across Greater Brisbane.'),
    'our-pricing': ('Bridal & Formal Makeup and Hair Prices | MDG Brisbane',
                    '2027 prices: bride hair & makeup $395, bridal party $275 pp, formals from $170. Mobile across Greater Brisbane & surrounds, travel from $55.'),
    'make-up-hair': ('Makeup & Hair Portfolio | MDG Makeup & Hair Brisbane',
                     'Portfolio of bridal, formal, event and editorial makeup and hair by MDG Makeup & Hair, a mobile team serving Greater Brisbane & surrounds.'),
    'photography': ('Portrait & Branding Photography Brisbane | MDG',
                    'Branding, content, milestone, formal and family photography by Marike de Groot, with makeup and hair as a one-stop shop across Greater Brisbane.'),
    'contact': ('Contact & Book | MDG Makeup & Hair, Greater Brisbane',
                'Enquire or book MDG Makeup & Hair: call 0410 616 408 or email info@mdgmakeuphairbrisbane.com.au. Mobile across Greater Brisbane & surrounds.'),
}
CRUMB = {'about-us': 'About', 'our-services': 'Services', 'our-pricing': 'Pricing',
         'make-up-hair': 'Make-up & Hair Portfolio', 'photography': 'Photography', 'contact': 'Contact'}
NAV = [('about-us', 'About'), ('our-services', 'Services'), ('our-pricing', 'Pricing'),
       ('make-up-hair', 'Portfolio'), ('photography', 'Photography'), ('contact', 'Contact')]

# ----------------------------------------------------------------------------- helpers
_size_cache = {}
def size(path):
    if path not in _size_cache:
        _size_cache[path] = Image.open(path).size
    return _size_cache[path]

def pic(src, alt, cls='', lazy=True, sizes=None, hi=False, webp=True):
    """<picture> with the .webp sibling + jpg/png fallback, explicit width/height.
    `src` is relative to the page: '../../assets/...' (shared) or 'img/...' (this version)."""
    disk = os.path.normpath(os.path.join(ROOT, src))
    w, h = size(disk)
    base = os.path.splitext(src)[0]
    attrs = f'src="{src}" alt="{escape(alt, quote=True)}" width="{w}" height="{h}" decoding="async"'
    attrs += ' loading="lazy"' if lazy else ''
    attrs += ' fetchpriority="high"' if hi else ''
    c = f' class="{cls}"' if cls else ''
    source = f'<source srcset="{base}.webp" type="image/webp">' if webp else ''
    return f'<picture{c}>{source}<img {attrs}></picture>'

def sec_head(num, label, tag='p'):
    return (f'<{tag} class="sec-num"><span class="n">{num}</span><span class="sl" aria-hidden="true">/</span>'
            f'<span class="l">{label}</span></{tag}>')

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'

def offer(name, price, desc=None):
    o = {'@type': 'Offer', 'price': str(price), 'priceCurrency': 'AUD',
         'itemOffered': {'@type': 'Service', 'name': name}}
    if desc:
        o['description'] = desc
    return o

def business_full():
    return {
        '@context': 'https://schema.org', '@type': ['BeautySalon', 'HairSalon'], '@id': BIZ_ID,
        'name': 'MDG Makeup & Hair', 'url': SITE, 'telephone': '+61 410 616 408', 'email': EMAIL,
        'slogan': 'Refined beauty. Personalised artistry.',
        'description': 'Mobile makeup and hair team serving Greater Brisbane and surrounds, led by Marike de Groot: bridal, formals, events, editorial, hairstyling and photography.',
        'image': SITE + 'assets/img/og-image.jpg', 'logo': SITE + 'assets/img/logo.png', 'priceRange': '$$',
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Brisbane', 'addressRegion': 'QLD', 'addressCountry': 'AU'},
        'areaServed': [{'@type': 'AdministrativeArea', 'name': 'Greater Brisbane'}, {'@type': 'City', 'name': 'Brisbane'}, {'@type': 'AdministrativeArea', 'name': 'Moreton Bay'}, {'@type': 'AdministrativeArea', 'name': 'Logan'}, {'@type': 'AdministrativeArea', 'name': 'Ipswich'}, {'@type': 'AdministrativeArea', 'name': 'Redland City'}],
        'founder': {'@type': 'Person', 'name': 'Marike de Groot', 'jobTitle': 'Head Make-up Artist and Hair Stylist'},
        'sameAs': [INSTA],
        'hasOfferCatalog': {
            '@type': 'OfferCatalog', 'name': 'Makeup, hair and photography services',
            'itemListElement': [
                {'@type': 'OfferCatalog', 'name': 'Bridal makeup & hair', 'itemListElement': [
                    offer('Bride hair & makeup', 395), offer('Bridal party hair & makeup', 275, 'Per person'),
                    offer('Mother hair & makeup', 260), offer('Bride makeup only', 200, 'As part of a group booking'),
                    offer('Bride hair only', 200, 'As part of a group booking'), offer('Bridal hair & makeup trial', 300),
                    offer('Flower girl', 95)]},
                {'@type': 'OfferCatalog', 'name': 'Formals, galas & corporate makeup and hair', 'itemListElement': [
                    offer('Formal & event makeup', 170), offer('Formal & event hairstyling', 170, 'From $170'),
                    offer('Formal & event hair & makeup', 340, 'From $340')]},
                {'@type': 'OfferCatalog', 'name': 'Other services', 'itemListElement': [
                    {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Editorial makeup & hair'}},
                    {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Hairstyling, extensions, padding and fine-hair styling'}},
                    {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Photography by Marike de Groot'}},
                    offer('Mobile travel', 55, 'From $55, quoted by location')]},
            ]},
    }

def business_ref():
    return {'@context': 'https://schema.org', '@type': ['BeautySalon', 'HairSalon'], '@id': BIZ_ID,
            'name': 'MDG Makeup & Hair', 'url': SITE, 'telephone': '+61 410 616 408', 'email': EMAIL,
            'image': SITE + 'assets/img/og-image.jpg', 'priceRange': '$$',
            'address': {'@type': 'PostalAddress', 'addressLocality': 'Brisbane', 'addressRegion': 'QLD', 'addressCountry': 'AU'}}

def breadcrumb(page):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE},
        {'@type': 'ListItem', 'position': 2, 'name': CRUMB[page], 'item': SITE + page}]}

def head(page, extra_ld=(), preload_img=None):
    title, desc = META[page]
    canon = SITE + ('' if page == 'index' else page)
    lds = [business_full(), {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'MDG Makeup & Hair', 'url': SITE}] \
        if page == 'index' else [business_ref(), breadcrumb(page)]
    lds += list(extra_ld)
    e = lambda s: escape(s, quote=True)
    pre = f'\n  <link rel="preload" as="image" href="{preload_img}" type="image/webp" fetchpriority="high">' if preload_img else ''
    return f'''<!DOCTYPE html>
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
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="{SITE}assets/img/og-image.jpg">
  <meta name="theme-color" content="#FFFBF3">
  <link rel="icon" href="{A}img/logo.png">
  <link rel="preload" href="{A}fonts/cinzel-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="fonts/cormorant-garamond-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{A}fonts/allura-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>{pre}
  <link rel="stylesheet" href="{A}motion/motion.css">
  <link rel="stylesheet" href="css/style.css">
  <script>document.documentElement.className='js'</script>
  {chr(10).join('  ' + ld(x) for x in lds).strip()}
</head>
'''

def header(page):
    items = ''.join(
        f'<li><a href="{slug}"{" aria-current=\"page\"" if slug == page else ""}><span class="i" aria-hidden="true">{i:02d}</span>{label}</a></li>'
        for i, (slug, label) in enumerate(NAV, 1))
    home_cur = ' aria-current="page"' if page == 'index' else ''
    return f'''<body class="p-{page}">
  <a class="skip-link" href="#main">Skip to main content</a>
  <header class="site-header" data-sticky-header>
    <div class="header-bar">
    <div class="header-inner">
      <a class="logo" href="./"{home_cur} aria-label="MDG Makeup &amp; Hair, home"><picture><source srcset="{A}img/logo.webp" type="image/webp"><img src="{A}img/logo.png" alt="MDG Makeup &amp; Hair" width="600" height="300" decoding="async"></picture></a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="nt-label">Menu</span><span class="nt-bars" aria-hidden="true"><i></i><i></i></span></button>
      <nav class="site-nav" id="site-nav" aria-label="Main">
        <ul>{items}</ul>
        <a class="btn btn-sm nav-cta" href="contact">Enquire</a>
      </nav>
    </div>
    </div>
  </header>
'''

def footer():
    links = ''.join(f'<li><a href="{s}">{l}</a></li>' for s, l in
                    [('./', 'Home'), ('about-us', 'About us'), ('our-services', 'Our services'), ('our-pricing', 'Our pricing'),
                     ('make-up-hair', 'Make-up &amp; hair'), ('photography', 'Photography'), ('contact', 'Contact us')])
    return f'''
  <footer class="site-footer">
    <div class="wrap">
      <div class="f-top" data-reveal>
        <p class="f-mark" aria-hidden="true"><span class="f-mdg">MDG</span><span class="script f-script">Makeup &amp; Hair</span></p>
        <p class="f-tag">Refined beauty. <em>Personalised artistry.</em></p>
      </div>
      <div class="f-grid">
        <div class="f-col">
          <h2 class="f-h">Enquiries</h2>
          <ul class="f-contact">
            <li><a href="{TEL_HREF}">{TEL}</a></li>
            <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li>Greater Brisbane &amp; surrounds</li>
            <li class="f-note">A mobile team: we travel to you, across Brisbane &amp; beyond.</li>
          </ul>
        </div>
        <nav class="f-col" aria-label="Footer">
          <h2 class="f-h">Pages</h2>
          <ul class="f-links">{links}</ul>
        </nav>
        <div class="f-col">
          <h2 class="f-h">Follow</h2>
          <p><a class="f-insta" href="{INSTA}" target="_blank" rel="noopener">Instagram <span>@mdg_makeup_hair</span></a></p>
          <p><a class="btn btn-blush" href="contact">Enquire &amp; book</a></p>
        </div>
      </div>
      <p class="copyright"><span>&copy; 2025 Marike De Groot. All Rights Reserved.</span><span>MDG Makeup &amp; Hair <span aria-hidden="true">&middot;</span> Brisbane &amp; beyond</span></p>
    </div>
  </footer>

  <dialog class="lightbox" id="lightbox" aria-label="Photo viewer">
    <div class="lb-bar"><p class="lb-count" aria-live="polite"></p><button class="lb-close" type="button" aria-label="Close photo viewer"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4l16 16M20 4L4 20"/></svg></button></div>
    <figure class="lb-fig"><img class="lb-img" alt="" width="1200" height="1500"><figcaption class="lb-cap"></figcaption></figure>
    <button class="lb-nav lb-prev" type="button" aria-label="Previous photo"><svg viewBox="0 0 48 18" aria-hidden="true"><path d="M48 9H2M9 1L1 9l8 8"/></svg></button>
    <button class="lb-nav lb-next" type="button" aria-label="Next photo"><svg viewBox="0 0 48 18" aria-hidden="true"><path d="M0 9h46M39 1l8 8-8 8"/></svg></button>
  </dialog>

  <script src="{A}motion/motion.js" defer></script>
  <script src="js/main.js" defer></script>
</body>
</html>
'''

ARROW = '<svg class="arr" viewBox="0 0 36 12" aria-hidden="true"><path d="M0 6h34M29 1l5 5-5 5"/></svg>'
def more(href, label, cls=''):
    return f'<a class="more {cls}" href="{href}">{label}{ARROW}</a>'

def form(prefix, subject, full=True, heading_id=None):
    """Enquiry form. No backend yet: js/main.js turns the fields into a mailto: to the business."""
    opts = ''.join(f'<option value="{v}">{l}</option>' for v, l in [
        ('bridal', 'Bridal makeup &amp; hair'), ('trial', 'Bridal trial'), ('formals-events', 'Formal / event makeup &amp; hair'),
        ('editorial', 'Editorial or shoot makeup &amp; hair'), ('hair', 'Hairstyling'), ('photography', 'Photography')])
    extra = f'''
          <div class="field"><label for="{prefix}-date">Event date <span class="opt">optional</span></label><input id="{prefix}-date" name="Event date" type="date"></div>
          <div class="field"><label for="{prefix}-service">Service <span class="opt">optional</span></label>
            <select id="{prefix}-service" name="Service"><option value="">Please choose</option>{opts}</select></div>
          <div class="field full"><label for="{prefix}-where">Where will we be coming to? <span class="opt">optional</span></label><input id="{prefix}-where" name="Location" type="text" autocomplete="address-level2" placeholder="Suburb or venue"></div>''' if full else ''
    lab = f' aria-labelledby="{heading_id}"' if heading_id else ' aria-label="Enquiry form"'
    return f'''<!-- FORM SERVICE: there is no backend yet, so js/main.js opens the visitor's email app (mailto).
             To use a form service (e.g. Formspree), add action="https://formspree.io/f/XXXXXXXX" method="post"
             to this <form> and remove the data-mailto attribute. -->
        <form class="form" data-mailto="{subject}" novalidate{lab}>
          <div class="field"><label for="{prefix}-first">First name</label><input id="{prefix}-first" name="First name" type="text" autocomplete="given-name" required></div>
          <div class="field"><label for="{prefix}-last">Last name <span class="opt">optional</span></label><input id="{prefix}-last" name="Last name" type="text" autocomplete="family-name"></div>
          <div class="field"><label for="{prefix}-email">Email</label><input id="{prefix}-email" name="Email" type="email" autocomplete="email" required></div>
          <div class="field"><label for="{prefix}-phone">Phone <span class="opt">optional</span></label><input id="{prefix}-phone" name="Phone" type="tel" autocomplete="tel"></div>{extra}
          <div class="field full"><label for="{prefix}-message">Message <span class="opt">optional</span></label><textarea id="{prefix}-message" name="Message" rows="4"></textarea></div>
          <div class="actions"><button class="btn" type="submit">Send enquiry</button><p class="form-note">Sending opens your email app with your details filled in.</p></div>
          <p class="form-status" role="status" aria-live="polite"></p>
        </form>'''

def S(word):
    """Handwritten accent word (Allura, from the shared motion kit)."""
    return f'<span class="script">{word}</span>'

TICKER = ['Bridal makeup', 'Hair styling', 'Formals &amp; events', 'Editorial', 'Photography']
def ticker(cls=''):
    """Full-width marquee of MDG's own service words, alternating display serif and script."""
    items = ''.join(
        f'<li class="{"tk-s" if i % 2 else "tk-d"}">{w}</li><li class="tk-sep" aria-hidden="true">/</li>'
        for i, w in enumerate(TICKER))
    return f'''
    <div class="ticker {cls}">
      <div class="mq" data-marquee data-speed="60"><div class="mq__track"><ul class="mq__group" aria-label="What we do">{items}</ul></div></div>
    </div>'''

COUNTERS = [('26', 'Years in makeup &amp; hair'), ('4', 'Artists on the team'), ('12', 'Luxury kit brands')]
def counters(cls='facts'):
    rows = ''.join(f'<div data-reveal><dt>{l}</dt><dd><span data-count-to="{n}">{n}</span></dd></div>' for n, l in COUNTERS)
    return f'<dl class="{cls}" data-reveal-stagger="0.14">{rows}</dl>'

def cta_band(kicker='Enquire', title=f'Tell us about {S("your")} day', text='Send us your date, location and the looks you have in mind. We come to you, across Brisbane &amp; beyond.', img=None):
    fig = f'<figure class="cta-fig" data-reveal="fade"><div class="plx-frame">{img}</div></figure>' if img else ''
    return f'''
    <section class="cta-band{' has-fig' if img else ''}" aria-labelledby="cta-h">
      <div class="wrap cta-inner">
        <div class="cta-copy" data-reveal>
          <p class="kicker">{kicker}</p>
          <h2 id="cta-h" class="display-2">{title}</h2>
          <p class="cta-text">{text}</p>
          <p class="cta-actions"><a class="btn" href="contact">Enquire &amp; book</a><a class="btn btn-ghost" href="{TEL_HREF}">Call {TEL}</a></p>
        </div>
        {fig}
      </div>
    </section>'''

def insta_block(num):
    tiles = ''.join(
        f'<li>{pic("../../assets/" + BY_NAME[n]["thumb"], "")}</li>' for n in INSTAGRAM)  # decorative: the link carries the label
    return f'''
    <section class="insta" aria-labelledby="insta-h">
      <div class="wrap">
        <div class="insta-head" data-reveal>
          {sec_head(num, 'Instagram')}
          <h2 id="insta-h" class="display-2">Follow the work</h2>
          <p class="insta-handle"><a href="{INSTA}" target="_blank" rel="noopener">@mdg_makeup_hair</a></p>
          <p class="insta-text">Recent brides, formals, shoots and behind-the-scenes moments live on Instagram. A few favourites from the portfolio, below.</p>
        </div>
        <a class="insta-link" data-reveal href="{INSTA}" target="_blank" rel="noopener" aria-label="Follow MDG Makeup &amp; Hair on Instagram, @mdg_makeup_hair (opens in a new tab)">
          <ul class="insta-grid">{tiles}</ul>
          <span class="insta-cta">Follow on Instagram{ARROW}</span>
        </a>
        <p class="insta-foot">Images from the MDG portfolio.</p>
      </div>
    </section>'''

TESTIMONIALS = [
    ('sarah', 'Sarah', 'Lasted all day and night', 'MDG Makeup and Hair exceeded my expectations! They created a stunning look that lasted all day and night. Highly recommended.'),
    ('emily', 'Emily', 'Like a princess', 'The team at MDG Makeup and Hair made me feel like a princess on my wedding day. Their attention to detail and professionalism were exceptional.'),
    ('jessica', 'Jessica', 'Beautiful and confident', "I couldn't have been happier with the results. MDG Makeup and Hair truly made me feel beautiful and confident for my special event."),
    ('olivia', 'Olivia', 'Brought them to life', 'I was amazed by the talent and creativity of the team. They listened to my ideas and brought them to life, making me feel incredible.'),
]
BRANDS = [('nars', 'NARS'), ('paul-mitchell', 'Paul Mitchell'), ('make-up-for-ever', 'Make Up For Ever'), ('makeup-by-mario', 'Makeup by Mario'),
          ('mac', 'MAC'), ('kyk-hair', 'KYK Hair'), ('loreal', "L'Oréal"), ('hourglass', 'Hourglass'), ('dior', 'Dior'),
          ('charlotte-tilbury', 'Charlotte Tilbury'), ('dyson', 'Dyson'), ('chanel', 'Chanel')]

# ----------------------------------------------------------------------------- pages
def page_index():
    strip = ''
    for i, n in enumerate(SELECTED, 1):
        p = BY_NAME[n]
        strip += (f'<li class="strip-item"><a href="{A}{p["file"]}" data-lb>{pic("img/m/" + n + ".jpg", p["alt"])}'
                  f'<span class="cap"><span>No. {i:02d}</span><span>{CAT_LABEL[p["category"]]}</span></span></a></li>')
    cards = [
        ('bridal', 'Bridal', 'service-bridal.jpg', 'Bride beneath a soft tulle veil with glowing bridal makeup and a lace gown',
         'Brides, bridal parties and mothers. Makeup that lasts all day and night, suited to your features and style.',
         'From $395', 'Bridal party $275 pp',
         [('our-pricing#bridal', 'Bridal prices'), ('contact?service=bridal', 'Enquire')]),
        ('formals-events', 'Formals &amp; events', 'service-formals.jpg', 'Soft glam formal makeup with a glossy pink lip and soft waves on a smiling client',
         'Formals, galas, corporate functions and special occasions: polished, long-lasting looks tailored to you.',
         'From $170', 'Hair &amp; makeup from $340',
         [('our-pricing#formals-events', 'Event prices'), ('contact?service=formals-events', 'Enquire')]),
        ('editorial', 'Editorial', 'service-editorial.jpg', 'Editorial look with a bold red lip and a red printed dress among tropical leaves',
         'Fashion editorials, campaigns, modelling test shoots and branding shoots.',
         'Quoted individually', 'Tell us about the shoot',
         [('make-up-hair#editorial', 'Editorial portfolio'), ('contact?service=editorial', 'Enquire')]),
        ('hairstyling', 'Hairstyling', 'service-hair.jpg', 'Half-up hairstyle with long blonde waves and a floral hair piece, seen from behind',
         'Long and shorter styles. Extensions, padding and fine-hair styling specialists.',
         'From $170', 'On its own or with makeup',
         [('our-pricing#formals-events', 'Hairstyling prices'), ('contact?service=hair', 'Enquire')]),
        ('photography', 'Photography', None, BY_NAME['photography-006']['alt'],
         'Branding, content, milestone and family shoots by Marike, with makeup and hair in one booking.',
         'Quoted individually', 'A one-stop shop',
         [('photography', 'Photography portfolio'), ('contact?service=photography', 'Enquire')]),
    ]
    ch = ''
    for i, (slug, name, img, alt, text, price, sub, links) in enumerate(cards, 1):
        im = pic(A + 'img/' + img, alt) if img else pic('img/m/photography-006.jpg', alt)
        ls = ''.join(more(h, l, 'more-light') for h, l in links)
        ch += f'''
          <li data-reveal>
            <div class="svc flip" tabindex="0" role="group" aria-label="{name}: details and prices">
              <div class="flip__inner">
                <div class="flip__front">
                  {im}
                  <p class="svc-n">Chapter {i:02d}</p>
                  <h3 class="svc-t">{name}</h3>
                  <p class="svc-hint" aria-hidden="true"><span>Turn over</span></p>
                </div>
                <div class="flip__back">
                  <p class="svc-n">Chapter {i:02d} <span aria-hidden="true">/</span> {name}</p>
                  <p class="svc-d">{text}</p>
                  <p class="svc-p">{price}<small>{sub}</small></p>
                  <p class="svc-l">{ls}<a class="svc-more" href="our-services#{slug}">Read the chapter</a></p>
                </div>
              </div>
            </div>
          </li>'''
    quotes = ''
    for i, (slug, name, head_, text) in enumerate(TESTIMONIALS):
        quotes += f'''
          <figure class="pq" data-reveal>
            <p class="pq-n" aria-hidden="true">{i + 1:02d}</p>
            <blockquote><p class="pq-h">{head_}</p><p class="pq-t">&ldquo;{escape(text)}&rdquo;</p></blockquote>
            <figcaption>{pic(A + "img/testimonial-" + slug + ".jpg", name + ", an MDG client")}<span>{name}</span></figcaption>
          </figure>'''
    brands = ''.join(f'<li>{pic(A + "img/brand-" + s + ".png", n)}</li>' for s, n in BRANDS)
    return head('index', preload_img=A + 'img/hero-poster.webp') + header('index') + f'''
  <main id="main">
    <section class="hero" aria-label="Introduction">
      <div class="hero-media">
        <video class="hero-video" autoplay muted loop playsinline preload="metadata" aria-hidden="true" tabindex="-1" width="1536" height="910">
          <source src="{A}video/hero.mp4" type="video/mp4">
        </video>
        {pic(A + 'img/hero-poster.jpg', '', cls='hero-poster', lazy=False, hi=True)}
      </div>
      <div class="hero-scrim" aria-hidden="true"></div>
      <div class="wrap hero-content">
        <p class="hero-kicker"><span>MDG Makeup &amp; Hair</span><span aria-hidden="true" class="hk-rule"></span><span>Refined beauty. Personalised artistry.</span></p>
        <h1 class="hero-title"><span class="ht-sm">Mobile</span> <span class="ht-lg">Bridal <span class="script">Makeup</span></span> <span class="ht-lg">&amp; Hair <span class="ht-it">in Brisbane</span></span></h1>
        <div class="hero-foot">
          <p class="hero-lede">A mobile makeup and hair team led by Marike de Groot, with 26 years in the industry. Weddings, formals, events and editorial: we come to you.</p>
          <p class="hero-actions"><a class="btn btn-cream" href="contact">Enquire &amp; book</a><a class="more more-light" href="make-up-hair">View the portfolio{ARROW}</a></p>
        </div>
      </div>
      <button class="hero-toggle" type="button" aria-pressed="false" hidden><span class="ht-icon" aria-hidden="true"></span><span class="ht-text">Pause video</span></button>
    </section>
{ticker()}

    <section class="intro sec">
      <div class="wrap intro-grid">
        <div class="intro-head" data-reveal>
          {sec_head('01', 'Introduction')}
          <h2 class="display-2 xl">Refined beauty.<br>{S('Personalised')} artistry.</h2>
        </div>
        <div class="intro-body" data-reveal>
          <p class="lede">MDG Makeup &amp; Hair is a mobile team based in Brisbane, led by Marike de Groot, with 26 years' experience in the industry.</p>
          <p>From weddings and formals to corporate events, special occasions and editorial shoots, we create beautiful makeup and hair that suits your features, your style and the occasion, and that lasts.</p>
          <p>Polished looks, skin that looks and feels like skin, and elevated hair. With a carefully chosen luxury kit and a calm, friendly approach, we bring the expertise to you, so you can relax and enjoy the experience.</p>
          <p>{more('about-us', 'Our MDG story')}</p>
        </div>
        <figure class="intro-fig a" data-reveal>{pic('img/m/make-up-hair-006.jpg', BY_NAME['make-up-hair-006']['alt'])}<figcaption>On set <span aria-hidden="true">&middot;</span> editorial makeup</figcaption></figure>
        <div class="intro-fig b" data-parallax="0.08"><figure data-reveal>{pic(A + 'img/service-hair-2.jpg', 'Soft textured blonde updo with loose face-framing strands, seen from behind')}<figcaption>Hairstyling <span aria-hidden="true">&middot;</span> Brisbane</figcaption></figure></div>
        {counters()}
      </div>
    </section>

    <section class="work sec" aria-labelledby="work-h">
      <div class="wrap work-head" data-reveal>
        <div>
          {sec_head('02', 'Selected work')}
          <h2 id="work-h" class="display-2">Bridal, formal <em>&amp;</em> editorial makeup and hair</h2>
        </div>
        <div class="strip-ctrl">
          <button class="round" type="button" data-strip-prev aria-label="Scroll selected work back"><svg viewBox="0 0 36 12" aria-hidden="true"><path d="M36 6H2M7 1L2 6l5 5"/></svg></button>
          <button class="round" type="button" data-strip-next aria-label="Scroll selected work forward"><svg viewBox="0 0 36 12" aria-hidden="true"><path d="M0 6h34M29 1l5 5-5 5"/></svg></button>
        </div>
      </div>
      <div class="strip" data-strip data-lb-group tabindex="0" role="region" aria-label="Selected work, scrollable gallery">
        <ul class="strip-track">{strip}
          <li class="strip-item strip-end"><a href="make-up-hair"><span class="se-n">140</span><span class="se-t">photographs in the full portfolio</span><span class="more">See them all{ARROW}</span></a></li>
        </ul>
      </div>
    </section>

    <section class="chapters sec" aria-labelledby="serv-h">
      <div class="wrap">
        <div class="chapters-head" data-reveal>
          {sec_head('03', 'Services')}
          <h2 id="serv-h" class="display-2">Wedding, formal <em>and</em> event makeup and hair in Brisbane</h2>
          <p class="chapters-lede">Five chapters, one team. Turn a card over for the details and a starting price.</p>
        </div>
        <ol class="svc-grid" data-reveal-stagger="0.1">{ch}
        </ol>
        <p class="chapters-foot" data-reveal>{more('our-services', 'All services')}{more('our-pricing', 'The price list')}</p>
      </div>
    </section>

    <section class="band" aria-label="Bridal party">
      <div class="plx-frame"><div class="plx" data-parallax="0.1">{pic('img/l/make-up-hair-078.jpg', BY_NAME['make-up-hair-078']['alt'])}</div></div>
      <p class="band-cap"><span>Bridal party</span><span>Hair &amp; makeup by MDG</span></p>
    </section>

    <section class="founder sec" aria-labelledby="founder-h">
      <div class="wrap founder-grid">
        <figure class="founder-fig" data-reveal="fade"><div class="plx-frame"><div class="plx" data-parallax="0.07">{pic(A + 'img/team-marike.jpg', 'Marike, head make-up artist and hair stylist, holding a makeup palette with a client behind her')}</div></div><figcaption>Marike de Groot <span aria-hidden="true">&middot;</span> Founder &amp; head artist</figcaption></figure>
        <div class="founder-body" data-reveal>
          {sec_head('04', 'The founder')}
          <h2 id="founder-h" class="display-2 xl founder-h">I'm {S('Marike')}</h2>
          <p class="lede">Founder of MDG Makeup &amp; Hair, and head make-up artist and hair stylist.</p>
          <p>With 26 years in makeup and hair, working in South Africa, Melbourne and now Brisbane, I've built my career through personal connections, word-of-mouth recommendations and a love for the craft.</p>
          <p>Alongside me are Alyssa, Darlene and Emma. Whether we're getting one client ready or looking after a whole bridal party, we come to you.</p>
          <p class="founder-actions"><a class="btn btn-ghost" href="about-us">Meet Marike &amp; the team</a></p>
        </div>
      </div>
    </section>

    <section class="quotes sec" aria-labelledby="exp-h">
      <div class="wrap">
        <div class="quotes-head" data-reveal>
          {sec_head('05', 'Your experience')}
          <h2 id="exp-h" class="display-2 xl">In their {S('words')}</h2>
        </div>
        <div class="pq-grid" data-reveal-stagger="0.12">{quotes}
        </div>
      </div>
    </section>

    <section class="kit sec" aria-labelledby="kit-h">
      <div class="wrap">
        <div class="kit-head" data-reveal>
          {sec_head('06', 'The kit')}
          <h2 id="kit-h" class="display-3">A carefully chosen luxury kit</h2>
          <p>Professional products chosen for beautiful skin, long wear and every skin texture, age and hair type.</p>
        </div>
      </div>
      <div class="mq brands-mq" data-marquee data-speed="42" data-reveal="fade"><div class="mq__track"><ul class="mq__group brands" aria-label="Brands in our kit">{brands}</ul></div></div>
    </section>
{insta_block('07')}
{cta_band(kicker='Brisbane &amp; beyond', title=f'Ready to feel {S("beautiful")} on your day?', text='Hair, makeup or both, for one client or a whole bridal party. Tell us your date and where you will be getting ready, and we will come to you.', img='<div class="plx" data-parallax="0.08">' + pic(A + 'img/slide-1.jpg', 'Soft glam makeup with defined brows, long lashes and a glossy rose lip, hair swept back from the face') + '</div>')}

    <section class="enquire sec" id="enquire" aria-labelledby="enq-h">
      <div class="wrap enquire-grid">
        <figure class="enquire-fig" data-reveal>{pic(A + 'img/service-events.jpg', 'Formal makeup with winged liner, soft blush and a red lip, with long dark hair')}<figcaption>Formal makeup <span aria-hidden="true">&middot;</span> we come to you</figcaption></figure>
        <div class="enquire-body" data-reveal>
          {sec_head('08', 'Enquire')}
          <h2 id="enq-h" class="display-2">Request a {S('quote')}</h2>
          <p>Tell us your date, where you'll be getting ready and who needs makeup and hair. Prefer to talk? Call <a href="{TEL_HREF}">{TEL}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
          {form('q', 'MDG Makeup &amp; Hair | Booking Enquiry', heading_id='enq-h')}
        </div>
      </div>
    </section>
  </main>
''' + footer()


def page_hero(num, label, h1, lede, long=False):
    return f'''
    <section class="phead">
      <div class="wrap">
        <p class="crumbs"><a href="./">Home</a><span aria-hidden="true">/</span><span>{label}</span></p>
        <h1 class="display-1{' long' if long else ''}">{h1}</h1>
        <div class="phead-foot"><p class="phead-lede">{lede}</p><p class="phead-meta"><span>MDG Makeup &amp; Hair</span><span>Brisbane &amp; beyond</span></p></div>
      </div>
    </section>'''


def page_about():
    team = [
        ('marike', 'Marike', 'Head Make-up Artist and Hair Stylist', 'Marike, head make-up artist and hair stylist, holding a makeup palette with a client behind her',
         ['With 26 years in makeup and hair, working in South Africa, Melbourne and now Brisbane, Marike brings an editorial eye and a calm, personal approach to every booking.',
          'Her signature is soft glam, beautiful skin and hair that feels effortless, with each look tailored to the woman wearing it.',
          'From bridal mornings to events and shoots, she still loves seeing a beautiful vision come together.']),
        ('alyssa', 'Alyssa', 'Senior Make-up &amp; Hair', 'Alyssa applying makeup to a client seated in a director\'s chair, in black and white',
         ['Alyssa has worked alongside her mum, Marike, since she was 16, developing a keen eye for colour matching, detail and beautiful skin, while keeping up with all the trends.',
          'Now taking on a growing role within MDG, she brings a fresh perspective and an easygoing presence to bridal and event bookings. Her relaxed, fun nature helps clients feel at ease and enjoy their time in the chair.']),
        ('darlene', 'Darlene', 'Makeup &amp; Hair Assistant', 'Darlene smiling, with long dark hair, in black and white',
         ['Originally from Melbourne, Darlene is the newest addition to MDG. A talented artist with a love of drawing, she brings an eye for detail and beautiful blending to her makeup work.',
          "Having already assisted Marike and Alyssa on several weddings, she's eager to keep learning and develop her skills."]),
        ('emma', 'Emma', 'Makeup &amp; Hair Assistant', 'Emma applying makeup to a bride seated by a window, in black and white',
         ['Originally from New Zealand, Emma loves makeup and experimenting with different looks.',
          "She's worked alongside Marike on weddings, from 3am wake-up calls to perfecting the final touches.",
          'Her gentle manner brings a reassuring presence to the chair, helping clients feel comfortable and cared for.']),
    ]
    spread = ''
    for i, (slug, name, role, alt, paras) in enumerate(team, 1):
        body = ''.join(f'<p>{escape(p)}</p>' for p in paras)
        spread += f'''
          <article class="member m{i}" data-reveal>
            <figure>{pic(A + 'img/team-' + slug + '.jpg', alt)}</figure>
            <div class="member-body">
              <p class="member-n">{i:02d}</p>
              <h3>{name}</h3>
              <p class="role">{role}</p>
              {body}
            </div>
          </article>'''
    people = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Person', 'name': n, 'jobTitle': j, 'worksFor': {'@id': BIZ_ID}} for n, j in
        [('Marike de Groot', 'Head Make-up Artist and Hair Stylist'), ('Alyssa', 'Senior Make-up & Hair'),
         ('Darlene', 'Makeup & Hair Assistant'), ('Emma', 'Makeup & Hair Assistant')]]}
    return head('about-us', [people]) + header('about-us') + f'''
  <main id="main">{page_hero('', 'About', f'Our MDG {S("Story")}', 'Beautiful hair and makeup starts with understanding the person in the chair: your style, your features, how you want to feel.')}

    <section class="story sec-b">
      <div class="wrap story-grid">
        <figure class="story-fig" data-reveal="fade"><div class="plx-frame"><div class="plx" data-parallax="0.07">{pic(A + 'img/about-story.jpg', "Marike styling a bride's hair behind the scenes on a shoot", lazy=False)}</div></div><figcaption>Behind the scenes <span aria-hidden="true">&middot;</span> Marike at work</figcaption></figure>
        <div class="story-body">
          {sec_head('01', 'The founder')}
          <h2 class="display-3">A Brisbane makeup artist and hair stylist, 26 years in the making</h2>
          <div class="prose dropcap">
            <p>I'm Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I've built my career through personal connections, word-of-mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
            <p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across <a href="our-services#bridal">bridal</a>, <a href="our-services#formals-events">formals, special occasions and corporate events</a>, and <a href="our-services#editorial">editorial shoots</a>.</p>
            <p>Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we're getting one client ready or looking after a whole bridal party.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="count-strip" aria-label="MDG in numbers">
      <div class="wrap">{counters('facts facts-row')}</div>
    </section>

    <section class="signature">
      <div class="wrap signature-grid">
        <blockquote class="sig-quote" data-reveal><p>Our signature is refined beauty with an <em>editorial influence</em>: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, and beautifully styled hair.</p></blockquote>
        <div class="sig-body" data-reveal>
          {sec_head('02', 'The approach')}
          <p>From understanding polish to something more striking, every look is personalised to suit you.</p>
          <p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p>
          <p>Book us for hair, makeup or both. We'll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready.</p>
          <p class="sig-links">{more('make-up-hair', 'See the portfolio')}{more('our-pricing', 'View the price list')}</p>
        </div>
      </div>
    </section>

    <section class="team sec" aria-labelledby="team-h">
      <div class="wrap">
        <div class="team-head" data-reveal>
          {sec_head('03', 'The team')}
          <h2 id="team-h" class="display-2 xl">Meet the {S('team')}</h2>
          <p>Your dedicated MDG make-up and hair styling team. We travel to your location for convenience.</p>
        </div>
        <div class="spread" data-reveal-stagger="0.1">{spread}
        </div>
      </div>
    </section>
{cta_band(title=f'Settle into the chair. {S("We come to you.")}', text='Hair, makeup or both, for one client or a whole bridal party, across Brisbane &amp; beyond.')}
  </main>
''' + footer()


def page_services():
    P = lambda n: BY_NAME[n]
    ch = [
        dict(id='bridal', name='Bridal makeup <em>&amp;</em> hair', label='Bridal', img=pic(A + 'img/service-bridal.jpg', 'Bride beneath a soft tulle veil with glowing bridal makeup and a lace gown', lazy=False),
             cap='Bridal makeup &amp; hair', lede='For brides, bridal parties and mothers.',
             body=["Beautifully applied wedding makeup that lasts all day and night, suited to your features and your style, with hair to match. We travel to you on the morning, bringing a calm presence and a luxury professional kit.",
                   "The bridal appointment includes luxury skin prep, premium lashes, hair padding, veil and clip-in placement, body glow and a touch-up kit. Trials are held on weekdays, and mobile trials are available with travel added."],
             facts=[('Bride · hair &amp; makeup', '$395'), ('Bridal party · hair &amp; makeup', '$275 pp'), ('Bridal trial', '$300')],
             links=[('our-pricing#bridal', 'Bridal prices'), ('make-up-hair#bridal', 'Bridal portfolio'), ('contact?service=bridal', 'Enquire about your date')]),
        dict(id='formals-events', name='Formals, galas <em>&amp;</em> corporate', label='Formals &amp; events', img=pic(A + 'img/service-formals.jpg', 'Soft glam formal makeup with a glossy pink lip and soft waves on a smiling client'),
             cap='Formal hair &amp; makeup', lede='Formals, semi-formals, end-of-year functions, conferences, glam bars, special occasions and birthdays.',
             body=["Professional, high-end formal hair and makeup in Brisbane: polished, long-lasting looks tailored to you.",
                   "Your appointment includes luxury skin prep, long-wearing makeup and custom lashes, personalised styling with face-framing trimming if needed, and a touch-up kit."],
             facts=[('Makeup', '$170'), ('Hairstyling', 'from $170'), ('Hair &amp; makeup', 'from $340')],
             links=[('our-pricing#formals-events', 'Formal &amp; event prices'), ('make-up-hair#formals-events', 'Formal &amp; events portfolio'), ('contact?service=formals-events', 'Enquire about your event')]),
        dict(id='editorial', name='Editorial makeup <em>&amp;</em> hair', label='Editorial', img=pic(A + 'img/service-editorial.jpg', 'Editorial look with a bold red lip and a red printed dress among tropical leaves'),
             cap='Editorial &amp; campaign', lede='Fashion editorials, campaigns, modelling test shoots and branding shoots.',
             body=["Marike has worked in makeup and hair for 26 years, across South Africa, Melbourne and Brisbane, including advertising and fashion campaigns. That editorial eye shapes every look, on set and off.",
                   "Editorial makeup and hair is quoted to the brief. Tell us about the shoot and we'll come back to you."],
             facts=[],
             links=[('our-pricing#travel-booking', 'Travel &amp; booking details'), ('make-up-hair#editorial', 'Editorial portfolio'), ('contact?service=editorial', 'Enquire about a shoot')]),
        dict(id='hairstyling', name='Hair<wbr>styling', label='Hairstyling', img=pic(A + 'img/service-hair.jpg', 'Half-up hairstyle with long blonde waves and a floral hair piece, seen from behind'),
             cap='Hairstyling', lede='Advanced hairstyling for long and shorter styles.',
             body=["We are extensions, padding and fine-hair styling specialists, working with different hair types to create styles that hold beautifully.",
                   "Book hairstyling on its own for a formal or event, or together with makeup."],
             facts=[('Hairstyling', 'from $170'), ('Extra-long / very thick hair', '+$30'), ('Clip-in extension placement', '+$30')],
             links=[('our-pricing#formals-events', 'Hairstyling prices'), ('make-up-hair#hair', 'Hair portfolio'), ('contact?service=hair', 'Enquire about hairstyling')]),
        dict(id='photography', name='Photo<wbr>graphy', label='Photography', img=pic('img/m/photography-006.jpg', P('photography-006')['alt']),
             cap='Photographed by Marike de Groot', lede='Branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots.',
             body=["Photography by Marike can be combined with makeup, hair and creative direction as a one-stop shop, for something personal or for your brand.",
                   "Shoots are quoted individually. Reach out for a chat and we can make it happen."],
             facts=[],
             links=[('our-pricing#travel-booking', 'Travel &amp; booking details'), ('photography', 'Photography portfolio'), ('contact?service=photography', 'Enquire about a shoot')]),
    ]
    toc = ''.join(f'<li><a href="#{c["id"]}"><span>{i:02d}</span>{c["label"]}</a></li>' for i, c in enumerate(ch, 1))
    out = ''
    for i, c in enumerate(ch, 1):
        facts = ''.join(f'<li><span>{k}</span><i aria-hidden="true"></i><b>{v}</b></li>' for k, v in c['facts'])
        facts = f'<ul class="mini-menu" aria-label="{c["label"]} prices at a glance">{facts}</ul>' if facts else ''
        links = ''.join(more(h, l) for h, l in c['links'])
        body = ''.join(f'<p>{b}</p>' for b in c['body'])
        out += f'''
    <section class="chapter{' alt' if i % 2 == 0 else ''}" id="{c['id']}" aria-labelledby="{c['id']}-h">
      <div class="wrap chapter-grid">
        <figure class="chapter-fig" data-reveal>{c['img']}<figcaption><span>Chapter {i:02d}</span><span>{c['cap']}</span></figcaption></figure>
        <div class="chapter-body" data-reveal>
          {sec_head(f'{i:02d}', c['label'])}
          <h2 id="{c['id']}-h" class="display-2">{c['name']}</h2>
          <p class="lede">{c['lede']}</p>
          {body}
          {facts}
          <p class="chapter-links">{links}</p>
        </div>
      </div>
    </section>'''
    return head('our-services') + header('our-services') + f'''
  <main id="main">{page_hero('', 'Services', f'Makeup &amp; Hair {S("Services")} in Brisbane', 'Five chapters, one team. A mobile service across Greater Brisbane: we bring the kit, the expertise and a calm presence to you.', long=True)}
    <nav class="toc" aria-label="Services on this page"><div class="wrap"><ol>{toc}</ol></div></nav>
{out}
{ticker('ticker-in')}
{cta_band(kicker='Book', title=f'Ready when {S("you")} are', text='A 50% deposit secures your booking. Send us your date and location for a quote, including travel.')}
  </main>
''' + footer()


FAQ = [
    ('Do you come to me?', 'Yes: we are a mobile team travelling across Greater Brisbane and surrounds. Travel starts from $55, is quoted by location, and parking and tolls are additional.'),
    ('How much is bridal hair and makeup in Brisbane?', 'Bride hair & makeup is $395; bridal party hair & makeup is $275 per person; mother of the bride/groom hair & makeup is $260.'),
    ('Do you offer bridal trials?', 'Yes: a bridal hair & makeup trial is $300, held on weekdays. Mobile trials are available with travel added.'),
    ('Can I book only hair or only makeup for my wedding day?', "Hair-only and makeup-only wedding-day services must form part of a group booking; single-service bookings aren't available."),
    ('How do I secure my wedding date?', 'A 50% deposit secures your booking, and the wedding balance is due one week before.'),
    ('Is there a charge for early starts or public holidays?', 'Starts before 6:00 am are +$100 per artist; public holidays are +15%.'),
    ('Do you work with hair extensions?', 'Yes: we specialise in extensions, padding and fine hair. Clip-in extension placement is +$30 for formals and events, and +$35 per person for the bridal party.'),
    ("What's included in a formal or event appointment?", 'Luxury skin prep, long-wearing makeup and custom lashes, personalised hair styling with face-framing trimming if needed, and a touch-up kit.'),
    ('Do you also offer photography?', 'Yes: Marike photographs branding and content shoots, milestone birthdays, formals, family and small weddings, and can combine the shoot with makeup and hair.'),
]

def menu(rows):
    return '<ul class="menu">' + ''.join(
        f'<li><span class="mi">{k}</span><i aria-hidden="true"></i><span class="mp">{v}</span></li>' for k, v in rows) + '</ul>'

def page_pricing():
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
    faqs = ''.join(f'<details class="faq"><summary><span class="fq-n" aria-hidden="true">{i:02d}</span><h3>{escape(q)}</h3><span class="fq-x" aria-hidden="true"></span></summary><p>{escape(a)}</p></details>'
                   for i, (q, a) in enumerate(FAQ, 1))
    return head('our-pricing', [faq_ld]) + header('our-pricing') + f'''
  <main id="main">{page_hero('', 'Pricing', f'Our Price {S("List")}', 'Bridal makeup prices and formal hair and makeup costs for Brisbane &amp; beyond. The 2027 list.')}

    <div class="menu-sheet-wrap">
      <div class="wrap">
        <div class="menu-sheet">
          <p class="menu-mast"><span>MDG Makeup &amp; Hair</span><span>2027 price list</span><span>Brisbane &amp; beyond</span></p>

          <section class="menu-sec" data-reveal id="bridal" aria-labelledby="bridal-h">
            <p class="menu-n">01</p>
            <h2 id="bridal-h">Bridal</h2>
            <p class="menu-sub">Hair &amp; makeup for your wedding day.</p>
            {menu([('Bride <em>hair &amp; makeup</em>', '$395'), ('Bridal party <em>hair &amp; makeup</em>', '$275 <small>per person</small>'),
                   ('Mother <em>hair &amp; makeup</em>', '$260'), ('Bride <em>makeup only</em>', '$200'), ('Bride <em>hair only</em>', '$200'),
                   ('Bridal hair &amp; makeup trial', '$300')])}
            <div class="menu-notes">
              <p><b>The bridal appointment includes</b> luxury skin prep, premium lashes, hair padding, veil &amp; clip-in placement, body glow and a touch-up kit.</p>
              <p><b>Minimum booking required.</b> Hair-only and makeup-only wedding-day services must form part of a group booking (no single-service bookings).</p>
              <p><b>Trials</b> are held on weekdays. Mobile trials are available with travel added.</p>
            </div>
            <p class="menu-links">{more('make-up-hair#bridal', 'Bridal portfolio')}{more('contact?service=bridal', 'Enquire about your date')}</p>
          </section>

          <section class="menu-sec" data-reveal id="formals-events" aria-labelledby="formals-h">
            <p class="menu-n">02</p>
            <h2 id="formals-h">Formals &amp; Events</h2>
            <p class="menu-sub">Semi-formals, formals &amp; special occasions.</p>
            {menu([('Makeup', '$170'), ('Hairstyling', '<small>from</small> $170'), ('Hair &amp; makeup', '<small>from</small> $340'),
                   ('Extra-long / very thick hair', '+$30'), ('Clip-in extension placement', '+$30')])}
            <div class="menu-notes">
              <p><b>Your appointment includes</b> luxury skin prep, long-wearing makeup and custom lashes; personalised styling, face-framing trimming if needed, and a touch-up kit.</p>
            </div>
            <p class="menu-links">{more('make-up-hair#formals-events', 'Formal &amp; events portfolio')}{more('contact?service=formals-events', 'Enquire about your event')}</p>
          </section>

          <section class="menu-sec" data-reveal id="travel-booking" aria-labelledby="travel-h">
            <p class="menu-n">03</p>
            <h2 id="travel-h">Travel &amp; Booking</h2>
            <p class="menu-sub">The details, so there are no surprises.</p>
            <div class="menu-cols">
              <div><h3>Mobile travel</h3>{menu([('Travel, quoted by location', '<small>from</small> $55')])}<p class="menu-fine">Parking and tolls are additional.</p></div>
              <div><h3>Bridal extras</h3>{menu([('Extra-long / very thick bridal hair', '+$35'), ('Bridal party clip-in placement', '+$35'), ('Flower girl', '$95')])}</div>
              <div><h3>Early starts &amp; public holidays</h3>{menu([('Before 6:00 am, per artist', '+$100'), ('Public holidays', '+15%')])}</div>
              <div><h3>Securing your date</h3><p class="menu-fine big">A 50% deposit secures your booking; the wedding balance is due one week prior.</p></div>
            </div>
          </section>
          <p class="menu-end" aria-hidden="true">&#10022;</p>
        </div>
      </div>
    </div>

    <section class="faqs sec" aria-labelledby="faq-h">
      <div class="wrap faqs-grid">
        <div class="faqs-head" data-reveal>
          {sec_head('04', 'Questions')}
          <h2 id="faq-h" class="display-2">Good to {S('know')}</h2>
          <p>Answers to what brides and clients ask us most about wedding hair and makeup costs, trials and travel in Brisbane.</p>
          <p>{more('contact', 'Ask us something else')}</p>
        </div>
        <div class="faq-list" data-reveal>{faqs}</div>
      </div>
    </section>
{cta_band(kicker='Book', title=f'Secure {S("your")} date', text='A 50% deposit secures your booking. Send us your date, location and numbers for a quote, including travel.')}
  </main>
''' + footer()


def page_portfolio():
    items = [p for p in PHOTOS if p['group'] == 'make-up-hair']
    counts = {c: sum(1 for p in items if p['category'] == c) for c, _ in CATS}
    chips = f'<li><a class="chip" href="#all" data-filter="all" aria-current="true">All <span class="ct">{len(items)}</span></a></li>'
    chips += ''.join(f'<li><a class="chip" href="#{CAT_SLUG[c]}" data-filter="{CAT_SLUG[c]}">{l} <span class="ct">{counts[c]}</span></a></li>' for c, l in CATS)
    grid = ''
    for i, p in enumerate(items, 1):
        lazy = i > 8
        grid += (f'\n          <li class="pf-item" data-cat="{CAT_SLUG[p["category"]]}"><a href="{A}{p["file"]}" data-lb>'
                 f'{pic(A + p["thumb"], p["alt"], lazy=lazy)}'
                 f'<span class="cap"><span>No. {i:03d}</span><span>{CAT_LABEL[p["category"]]}</span></span></a></li>')
    return head('make-up-hair') + header('make-up-hair') + f'''
  <main id="main">{page_hero('', 'Portfolio', f'Make-up &amp; Hair {S("Portfolio")}', 'Bridal makeup, wedding hair, formals, events and editorial work by the MDG team in Brisbane. 140 photographs.', long=True)}

    <section class="portfolio" aria-label="Portfolio gallery">
      <div class="wrap">
        <nav class="filters js-only" aria-label="Filter the portfolio by category"><ul>{chips}</ul></nav>
        <p class="pf-status js-only" role="status" aria-live="polite"></p>
        <ul class="pf-grid" id="pf-grid" data-lb-group data-batch="24">{grid}
        </ul>
        <p class="pf-more js-only"><button class="btn btn-ghost" type="button" id="pf-more">Load more</button></p>
        <noscript><p class="pf-status">Showing all 140 photographs.</p></noscript>
      </div>
    </section>
{insta_block('02')}
{cta_band(title=f'Love a look? {S("Make it yours.")}', text='Tell us which photographs caught your eye and we will tailor the look to your features, your style and the occasion.')}
  </main>
''' + footer()


def page_photography():
    items = [p for p in PHOTOS if p['group'] == 'photography']
    grid = ''
    for i, p in enumerate(items, 1):
        n = os.path.splitext(os.path.basename(p['file']))[0]
        grid += (f'\n          <li class="ms-item"><a href="{A}{p["file"]}" data-lb>{pic("img/m/" + n + ".jpg", p["alt"])}'
                 f'<span class="cap"><span>Plate {i:02d}</span><span>{CAT_LABEL[p["category"]]}</span></span></a></li>')
    return head('photography') + header('photography') + f'''
  <main id="main">{page_hero('', 'Photography', 'Photo<wbr>graphy', 'Portrait and branding photography in Brisbane by Marike de Groot, with makeup, hair and creative direction as a one-stop shop.')}

    <section class="feature sec-b">
      <div class="wrap feature-grid">
        <aside class="feature-side" data-reveal>
          {sec_head('01', 'The story')}
          <p class="byline"><span>Words &amp; photographs</span><span>Marike de Groot</span></p>
          <ul class="feature-list" aria-label="Shoots Marike photographs">
            <li>Branding &amp; content shoots</li><li>Milestone birthdays</li><li>Formals</li><li>Family</li><li>Boudoir</li><li>Small weddings</li><li>Modelling test shoots</li>
          </ul>
        </aside>
        <div class="feature-body">
          <h2 class="display-3">A keen eye for striking, impactful images</h2>
          <div class="prose dropcap">
            <p>Being surrounded by photographers, working at a photo studio in South Africa for four years and on various advertising and fashion campaigns, as well as having a stint in marketing, assisting clients with their brand aesthetic, I started developing a keen eye for capturing striking, impactful images.</p>
            <p>This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew into modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.</p>
          </div>
          <blockquote class="feature-quote" data-reveal><p>A one-stop shop: photographs, make-up, hair and creative assistance, for something personal or for your brand.</p></blockquote>
          <div class="prose">
            <p>If you are interested in having your photos taken, and making it a one-stop shop including <a href="our-services">make-up, hair</a> and creative assistance, please <a href="contact?service=photography">reach out for a chat</a>, and we can make it happen.</p>
          </div>
        </div>
        <figure class="feature-fig" data-reveal>{pic('img/m/photography-020.jpg', BY_NAME['photography-020']['alt'], lazy=False)}<figcaption>Photographed by Marike de Groot</figcaption></figure>
      </div>
    </section>

    <section class="plates sec" aria-labelledby="plates-h">
      <div class="wrap">
        <div class="plates-head" data-reveal>
          {sec_head('02', 'The photographs')}
          <h2 id="plates-h" class="display-2 xl">Sixty-two {S('plates')}</h2>
          <p>Portraits, branding, milestones and editorial photography. Select any photograph to view it full size.</p>
        </div>
        <ul class="masonry" data-lb-group>{grid}
        </ul>
      </div>
    </section>
{cta_band(kicker='Book a shoot', title='Photographs, make-up <em>&amp;</em> hair in one booking', text='For something personal or for your brand. Reach out for a chat and we can make it happen.')}
  </main>
''' + footer()


def page_contact():
    return head('contact') + header('contact') + f'''
  <main id="main">{page_hero('', 'Contact', f'Contact {S("Us")}', 'Enquire or book a makeup artist and hair stylist in Brisbane. Tell us your date and where you will be getting ready, and we will come back to you.')}

    <section class="contact sec-b">
      <div class="wrap contact-grid">
        <div class="contact-side" data-reveal>
          {sec_head('01', 'Direct')}
          <h2 class="display-3">Call or email</h2>
          <dl class="contact-list">
            <div><dt>Phone</dt><dd><a href="{TEL_HREF}">{TEL}</a></dd></div>
            <div><dt>Email</dt><dd><a class="brk" href="mailto:{EMAIL}">info@<wbr>mdgmakeuphairbrisbane<wbr>.com.au</a></dd></div>
            <div><dt>Service area</dt><dd>Greater Brisbane &amp; surrounds: we travel to you</dd></div>
            <div><dt>Instagram</dt><dd><a class="brk" href="{INSTA}" target="_blank" rel="noopener">@mdg_makeup_hair</a></dd></div>
          </dl>
          <p class="contact-quick"><a class="btn btn-ghost" href="{ENQUIRE_MAILTO}">Email a booking enquiry</a></p>
          <figure class="contact-fig">{pic(A + 'img/banner-kit.jpg', 'Makeup palettes and products from the MDG professional kit')}<figcaption>The kit <span aria-hidden="true">&middot;</span> it travels with us</figcaption></figure>
        </div>
        <div class="contact-main" data-reveal>
          {sec_head('02', 'Enquiry form')}
          <h2 id="contact-h" class="display-3">Send us a message</h2>
          <p>Useful to include: your event date, the suburb or venue, and how many people need makeup, hair or both. For prices, see the <a href="our-pricing">price list</a>.</p>
          {form('c', 'MDG Makeup &amp; Hair | Booking Enquiry', heading_id='contact-h')}
        </div>
      </div>
    </section>
{insta_block('03')}
  </main>
''' + footer()


PAGES = {'index': page_index, 'about-us': page_about, 'our-services': page_services, 'our-pricing': page_pricing,
         'make-up-hair': page_portfolio, 'photography': page_photography, 'contact': page_contact}

if __name__ == '__main__':
    for name, fn in PAGES.items():
        html = fn()
        with open(os.path.join(ROOT, name + '.html'), 'w', encoding='utf-8') as f:
            f.write(html)
        print(f'{name}.html  {len(html) // 1024} KB')
