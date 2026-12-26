# The words and layout of each page. Loaded by build.py (which has the helpers: sec, pr, cast, rise, standing, page).
BUILD = {}
n_port, n_photo = len(mdg.PORTFOLIO), len(mdg.PHOTOGRAPHY)
quote = lambda i, cls="": (lambda t: f'<blockquote class="quote {cls}" data-ink><p>{t[2]}</p><footer>{t[1]}</footer></blockquote>')(mdg.TESTIMONIALS[i])
PB = {k: v for k, v, *_ in mdg.BRIDAL_PRICES}; PF = {k: v for k, v, *_ in mdg.FORMAL_PRICES}
early = mdg.EXTRAS["early"][0][1]
# ending every page the same way: the view comes back down to the river and the grasses rise to meet the footer
def ending(t0, t1, name, title, words, link=("Enquire about your date", "contact#enquire")):
    return sec("book", t0, t1, [[-1.15, t0 - .25, 1.1], [-.1, t1, .20], [0, t1, .20], ["e-0.62", t1, 0, 0, 0, .26]], f'''<div class="end-words" data-ink><h2 class="mid" id="book-h">{title}</h2><p>{words}</p>{rise(link[0], link[1], "big")}</div>''', "end", land=name, label="book-h")

def index():
    b = ""
    b += sec("top", 4.5, 4.9, [[0, 4.58, 0, 0, 0, -.20], [.8, 6.0, 0, 0, 0, -.20], [1.02, 6.3, .10, 0, 0, -.14], [1.75, 6.9, 1.1, 0, 0, 0]], f'''
<div class="hero-words" data-ink><h1>{"".join(f"<span>{l}</span> " for l in ("Mobile bridal", "makeup and hair", "in Brisbane, from", "first light"))}</h1></div>
<div class="hero-more" data-ink><p>Some wedding days begin before the sun does. We’re a mobile team, so wherever you’re getting ready, we come to you.</p>{rise("Enquire about your date", "contact#enquire")}</div>
{standing("076", "(max-width: 760px) 50vw, 26vw", "hero-print")}''', "hero", land="dawn", first=True)
    b += sec("arrive", 6.9, 7.4, [[.1, 6.95, 1.1], ["e-0.8", 7.4, 1.1]], f'''
<h2 class="giant" data-ink id="arrive-h">{cast("We come to you")}</h2>
<div class="arrive-grid">{pr("099", "(max-width: 760px) 78vw, 33vw", "a-one")}
<div class="words" data-ink><p class="lead">MDG is a mobile makeup and hair team led by Marike de Groot, who brings 26 years in makeup and hair, and an editorial eye, to every booking.</p>
<p>We travel across {mdg.AREA}, to wherever you’re getting ready. If your morning starts before 6:00 am, we start with you. It’s {early} per artist.</p>{rise("Meet the team", "about-us")}</div>
{pr("129", "(max-width: 760px) 60vw, 28vw", "a-two")}</div>''', "arrive", label="arrive-h")
    b += sec("skin", 7.8, 9.4, [[-.2, 7.7, 1.1], ["e-0.9", 9.4, 1.1]], f'''
<div class="skin-a">{pr("019", "(max-width: 760px) 92vw, 52vw", "s-one")}<div class="words" data-ink><h2 class="mid" id="skin-h">{cast("Skin that still", "looks like skin")}</h2><p class="lead">It begins with luxury skin prep, then soft, natural bridal makeup or something more striking. It’s made to last all day and night, and suited to your features and style.</p></div></div>
<div class="skin-b"><div class="words" data-ink><h2 class="mid">{cast("Hair, long", "or shorter")}</h2><p class="lead">Waves, updos and everything between. We specialise in extensions, padding and fine hair.</p>{rise("See the services", "our-services#hairstyling")}</div>{pr("135", "(max-width: 760px) 78vw, 30vw", "s-two")}{pr("046", "(max-width: 760px) 46vw, 20vw", "s-three")}</div>''', "skin", label="skin-h")
    inc = mdg.EXTRAS["bridal_includes"]
    b += sec("veil", 10.2, 11.2, [[-.45, 9.9, 1.1, 0, .2], [.1, 10.4, 1.05, 0, 1], ["e-0.9", 11.2, 1.05, 0, 1], ["e-0.3", 11.7, 1.05, 0, .15]], f'''
{pr("056", "(max-width: 760px) 92vw, 40vw", "v-one", widths=(480, 800, 1105))}
<div class="words" data-ink><h2 class="giant" id="veil-h">{cast("Then", "the veil")}</h2><p class="flow">{inc[0]}, {inc[1].lower()}, {inc[2].lower()}, {inc[3].lower()}, {inc[4].lower()} and a {inc[5].lower()} are all part of the bridal appointment.</p>{rise("See bridal looks", "make-up-hair#bridal")}</div>''', "veil", label="veil-h")
    rows = [("Bride", PB["Bride · hair & makeup"], ""), ("Bridal party", PB["Bridal party · hair & makeup"], "per person"), ("Mother", PB["Mother · hair & makeup"], ""), ("Trial", PB["Bridal hair & makeup trial"], "on a weekday")]
    b += sec("noon", 12, 12.4, [[-.2, 11.9, 1.1], ["e-0.9", 12.5, 1.1]], f'''
<div class="noon-in"><h2 class="mid" data-ink id="noon-h">{cast("Prices, in plain daylight")}</h2>
<dl class="big-prices" data-ink>{"".join(f"<div><dt>{a}</dt><dd>{cast(p)}{f'<small>{s}</small>' if s else ''}</dd></div>" for a, p, s in rows)}</dl>
<div class="noon-foot" data-ink><p>All four are hair and makeup together. Travel is from $55, quoted by location.</p>{rise("Read the full price list", "our-pricing")}</div></div>''', "noon", label="noon-h")
    b += sec("studio", 14.5, 16, [[-.35, 14.2, 1.1], [.6, 15.6, 1.1], ["e-0.95", 16.2, 1.1]], f'''
<div class="words" data-ink><h2 class="mid" id="studio-h">{cast("Marike also makes", "the photograph")}</h2><p class="lead">Branding and content shoots, milestone birthdays, formals and family, with makeup, hair and creative direction in one place. For editorials and campaigns, the team works on set.</p>{rise("See the photography", "photography")}</div>
{pr("020", "(max-width: 760px) 70vw, 44vw", "p-one", "photography")}{pr("027", "(max-width: 760px) 52vw, 29vw", "p-two", "photography")}''', "studio", label="studio-h")
    b += sec("golden", 16.9, 17.8, [[-.62, 16.3, 1.1], [0, 16.95, 0, 0, 0, 0, .5], [.5, 17.4, 0, 0, 0, 0, 1], [.95, 17.98, 0, 0, 0, 0, .6], [1.2, 18.25, .2, 0, 0, 0, 0], [1.6, 18.75, 1.1]], f'''
<h2 class="sr">What clients say</h2><div class="golden-quote" data-note="[-0.12, 0.98]">{quote(0).replace("data-ink", "data-ink=\"fixed\"")}</div>{standing("111", "(max-width: 760px) 90vw, 46vw", "golden-print", True, -.62)}''', "golden", land="golden")
    b += sec("evening", 18.7, 19.5, [[-.1, 18.85, 1.1], ["e-0.9", 19.5, 1.1]], f'''
<div class="eve-top"><h2 class="giant" data-ink id="eve-h">After dark</h2><div class="words" data-ink><p class="lead">Formals, semi-formals, galas, end-of-year functions and birthdays. Polished, long-lasting looks, tailored to you.</p><p>Makeup is {PF["Makeup"]}, hairstyling from {PF["Hairstyling"]}, or both from {PF["Hair & makeup"]}.</p>{rise("See formals and events", "our-services#formals")}</div></div>
<div class="eve-row">{pr("091", "(max-width: 760px) 70vw, 27vw", "e-one")}{pr("125", "(max-width: 760px) 58vw, 20vw", "e-two")}{pr("123", "(max-width: 760px) 58vw, 20vw", "e-three")}{pr("095", "(max-width: 760px) 70vw, 24vw", "e-four")}</div>
<p class="eve-all" data-ink>{rise(f"All {n_port} photographs in the portfolio", "make-up-hair")}</p>''', "evening", label="eve-h")
    b += sec("words", 19.8, 20.2, [[0, 19.8, 1.1], ["e-1", 20.2, 1.1]], f'''<h2 class="sr">More from clients</h2>{quote(1, "q-one")}{quote(2, "q-two")}{quote(3, "q-three")}''', "stars")
    b += ending(20.4, 20.8, "night", "Tell us your date", f'Send us your date, where you’ll be and who we’re looking after. {mdg.EXTRAS["deposit"].split(".")[0]}.')
    return page("index", b, wake=4.35)
