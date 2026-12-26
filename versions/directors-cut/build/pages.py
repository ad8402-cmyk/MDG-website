"""The seven pages, in the order and with the words of the current website."""
import mdg
from mdg import A, e
from parts import *
from pictures import name

price = {n: (p, (r or [""])[0]) for n, p, *r in mdg.BRIDAL_PRICES + mdg.FORMAL_PRICES}
BRIDE, PARTY, TRIAL = price["Bride · hair & makeup"][0], price["Bridal party · hair & makeup"][0], price["Bridal hair & makeup trial"][0]
MAKEUP, HAIR, BOTH = price["Makeup"][0], price["Hairstyling"][0], price["Hair & makeup"][0]
ALT = {p["file"]: p["alt"] for p in mdg.PHOTOS}

# key, name in the arcade, sentence, prices, first link, photo, film, colour of the wall, short name, alt
SERVICES = [
    ("bridal", "Bridal makeup", "Beautifully applied make-up to last all day &amp; night, suiting your features &amp; style.", [("Bride hair &amp; makeup", BRIDE), ("Bridal party", f"{PARTY} pp")],
     ("our-pricing", "See prices"), "img/service-bridal.jpg", "bridal", "light", "Bridal", "Bride in a lace gown looking up under her veil, holding deep purple and white flowers"),
    ("formals", "Formals, Gala’s &amp; Corporate", "Polished, long lasting looks for formals, end of year functions, conferences and glam bars, tailored to you.", [("", f"From {MAKEUP}")],
     ("our-pricing", "See prices"), "img/service-formals.jpg", "formals", "light", "Formals", "Guest with soft formal makeup, a glossy pink lip and loose copper waves"),
    ("editorial", "Editorial Makeup &amp; Hair", "Fashion editorials, campaigns, modelling test shoots, branding shoots.", [("", "Quoted individually")],
     ("make-up-hair", "See our work"), "img/service-editorial.jpg", "editorial", "dark", "Editorial", "Model in a red dress and shell necklaces among tropical leaves"),
    ("hair", "Hairstyling", "Advanced hairstyling for long &amp; shorter styles. Extensions, padding &amp; fine hair styling specialists.", [("", f"From {HAIR}")],
     ("our-pricing", "See prices"), "img/service-hair.jpg", "hair", "light", "Hair", "Long blonde waves, half up, with a comb of white flowers, seen from behind"),
    ("photography", "Photography", "Branding shoots, content shoots, milestone birthdays, family, boudoir shoots.", [("", "Quoted individually")],
     ("photography", "See photography"), "gallery/photography-020.jpg", "photography", "light", "Photography", ALT["gallery/photography-020.jpg"]),
]
SLAB = '<i class="slab" aria-hidden="true"><b></b></i>'                    # small screens: the charcoal wall comes forward and carries the words
HEADS = ["Lasted all day and night", "Like a princess", "Beautiful and confident", "Brought my ideas to life"]


def rows(prices):
    return '<ul class="cost">' + "".join(f"<li>{f'<span>{n}</span> ' if n else ''}<b>{p}</b></li>" for n, p in prices) + "</ul>"


