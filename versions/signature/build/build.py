#!/usr/bin/env python3
"""Signature version of the MDG Makeup & Hair site.
Generates the 10 static pages into the parent folder:  python3 build/build.py
(lib.py = data + components, chrome.py = head/header/footer/JSON-LD, this file = page bodies)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from chrome import page, BIZ

def sec(cls, inner, label=None, id=None):
    return '<section class="sec %s"%s%s>%s</section>' % (cls, ' id="%s"' % id if id else '', ' aria-labelledby="%s"' % label if label else '', inner)

def phero(eyebrow_t, h1, lede, media='', after='', cls=''):
    return '''<section class="phero %s">
  <div class="wrap phero__in">
    <div class="phero__txt">
      <p class="eyebrow" data-reveal="fade">%s</p>
      <h1 class="h-hero" data-reveal="up">%s</h1>
      <div class="phero__lede" data-reveal="up" data-reveal-delay="120">%s</div>
    </div>
    %s
  </div>
  %s
</section>''' % (cls, eyebrow_t, h1, lede, media, after)

def arch(inner, cls='', speed='0.04', reveal='zoom'):
    return '<div class="arch %s" data-reveal="%s"><div class="arch__in" data-parallax="%s">%s</div></div>' % (cls, reveal, speed, inner)

def duo(a, b, cls=''):
    return '<div class="duo %s"><div class="duo__a" data-reveal="up"><div data-parallax="0.04">%s</div></div><div class="duo__b" data-reveal="up" data-reveal-delay="150"><div data-parallax="-0.04">%s</div></div></div>' % (cls, a, b)

def steps(items, numbered=True):
    out = []
    for n, (ic, title, text, more) in enumerate(items, 1):
        det = ''
        if more:
            det = accordion([(m[0], m[1]) for m in more], 'acc--step')
        out.append('<li class="step" data-reveal="up"><div class="step__ico">%s</div><div class="step__body"><p class="step__n">Step %d</p><h3 class="step__h">%s</h3><p>%s</p>%s</div></li>' % (icon(ic, 'ico ico--lg'), n, title, text, det))
    return '<ol class="steps">%s</ol>' % ''.join(out)

# =====================================================================  HOME
def home():
    logos = ['nars', 'paul-mitchell', 'make-up-for-ever', 'makeup-by-mario', 'mac', 'kyk-hair', 'loreal', 'hourglass', 'dior', 'charlotte-tilbury', 'dyson', 'chanel']
    names = ['NARS', 'Paul Mitchell', 'Make Up For Ever', 'Makeup by Mario', 'MAC', 'KYK Hair', "L'Oréal", 'Hourglass', 'Dior', 'Charlotte Tilbury', 'Dyson', 'Chanel']
    def row(idx, direction):
        return '<div class="mq logos__row" data-marquee data-speed="34" data-direction="%s"><div class="mq__track"><div class="mq__group">%s</div></div></div>' % (
            direction, ''.join('<span class="logos__item">%s</span>' % pic('img/brand-%s.png' % logos[i], names[i]) for i in idx))
    b = []
    b.append('''<section class="hero">
  <div class="wrap hero__in">
    <div class="hero__txt">
      <p class="eyebrow" data-reveal="fade">Bridal &middot; Formals &middot; Events &middot; Editorial</p>
      <h1 class="hero__h" data-reveal="up"><span class="hero__l">Mobile bridal</span> <span class="hero__l hero__l--script">%s &amp; hair</span> <span class="hero__l">in Brisbane</span></h1>
      <div class="hero__row" data-reveal="up" data-reveal-delay="200">
        <p class="lede">Refined beauty. Personalised artistry. A mobile makeup and hair team led by Marike de Groot, and we come to you.</p>
        %s
      </div>
    </div>
    <div class="hero__media">
      %s
      %s
    </div>
  </div>
</section>''' % (S('makeup'), pill('Check your date', 'contact'),
                 arch(pic('img/service-bridal.jpg', 'Bride beneath a soft tulle veil with glowing bridal makeup and a lace gown', w=900, lazy=False), 'hero__a', '0.04', 'fade'),
                 arch(gp(83, 520, lazy=False).replace('fetchpriority="high" ', ''), 'hero__b', '-0.04', 'fade')))
    b.append(sec('statement', '''<div class="wrap">
    %s
    <h2 id="st-h" class="h-xl statement__h" data-reveal="up">Refined beauty and personalised <span class="nw">%s:</span> skin that looks and feels like skin, makeup that lasts, and a calm, friendly team that comes to %s</h2>
    <div data-reveal="up" data-reveal-delay="150">%s</div>
  </div>''' % (eyebrow('What we&rsquo;re all about'), S('artistry'), S('you.'), pill('Enquire about a consultation', 'contact')), 'st-h'))
    b.append(sec('sec--stone kit', '''<div class="wrap"><h2 id="kit-h" class="h-xl" data-reveal="up">In our %s</h2><p class="lede kit__lede" data-reveal="up">A carefully chosen luxury kit, so every look feels comfortable and lasts.</p></div>
  <div class="logos" data-reveal="fade">%s%s</div>
  <div class="wrap">%s
    <div class="ifyou">
      <div class="ifyou__txt">
        <h2 class="h-xl" data-reveal="up">Perfect for you if %s</h2>
        %s
      </div>
      %s
    </div>
  </div>''' % (S('kit'), row(range(0, 6), 'left'), row(range(6, 12), 'right'), divider(), S('you&rsquo;re:'),
               iconboxes([('ring', 'A bride who wants makeup that looks like skin and lasts all day and night'),
                          ('party', 'A bridal party getting ready together'),
                          ('sparkle', 'Heading to a formal, gala or corporate event'),
                          ('camera', 'Planning an editorial, campaign or branding shoot')], 'iboxes--2'),
               duo(gp(59, 760), gp(79, 620))), 'kit-h'))
    b.append(sec('notjust', '''<div class="wrap notjust__in">
    <h2 id="nj-h" class="h-xl" data-reveal="up">%s isn&rsquo;t just another booking in your day.</h2>
    <div class="notjust__cols">
      <p data-reveal="up">Beautiful hair and makeup starts with understanding the person in the chair: your style, your features, how you want to feel. We bring professional kits, an experienced eye and a calm presence to your preparations, so you can settle in and enjoy getting ready.</p>
      <p data-reveal="up" data-reveal-delay="120">With 26 years in the industry, Marike has built MDG through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting her with their biggest occasions. That trust still means everything.</p>
    </div>
    <div data-reveal="up">%s</div>
  </div>''' % (S('MDG'), pill('See our work', 'make-up-hair')), 'nj-h'))
    b.append(sec('sec--blush numbers', '<div class="wrap">%s<h2 id="num-h" class="h-lg numbers__h" data-reveal="up">And every look is still %s</h2></div>' % (counters(), S('personal.')), 'num-h'))
    b.append(sec('founder', '''<div class="wrap split">
    <div class="split__media">%s</div>
    <div class="split__txt">
      %s
      <h2 id="fo-h" class="h-xl" data-reveal="up">I&rsquo;m <span class="nowrap">%s,</span> founder and head make-up artist and hair stylist.</h2>
      <p data-reveal="up">With 26 years in makeup and hair, working in South Africa, Melbourne, and now Brisbane, I bring an editorial eye and a calm, personal approach to every booking.</p>
      <p data-reveal="up">Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we&rsquo;re getting one client ready or looking after a whole bridal party.</p>
      <div data-reveal="up">%s</div>
    </div>
  </div>''' % (arch(pic('img/team-marike.jpg', 'Marike, head make-up artist and hair stylist, holding a makeup palette with a client behind her'), 'founder__img'),
               eyebrow('Founder &amp; head artist'), S('Marike'), pill('Meet Marike &amp; the team', 'about-us')), 'fo-h'))
    b.append(ways_band())
    b.append(testimonials())
    stack = ''.join('<div class="stack__card stack__card--%d">%s</div>' % (n, pic('img/pricing-%s.jpg' % f, a, w=640)) for n, (f, a) in enumerate([
        ('travel-booking', ''), ('formals-events', ''), ('bridal', 'The MDG 2027 bridal price list card')], 1))
    b.append(sec('sec--stone magnet', '''<div class="wrap magnet__in">
    <div class="magnet__txt">
      %s
      <h2 id="mg-h" class="h-xl" data-reveal="up">The 2027 %s list</h2>
      <p class="lede" data-reveal="up">Bridal, formals and events, travel and booking details: every price in one place, with nothing hidden.</p>
      <div class="btnrow" data-reveal="up">%s<a class="pill pill--ghost" href="mdg-price-list-2027.pdf" download><span>Download the price list (PDF)</span>%s</a></div>
    </div>
    <div class="stack" data-reveal="zoom"><div class="stack__in" data-parallax="0.04">%s</div></div>
  </div>''' % (eyebrow('Brisbane &amp; beyond'), S('price'), pill('View prices', 'our-pricing'), icon('doc', 'pill__arr'), stack), 'mg-h'))
    b.append(cta_band('Planning your %s morning?' % S('wedding'), 'Makeup and hair that suits your features and style, lasts all day and night, and comes to you.',
                      'Take me to the Bridal Package', 'bridal', gp(48, 760)))
    return page('index', '\n'.join(b))

# =====================================================================  ABOUT
TEAM = [
 ('Marike', 'Head Make-up Artist and Hair Stylist', 'img/team-marike.jpg', 'Marike holding a makeup palette with a client seated behind her',
  ['With 26 years in makeup and hair, working in South Africa, Melbourne, and now Brisbane, Marike brings an editorial eye and calm, personal approach to every booking.',
   'Her signature is soft glam, beautiful skin, and hair that feels effortless, with each look tailored to the woman wearing it.',
   'From bridal mornings to events and shoots, she still loves seeing a beautiful vision come together.']),
 ('Alyssa', 'Senior Make-up &amp; Hair', 'img/team-alyssa.jpg', "Alyssa applying makeup to a client seated in a director's chair, in black and white",
  ['Alyssa has worked alongside her mum, Marike, since she was 16, developing a keen eye for colour matching, detail and beautiful skin, while keeping up with all the trends.',
   'Now taking on a growing role within MDG, she brings a fresh perspective and an easygoing presence to bridal and event bookings. Her relaxed, fun nature helps clients feel at ease and enjoy their time in the chair.']),
 ('Darlene', 'Makeup &amp; Hair Assistant', 'img/team-darlene.jpg', 'Darlene smiling, with long dark hair, in black and white',
  ['Originally from Melbourne, Darlene is the newest addition to MDG. A talented artist with a love of drawing, she brings an eye for detail and beautiful blending to her makeup work.',
   'Having already assisted Marike &amp; Alyssa on several weddings, she&rsquo;s eager to keep learning and develop her skills.']),
 ('Emma', 'Makeup &amp; Hair Assistant', 'img/team-emma.jpg', 'Emma applying makeup to a bride seated by a window, in black and white',
  ['Originally from New Zealand, Emma loves makeup and experimenting on different looks.',
   'She&rsquo;s worked alongside Marike on weddings, from 3am wake-up calls to perfecting the final touches.',
   'Her gentle manner brings a reassuring presence to the chair, helping clients feel comfortable and cared for.']),
]
def about():
    b = []
    b.append(phero('Nice to meet you', 'Our MDG %s' % S('Story'),
        '<p class="lede">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p>',
        after='<div aria-hidden="true">%s</div>' % ticker('I&rsquo;m %s' % S('Marike'), 'ticker--soft', 60), cls='phero--center'))
    b.append(sec('story', '''<div class="wrap story__grid">
    <div class="story__col">
      <div class="chapter" data-reveal="up"><p class="chapter__n">01</p><h2 id="story-h" class="h-md">Where it started</h2><p>I&rsquo;m Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, working in South Africa, Melbourne, and now Brisbane, I&rsquo;ve built my career through a love for the craft.</p></div>
      <div class="story__img story__img--a" data-reveal="up"><div data-parallax="0.04">%s</div></div>
      <div class="chapter" data-reveal="up"><p class="chapter__n">03</p><h2 class="h-md">The team today</h2><p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots. Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we&rsquo;re getting one client ready, or looking after a whole bridal party.</p></div>
    </div>
    <div class="story__col story__col--b">
      <div class="chapter" data-reveal="up"><p class="chapter__n">02</p><h2 class="h-md">Built on trust</h2><p>My career has grown through personal connections and word of mouth recommendations. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p></div>
      <div class="story__img story__img--b" data-reveal="up"><div data-parallax="-0.04">%s</div></div>
      <div class="chapter" data-reveal="up"><p class="chapter__n">04</p><h2 class="h-md">Our signature</h2><p>Our signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p></div>
    </div>
  </div>''' % (pic('img/about-story.jpg', "Marike styling a bride's hair behind the scenes on a shoot", w=900), gp(120, 900)), 'story-h'))
    b.append(sec('sec--dark pull', '''<div class="wrap wrap--narrow">%s
    <blockquote class="pull__q" data-reveal="up"><p>&ldquo;Long before there were %s, there were clients trusting me with their biggest occasions.&rdquo;</p><footer>Marike de Groot, founder</footer></blockquote>
    <div data-reveal="up">%s</div></div>''' % (divider(), S('followers'), pill('See our work', 'make-up-hair', 'light'))))
    b.append(sec('numbers', '<div class="wrap"><h2 id="num-h" class="vh">MDG in numbers</h2>%s</div>' % counters(), 'num-h'))
    b.append(sec('sec--stone matters', '''<div class="wrap matters__in">
    <div class="matters__txt">
      %s
      <h2 id="mat-h" class="h-xl" data-reveal="up">What %s to us</h2>
      <p class="lede" data-reveal="up">That you can settle into the chair and enjoy getting ready.</p>
      <p data-reveal="up">We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p>
      <p data-reveal="up">Book us for hair, makeup or both. We&rsquo;ll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready.</p>
    </div>
    <div class="collage">
      <div class="collage__i collage__i--1" data-reveal="up"><div data-parallax="0.04">%s</div></div>
      <div class="collage__i collage__i--2" data-reveal="up"><div data-parallax="-0.04">%s</div></div>
      <div class="collage__i collage__i--3" data-reveal="up"><div data-parallax="0.04">%s</div></div>
    </div>
  </div>''' % (eyebrow('In our own words'), S('matters'), gp(128, 760), gp(5, 620), gp(18, 620)), 'mat-h'))
    b.append(sec('allabout', '''<div class="wrap">
    <h2 id="aa-h" class="h-xl center" data-reveal="up">We&rsquo;re all %s</h2>
    %s
    <div class="center" data-reveal="up">%s</div>
  </div>''' % (S('about&hellip;'), iconboxes([('leaf', 'Skin that looks and feels like skin'), ('clock', 'Makeup that lasts'), ('heart', 'A calm, friendly presence'),
                                             ('brush', 'Looks personalised to you'), ('kit', 'A carefully chosen luxury kit'), ('car', 'We come to you')], 'iboxes--3'),
               pill('Check your date', 'contact')), 'aa-h'))
    team = ''.join('''<article class="member" data-reveal="up">
      <div class="member__img">%s</div>
      <div class="member__txt"><h3 class="member__name">%s</h3><p class="member__role">%s</p>%s</div>
    </article>''' % (pic(img, alt, w=700), name, role, ''.join('<p>%s</p>' % p for p in bio)) for name, role, img, alt, bio in TEAM)
    b.append(sec('sec--stone team', '''<div class="wrap">
    %s
    <h2 id="team-h" class="h-xl" data-reveal="up">Meet the %s</h2>
    <p class="lede" data-reveal="up">Your dedicated MDG make-up &amp; hair styling team. We travel to your location for convenience.</p>
    <div class="team__grid">%s</div>
  </div>''' % (eyebrow('The artists'), S('team'), team), 'team-h', 'team'))
    b.append(ways_band())
    b.append(sec('follow', '''<div class="wrap center">
    <h2 id="fl-h" class="h-lg" data-reveal="up">See what we&rsquo;re %s on</h2>
    <p class="lede" data-reveal="up">Recent bridal mornings, formals and shoots, as they happen.</p>
    <div data-reveal="up"><a class="pill" href="%s" rel="noopener"><span>Follow on Instagram</span>%s</a></div>
  </div>''' % (S('working'), IG, icon('insta', 'pill__arr')), 'fl-h'))
    people = [{"@type": "Person", "name": "Marike de Groot", "jobTitle": "Head Make-up Artist and Hair Stylist", "worksFor": {"@id": BIZ}},
              {"@type": "Person", "name": "Alyssa", "jobTitle": "Senior Make-up & Hair", "worksFor": {"@id": BIZ}},
              {"@type": "Person", "name": "Darlene", "jobTitle": "Makeup & Hair Assistant", "worksFor": {"@id": BIZ}},
              {"@type": "Person", "name": "Emma", "jobTitle": "Makeup & Hair Assistant", "worksFor": {"@id": BIZ}}]
    return page('about-us', '\n'.join(b), people)

# =====================================================================  BRIDAL
def service_ld(name, desc, url, offers):
    return {"@type": "Service", "name": name, "description": desc, "url": SITE + url, "provider": {"@id": BIZ}, "areaServed": [{"@type": "AdministrativeArea", "name": "Greater Brisbane"}, {"@type": "City", "name": "Brisbane"}, {"@type": "AdministrativeArea", "name": "Moreton Bay"}, {"@type": "AdministrativeArea", "name": "Logan"}, {"@type": "AdministrativeArea", "name": "Ipswich"}, {"@type": "AdministrativeArea", "name": "Redland City"}],
            "offers": [{"@type": "Offer", "name": n, "price": p, "priceCurrency": "AUD"} for n, p in offers]}

def tabs(groups):
    btns = ''.join('<button type="button" role="tab" id="tab-%d" aria-controls="panel-%d" aria-selected="%s"%s>%s</button>' % (i, i, 'true' if i == 0 else 'false', '' if i == 0 else ' tabindex="-1"', g[0]) for i, g in enumerate(groups))
    panels = ''.join('<div role="tabpanel" id="panel-%d" aria-labelledby="tab-%d" class="tabs__panel" tabindex="0"%s>%s</div>' % (i, i, '' if i == 0 else ' data-tab-hidden', checklist(g[1], 'checks--lg')) for i, g in enumerate(groups))
    return '<div class="tabs" data-tabs><div class="tabs__list" role="tablist" aria-label="Who is getting ready">%s</div>%s</div>' % (btns, panels)

def bridal():
    b = []
    b.append(phero('Wedding-day makeup &amp; hair', 'The Bridal Package <span class="h-hero__by">%s</span>' % S('by MDG'),
        '<p class="lede">Mobile bridal makeup and hair in Brisbane for brides, bridal parties and mothers, from a team that comes to you.</p>',
        after='<div aria-hidden="true">%s</div>' % ticker('The Bridal %s' % S('Package'), 'ticker--soft', 60), cls='phero--center'))
    b.append(sec('picture', '''<div class="wrap picture__in">
    <div class="picture__txt">
      %s
      <h2 id="pic-h" class="h-xl" data-reveal="up">Picture your wedding %s&hellip;</h2>
      <p class="lede" data-reveal="up">You&rsquo;re in the chair, coffee in hand, with the people you love around you and nowhere else to be.</p>
      %s
      <p data-reveal="up">That is the morning we plan for. Thoughtfully prepared skin that looks and feels like skin, makeup that is beautifully applied to last all day and night, and hair styled to suit your features and your style. We bring the kit, an experienced eye and a calm, friendly presence, so you can relax and enjoy getting ready.</p>
      <div data-reveal="up">%s</div>
    </div>
    %s
  </div>''' % (eyebrow('For the bride'), S('morning'), divider(), pill('Check your date', 'contact'), duo(gp(13, 760), gp(126, 620))), 'pic-h'))
    pillars = [('eye', 'Skin &amp; makeup', ['Luxury skin prep', 'Premium lashes', 'Body glow']),
               ('comb', 'Hair', ['Hair padding', 'Veil &amp; clip-in placement', 'Extensions, padding and fine-hair specialists']),
               ('car', 'On the day', ['We come to you', 'A touch-up kit', 'A calm, friendly presence'])]
    b.append(sec('sec--dark answer', '''<div class="wrap">
    <p class="eyebrow center" data-reveal="fade">The answer?</p>
    <h2 id="ans-h" class="h-xl center" data-reveal="up">One team for skin, makeup %s hair.</h2>
    <div class="pillars" data-reveal-stagger="0.14">%s</div>
    <div class="center" data-reveal="up">%s</div>
  </div>''' % (S('and'), ''.join('<div class="pillar" data-reveal="up">%s<h3 class="pillar__h">%s</h3><ul>%s</ul></div>' % (icon(i, 'ico ico--lg'), t, ''.join('<li>%s</li>' % x for x in l)) for i, t, l in pillars),
               pill('See bridal prices', '#prices', 'light')), 'ans-h'))
    res = [6, 14, 48, 55, 99, 138, 36, 78]
    b.append(sec('results', '''<div class="wrap">
    <div class="results__top">
      <div>%s<h2 id="res-h" class="h-xl" data-reveal="up">Real brides, real %s</h2></div>
      <div class="results__side"><p data-reveal="up">Bridal and bridal party looks from our portfolio, each one personalised to the woman wearing it.</p><div data-reveal="up">%s</div></div>
    </div>
    <ul class="mosaic" data-reveal-stagger="0.06">%s</ul>
  </div>''' % (eyebrow('From the portfolio'), S('mornings'), pill('See the bridal portfolio', 'make-up-hair#bridal'),
               ''.join('<li data-reveal="zoom">%s</li>' % thumb(i) for i in res)), 'res-h'))
    b.append(testimonials(cls='sec--stone'))
    b.append(sec('loveus', '''<div class="wrap wrap--narrow">
    <h2 id="lu-h" class="h-xl center" data-reveal="up">You&rsquo;ll %s us if&hellip;</h2>
    <div data-reveal="up">%s</div>
    <div class="center" data-reveal="up">%s</div>
  </div>''' % (S('love'), tabs([
        ('You&rsquo;re the bride', ['You want skin that still looks and feels like skin', 'You want makeup and hair that last all day and night',
                                     'You would rather get ready where you are than travel to a salon', 'You want a look personalised to your features and your style',
                                     'You&rsquo;re wearing a veil, clip-ins or extensions and want them placed properly', 'You like a calm, friendly morning']),
        ('You&rsquo;re in the bridal party', ['You&rsquo;re getting ready together and want everyone looked after', 'You want a team that understands different skin textures, ages and hair types',
                                               'You have fine hair, or want padding or clip-in extensions', 'You&rsquo;re the mother of the bride or groom and want to feel like yourself, polished',
                                               'You want a touch-up kit in your bag for later'])]), pill('Check your date', 'contact')), 'lu-h'))
    b.append(sec('sec--stone process', '''<div class="wrap process__in">
    <div class="process__head">%s<h2 id="pr-h" class="h-xl" data-reveal="up">From enquiry to %s</h2><p class="lede" data-reveal="up">Five simple steps. Open each one for the details.</p><div data-reveal="up">%s</div></div>
    %s
  </div>''' % (eyebrow('How it works'), S('aisle'), pill('Start with step one', 'contact'), steps([
        ('mail', 'Enquire', 'Tell us your date, your location and who needs hair and makeup.',
         [('What to include', '<p>Your wedding date, where you&rsquo;ll be getting ready, and how many people need hair, makeup or both: bride, bridal party, mothers and flower girls.</p>'),
          ('Travel', '<p>We are a mobile team travelling across Greater Brisbane and surrounds. Travel starts from $55 and is quoted by location; parking and tolls are additional.</p>')]),
        ('brush', 'Trial', 'A bridal hair &amp; makeup trial is $300, held on weekdays.',
         [('Can the trial come to me?', '<p>Mobile trials are available with travel added.</p>')]),
        ('calendar', 'Secure your date', 'A 50% deposit secures your booking.',
         [('Minimum booking', '<p>Hair-only and makeup-only wedding-day services must form part of a group booking. Single-service bookings aren&rsquo;t available.</p>')]),
        ('card', 'Final details', 'The wedding balance is due one week prior.',
         [('Early starts &amp; public holidays', '<p>Starts before 6:00 am are +$100 per artist. Public holidays are +15%.</p>')]),
        ('ring', 'Your wedding morning', 'We come to you, with a touch-up kit to keep for later.',
         [('What the bridal appointment includes', '<p>Luxury skin prep, premium lashes, hair padding, veil &amp; clip-in placement, body glow and a touch-up kit.</p>')]),
    ])), 'pr-h', 'process'))
    b.append(sec('expect', '''<div class="wrap split split--rev">
    <div class="split__media">%s</div>
    <div class="split__txt">
      %s
      <h2 id="ex-h" class="h-xl" data-reveal="up">How your morning %s out</h2>
      <p data-reveal="up">We arrive with a carefully chosen luxury kit and set up where you&rsquo;re getting ready. The bridal appointment includes:</p>
      %s
    </div>
  </div>''' % (arch(gp(51, 760), 'expect__img'), eyebrow('What to expect'), S('plays'), checklist(BRIDAL_INCL, 'checks--2')), 'ex-h'))
    b.append(sec('sec--blush walk', '''<div class="wrap split">
    <div class="split__txt">
      <h2 id="wa-h" class="h-xl" data-reveal="up">You&rsquo;ll walk %s with:</h2>
      %s
    </div>
    <div class="split__media">%s</div>
  </div>''' % (S('away'), checklist(['Skin that looks and feels like skin, prepared with luxury skin prep', 'Makeup that lasts all day and night, finished with premium lashes',
                                      'Beautifully styled hair, with padding where it&rsquo;s needed', 'Your veil and clip-ins placed and secure', 'Body glow', 'A touch-up kit for later'], 'checks--lg'),
               arch(gp(16, 760), 'walk__img')), 'wa-h'))
    em = T('Emily')
    b.append(sec('feature', '''<div class="wrap feature__in">
    <div class="feature__img" data-reveal="zoom"><div data-parallax="0.04">%s</div></div>
    <figure class="feature__q">
      %s
      <blockquote data-reveal="up"><p class="h-lg">&ldquo;%s&rdquo;</p></blockquote>
      <figcaption data-reveal="up">Emily &middot; Bride</figcaption>
    </figure>
  </div>''' % (pic(em['img'], 'Emily with her bridesmaid on her wedding day', w=700), eyebrow('In a bride&rsquo;s words'), esc(em['q']))))
    b.append(sec('sec--stone prices', '''<div class="wrap prices__in">
    <div class="prices__head">%s<h2 id="prices-h" class="h-xl" data-reveal="up">Bridal %s</h2><p class="lede" data-reveal="up">Hair &amp; makeup for your wedding day. 2027 price list, Brisbane &amp; beyond.</p>
      <p data-reveal="up">Trials are held on weekdays. Mobile trials are available with travel added.</p>
      <div data-reveal="up">%s</div></div>
    <div class="prices__tables">%s%s</div>
  </div>''' % (eyebrow('Bridal makeup &amp; hair prices'), S('prices'), pill('See the full price list', 'our-pricing', 'ghost'),
               price_table('Wedding day', BRIDAL_ROWS, MIN_NOTE),
               price_table('Bridal extras &amp; travel', BRIDAL_EXTRA_ROWS + [('Mobile travel <small>Quoted by location; parking and tolls additional</small>', 'from $55')])), 'prices-h', 'prices'))
    idx = [0, 1, 2, 3, 4, 5, 6]
    b.append(faq_section(idx, 'Bridal questions, answered'))
    b.append(cta_band('Your date, your %s way.' % S('morning,'), 'Tell us your date, your location and who needs hair and makeup, and we&rsquo;ll take it from there.', 'Check your date', 'contact', gp(75, 760), 'sec--dark'))
    ld = [service_ld('Bridal makeup and hair', 'Mobile wedding-day makeup and hair for brides, bridal parties and mothers in Brisbane. Includes luxury skin prep, premium lashes, hair padding, veil and clip-in placement, body glow and a touch-up kit.', 'bridal',
                     [('Bride hair & makeup', '395'), ('Bridal party hair & makeup (per person)', '275'), ('Mother hair & makeup', '260'), ('Bridal hair & makeup trial', '300')]), faq_ld(idx)]
    return page('bridal', '\n'.join(b), ld)

# =====================================================================  FORMALS & EVENTS
def formals():
    b = []
    b.append(phero('Semi-formals, formals &amp; special occasions', 'Formals %s Events' % S('&amp;'),
        '''<p class="lede">Polished, long-lasting makeup and hair, tailored to you.</p>
<p>For formals and semi-formals, galas, end-of-year functions and conferences, through to glam bars, birthdays and special occasions.</p>
<p>We are a mobile team, so your formal makeup and hair in Brisbane happens wherever you&rsquo;re getting ready.</p>''',
        media='<div class="phero__media">%s%s</div>' % (arch(pic('img/service-events.jpg', 'Formal makeup with winged liner, soft blush and a red lip, with long dark hair', w=760, lazy=False), 'phero__a', '0.04', 'fade'),
                                                       arch(gp(49, 520), 'phero__b', '-0.04', 'fade')),
        after='<div aria-hidden="true">%s</div>' % ticker('Formals %s Events' % S('&amp;'), 'ticker--soft', 60)))
    b.append(sec('sec--stone process', '''<div class="wrap process__in">
    <div class="process__head">%s<h2 id="pr-h" class="h-xl" data-reveal="up">Five steps to %s ready</h2><p class="lede" data-reveal="up">Simple from the first message to the final touch.</p><div data-reveal="up">%s</div></div>
    %s
  </div>''' % (eyebrow('How it works'), S('event'), pill('Let&rsquo;s get started', 'contact'), steps([
        ('mail', 'Enquire', 'Send us your event date, your location and whether you&rsquo;d like makeup, hairstyling or both.', None),
        ('heart', 'Choose your look', 'From understated polish to something more striking, every look is personalised to suit you, your features and the occasion.', None),
        ('car', 'We come to you', 'We travel to your location. Mobile travel is from $55, quoted by location, with parking and tolls additional.', None),
        ('eye', 'Skin prep, makeup &amp; lashes', 'Luxury skin prep, long-wearing makeup and custom lashes.', None),
        ('comb', 'Hair &amp; finishing touches', 'Personalised styling, face-framing trimming if needed, and a touch-up kit to take with you.', None),
    ])), 'pr-h'))
    b.append(sec('expect', '''<div class="wrap split split--rev">
    <div class="split__media">%s</div>
    <div class="split__txt">
      %s
      <h2 id="ex-h" class="h-xl" data-reveal="up">Polished, and made to %s</h2>
      <p data-reveal="up">We create beautiful makeup and hair that suits your features, your style and the occasion: skin that looks and feels like skin, with elevated makeup and hair. Your appointment includes:</p>
      %s
      <p data-reveal="up">For hair, we style long and shorter lengths and specialise in extensions, padding and fine hair.</p>
    </div>
  </div>''' % (arch(gp(90, 760), 'expect__img'), eyebrow('What to expect'), S('last'),
               checklist(['Luxury skin prep', 'Long-wearing makeup', 'Custom lashes', 'Personalised styling', 'Face-framing trimming if needed', 'A touch-up kit'], 'checks--2')), 'ex-h'))
    b.append(sec('sec--dark ourwork', '''<div class="wrap center">
    <h2 id="ow-h" class="h-xl" data-reveal="up">Our %s</h2>
    <p class="lede" data-reveal="up">Browse the portfolio by the kind of look you have in mind.</p>
    <div class="btnrow btnrow--center" data-reveal="up">%s%s%s</div>
    <ul class="mosaic mosaic--6" data-reveal-stagger="0.06">%s</ul>
  </div>''' % (S('work'), pill('Formals &amp; events', 'make-up-hair#formals-events', 'light'), pill('Editorial', 'make-up-hair#editorial', 'light'), pill('Hair', 'make-up-hair#hair', 'light'),
               ''.join('<li data-reveal="zoom">%s</li>' % thumb(i) for i in [73, 31, 85, 39, 107, 25])), 'ow-h'))
    def bigq(t, rev=''):
        return '''<figure class="bigq %s">
      <div class="bigq__img" data-reveal="zoom">%s</div>
      <div class="bigq__txt"><h3 class="h-lg" data-reveal="up">%s</h3><blockquote data-reveal="up"><p>&ldquo;%s&rdquo;</p></blockquote><figcaption data-reveal="up">%s</figcaption></div>
    </figure>''' % (rev, pic(t['img'], '%s, an MDG client' % t['name'], w=700), t['head'], esc(t['q']), t['name'])
    b.append(sec('says', '''<div class="wrap">
    <h2 id="sy-h" class="h-xl" data-reveal="up">What our clients %s</h2>
    %s
    %s%s
  </div>''' % (S('say&hellip;'), divider(), bigq(T('Jessica')), bigq(T('Sarah'), 'bigq--rev')), 'sy-h'))
    b.append(sec('sec--stone prices', '''<div class="wrap prices__in">
    <div class="prices__head">%s<h2 id="prices-h" class="h-xl" data-reveal="up">Formal &amp; event %s</h2><p class="lede" data-reveal="up">Semi-formals, formals &amp; special occasions. 2027 price list, Brisbane &amp; beyond.</p>
      <div data-reveal="up">%s</div></div>
    <div class="prices__tables">%s%s</div>
  </div>''' % (eyebrow('Formal makeup &amp; hair prices'), S('prices'), pill('See the full price list', 'our-pricing', 'ghost'),
               price_table('Formals &amp; events', FORMAL_ROWS), price_table('Travel &amp; timing', TRAVEL_ROWS[:3])), 'prices-h', 'prices'))
    idx = [0, 7, 6, 5]
    b.append(faq_section(idx, 'Formal &amp; event questions'))
    b.append(cta_band('Got an event %s up?' % S('coming'), 'Tell us the date and where you&rsquo;re getting ready, and we&rsquo;ll bring the rest.', 'Check your date', 'contact', gp(54, 760), 'sec--blush'))
    ld = [service_ld('Formal and event makeup and hair', 'Mobile makeup and hairstyling in Brisbane for formals, semi-formals, galas, end-of-year functions, conferences, glam bars, birthdays and special occasions.', 'formals-events',
                     [('Makeup', '170'), ('Hairstyling (from)', '170'), ('Hair & makeup (from)', '340')]), faq_ld(idx)]
    return page('formals-events', '\n'.join(b), ld)

# =====================================================================  PRICE LIST
def pricing():
    b = []
    b.append(phero('2027 &middot; Brisbane &amp; beyond', 'Our %s List' % S('Price'),
        '<p class="lede">Bridal makeup and hair prices, formal and event prices, travel and booking details, all in plain numbers.</p>',
        after='<div aria-hidden="true">%s</div>' % ticker('The 2027 %s list' % S('price'), 'ticker--soft', 60), cls='phero--center'))
    b.append(sec('ifyou2', '''<div class="wrap ifyou">
    <div class="ifyou__txt">
      <h2 id="if-h" class="h-xl" data-reveal="up">If %s</h2>
      %s
    </div>
    %s
  </div>''' % (S('you&rsquo;re&hellip;'), iconboxes([('ring', 'Planning a wedding and want to know what bridal hair and makeup costs in Brisbane'),
                                                     ('sparkle', 'Going to a formal or event and want a polished, long-lasting look'),
                                                     ('camera', 'Planning a shoot and need makeup, hair or photography')], 'iboxes--1'),
               duo(gp(101, 760), gp(73, 620))), 'if-h'))
    b.append(sec('sec--dark answer', '''<div class="wrap center">
    <p class="eyebrow" data-reveal="fade">The answer?</p>
    <h2 id="ans-h" class="h-xl" data-reveal="up">Clear prices, and a team that comes to %s</h2>
    <p class="lede" data-reveal="up">What you see here is the 2027 price list. Travel is quoted by location, and we&rsquo;ll confirm everything when you enquire.</p>
    <div data-reveal="up">%s</div>
  </div>''' % (S('you.'), pill('Check your date', 'contact', 'light')), 'ans-h'))
    b.append(sec('included', '''<div class="wrap included__in">
    <div><h2 id="inc-h" class="h-xl" data-reveal="up">What&rsquo;s %s</h2><p class="lede" data-reveal="up">The bridal appointment includes:</p>%s</div>
    <div class="headline" data-reveal-stagger="0.15">
      <div class="headline__card" data-reveal="up"><p class="headline__l">Bride &middot; hair &amp; makeup</p><p class="headline__p">$395</p><a class="tlink" href="bridal">The Bridal Package %s</a></div>
      <div class="headline__card" data-reveal="up"><p class="headline__l">Formal &middot; hair &amp; makeup</p><p class="headline__p"><small>from</small> $340</p><a class="tlink" href="formals-events">Formals &amp; Events %s</a></div>
    </div>
  </div>''' % (S('included?'), checklist(BRIDAL_INCL, 'checks--2'), icon('arrow', 'tlink__arr'), icon('arrow', 'tlink__arr')), 'inc-h'))
    b.append(testimonials(cls='sec--stone'))
    looks = [9, 17, 25, 31, 44, 59, 66, 85, 107, 116]
    b.append(sec('objection', '''<div class="wrap objection__in">
    <div class="objection__txt">
      <h2 id="ob-h" class="h-xl" data-reveal="up">&ldquo;Do you come to %s&rdquo;</h2>
      <p class="lede" data-reveal="up">%s</p>
    </div>
    <div class="objection__car" data-reveal="up">%s</div>
  </div>''' % (S('me?'), esc(FAQ[0][1]), carousel(['<div class="car__slide look">%s</div>' % thumb(i) for i in looks], 'Looks from the MDG portfolio', 'car--looks')), 'ob-h'))
    proc = [('mail', 'Enquire', 'Tell us your date, your location and who needs hair and makeup.'), ('brush', 'Trial', 'Bridal trial $300, on weekdays.'),
            ('calendar', 'Secure your date', 'A 50% deposit secures your booking.'), ('card', 'Balance', 'The wedding balance is due one week prior.'), ('sparkle', 'Your day', 'We come to you.')]
    b.append(sec('sec--blush booking', '''<div class="wrap">
    <h2 id="i5-h" class="h-xl center" data-reveal="up">How booking %s</h2>
    <ol class="icons5" data-reveal-stagger="0.1">%s</ol>
  </div>''' % (S('works'), ''.join('<li data-reveal="up">%s<h3>%s</h3><p>%s</p></li>' % (icon(i, 'ico ico--lg'), t, d) for i, t, d in proc)), 'i5-h'))
    recap = [(2, 'Enquire'), (18, 'Trial'), (127, 'Secure your date'), (16, 'Final details'), (14, 'Your day')]
    b.append(sec('recap', '''<div class="wrap">
    <p class="eyebrow center" data-reveal="fade">Let&rsquo;s recap</p>
    <h2 id="rc-h" class="h-xl center" data-reveal="up">Here&rsquo;s how it %s</h2>
    <ol class="recap__row" data-reveal-stagger="0.1">%s</ol>
    <div class="recap__incl">
      <h3 class="h-md" data-reveal="up">Every formal &amp; event appointment includes</h3>
      %s
    </div>
  </div>''' % (S('works&hellip;'), ''.join('<li data-reveal="up">%s<span><b>%02d</b> %s</span></li>' % (thumb(i), n, t) for n, (i, t) in enumerate(recap, 1)),
               checklist(['Luxury skin prep', 'Long-wearing makeup and custom lashes', 'Personalised styling', 'Face-framing trimming if needed', 'A touch-up kit'], 'checks--row')), 'rc-h'))
    extras = [('Extra-long / very thick bridal hair', '+$35', 'Bridal'), ('Bridal party clip-in placement', '+$35 <small>per person</small>', 'Bridal'), ('Flower girl', '$95', 'Bridal'),
              ('Extra-long / very thick hair', '+$30', 'Formals &amp; events'), ('Clip-in extension placement', '+$30', 'Formals &amp; events'),
              ('Early start before 6:00 am', '+$100 <small>per artist</small>', 'Timing'), ('Public holidays', '+15%', 'Timing')]
    b.append(sec('sec--stone extras', '''<div class="wrap">
    <h2 id="xt-h" class="h-xl" data-reveal="up">Let&rsquo;s talk %s</h2>
    <p class="lede" data-reveal="up">The add-ons, so there are no surprises.</p>
    <ul class="extras__grid" data-reveal-stagger="0.07">%s</ul>
  </div>''' % (S('extras:'), ''.join('<li class="extra" data-reveal="up"><p class="extra__k">%s</p><h3 class="extra__t">%s</h3><p class="extra__p">%s</p></li>' % (k, t, p) for t, p, k in extras)), 'xt-h'))
    b.append(sec('secure', '''<div class="wrap">
    <h2 id="sc-h" class="h-xl center" data-reveal="up">Securing your %s</h2>
    <div class="secure__cards" data-reveal-stagger="0.15">
      <div class="secure__card" data-reveal="up"><p class="secure__k">To book</p><p class="secure__big">50%% deposit</p><p>A 50%% deposit secures your booking.</p>%s</div>
      <div class="secure__card secure__card--dark" data-reveal="up"><p class="secure__k">Before the day</p><p class="secure__big">Balance</p><p>The wedding balance is due one week prior.</p>%s</div>
    </div>
  </div>''' % (S('date'), pill('Check your date', 'contact'), pill('Ask a question', 'contact', 'light')), 'sc-h'))
    b.append(sec('sec--stone prices prices--full', '''<div class="wrap">
    <div class="prices__headrow">%s<h2 id="prices-h" class="h-xl" data-reveal="up">The full %s list</h2>
    <p class="lede" data-reveal="up">Trials are held on weekdays. Mobile trials are available with travel added.</p></div>
    <div class="prices__3">
      <div>%s%s</div>
      <div>%s<p class="ptable__incl" data-reveal="up"><strong>Your appointment includes:</strong> luxury skin prep, long-wearing makeup and custom lashes; personalised styling, face-framing trimming if needed, and a touch-up kit.</p></div>
      <div>%s</div>
    </div>
    <div class="btnrow btnrow--center" data-reveal="up">%s<a class="pill pill--ghost" href="mdg-price-list-2027.pdf" download><span>Download the price list (PDF)</span>%s</a></div>
  </div>''' % (eyebrow('2027 prices'), S('price'),
               price_table('Bridal <span>Hair &amp; makeup for your wedding day.</span>', BRIDAL_ROWS, MIN_NOTE),
               price_table('Bridal extras', BRIDAL_EXTRA_ROWS),
               price_table('Formals &amp; Events <span>Semi-formals, formals &amp; special occasions.</span>', FORMAL_ROWS),
               price_table('Travel &amp; booking', TRAVEL_ROWS), pill('Check your date', 'contact'), icon('doc', 'pill__arr')), 'prices-h', 'prices'))
    idx = list(range(9))
    b.append(faq_section(idx))
    b.append(cta_band('Ready when %s are.' % S('you'), 'Send us your date and location and we&rsquo;ll confirm availability and travel.', 'Check your date', 'contact', gp(55, 760), 'sec--dark'))
    return page('our-pricing', '\n'.join(b), [faq_ld(idx)])

# =====================================================================  OUR WORK
CATS = [('all', 'All work', None), ('bridal', 'Bridal', 'bridal'), ('bridal-party', 'Bridal party', 'bridal-party'), ('formals-events', 'Formals &amp; events', 'formal-event'),
        ('editorial', 'Editorial', 'editorial'), ('hair', 'Hair', 'hair')]
SLUG = {c[2]: c[0] for c in CATS if c[2]}

def gallery_items(indices, masonry=False):
    out = []
    for n, i in enumerate(indices):
        p = PHOTOS[i]
        if masonry:
            im = pic(p['file'], p['alt'], w=520)
        else:
            im = pic(p['thumb'], p['alt'])
        if n < 4: im = im  # all lazy: the gallery sits below the fold
        out.append('<li class="g-item" data-cat="%s"><a href="%s%s" data-lightbox>%s</a></li>' % (SLUG.get(p['category'], p['category']), A, p['file'], im))
    return ''.join(out)

def work():
    stories = [
        ('Emily', 'Bridal', 'bridal', [6, 14, 48, 55, 99, 138], 'Bridal looks from our portfolio',
         '<ul class="plist"><li><span>Bride &middot; hair &amp; makeup</span><b>$395</b></li><li><span>Bridal hair &amp; makeup trial</span><b>$300</b></li><li><span>Mobile travel</span><b>from $55</b></li></ul><p><a class="tlink" href="bridal">The Bridal Package %s</a></p>', 'bridal'),
        ('Jessica', 'Formals &amp; events', 'formals-events', [25, 31, 49, 73, 85, 90], 'Formal and event looks from our portfolio',
         '<ul class="plist"><li><span>Makeup</span><b>$170</b></li><li><span>Hairstyling</span><b>from $170</b></li><li><span>Hair &amp; makeup</span><b>from $340</b></li></ul><p><a class="tlink" href="formals-events">Formals &amp; Events %s</a></p>', 'formals-events'),
        ('Olivia', 'Editorial', 'editorial', [22, 23, 26, 111, 112, 131], 'Editorial looks from our portfolio',
         '<ul class="plist"><li><span>Editorial makeup &amp; hair</span><b>Quoted individually</b></li><li><span>Photography by Marike</span><b>Quoted individually</b></li></ul><p><a class="tlink" href="our-services#editorial">Editorial &amp; Photography %s</a></p>', 'our-services#editorial'),
        ('Sarah', 'Bridal party', 'bridal-party', [4, 7, 36, 68, 78, 100], 'Bridal party looks from our portfolio',
         '<ul class="plist"><li><span>Bridal party &middot; hair &amp; makeup</span><b>$275 per person</b></li><li><span>Mother &middot; hair &amp; makeup</span><b>$260</b></li><li><span>Bridal party clip-in placement</span><b>+$35 per person</b></li></ul><p><a class="tlink" href="our-pricing">The full price list %s</a></p>', 'bridal'),
    ]
    b = []
    b.append(phero('Client stories', 'Make-up &amp; Hair %s' % S('Portfolio'),
        '<p class="lede">Bridal, formal, event and editorial makeup and hair by the MDG team, in our clients&rsquo; words and in pictures.</p><p class="phero__jump"><a class="tlink" href="#portfolio">Jump to the full portfolio %s</a></p>' % icon('arrow', 'tlink__arr'),
        cls='phero--center'))
    for n, (name, label, cat, looks, lt, prices, href) in enumerate(stories):
        t = T(name)
        acc = accordion([
            ('The looks', '<p class="acc__lead">%s.</p><ul class="minis">%s</ul><p><a class="tlink" href="#%s">See all %s work %s</a></p>' % (
                lt, ''.join('<li><a href="%s%s" data-lightbox aria-label="View larger: %s">%s</a></li>' % (A, PHOTOS[i]['file'], esc(PHOTOS[i]['alt']), thumb(i, alt='')) for i in looks),
                cat, label.lower(), icon('arrow', 'tlink__arr'))),
            ('Services &amp; prices', prices % icon('arrow', 'tlink__arr')),
            ('Book something similar', '<p>Tell us your date, your location and what you have in mind.</p><p>%s</p>' % pill('Check your date', 'contact')),
        ], 'acc--story', name='story-%d' % n)
        b.append('''<section class="sec storyb %s" aria-labelledby="s%d-h">
  <div class="wrap storyb__in">
    <div class="storyb__img" data-reveal="zoom"><div data-parallax="0.04">%s</div></div>
    <div class="storyb__txt">
      <h2 id="s%d-h" class="eyebrow" data-reveal="fade">%s &middot; %s</h2>
      <blockquote data-reveal="up"><p class="h-lg">&ldquo;%s&rdquo;</p></blockquote>
      <div data-reveal="up">%s</div>
    </div>
  </div>
</section>''' % ('storyb--rev sec--stone' if n % 2 else '', n, pic(t['img'], '%s, an MDG client' % name, w=700), n, name, label, esc(t['q']), acc))
    idx = [i for i, p in enumerate(PHOTOS) if p['group'] == 'make-up-hair']
    chips = ''.join('<li><a class="chip" href="#%s" data-filter="%s"%s>%s <span class="chip__n">%d</span></a></li>' % (
        s, s, ' aria-current="true"' if s == 'all' else '', l, len(idx) if c is None else sum(1 for i in idx if PHOTOS[i]['category'] == c)) for s, l, c in CATS)
    b.append('''<section class="sec sec--dark folio" id="portfolio" aria-labelledby="folio-h">
  <div class="wrap">
    <p class="eyebrow center" data-reveal="fade">%d photos</p>
    <h2 id="folio-h" class="h-xl center" data-reveal="up">The full %s</h2>
    <nav aria-label="Filter the portfolio"><ul class="chips">%s</ul></nav>
    <p class="vh" role="status" aria-live="polite" data-gallery-status></p>
    <ul class="gal" data-gallery data-page="24">%s</ul>
    <div class="center"><button type="button" class="pill pill--light" data-load-more hidden><span>Load more</span>%s</button></div>
  </div>
</section>''' % (len(idx), S('portfolio'), chips, gallery_items(idx), icon('plus', 'pill__arr')))
    b.append(cta_band('Planning your %s morning?' % S('wedding'), 'Makeup and hair that suits your features and style, lasts all day and night, and comes to you.',
                      'Take me to the Bridal Package', 'bridal', gp(109, 760)))
    return page('make-up-hair', '\n'.join(b))

# =====================================================================  SERVICES
def services():
    rows = [
        ('bridal', 'Bridal makeup &amp; hair', 'Bridal', 'For brides, bridal parties and mothers, with trials available. Beautifully applied make-up to last all day &amp; night, suiting your features &amp; style.',
         ['Bride hair &amp; makeup $395', 'Bridal party $275 per person', 'Mother $260', 'Trial $300'], [('The Bridal Package', 'bridal'), ('See prices', 'our-pricing')],
         pic('img/service-bridal.jpg', 'Bride beneath a soft tulle veil with glowing bridal makeup and a lace gown', w=760)),
        ('formals-events', 'Formals, galas &amp; corporate', 'Formals &amp; events', 'Polished, long-lasting looks for formals, semi-formals, end-of-year functions, conferences and glam bars, special occasions and birthdays, tailored to you.',
         ['Makeup $170', 'Hairstyling from $170', 'Hair &amp; makeup from $340'], [('Formals &amp; Events', 'formals-events'), ('See prices', 'our-pricing')],
         pic('img/service-formals.jpg', 'Soft glam formal makeup with a glossy pink lip and soft waves on a smiling client', w=760)),
        ('editorial', 'Editorial makeup &amp; hair', 'Editorial', 'Fashion editorials, campaigns, modelling test shoots and branding shoots. Refined beauty with an editorial influence, and photography by Marike if you would like one team for the whole shoot.',
         ['Quoted individually'], [('See editorial work', 'make-up-hair#editorial'), ('Photography', 'photography')],
         pic('img/service-editorial.jpg', 'Editorial look with a bold red lip and a red printed dress among tropical leaves', w=760)),
        ('hairstyling', 'Hairstyling', 'Hairstyling', 'Advanced hairstyling for long &amp; shorter styles. We are extensions, padding &amp; fine hair styling specialists.',
         ['Hairstyling from $170', 'Clip-in extension placement +$30', 'Extra-long / very thick hair +$30'], [('See hair work', 'make-up-hair#hair'), ('See prices', 'our-pricing')],
         pic('img/service-hair.jpg', 'Half-up hairstyle with long blonde waves and a floral hair piece, seen from behind', w=760)),
        ('photography', 'Photography by Marike', 'Photography', 'Branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots. Combine it with makeup, hair and creative direction as a one-stop shop.',
         ['Quoted individually'], [('See photography', 'photography'), ('Enquire', 'contact')], gp(143, 760)),
    ]
    b = []
    b.append(phero('Ways to work with us', 'Makeup &amp; Hair %s in Brisbane' % S('Services'),
        '<p class="lede">Bridal makeup and hair, formals and events, editorial shoots, hairstyling and photography. Mobile across Greater Brisbane &amp; surrounds.</p>',
        after='<div aria-hidden="true">%s</div>' % ticker(None, 'ticker--soft', 60), cls='phero--center'))
    for n, (id_, eb, title, text, prices, links, im) in enumerate(rows):
        b.append('''<section class="sec svc %s" id="%s" aria-labelledby="%s-h">
  <div class="wrap split %s">
    <div class="split__media">%s</div>
    <div class="split__txt">
      <p class="svc__n" data-reveal="fade">%02d <span>/ 05</span></p>
      %s
      <h2 id="%s-h" class="h-xl" data-reveal="up">%s</h2>
      <p data-reveal="up">%s</p>
      <ul class="svc__prices" data-reveal="up">%s</ul>
      <div class="btnrow" data-reveal="up">%s%s</div>
    </div>
  </div>
</section>''' % ('sec--stone' if n % 2 else '', id_, id_, 'split--rev' if n % 2 else '', arch(im, 'svc__img'), n + 1, eyebrow(eb), id_, title, text,
                 ''.join('<li>%s</li>' % p for p in prices), pill(links[0][0], links[0][1]), pill(links[1][0], links[1][1], 'ghost')))
    b.append(sec('sec--blush quote', '''<div class="wrap quote__in">
    <div class="quote__txt">%s<h2 id="q-h" class="h-xl" data-reveal="up">Get a %s</h2><p class="lede" data-reveal="up">Please take a moment to fill out the form.</p>%s</div>
    <div class="quote__form" data-reveal="up">%s</div>
  </div>''' % (eyebrow('Bookings &amp; enquiries'), S('quote'), nap('nap--compact'), form('mini')), 'q-h', 'quote'))
    b.append(cta_band('Planning your %s morning?' % S('wedding'), 'Start with the Bridal Package: what&rsquo;s included, how it works and what it costs.', 'Take me to the Bridal Package', 'bridal', gp(126, 760)))
    return page('our-services', '\n'.join(b))

# =====================================================================  PHOTOGRAPHY
def photography():
    idx = [i for i, p in enumerate(PHOTOS) if p['group'] == 'photography']
    ol = T('Olivia')
    b = []
    b.append(phero('By Marike de Groot', 'Photography',
        '<p class="lede">Striking, impactful images for something personal or for your brand: %s</p>' % 'portrait and branding photography in Brisbane, with makeup and hair in the same pair of hands.',
        media='<div class="phero__media">%s%s</div>' % (arch(gp(187, 760, lazy=False), 'phero__a', '0.04', 'fade'), arch(gp(167, 520), 'phero__b', '-0.04', 'fade')),
        after='<div aria-hidden="true">%s</div>' % ticker('Photography %s Marike' % S('by'), 'ticker--soft', 60)))
    b.append(sec('pstory', '''<div class="wrap pstory__in">
    <h2 id="ps-h" class="h-xl" data-reveal="up">A keen eye, %s behind the lens and the brush</h2>
    <div class="pstory__cols">
      <p data-reveal="up">Being surrounded by photographers, working at a photo studio in South Africa for 4 years, and various advertising and fashion campaigns, as well as having a stint in marketing, assisting clients with their brand aesthetic, I started developing a keen eye capturing striking, impactful images.</p>
      <p data-reveal="up" data-reveal-delay="120">This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew to modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.</p>
    </div>
  </div>''' % S('developed'), 'ps-h'))
    b.append(sec('sec--dark shoot', '''<div class="wrap shoot__in">
    <div>%s<h2 id="sh-h" class="h-xl" data-reveal="up">What we %s</h2></div>
    <div>%s
    <p class="shoot__one" data-reveal="up">If you are interested in having your photos taken, and making it a one-stop shop including make-up, hair and creative assistance, for something personal or for your brand, please reach out for a chat, and we can make it happen.</p>
    <div data-reveal="up">%s</div></div>
  </div>''' % (eyebrow('Quoted individually'), S('shoot'),
               checklist(['Branding &amp; content shoots', 'Milestone birthdays', 'Formals', 'Family', 'Boudoir', 'Small weddings', 'Modelling test shoots'], 'checks--2 checks--light'),
               pill('Reach out for a chat', 'contact', 'light')), 'sh-h'))
    b.append('''<section class="sec pgal" id="gallery" aria-labelledby="pg-h">
  <div class="wrap">
    <p class="eyebrow center" data-reveal="fade">%d photos</p>
    <h2 id="pg-h" class="h-xl center" data-reveal="up">The %s</h2>
    <ul class="masonry" data-gallery data-page="18">%s</ul>
    <div class="center"><button type="button" class="pill" data-load-more hidden><span>Load more</span>%s</button></div>
  </div>
</section>''' % (len(idx), S('gallery'), gallery_items(idx, True), icon('plus', 'pill__arr')))
    b.append(sec('sec--stone feature', '''<div class="wrap feature__in">
    <div class="feature__img" data-reveal="zoom"><div data-parallax="0.04">%s</div></div>
    <figure class="feature__q">
      %s
      <blockquote data-reveal="up"><p class="h-lg">&ldquo;%s&rdquo;</p></blockquote>
      <figcaption data-reveal="up">Olivia</figcaption>
    </figure>
  </div>''' % (pic(ol['img'], 'Olivia, an MDG client', w=700), eyebrow('In a client&rsquo;s words'), esc(ol['q']))))
    b.append(cta_band('Let&rsquo;s make it %s' % S('happen.'), 'Tell us what you have in mind, for something personal or for your brand.', 'Check your date', 'contact', gp(163, 760), 'sec--blush'))
    return page('photography', '\n'.join(b))

# =====================================================================  CONTACT
def contact():
    b = []
    b.append('''<section class="phero phero--contact">
  <div class="wrap contact__in">
    <div class="contact__txt">
      <p class="eyebrow" data-reveal="fade">Bookings &amp; enquiries</p>
      <h1 class="h-hero" data-reveal="up">Contact %s</h1>
      <p class="contact__sub" data-reveal="up">Got a date in %s So do we.</p>
      <p class="lede" data-reveal="up">Tell us your date, your location and who needs hair and makeup, and we&rsquo;ll come back to you with availability and a quote.</p>
      %s
      <div class="contact__img" data-reveal="up"><div data-parallax="0.04">%s</div></div>
    </div>
    <div class="contact__form" data-reveal="up" data-reveal-delay="150"><h2 class="h-md">Send an enquiry</h2>%s</div>
  </div>
</section>''' % (S('Us'), S('mind?'), nap(), gp(1, 760, lazy=False), form('full')))
    b.append(testimonials(cls='sec--stone'))
    return page('contact', '\n'.join(b), [{"@type": "ContactPage", "name": "Contact MDG Makeup & Hair", "url": SITE + "contact", "about": {"@id": BIZ}}])

# =====================================================================  PRIVACY
def privacy():
    secs = [
        ('Who we are', '<p>This website is run by MDG Makeup &amp; Hair, a mobile makeup and hair team serving Greater Brisbane and surrounds. You can reach us on <a href="tel:+61410616408">0410 616 408</a> or at <a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL)),
        ('Information we collect', '<p>We only collect what you choose to give us when you enquire or book, whether through the forms on this website, by email, by phone or on Instagram. That is usually:</p><ul><li>your name</li><li>your email address and phone number</li><li>your event date and location</li><li>the services you are interested in</li><li>anything else you tell us in your message</li></ul>'),
        ('How we use it', '<p>We use your details to respond to your enquiry, prepare a quote, and manage and deliver your booking. We do not use them for anything unrelated to your enquiry or booking.</p>'),
        ('How it is sent', '<p>The forms on this website do not send your details to a website database. When you press send, your own email app opens with your enquiry filled in, and nothing is sent until you send that email yourself. This website does not use tracking, analytics or advertising cookies.</p>'),
        ('Sharing', '<p>We do not sell your personal information. We do not share it with anyone else, except where that is needed to provide the service you have asked for, or where the law requires it.</p>'),
        ('Your rights', '<p>You can ask to see the personal information we hold about you, or ask us to correct it, by emailing <a href="mailto:%s">%s</a>. We aim to handle personal information in line with the Australian Privacy Principles.</p>' % (EMAIL, EMAIL)),
        ('Cookies', '<p>This website does not set any cookies.</p>'),
        ('Contact', '<p>If you have a question about this policy or about how your details are handled, please contact MDG Makeup &amp; Hair on <a href="tel:+61410616408">0410 616 408</a> or at <a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL)),
    ]
    body = '''<section class="phero phero--center phero--plain">
  <div class="wrap phero__in"><div class="phero__txt">
    <p class="eyebrow">The fine print</p>
    <h1 class="h-hero">Privacy %s</h1>
    <p class="lede">How MDG Makeup &amp; Hair handles the personal details you share when you enquire or book.</p>
  </div></div>
</section>
<section class="sec policy">
  <div class="wrap wrap--narrow">
    <p class="draft" role="note"><strong>Draft:</strong> please have this reviewed before launch.</p>
    <ol class="policy__list">%s</ol>
    <p class="policy__back">%s</p>
  </div>
</section>''' % (S('Policy'), ''.join('<li><h2 class="h-md">%s</h2>%s</li>' % s for s in secs), pill('Back to home', './', 'ghost'))
    return page('privacy-policy', body)

# =====================================================================  PDF
def make_pdf():
    out = os.path.join(ROOT, 'mdg-price-list-2027.pdf')
    pages = []
    for f in ['pricing-bridal', 'pricing-formals-events', 'pricing-travel-booking']:
        im = Image.open(os.path.join(ASSETS, 'img', f + '.jpg')).convert('RGB')
        im = im.resize((1240, round(im.height * 1240 / im.width)), Image.LANCZOS)
        pages.append(im)
    pages[0].save(out, 'PDF', save_all=True, append_images=pages[1:], resolution=150.0, quality=85,
                  title='MDG Makeup & Hair: 2027 price list', author='MDG Makeup & Hair')

if __name__ == '__main__':
    PAGES = {'index': home, 'about-us': about, 'bridal': bridal, 'formals-events': formals, 'our-pricing': pricing, 'make-up-hair': work,
             'our-services': services, 'photography': photography, 'contact': contact, 'privacy-policy': privacy}
    for slug, fn in PAGES.items():
        with open(os.path.join(ROOT, slug + '.html'), 'w', encoding='utf-8') as f: f.write(fn())
        print('wrote', slug + '.html')
    make_pdf(); print('wrote mdg-price-list-2027.pdf')
