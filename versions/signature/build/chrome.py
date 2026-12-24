"""Signature version: page shell (head, announcement bar, header with mega-menu, footer, JSON-LD)."""
import json
from lib import *

META = {
 'index': ('Mobile Bridal Makeup & Hair Brisbane | MDG Makeup & Hair', "Mobile makeup and hair team led by Marike de Groot, 26 years' experience. Bridal, formals, events and editorial across Greater Brisbane & surrounds.", 'Home'),
 'about-us': ('About Our Brisbane Makeup & Hair Team | MDG Makeup & Hair', 'Meet Marike de Groot and the MDG team: mobile makeup and hair artists for weddings, formals, events and editorial shoots across Greater Brisbane.', 'About'),
 'our-services': ('Bridal, Formal & Editorial Makeup and Hair | MDG Brisbane', 'Bridal makeup and hair, formals and events, editorial shoots, hairstyling with extensions, and photography. We come to you across Greater Brisbane.', 'Services'),
 'our-pricing': ('Bridal & Formal Makeup and Hair Prices | MDG Brisbane', '2027 prices: bride hair & makeup $395, bridal party $275 pp, formals from $170. Mobile across Greater Brisbane & surrounds, travel from $55.', 'Price List'),
 'make-up-hair': ('Makeup & Hair Portfolio | MDG Makeup & Hair Brisbane', 'Portfolio of bridal, formal, event and editorial makeup and hair by MDG Makeup & Hair, a mobile team serving Greater Brisbane & surrounds.', 'Our Work'),
 'photography': ('Portrait & Branding Photography Brisbane | MDG', 'Branding, content, milestone, formal and family photography by Marike de Groot, with makeup and hair as a one-stop shop across Greater Brisbane.', 'Photography'),
 'contact': ('Contact & Book | MDG Makeup & Hair, Greater Brisbane', 'Enquire or book MDG Makeup & Hair: call 0410 616 408 or email info@mdgmakeuphairbrisbane.com.au. Mobile across Greater Brisbane & surrounds.', 'Contact'),
 'bridal': ('Bridal Makeup & Hair Brisbane | The MDG Bridal Package', 'Mobile bridal makeup and hair in Brisbane: bride from $395, bridal party $275 pp, trials on weekdays. Luxury skin prep, lashes and touch-up kit.', 'The Bridal Package'),
 'formals-events': ('Formal & Event Makeup and Hair Brisbane | MDG', 'Formal, gala, corporate and special-occasion makeup and hair in Brisbane: makeup $170, hair from $170, both from $340. We come to you.', 'Formals & Events'),
 'privacy-policy': ('Privacy Policy | MDG Makeup & Hair', 'How MDG Makeup & Hair handles the personal details you share when you enquire or book.', 'Privacy Policy'),
}

def offer(name, price, desc=None, unit=None):
    o = {"@type": "Offer", "price": price, "priceCurrency": "AUD", "itemOffered": {"@type": "Service", "name": name}}
    if desc: o["description"] = desc
    return o

def business_full():
    return {
     "@type": ["BeautySalon", "HairSalon"], "@id": BIZ, "name": "MDG Makeup & Hair", "url": SITE,
     "description": "Mobile makeup and hair team in Brisbane led by Marike de Groot. Refined beauty. Personalised artistry.",
     "slogan": "Refined beauty. Personalised artistry.",
     "telephone": "+61 410 616 408", "email": EMAIL, "image": SITE + "assets/img/og-image.jpg", "logo": SITE + "assets/img/logo.png",
     "priceRange": "$$",
     "address": {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"},
     "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}, {"@type": "AdministrativeArea", "name": "Moreton Bay"}, {"@type": "AdministrativeArea", "name": "Logan"}, {"@type": "AdministrativeArea", "name": "Ipswich"}, {"@type": "AdministrativeArea", "name": "Redland City"}],
     "founder": {"@type": "Person", "name": "Marike de Groot", "jobTitle": "Head Make-up Artist and Hair Stylist"},
     "sameAs": [IG],
     "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Makeup and hair services", "itemListElement": [
        {"@type": "OfferCatalog", "name": "Bridal makeup & hair", "itemListElement": [
            offer("Bride hair & makeup", "395"), offer("Bridal party hair & makeup", "275", "Per person"), offer("Mother hair & makeup", "260"),
            offer("Bride makeup only", "200", "Must form part of a group booking"), offer("Bride hair only", "200", "Must form part of a group booking"),
            offer("Bridal hair & makeup trial", "300", "Held on weekdays; mobile trials available with travel added"), offer("Flower girl", "95")]},
        {"@type": "OfferCatalog", "name": "Formals & events", "itemListElement": [
            offer("Formal and event makeup", "170"), offer("Formal and event hairstyling", "170", "From $170"), offer("Formal and event hair & makeup", "340", "From $340")]},
        {"@type": "OfferCatalog", "name": "Editorial makeup & hair", "itemListElement": [{"@type": "Offer", "description": "Quoted individually", "itemOffered": {"@type": "Service", "name": "Editorial makeup & hair for fashion editorials, campaigns, modelling test shoots and branding shoots"}}]},
        {"@type": "OfferCatalog", "name": "Photography by Marike", "itemListElement": [{"@type": "Offer", "description": "Quoted individually", "itemOffered": {"@type": "Service", "name": "Branding, content, milestone birthday, formal, family, boudoir and small wedding photography"}}]},
        {"@type": "OfferCatalog", "name": "Travel", "itemListElement": [offer("Mobile travel", "55", "From $55, quoted by location; parking and tolls additional")]},
     ]},
    }