# ------------------------------------------------------------------ home
def index():
    o = [head("index", first="forecourt", forms=True), header("index"), '<main id="main" tabindex="-1">']
    # the forecourt: three doors, the headline on the sunlit wall, the satin strip at the foot of the picture
    strip = ("Bridal makeup", S("Hair styling"), "Formals &amp; events", S("Editorial"), "Photography")
    doors = "".join(look(f"img/pic/door-{n}.webp", f"door-{k}", "doors", t) for n, k, t in ((1, "l", "long dark hair and natural bridal makeup"), (2, "c", "blonde waves and soft bronze makeup"), (3, "r", "dark waves with pearl pins and soft winged liner")))
    words = f'''<p class="eyebrow"><span>Bridal</span> <i>·</i> <span>Formals</span> <i>·</i> <span>Events</span> <i>·</i> <span>Editorial</span></p>
<h1 class="h-0"><span class="ln"><span>Mobile bridal</span></span> <span class="ln"><span>{S("makeup")} &amp; hair</span></span> <span class="ln"><span>in Brisbane</span></span></h1>
<p class="acts"><a class="pill pill-ink" href="{ENQUIRE}">Enquire</a><a class="pill pill-line" href="#quote">Request a quote</a>{watch()}</p>
<p class="hits">{doors}</p>'''
    o.append(shot("top", "forecourt", 220, still("forecourt", 1, "Three arched doors in a blush plaster wall, each with a portrait of a woman wearing makeup and hair by MDG", first=True) + step(1, words, 0, .28, shot="forecourt", cls="hero", first=True) +
        '<div class="strip" data-strip role="group" aria-label="What we do"><i class="satin" aria-hidden="true"></i><p class="strip-row">' + "".join(f"<span>{w}</span> <i>/</i> " for w in strip) + '</p></div>\n<i class="fbar fbar-t" aria-hidden="true"></i><i class="fbar fbar-b" aria-hidden="true"></i>', first=True))
    # the court: the charcoal wall, then the three numbers
    words = f'''<h2 class="h-2 caps" data-rise>Refined beauty. <br>Personalised artistry</h2>
<div class="beats"><div class="beat say" data-from="0" data-to=".23"><p>MDG Makeup &amp; Hair is a mobile team based in Brisbane, Australia, led by Marike de Groot, with 26 years experience in the industry. From weddings and formals, to corporate events, special occasions, and editorial shoots.</p></div>
<div class="beat say" data-from=".25" data-to=".47"><p>We create beautiful makeup and hair that suits your features, your style, the occasion, and that lasts.</p><p>Polished looks with skin that looks and feels like skin and elevated makeup and hair. With a carefully chosen luxury kit and a calm, friendly approach, we bring the expertise to you, so you can relax and enjoy the experience.</p><p><a class="more" href="about-us">About us</a></p></div></div>'''
    o.append(shot("intro", "court", 200, still("court", 1, "A charcoal wall in a sunlit courtyard, with an arch beyond it leading to a gallery") + step(1, words, 0, .47, "dark", "court", "intro") + step(2, stats(), .53, 1, "dark", "court", "numbers") + SLAB, tall=300, cls="slab-in"))
    # the dark gallery: fourteen pictures, each a real link
    prints = "".join(f'<li><a href="{A}img/slide-{n}.jpg" data-view="prints" data-rect="print-{n:02d}" aria-label="Open the photo: {e(ALT[f"img/slide-{n}.jpg"])}">{img(f"img/pic/print-{n:02d}-s.webp", ALT[f"img/slide-{n}.jpg"])}</a></li>' for n in range(1, 15))
    o.append(shot("gallery", "gallery", 260, still("gallery", 1, "A dark gallery lined with large portraits of MDG clients, daylight at the far end") +
        f'<div class="step on-dark prints-step" data-step="1" data-from="0" data-to="1" style="--floor:{floor("gallery")[0]}"><div class="lay"><ul class="prints" aria-label="Our work">{prints}</ul><p class="open-prints"><button type="button" class="pill pill-blush" data-open="prints">Open the gallery</button></p></div></div>', label='aria-label="Our work"'))
    # the arcade: five services
    inside = "".join(still(f"arcade-{i}", i, s[9]) for i, s in enumerate(SERVICES, 1)); links = ""
    for i, (k, n, text, prices, (to, t), photo, f, tone, short, alt) in enumerate(SERVICES, 1):
        top = f'<header class="svc-head"><p class="eyebrow">What we do</p><h2 class="h-1" data-rise>Our {S("Services")}</h2></header>' if i == 1 else '<p class="eyebrow svc-run" aria-hidden="true">Our services</p>'
        list_ = '<a class="more" href="our-pricing">See our price list</a>' if i == 1 else ""
        inside += "\n" + step(i, f'''{top}
<h3 class="h-3" data-rise>{n}</h3>
<p class="say">{text}</p>
{rows(prices)}
<p class="acts"><a class="pill pill-{"cream" if tone == "dark" else "ink"}" href="{to}">{t}</a><a class="more" href="contact">Enquire</a>{look(A + photo, f"arch-0{i}", "services", alt)}</p>''', round((i - 1) * .2 + (.025 if i > 1 else 0), 3), round(i * .2 - .025, 3) if i < 5 else 1, tone, f"arcade-{i}", f"svc svc-{k}")
        links += f'<li><button type="button" data-go="{i}">{short}</button></li>'
    inside += f'\n<nav class="jump" aria-label="The five services"><ul>{links}</ul></nav>'
    o.append(shot("services", "arcade", 520, inside, tall=560, under=True))
    # two tiles, as today
    o.append(ground(f'''<a class="tile tile-a" href="our-services">{film("tile-services", "Client with winged liner, a red lip and drop earrings", stand_in="img/pic/events.webp", doors=True)}<div class="tile-say"><h2 class="h-1">Our Services</h2><span class="pill pill-cream">Click here</span></div></a>
<a class="tile tile-b" href="make-up-hair">{film("tile-galleries", "Portrait with gold earrings and smoky eyes at dusk", stand_in="img/pic/price-formals.webp", doors=True)}<div class="tile-say"><h2 class="h-1">See Galleries</h2><span class="pill pill-ink">See more</span></div></a>''', "split", "tiles", 'aria-label="Our services and galleries"'))
    # the founder
    words = f'''<p class="eyebrow">Founder &amp; head artist</p>
<h2 class="h-1" data-rise>I'm {S("Marike")}</h2>
<div class="beats"><div class="beat" data-from="0" data-to=".48"><p>Founder of MDG Makeup &amp; Hair, with 26 years in makeup and hair, working in South Africa, Melbourne, and now Brisbane.</p><p>I've built my career through personal connections, word of mouth recommendations and a love for the craft.</p></div>
<div class="beat" data-from=".5" data-to="1"><p>Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p><p>Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience.</p><p class="acts"><a class="pill pill-ink" href="about-us">Meet the team</a>{look(A + "img/team-marike.jpg", "arch-06", "marike", "Marike applying a client's makeup")}</p></div></div>'''
    o.append(shot("founder", "founder", 160, still("founder", 1, "Marike applying a client's makeup, her portrait in a tall arch beside a giant powder brush") + step(1, words, 0, 1, "light", "founder", "right"), tall=240))
    # four voices over the water
    inside = "".join(still(f"water-{i}", i, t[3]) for i, t in enumerate(mdg.TESTIMONIALS, 1))
    for i, (k, who, quote_, alt) in enumerate(mdg.TESTIMONIALS, 1):
        top = f'<header class="svc-head"><p class="eyebrow">In our clients\' words</p><h2 class="h-1" data-rise>Your {S("Experience")}</h2></header>' if i == 1 else '<p class="eyebrow svc-run" aria-hidden="true">Your experience</p>'
        inside += "\n" + step(i, f'''{top}
<figure class="voice"><blockquote><h3 class="h-3" data-rise>{HEADS[i - 1]}</h3><p class="say">“{quote_}”</p></blockquote><figcaption><span>{who}</span>{look(f"{A}img/testimonial-{k}.jpg", f"portrait-{i}", "clients", alt)}</figcaption></figure>''', round((i - 1) * .25 + (.03 if i > 1 else 0), 3), round(i * .25 - .03, 3) if i < 4 else 1, "light", f"water-{i}", "voices")
    o.append(shot("experience", "water", 420, inside, tall=440, under=True))
    # the kit
    logos = "".join(f'<li{" class=neg" if k == "makeup-by-mario" else ""}><picture><source srcset="{A}img/brand-{k}.webp" type="image/webp"><img src="{A}img/brand-{k}.png" alt="{e(n)}" width="350" height="200" loading="lazy" decoding="async"></picture></li>' for k, n in mdg.BRANDS)
    o.append(ground(f'<div class="wrap"><h2 class="eyebrow">Our luxury kit</h2><ul class="logos">{logos}</ul></div>', "white", "kit"))
    # night, then the form
    words = f'<p class="eyebrow">Bookings &amp; enquiries</p>\n<h2 class="h-1" data-rise>{READY}</h2>\n<p class="acts"><a class="pill pill-blush" href="#quote">Request a quote</a>{watch()}</p>'
    o.append(shot("ready", "dusk", 160, still("dusk", 1, "The letters MDG standing at a pool at dusk, with Makeup & Hair written across them in light") + step(1, words, 0, 1, "dark", "dusk", "centre"), under=True))
    checks = "".join(f'<label class="check"><input type="checkbox" name="Services" value="{v}"><span>{v}</span></label>' for v in ("Consultation", "Trial Session", "Hairstyling", "Makeup"))
    fields = f'''<div class="grid">
{field("q-first", "First Name", 'name="First Name" type="text" autocomplete="given-name"')}
{field("q-last", "Last Name", 'name="Last Name" type="text" autocomplete="family-name"')}
{field("q-email", "Email", 'name="Email" type="email" autocomplete="email"', True)}
{field("q-phone", "Phone", 'name="Phone" type="tel" autocomplete="tel" inputmode="tel"', True)}
<fieldset class="field wide checks"><legend>What services are you interested in?</legend>{checks}</fieldset>
{field("q-date", "Event Date", 'name="Event Date" type="date"')}
{field("q-where", "Where will we be doing your service(s)?", 'name="Where" type="text"')}
{field("q-other", "Anything else you would like to share or ask?", 'name="Anything else" type="text"', cls="wide")}
<div class="field wide"><label for="q-message">Leave us a message...</label><textarea id="q-message" name="Message" rows="4"></textarea></div>
</div>'''
    o.append(ground(f'''<div class="quote-pic">{img("img/pic/collage.webp", "MDG portfolio collage")}</div>
<div class="quote-say"><h2 class="h-2" tabindex="-1" id="quote-h">Request a Quote</h2><p class="lead">Please take a moment to fill out the form.</p>
{form("MDG Makeup & Hair | Quote Request", fields, "Submit")}</div>''', "cream", "quote", 'id="quote"'))
    return "\n".join(o + ["</main>", footer(live=True)])