BUILD["index"] = index

# ------------------------------------------------------------------ about: early morning
def about():
    T = {k: (n, role, full, alt, ps) for k, n, role, full, alt, ps in mdg.TEAM}
    b = sec("top", 6.4, 6.7, [[0, 6.45, 0, 0, 0, -.2], [.35, 6.75, 0, 0, 0, -.2], [1.2, 7.0, 1.1]], f'''
<div class="page-words" data-ink><h1>{cast("Our MDG", "Story")}</h1><p class="lead">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p></div>
{standing("", "(max-width: 760px) 50vw, 27vw", "page-print", src="img/team-marike.jpg", alt=T["marike"][3])}''', "hero page-hero", land="mist", first=True)
    b += sec("story", 6.95, 7.6, [[-.1, 6.95, 1.1], ["e-0.8", 7.6, 1.1]], f'''
<div class="story" data-ink><h2 class="sr">Marike’s story</h2>
<p class="flow">I’m Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I’ve built my career through personal connections, word of mouth recommendations and a love for the craft.</p>
<p class="flow in-1">Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
<div class="two"><p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots. Alongside me are Emma, Alyssa and Darlene, each bringing their own skills and care, whether we’re getting one client ready or looking after a whole bridal party.</p>
<p>Our signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p></div></div>''', "story-sec")
    people = ""
    for i, k in enumerate(("marike", "alyssa", "darlene", "emma")):
        n, role, full, alt, ps = T[k]
        im = pr("129", "(max-width: 760px) 92vw, 50vw", "wide") if k == "marike" else pr_file(f"img/team-{k}.jpg", alt, "(max-width: 760px) 78vw, 34vw")
        people += f'<article class="person p{i}" id="{k}">{im}<div class="words" data-ink><h3 class="giant">{cast(n)}</h3><p class="role">{role}</p>{"".join(f"<p>{p}</p>" for p in ps)}</div></article>'
    b += sec("team", 7.4, 9.4, [[-.2, 7.4, 1.1], ["e-0.9", 9.4, 1.1]], f'<h2 class="mid team-h" data-ink id="team-h">{cast("The four of us")}</h2>{people}', "team", label="team-h")
    names = [n for _, n in mdg.BRANDS]
    b += sec("kit", 9.8, 10.2, [[-.2, 9.7, 1.1, 0, .3], ["e-0.9", 10.2, 1.1, 0, .6]], f'''<div class="kit" data-ink><h2 class="mid" id="kit-h">{cast("In the kit")}</h2><p class="flow">{", ".join(names[:-1])} and {names[-1]}.</p><p class="kit-note">We bring professional kits, an experienced eye and a calm presence, and we work with different skin textures, ages and hair types.</p></div>''', "kit-sec", label="kit-h")
    b += ending(8.2, 7.2, "mist", "Settle into the chair", "Book us for hair, makeup or both. We’ll come to you.")
    return page("about-us", b, "About", mdg.people_ld())