def ld(slug, extra):
    graph = []
    if slug == 'index':
        graph += [business_full(), {"@type": "WebSite", "@id": SITE + "#website", "name": "MDG Makeup & Hair", "url": SITE, "publisher": {"@id": BIZ}, "inLanguage": "en-AU"}]
    else:
        graph += [{"@type": ["BeautySalon", "HairSalon"], "@id": BIZ, "name": "MDG Makeup & Hair", "url": SITE, "telephone": "+61 410 616 408", "email": EMAIL,
                   "image": SITE + "assets/img/og-image.jpg", "priceRange": "$$",
                   "address": {"@type": "PostalAddress", "addressLocality": "Brisbane", "addressRegion": "QLD", "addressCountry": "AU"}},
                  {"@type": "BreadcrumbList", "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                      {"@type": "ListItem", "position": 2, "name": META[slug][2], "item": SITE + slug}]}]
    graph += extra or []
    return '<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(',', ':'))

NAV = [('make-up-hair', 'Our Work'), ('our-pricing', 'Price List'), ('about-us', 'About'), ('contact', 'Contact')]
MEGA_PAGES = {'bridal', 'formals-events', 'our-services', 'photography'}

def header(slug):
    cards = ''.join('''<li><a class="mega__card" href="%s"%s>%s<span class="mega__txt"><span class="mega__title">%s</span><span class="mega__line">%s</span><span class="mega__go">Learn more %s</span></span></a></li>''' % (
        w['href'], ' aria-current="page"' if w['href'] == slug else '', pic(w['img'], '', w=320), w['title'], w['short'], icon('arrow', 'mega__arr')) for w in WAYS)
    links = ''.join('<li><a class="nav__link" href="%s"%s>%s</a></li>' % (h, ' aria-current="page"' if h == slug else '', t) for h, t in NAV)
    return '''<a class="skip" href="#main">Skip to content</a>
<div class="announce"><a href="our-pricing"><span>2027 price list now available.</span> <strong>View prices %s</strong></a></div>
<header class="hdr" data-sticky-header>
  <div class="wrap hdr__in">
    <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home">%s</a>
    <button type="button" class="burger" aria-expanded="false" aria-controls="site-nav"><span class="vh">Menu</span><span class="burger__bars" aria-hidden="true"><i></i><i></i></span></button>
    <nav id="site-nav" class="nav" aria-label="Main">
      <ul class="nav__list">
        <li class="nav__mega%s">
          <button type="button" class="nav__link nav__megabtn" aria-expanded="false" aria-controls="mega">Ways to work with us%s</button>
          <div id="mega" class="mega">
            <ul class="mega__grid">%s</ul>
            <p class="mega__more"><a href="our-services"%s>See all services %s</a><a href="photography"%s>Photography by Marike %s</a></p>
          </div>
        </li>
        %s
        <li class="nav__cta"><a class="pill pill--sm" href="contact"><span>Check your date</span>%s</a></li>
      </ul>
      <p class="nav__foot"><a href="tel:+61410616408">0410 616 408</a><a href="%s" rel="noopener">@mdg_makeup_hair</a></p>
    </nav>
  </div>
</header>''' % (icon('arrow', 'announce__arr'), pic('img/logo.png', 'MDG Makeup & Hair', lazy=False, attrs='fetchpriority="low"').replace('fetchpriority="high" ', ''),
                ' is-current' if slug in MEGA_PAGES else '', icon('chev', 'nav__chev'), cards,
                ' aria-current="page"' if slug == 'our-services' else '', icon('arrow', 'mega__arr'),
                ' aria-current="page"' if slug == 'photography' else '', icon('arrow', 'mega__arr'),
                links, icon('arrow', 'pill__arr'), IG)

IG_STRIP = [0, 8, 22, 55, 91, 134]

def footer():
    strip = ''.join('<span class="igs__cell">%s</span>' % thumb(i, alt='') for i in IG_STRIP)
    return '''<footer class="ftr">
  <div class="igs" data-reveal="fade">
    <a class="igs__link" href="%s" rel="noopener" aria-label="Images from the MDG portfolio. Follow @mdg_makeup_hair on Instagram">
      <span class="igs__row">%s</span>
      <span class="igs__cap"><span>Images from the MDG portfolio</span><span class="igs__handle">%s @mdg_makeup_hair</span></span>
    </a>
  </div>
  <div class="ftr__mark" aria-hidden="true"><span class="ftr__mdg" data-parallax="-0.04">MDG</span><span class="ftr__script script">Makeup &amp; Hair</span></div>
  <div class="wrap ftr__cols">
    <div class="ftr__col ftr__intro"><p class="ftr__tag">Refined beauty. Personalised artistry.</p><p>A mobile makeup and hair team travelling across Greater Brisbane and surrounds.</p>%s</div>
    <nav class="ftr__col" aria-label="Quick links"><h2 class="ftr__h">Quick links</h2><ul><li><a href="./">Home</a></li><li><a href="make-up-hair">Our Work</a></li><li><a href="our-pricing">Price List</a></li><li><a href="about-us">About</a></li><li><a href="contact">Contact</a></li></ul></nav>
    <nav class="ftr__col" aria-label="Ways to work with us"><h2 class="ftr__h">Ways to work with us</h2><ul><li><a href="bridal">Bridal Package</a></li><li><a href="formals-events">Formals &amp; Events</a></li><li><a href="our-services#editorial">Editorial &amp; Photography</a></li><li><a href="photography">Photography</a></li><li><a href="our-services">All services</a></li></ul></nav>
    <div class="ftr__col"><h2 class="ftr__h">Get in touch</h2>
      <address class="ftr__nap"><strong>MDG Makeup &amp; Hair</strong><br>Greater Brisbane &amp; surrounds<br><a href="tel:+61410616408">0410 616 408</a><br><a class="ftr__mail" href="mailto:%s">%s</a><br><a href="%s" rel="noopener">Instagram @mdg_makeup_hair</a></address>
    </div>
  </div>
  <div class="wrap ftr__base"><p>&copy; 2025 Marike De Groot. All Rights Reserved.</p><p><a href="privacy-policy">Privacy Policy</a></p></div>
</footer>''' % (IG, strip, icon('insta', 'igs__ico'), pill('Check your date', 'contact', 'light'), EMAIL, EMAIL, IG)

def page(slug, body, extra_ld=None, body_cls=''):
    title, desc, _ = META[slug]
    canon = SITE + ('' if slug == 'index' else slug)
    return '''<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- DRAFT: remove this robots tag when the site goes live on the real domain -->
<meta name="robots" content="noindex, nofollow">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(canon)s">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MDG Makeup &amp; Hair">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(canon)s">
<meta property="og:image" content="%(site)sassets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%(title)s">
<meta name="twitter:description" content="%(desc)s">
<meta name="twitter:image" content="%(site)sassets/img/og-image.jpg">
<meta name="theme-color" content="#31353D">
<link rel="icon" href="../../assets/img/logo.png" type="image/png">
<link rel="preload" href="fonts/cormorant-garamond-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../../assets/fonts/jost-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../../assets/motion/motion.css">
<link rel="stylesheet" href="css/signature.css">
<script>document.documentElement.classList.add('js')</script>
%(ld)s
</head>
<body class="p-%(slug)s %(cls)s">
%(header)s
<main id="main">
%(body)s
</main>
%(footer)s
<script src="../../assets/motion/motion.js" defer></script>
<script src="js/signature.js" defer></script>
</body>
</html>
''' % dict(title=esc(title), desc=esc(desc), canon=canon, site=SITE, ld=ld(slug, extra_ld), slug=slug, cls=body_cls, header=header(slug), body=body, footer=footer())