# ------------------------------------------------------------------ inner pages
def banner(key, name_, still_, words, tone, alt="", cls="", cam=None, slab=False):
    """The opening shot of an inner page: one picture, the page's name on its quiet side."""
    more = f' data-cam="{cam}"' if cam else ""
    return shot("top", name_, 130, still(still_, 1, alt, first=True) + step(1, words, 0, 1, tone, still_, "title " + cls, first=True) + (SLAB if slab else ""), more=more, first=True, cls="slab-in" if slab else "", under=True)


def title(h1, eyebrow="MDG Makeup &amp; Hair"):
    return f'<p class="eyebrow">{eyebrow}</p>\n<h1 class="h-0">{h1}</h1>'


def about_us():
    story = ["Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.",
        "I'm Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.",
        "Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots.",
        "Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care to the experience, whether we're getting one client ready, or looking after a whole bridal party.",
        "Our signature is refined beauty with an editorial influence - thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.",
        "We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.",
        "Book us for hair, makeup or both. We'll come to you, bringing the expertise and attention that let you settle into the chair and enjoy getting ready."]
    p = lambda a, b: "".join(f"<p>{t}</p>" for t in story[a:b])
    team = ""
    for n, (k, who, role, full, alt, text) in enumerate(mdg.TEAM):
        team += f'<li class="mate{" mate-lead" if not n else ""}"><figure class="arch">{img(f"img/pic/team-{k}.webp", alt)}</figure><div><h3 class="h-3">{who}</h3><p class="label">{e(role)}</p>' + "".join(f"<p>{e(t)}</p>" for t in text) + "</div></li>"
    return "\n".join([head("about-us", "About", mdg.people_ld(), first="founder"), header("about-us"), '<main id="main" tabindex="-1">',
        banner("about-us", "founder", "founder", title(f"Our MDG {S('Story')}"), "light", "Marike applying a client's makeup, her portrait in a tall arch beside a giant powder brush", "right"),
        ground(f'''<div class="wrap story"><p class="story-a say-l" data-rise-soft>{story[0]}</p>{film("marike", "Marike de Groot smiling, palette and brush in hand, with a client beside her", "story-film", stand_in="img/pic/team-marike.webp", doors=True)}
<div class="story-b">{p(1, 4)}</div><figure class="story-pic">{img("img/pic/story.webp", "Marike styling a bride's hair behind the scenes on a shoot")}</figure><div class="story-c">{p(4, 7)}</div></div>''', "cream"),
        ground(f'<div class="wrap">{stats("stats-row")}</div>', "blush", "count", 'aria-label="MDG in numbers"', edge=False),
        ground(f'<div class="wrap"><header class="head"><h2 class="h-1" data-rise>Meet the {S("Team")}</h2><p class="lead">Your dedicated MDG Make-up &amp; Hair styling team. We travel to your location for convenience.</p></header><ul class="team">{team}</ul></div>', "white", "crew"),
        cta(), "</main>", footer()])