BUILD["about-us"] = about

# ------------------------------------------------------------------ services: dawn to night in five bands
def services():
    band = [("bridal", "Bridal", "first light"), ("hairstyling", "Hairstyling", "morning"), ("editorial", "Editorial", "noon"), ("photography", "Photography", "golden hour"), ("formals", "Formals and events", "night")]
    b = sec("top", 4.7, 4.9, [[0, 4.58, 0, 0, 0, -.2], [.4, 5.7, 0, 0, 0, -.2], [1.15, 6.3, 1.1]], f'''
<div class="page-words" data-ink="fixed-top"><h1><span>Makeup &amp; Hair</span> <span>Services in</span> <span>Brisbane</span></h1></div>
<nav class="day-nav" aria-label="Services on this page" data-ink><ul>{"".join(f'<li><a href="#{i}">{t}<small>{w}</small></a></li>' for i, t, w in band)}</ul></nav>
{standing("003", "(max-width: 760px) 50vw, 27vw", "page-print")}''', "hero page-hero svc-hero", land="dawn", first=True).replace('data-ink="fixed-top"', "data-ink")
    b += sec("bridal", 6.4, 7.1, [[-.15, 6.45, 1.1], ["e-0.9", 7.1, 1.1]], f'''
<h2 class="giant" data-ink id="bridal-h">{cast("Bridal")}</h2><div class="band b-bridal">{pr("014", "(max-width: 760px) 92vw, 42vw", "x1")}
<div class="words" data-ink><p class="lead">Wedding-day makeup and hair for brides, bridal parties and mothers, to last all day and night and suit your features and style.</p>
<p>Your appointment includes {", ".join(x.lower() for x in mdg.EXTRAS["bridal_includes"][:-1])} and a touch-up kit. {mdg.EXTRAS["bridal_trials"]}</p>
<p class="from">Bride {PB["Bride · hair & makeup"]}, bridal party {PB["Bridal party · hair & makeup"]} per person</p><p class="links">{rise("Bridal prices", "our-pricing#bridal")}{rise("Bridal portfolio", "make-up-hair#bridal")}</p></div>{pr("079", "(max-width: 760px) 80vw, 40vw", "x2")}{pr("102", "(max-width: 760px) 48vw, 22vw", "x3")}</div>''', "svc", label="bridal-h")
    b += sec("hairstyling", 8.4, 9.4, [[-.2, 8.4, 1.1], ["e-0.9", 9.4, 1.1]], f'''
<h2 class="giant right" data-ink id="hair-h">{cast("Hairstyling")}</h2><div class="band b-hair">{pr("062", "(max-width: 760px) 60vw, 27vw", "x1")}{pr("041", "(max-width: 760px) 50vw, 21vw", "x2")}{pr("130", "(max-width: 760px) 54vw, 23vw", "x3")}
<div class="words" data-ink><p class="lead">Advanced hairstyling for long and shorter styles, from brushed-out waves to pinned updos.</p><p>We’re specialists in extensions, padding and fine hair.</p><p class="from">Hairstyling from {PF["Hairstyling"]}, clip-in extension placement {PF["Clip-in extension placement"]}</p><p class="links">{rise("Hair prices", "our-pricing#formals")}{rise("Hair portfolio", "make-up-hair#hair")}</p></div></div>''', "svc", label="hair-h")
    b += sec("editorial", 11.8, 12.4, [[-.2, 11.8, 1.1, 0, .5], ["e-0.9", 12.4, 1.1, 0, .5]], f'''
<h2 class="giant" data-ink id="ed-h">{cast("Editorial")}</h2><div class="band b-ed">{pr("132", "(max-width: 760px) 80vw, 38vw", "x1")}{pr("028", "(max-width: 760px) 60vw, 29vw", "x2")}<div class="words" data-ink><p class="lead">Makeup and hair for fashion editorials, campaigns, modelling test shoots and branding shoots.</p><p>Marike has worked on advertising and fashion campaigns, and brings that editorial eye to every set.</p><p class="links">{rise("Editorial portfolio", "make-up-hair#editorial")}{rise("Talk about a shoot", "contact#enquire")}</p></div></div>''', "svc", label="ed-h")
    b += sec("photography", 16.6, 17.2, [[-.25, 16.5, 1.1], ["e-0.9", 17.15, 1.1], ["e-0.45", 17.7, 1.1]], f'''
<h2 class="giant right" data-ink id="ph-h">{cast("Photography")}</h2><div class="band b-ph">{pr("025", "(max-width: 760px) 58vw, 26vw", "x1", "photography")}<div class="words" data-ink><p class="lead">Marike photographs too: branding and content shoots, milestone birthdays, formals, family, boudoir and small weddings.</p><p>Combine it with makeup, hair and creative direction, and the whole shoot comes from one team. Sessions are quoted individually.</p><p class="links">{rise("See the photography", "photography")}</p></div>{pr("004", "(max-width: 760px) 86vw, 42vw", "x2", "photography")}</div>''', "svc", label="ph-h")
    b += sec("formals", 19, 19.8, [[-.42, 18.75, 1.1], [0, 19.05, 1.1], ["e-0.9", 19.8, 1.1]], f'''
<h2 class="giant" data-ink id="fo-h">Formals and events</h2><div class="band b-fo">{pr("105", "(max-width: 760px) 74vw, 33vw", "x1")}<div class="words" data-ink><p class="lead">Formals, semi-formals, end-of-year functions, conferences, glam bars, special occasions and birthdays.</p><p>Your appointment includes luxury skin prep, long-wearing makeup and custom lashes, personalised styling, face-framing trimming if needed, and a touch-up kit.</p><p class="from">Makeup {PF["Makeup"]}, hair and makeup from {PF["Hair & makeup"]}</p><p class="links">{rise("Formal prices", "our-pricing#formals")}{rise("Formal portfolio", "make-up-hair#formal-event")}</p></div>{pr("073", "(max-width: 760px) 58vw, 25vw", "x2")}{pr("032", "(max-width: 760px) 44vw, 20vw", "x3")}</div>''', "svc", label="fo-h")
    b += ending(20.2, 20.8, "night", "Any hour of the day", f"Tell us the occasion and where you’ll be. We travel across {mdg.AREA}.")
    return page("our-services", b, "Services")