def our_services():
    bays = [  # order and words of the current page; the editorial bay is the one from the home page
        ("photography", "Photography", SERVICES[4][2], [("", "Quoted individually")], "", ("photography", "See photography"), "photography", SERVICES[4][9], "blush", "img/pic/portrait-3.webp"),
        ("bridal", "Bridal makeup", SERVICES[0][2], [("Bride hair &amp; makeup", BRIDE), ("Bridal party", f"{PARTY} pp"), ("Bridal hair &amp; makeup trial", TRIAL)], mdg.EXTRAS["bridal_includes"], ("our-pricing", "See prices"), "bridal", SERVICES[0][9], "grey", "img/pic/portrait-1.webp"),
        ("hair", "Hairstyling", "Advanced hairstyling for long &amp; shorter styles. Extensions &amp; padding specialists.", [("", f"From {HAIR}")], "", ("our-pricing", "See prices"), "hair", SERVICES[3][9], "ink", "img/pic/hair-2.webp"),
        ("events", "Special events", "From birthdays to formals and everything in between. Packages available.", [("Makeup", MAKEUP), ("Hair &amp; makeup", f"from {BOTH}")], mdg.EXTRAS["formal_includes"], ("our-pricing", "See prices"), "formals", SERVICES[1][9], "cream", "img/pic/events.webp"),
        ("editorial", "Editorial <br>Makeup &amp; Hair", SERVICES[2][2], [("", "Quoted individually")], "", ("make-up-hair", "See our work"), "editorial", SERVICES[2][9], "blush", "img/pic/price-formals.webp"),
    ]
    out = ""
    for n, (k, t, text, prices, inc, (to, link), f, alt, colour, stand) in enumerate(bays):
        inc = f'<div class="inc"><h3 class="label">Your appointment includes</h3><p>{" · ".join(e(x) for x in inc)}</p></div>' if inc else ""
        out += ground(f'''<div class="wrap bay-in">{film(f, alt, "bay-film", stand_in=stand, doors=True)}<div class="bay-say"><h2 class="h-1" data-rise>{t}</h2><p class="say">{text}</p>{rows(prices)}{inc}
<p class="acts"><a class="pill pill-{"cream" if colour == "ink" else "ink"}" href="{to}">{link}</a><a class="more" href="contact">Enquire</a></p></div></div>''', colour, f"bay{' bay-flip' if n % 2 else ''}", f'id="{k}"', "article", edge=n == 0)
    fields = '<div class="grid grid-3">' + field("s-first", "First Name", 'name="First Name" type="text" autocomplete="given-name"') + field("s-last", "Last Name", 'name="Last Name" type="text" autocomplete="family-name"') + field("s-email", "Email", 'name="Email" type="email" autocomplete="email"', True) + "</div>"
    quote_ = ground(f'<div class="wrap"><header class="head"><h2 class="h-1" data-rise>Get a {S("Quote")}</h2><p class="lead">Please take a moment to fill out the form.</p></header>{form("MDG Makeup & Hair | Quote Request", fields, "Send", "form-row")}</div>', "white", "short-quote", 'id="quote"', edge=False)
    return "\n".join([head("our-services", "Services", first="arcade-1", forms=True), header("our-services"), '<main id="main" tabindex="-1">',
        banner("our-services", "arcade", "arcade-1", title(f"Our {S('Services')}"), "light", SERVICES[0][9], cam="0.02 0.17"), out, quote_, cta(), "</main>", footer()])


def table(caption, items, price_head="Price"):
    show = lambda p, r: f"{p} <small>{r}</small>" if r and r.startswith("per") else (f"{r.capitalize()} {p}" if r else p)
    body = "".join(f'<tr><th scope="row">{e(n)}</th><td>{show(p, (r or [""])[0])}</td></tr>' for n, p, *r in items)
    return f'<table class="list"><thead><tr><th scope="col">{caption}</th><th scope="col">{price_head}</th></tr></thead><tbody>{body}</tbody></table>'


def our_pricing():
    X = mdg.EXTRAS
    faq = "".join(f'<details class="qa"><summary><h3>{e(q)}</h3><i aria-hidden="true"></i></summary><p>{e(a)}</p></details>' for q, a in mdg.FAQ)
    P = {n: mdg.photo(n)["alt"] for n in ("079", "073", "139")}
    travel = f'''<div><h3 class="h-3">Mobile travel</h3>{table("Travel", X["travel"])}<p>{X["travel_note"]} Travel is quoted by location.</p></div>
<div><h3 class="h-3">Bridal extras</h3>{table("Bridal extras", X["bridal_extras"])}</div>
<div><h3 class="h-3">Early starts &amp; public holidays</h3>{table("Early starts", X["early"])}</div>
<div><h3 class="h-3">Securing your date</h3><p>{X["deposit"]}</p><p class="quiet">Formals &amp; Events hair and extension extras are listed in that section.</p></div>'''
    return "\n".join([head("our-pricing", "Pricing", [mdg.faq_ld()], first="court"), header("our-pricing"), '<main id="main" tabindex="-1">',
        banner("our-pricing", "court", "court", title(f"Our Price {S('List')}"), "dark", "A charcoal wall in a sunlit courtyard, with an arch beyond it leading to a gallery", cam="0 0.42", slab=True),
        ground(f'''<div class="wrap"><p class="eyebrow">2027 <i>·</i> Brisbane &amp; Beyond</p>
<article class="pr" id="bridal"><header><h2 class="h-1" data-rise>Bridal</h2><p class="lead">Hair &amp; makeup for your wedding day.</p><figure class="pr-pic pr-wide">{img("img/pic/price-bridal.webp", P["079"])}</figure></header>
<div>{table("Bridal services", mdg.BRIDAL_PRICES)}<h3 class="label">The bridal appointment</h3><p>{" · ".join(e(x) for x in X["bridal_includes"])}</p>
<h3 class="label">Minimum booking required</h3><p>{e(X["bridal_minimum"])}</p><p>{X["bridal_trials"]}</p><p class="quiet">Please see <a href="#travel">Travel &amp; Booking Details</a> for additional fees.</p></div></article>
<article class="pr" id="formals"><header><h2 class="h-1" data-rise>Formals <br>&amp; Events</h2><p class="lead">Semi-formals, formals &amp; special occasions.</p><figure class="pr-pic arch">{img("img/pic/price-formals.webp", P["073"])}</figure></header>
<div>{table("Formals &amp; events", mdg.FORMAL_PRICES)}<h3 class="label">Your appointment includes</h3><p>{" · ".join(e(x) for x in X["formal_includes"])}</p></div></article>
<article class="pr pr-travel" id="travel"><header><h2 class="h-1" data-rise>Travel <br>&amp; Booking Details</h2><figure class="pr-pic arch">{img("img/pic/price-travel.webp", P["139"])}</figure></header><div class="pr-grid">{travel}</div></article></div>''', "cream", "prices"),
        ground(f'<div class="wrap faq"><h2 class="h-1" data-rise>Frequently asked questions</h2><div>{faq}</div></div>', "white", "", 'id="faq"', edge=False),
        cta(), "</main>", footer()])