BUILD["our-services"] = services

# ------------------------------------------------------------------ pricing: noon
def pricing():
    X = mdg.EXTRAS
    def table(cap, rows, id=""):
        r = ""
        for a, p, *n in rows:
            n = n[0] if n else ""; pre = f"<small>{n}</small> " if n == "from" else ""; post = f" <small>{n}</small>" if n and n != "from" else ""
            head, _, tail = a.partition(" · "); r += f'<tr><th scope="row">{e(head)}{f"<span> {e(tail)}</span>" if tail else ""}</th><td>{pre}<b class="cl">{p}</b>{post}</td></tr>'
        return f'<table class="prices"><caption class="sr">{cap}</caption><tbody>{r}</tbody></table>'
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    b = sec("top", 12, 12, [[0, 12, 1.1, 1]], f'''<div class="price-top" data-ink><h1>{cast("Our Price List")}</h1><p class="lead">2027 prices for makeup and hair across Brisbane and beyond.</p>
<nav aria-label="On this page"><ul class="jump"><li><a href="#bridal">Bridal</a></li><li><a href="#formals">Formals and events</a></li><li><a href="#travel">Travel and booking</a></li><li><a href="#faq">Questions</a></li></ul></nav></div>''', "price-hero", wall=1)
    b += sec("bridal", 12, 12.1, [[0, 12.05, 1.1, 1]], f'''<div class="price-grid" data-ink><div class="p-head"><h2 class="mid" id="b-h">{cast("Bridal")}</h2><p>Hair &amp; makeup for your wedding day.</p></div>{table("Bridal hair and makeup prices", mdg.BRIDAL_PRICES)}
<div class="p-side"><h3>Your bridal appointment includes</h3><ul>{li(X["bridal_includes"])}</ul></div>
<div class="p-side"><h3>Also for the wedding day</h3>{table("Bridal extras", X["bridal_extras"])}<div class="notes"><p>{X["bridal_minimum"]}</p><p>{X["bridal_trials"]}</p></div></div></div>''', "price-sec", wall=1, label="b-h")
    b += sec("formals", 12.1, 12.3, [[0, 12.2, 1.1, 1]], f'''<div class="price-grid" data-ink><div class="p-head"><h2 class="mid" id="f-h">{cast("Formals &", "events")}</h2><p>Semi-formals, formals &amp; special occasions.</p></div>{table("Formal and event prices", mdg.FORMAL_PRICES)}
<div class="p-side"><h3>Your appointment includes</h3><ul>{li(X["formal_includes"])}</ul></div></div>''', "price-sec", wall=1, label="f-h")
    ea, ph = X["early"]
    b += sec("travel", 12.3, 12.4, [[0, 12.3, 1.1, 1]], f'''<div class="price-grid" data-ink><div class="p-head"><h2 class="mid" id="t-h">{cast("Travel &", "booking")}</h2></div>{table("Travel prices", X["travel"])}<div class="p-side"><p>We come to you. {X["travel_note"]}</p></div></div>
<div class="early lt"><p class="early-a"><span>{ea[0]}</span><b>{ea[1]}</b> <i>{ea[2]}</i></p><p class="early-b">For mornings that start before the sun does.</p></div>
<div class="price-grid after" data-ink>{table("Public holidays", [ph])}<div class="p-side wide"><h3>Securing your date</h3><p class="lead">{X["deposit"]}</p>{rise("Enquire about your date", "contact#enquire")}</div></div>''', "price-sec travel", wall=1, label="t-h")
    b += sec("faq", 12.4, 12.5, [[0, 12.4, 1.1, 1], ["e-1.15", 12.5, 1.1, 1], ["e-0.75", 12.6, 1.1, 0]], f'''<div class="faq" data-ink><h2 class="mid" id="q-h">{cast("Good questions")}</h2>{"".join(f"<details{' open' if i == 0 else ''}><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>" for i, (q, a) in enumerate(mdg.FAQ))}</div>''', "price-sec", wall=1, label="q-h")
    b += ending(12.7, 13.2, "noon", "Ready when you are", "Tell us your date and who we’re looking after, and we’ll quote travel for your location.")
    return page("our-pricing", b, "Pricing", [mdg.faq_ld()])