BIG = {"make-up-hair-021", "make-up-hair-028", "make-up-hair-056", "make-up-hair-076", "make-up-hair-093", "make-up-hair-112", "make-up-hair-113", "make-up-hair-127", "make-up-hair-132", "make-up-hair-139",
       "photography-001", "photography-009", "photography-017", "photography-020", "photography-029", "photography-050", "photography-061"}


def wall(photos, group, to, there_):
    """The photo wall. Every photo is a link to the full picture, so it works without any script. The last field leads to the other gallery."""
    out = ""
    for p in photos:
        k = name(p); w, h = mdg.size(f"img/pf/{k}.webp"); wide = w > h * 1.15; big = k in BIG and not wide
        src = f'img/pf/{k}{"-l" if big else ""}.webp'; bw, bh = mdg.size(src)
        cls = " class=w2" if wide else " class=x2" if big else ""; cat = p["category"]
        out += f'<li{cls} data-cat="{cat}"><a href="{A}{p["file"]}" data-view="{group}"><img src="{src}" alt="{e(p["alt"])}" width="{bw}" height="{bh}" loading="lazy" decoding="async"></a></li>'
    return f'<ul class="wall">{out}<li class="end"><a href="{to}"><span class="label">Our work</span><span class="h-3">{there_}</span></a></li></ul>'