BUILD["our-pricing"] = pricing

# ------------------------------------------------------------------ the photo walls
def wall_of(photos, group):
    out = ""; seen = set()
    for i, p in enumerate(photos):
        full = A + p["file"]; W, H = mdg.size(full); r = W / H; c = p["category"]; idt = "" if c in seen or group == "photography" else f' id="{c}"'; seen.add(c)
        got, jpg = sized(p["file"], os.path.splitext(os.path.basename(p["file"]))[0], (420, 760)); gw, gh, _ = got[-1]
        ss = ", ".join(f"{u} {x}w" for x, _, u in got)
        out += f'<li class="hang" data-cat="{c}"{idt} style="--r:{r:.3f}"><a href="{full}" data-full data-w="{W}" data-h="{H}">{SH}<picture><source type="image/webp" srcset="{ss}" sizes="(max-width: 760px) {50 if r < 1.1 else 92}vw, {round(24 * r)}vw"><img src="{jpg}" alt="{e(p["alt"])}" width="{gw}" height="{gh}" loading="lazy" decoding="async"></picture></a></li>'
    return out
VIEWER = '''<dialog class="viewer" aria-label="Photograph"><button class="v-close" type="button">Close</button><button class="v-prev" type="button" aria-label="Previous photograph"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M24 8 12 20l12 12"/></svg></button><figure><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="" width="1" height="1"><figcaption><span class="v-cap"></span><span class="v-num"></span></figcaption></figure><button class="v-next" type="button" aria-label="Next photograph"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="m16 8 12 12-12 12"/></svg></button></dialog>'''

def portfolio():
    order = [k for k, *_ in mdg.CATS]; ph = [p for k in order for p in mdg.by_cat(k)]
    fil = f'<a href="#wall" data-show="all" aria-current="true">Everything <small>{len(ph)}</small></a>' + "".join(f'<a href="#{k}" data-show="{k}">{l} <small>{len(mdg.by_cat(k))}</small></a>' for k, l, _ in mdg.CATS)
    b = sec("top", 16.7, 16.8, [[0, 16.7, 1.1, 1]], f'''<div class="folio-top" data-ink><h1>{cast("Make-up & Hair", "Portfolio")}</h1><p class="lead">Bridal, formal, event and editorial looks by the MDG team, hung where the late sun can reach them.</p></div>''', "folio-hero", wall=1)
    b += sec("wall", 16.8, 17.3, [[0, 16.8, 1.1, 1], ["e-1.1", 17.3, 1.1, 1], ["e-0.7", 17.4, 1.1, 0]], f'''<div class="filter" role="group" aria-label="Show photographs of" data-ink>{fil}<p class="filter-count sr" role="status"></p></div><h2 class="sr">Photographs</h2><ul class="hangs">{wall_of(ph, "make-up-hair")}</ul>''', "wall", wall=1)
    b += ending(17.5, 17.75, "golden", "Found your look?", "Send us your favourites with your date, and we’ll tailor it to you.")
    return page("make-up-hair", b + VIEWER, "Portfolio")
BUILD["make-up-hair"] = portfolio