def make_up_hair():
    count = {k: len(mdg.by_cat(k)) for k, *_ in mdg.CATS}
    btn = f'<button type="button" data-cat="all" aria-pressed="true">All <span>{len(mdg.PORTFOLIO)}</span></button>' + "".join(f'<button type="button" data-cat="{k}" aria-pressed="false">{e(l)} <span>{count[k]}</span></button>' for k, l, _ in mdg.CATS)
    return "\n".join([head("make-up-hair", "Portfolio", first="gallery"), header("make-up-hair"), '<main id="main" tabindex="-1">',
        banner("make-up-hair", "gallery", "gallery", title(f"Make-up &amp; {S('Hair')}"), "dark", "A dark gallery lined with large portraits of MDG clients, daylight at the far end", "low", cam="0 0.3"),
        ground(f'<div class="wrap wrap-wide"><div class="filters" role="group" aria-label="Show">{btn}</div><p class="vh" role="status" data-count></p>{wall(mdg.PORTFOLIO, "portfolio", "photography", "Photography")}</div>', "cream", "folio", 'id="photos" aria-label="Portfolio"'),
        cta(), "</main>", footer()])


def photography():
    text = ["Being surrounded by photographers, working at a photo studio in South Africa for 4 years, and various advertising and fashion campaigns, as well as having a stint in marketing, assisting clients with their brand aesthetic, I started developing a keen eye capturing striking, impactful images.",
        "This was further developed when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I had the need to capture my make-up and hair work, which grew to modelling test shoots, milestone birthday shoots, formals, some family shoots, small weddings and branding photography.",
        "If you are interested in having your photo's taken, and making it a one-stop shop including make-up, hair and creative assistance, for something personal or for your brand, please reach out for a chat, and we can make it happen."]
    return "\n".join([head("photography", "Photography", first="arcade-5"), header("photography"), '<main id="main" tabindex="-1">',
        banner("photography", "arcade", "arcade-5", title(S("Photography"), "By Marike de Groot"), "light", SERVICES[4][9], cam="0.83 0.98"),
        ground(f'<div class="wrap lens">{film("photography", "Fashion portrait by Marike de Groot, a woven sun hat casting dappled light over the face", "lens-film", stand_in="img/pic/portrait-3.webp", doors=True)}<div class="lens-say"><p class="say">{text[0]}</p><p>{text[1]}</p><p>{text[2]}</p><p class="acts"><a class="pill pill-ink" href="contact">Enquire</a></p></div></div>', "cream"),
        ground(f'<div class="wrap wrap-wide">{wall(mdg.PHOTOGRAPHY, "photography", "make-up-hair", "Make-up &amp; Hair")}</div>', "ink", "folio", 'id="photos" aria-label="Photographs"', edge=False),
        cta(), "</main>", footer()])


def contact():
    fields = f'''<div class="grid">
{field("c-first", "First Name", 'name="First Name" type="text" autocomplete="given-name"', True)}
{field("c-last", "Last Name", 'name="Last Name" type="text" autocomplete="family-name"', True)}
{field("c-email", "Your Email", 'name="Email" type="email" autocomplete="email"', True)}
{field("c-phone", "Phone No.", 'name="Phone" type="tel" autocomplete="tel" inputmode="tel"')}
<div class="field wide"><label for="c-message">Message</label><textarea id="c-message" name="Message" rows="5"></textarea></div>
</div>'''
    return "\n".join([head("contact", "Contact", first="dusk", forms=True), header("contact"), '<main id="main" tabindex="-1">',
        banner("contact", "dusk", "dusk", title(f"Contact {S('Us')}"), "dark", "The letters MDG standing at a pool at dusk, with Makeup & Hair written across them in light", "centre"),
        ground(f'''<div class="wrap reach"><div class="reach-a"><h2 class="lead">Feel free to contact us by email</h2><ul class="reach-list"><li><a href="mailto:{mdg.EMAIL}">{mdg.EMAIL.replace("@", "@<wbr>")}</a></li><li><a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a></li><li>{mdg.AREA}</li></ul></div>
<div class="reach-b"><h2 class="lead">You can also send us a message using the contact form below:</h2>
{form("MDG Makeup & Hair | Website Message", fields, "Submit")}</div></div>''', "cream"),
        "</main>", footer(live=True)])