def photography():
    first = "025 056 003 021 016 029 018 012 048 050 013 002 051 020 061 015 010 060 007 005 035 052 011 027 004 049 058 006 022 024 001 014 028 019".split(); last = ["032", "023"]
    num = lambda p: os.path.splitext(p["file"])[0][-3:]
    ph = sorted(mdg.PHOTOGRAPHY, key=lambda p: first.index(num(p)) if num(p) in first else 900 + last.index(num(p)) if num(p) in last else 500)
    b = sec("top", 18.45, 18.5, [[0, 18.45, 0, 0, 0, -.2], [.4, 18.55, 0, 0, 0, -.2], [1.15, 18.85, 1.1]], f'''
<div class="page-words" data-ink><h1><span>Photography</span></h1><p class="lead">Portraits, branding, milestones and small weddings, photographed by Marike de Groot.</p></div>
{standing("061", "(max-width: 760px) 50vw, 27vw", "page-print", group="photography")}''', "hero page-hero ph-hero", land="dusk", first=True)
    b += sec("eye", 18.85, 19.1, [[-.1, 18.85, 1.1], ["e-0.8", 19.05, 1.1]], f'''<div class="story" data-ink><h2 class="mid" id="eye-h">An eye for the last of the light</h2>
<div class="two"><p>Being surrounded by photographers, working at a photo studio in South Africa for four years, and on advertising and fashion campaigns, Marike developed a keen eye for striking, impactful images. What began as capturing her own makeup and hair work grew into modelling test shoots, milestone birthdays, formals, family shoots, small weddings and branding.</p>
<p>If you’d like your photo taken, for something personal or for your brand, it can be a one-stop shop, with makeup, hair and creative direction from the same team. Sessions are quoted individually.</p></div>{rise("Talk about a shoot", "contact#enquire", "big")}</div>''', "story-sec", label="eye-h")
    b += sec("wall", 19.1, 20.0, [[0, 19.1, 1.1], ["e-0.9", 20.0, 1.1]], f'''<h2 class="sr">Photographs</h2><ul class="hangs tall">{wall_of(ph, "photography")}</ul>''', "wall")
    b += ending(20.2, 20.8, "night", "Let’s make a picture", "Tell us what the photographs are for, and we’ll take it from there.", ("Enquire about a shoot", "contact#enquire"))
    return page("photography", b + VIEWER, "Photography")
BUILD["photography"] = photography

# ------------------------------------------------------------------ contact: night, until you move the sun
def contact():
    b = sec("top", 20.3, 20.4, [[0, 20.3, 0, 0, 0, 0], [.55, 20.3, .1], [1.2, 20.3, 1.1]], f'''
<div class="contact-words" data-ink><h1>Contact Us</h1><p class="reach"><a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a><a href="mailto:{mdg.EMAIL}">{mdg.EMAIL.replace("@", "@<wbr>")}</a></p></div>
<div class="dial" data-dial="20.3" hidden><svg class="arc-line" aria-hidden="true"><path d=""/></svg><div class="grip" role="slider" tabindex="0" aria-label="Choose the hour" aria-valuemin="4.4" aria-valuemax="20.8" aria-valuenow="20.3" aria-valuetext="Night"><i></i></div></div>
<p class="dial-hint" data-ink><span>Drag the sun. It’s <span class="hour-name">Night</span> here.</span></p>''', "hero contact-hero", land="night", first=True)
    b += sec("enquire", 20.4, 20.6, [[-.1, 20.4, 1.1], ["e-0.9", 20.6, 1.1]], f'''<div class="form-wrap" data-ink><div class="form-intro"><h2 class="mid" id="enq-h">Tell us about your day</h2><p>We’re mobile across {mdg.AREA}. Let us know the date, where you’ll be and who we’re looking after.</p><p>A 50% deposit secures your booking. Prices are on the <a href="our-pricing">price list</a>, and there’s more of our work on <a href="{mdg.INSTA}">Instagram</a>.</p></div>{mdg.form("Send enquiry", "send")}</div>''', "enquire", label="enq-h")
    b += sec("book", 20.6, 20.8, [[-.6, 20.6, 1.1], [.0, 20.8, .1], ["e-0.62", 20.8, 0, 0, 0, .26]], "", "end short", land="night")
    return page("contact", b, "Contact")
BUILD["contact"] = contact
