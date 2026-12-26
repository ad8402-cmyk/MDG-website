"""Builds the seven pages of Veil.   python3 build/build.py
Facts, prices, photos and search metadata come from ../shared/mdg.py; this file only decides how they are set."""
import os, sys, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
import mdg; mdg.setup(__file__)
from mdg import e, href, photo, EXTRAS, FAQ, TESTIMONIALS, TEAM, BRANDS, PHONE_DISPLAY, PHONE_HREF, EMAIL, INSTA, AREA
from PIL import Image

HERE = mdg.OUT
VER = "1"
# ------------------------------------------------------------------ images
def sized(src, name, widths, q=80):
    """Right-sized webp copies of a shared photograph, written once into img/p/."""
    os.makedirs(os.path.join(HERE, "img/p"), exist_ok=True); out = []
    with Image.open(src) as im:
        W, H = im.size
        for w in widths:
            w = min(w, W); f = f"img/p/{name}-{w}.webp"; p = os.path.join(HERE, f)
            if not os.path.exists(p): im.convert("RGB").resize((w, round(H * w / W)), Image.LANCZOS).save(p, quality=q, method=6)
            if (f, w) not in out: out.append((f, w))
    return out, W, H

def img(src_rel, name, alt, widths, sizes, lazy=True, cls="", pos=""):
    url = mdg.A + src_rel; s, W, H = sized(mdg.fs(url), name, widths)
    st = f' style="object-position:{pos}"' if pos else ""
    return (f'<picture><source type="image/webp" srcset="{", ".join(f"{f} {w}w" for f, w in s)}" sizes="{sizes}">'
            f'<img src="{url}" alt="{e(alt)}" width="{W}" height="{H}" decoding="async"{" loading=lazy" if lazy else " fetchpriority=high"}{f" class={cls}" if cls else ""}{st}></picture>')

def ph(num, sizes, group="make-up-hair", widths=(560, 1100), **k):
    p = photo(num, group); return img(p["file"], os.path.splitext(os.path.basename(p["file"]))[0], p["alt"], widths, sizes, **k)

stitch = lambda kind, cls="", extra="": f'<span class="stitch {cls}" data-stitch="{kind}" aria-hidden="true"{" " + extra if extra else ""}></span>'
label = lambda text, to, cls="": f'<a class="label {cls}" href="{to}"><span>{text}</span></a>'
link = lambda text, to: f'<a class="thread" href="{to}">{text}</a>'

# ------------------------------------------------------------------ frame
def page(key, body, crumb=None, extra_ld=(), night=False, scripts=""):
    css = f'''<link rel="preload" href="fonts/imbue-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/figtree-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/veil.css?v={VER}">
<script src="js/site.js?v={VER}" defer></script>{scripts}'''
    head = mdg.head(key, crumb, extra_ld, theme="#0f0e10" if night else "#f1efeb", scheme="dark" if night else "light", assets=css)
    if night: head = head.replace('<html lang="en-AU">', '<html lang="en-AU" class="night-page">')
    nav = "".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{mdg.PAGES[k]["nav"]}</a></li>' for k in mdg.ORDER)
    return head + f'''<body class="p-{key}{" night" if night else ""}">
<a class="skip" href="#main">Skip to content</a>
<header class="top" id="top">
  <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home"><img src="{mdg.A}img/logo.webp" width="600" height="300" alt="MDG Makeup &amp; Hair"></a>
  <nav class="quick" aria-label="Quick links"><a href="our-pricing" class="q-price">Prices</a><a href="make-up-hair" class="q-port">Portfolio</a>{label("Enquire", "contact#enquire", "small")}</nav>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span class="o">Menu</span><span class="c">Close</span></button>
</header>
<div class="menu" id="menu">
  <div class="menu-sheet"></div>
  <nav class="menu-in" aria-label="Main"><ul>{nav}</ul>
  <p><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a><a href="mailto:{EMAIL}">{EMAIL}</a></p></nav>
</div>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="foot">
  {stitch("line", "foot-line")}
  <div class="foot-in">
    <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home"><img src="{mdg.A}img/logo.webp" width="600" height="300" alt="MDG Makeup &amp; Hair" loading="lazy"></a>
    <address><a class="big" href="{PHONE_HREF}">{PHONE_DISPLAY}</a><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{INSTA}" rel="noopener">Instagram @mdg_makeup_hair</a><span>Mobile across {AREA}</span></address>
    <nav aria-label="Footer"><ul>{nav}</ul></nav>
    <p class="legal">© 2025 Marike De Groot. All Rights Reserved.</p>
  </div>
</footer>
<button class="still" type="button" aria-pressed="false" hidden><span class="pearl" aria-hidden="true"></span><span class="t">Pause movement</span></button>
</body>
</html>
'''

def closing(h, p, cls="", at='data-at=".80,.06" data-train="-.55,1.0"'):
    return f'''<section class="closing {cls}" data-veil="gather" {at}>
  {stitch("bough", "closing-bough", "data-accent")}
  <div class="closing-in"><h2>{h}</h2><p>{p}</p><div class="acts">{label("Enquire about your date", "contact#enquire")}<a class="thread" href="{PHONE_HREF}">Call {PHONE_DISPLAY}</a></div></div>
</section>'''

# ------------------------------------------------------------------ home
SWATCH = [("bridal", "tulle", "Bridal", "Bride, hair and makeup $395"), ("formals", "sequin", "Formals &amp; events", "Makeup $170, hair from $170"),
          ("editorial", "satin", "Editorial", "Campaigns and test shoots"), ("hairstyling", "silk", "Hairstyling", "Long, short, fine, extended"), ("photography", "linen", "Photography", "Portraits, branding, milestones")]
def scene():
    return '''<picture><source media="(max-aspect-ratio:1/1)" type="image/webp" srcset="img/scene-tall.webp"><source media="(max-aspect-ratio:1/1)" srcset="img/scene-tall.jpg"><source type="image/webp" srcset="img/scene-wide.webp"><img class="scene-img" src="img/scene-wide.jpg" width="2100" height="1320" fetchpriority="high" decoding="async" alt="''' + e(photo("011")["alt"]) + '''"></picture>
    <picture><source media="(max-aspect-ratio:1/1)" srcset="img/veil-tall.webp"><img class="scene-img veil-still" src="img/veil-wide.webp" width="2100" height="1320" decoding="async" alt=""></picture>'''

def index():
    quotes = "".join(f'<figure class="note n{i}"><blockquote><p>{e(q)}</p></blockquote><figcaption>{n}</figcaption></figure>' for i, (_, n, q, _a) in enumerate(TESTIMONIALS))
    sw = "".join(f'<li class="sw sw-{m}"><a href="our-services#{i}"><span class="cloth"><img src="img/cloth-{m}.webp" width="600" height="760" alt="" loading="lazy" decoding="async"></span><span class="pearl" aria-hidden="true"></span><strong>{n}</strong><span class="d">{d}</span></a></li>' for i, m, n, d in SWATCH)
    brands = ", ".join(n for _, n in BRANDS[:-1]) + " and " + BRANDS[-1][1]
    return page("index", f'''<section class="hero">
  <div class="hero-stage" data-veil="worn">
    {scene()}
  </div>
  <div class="hero-text">
    <h1><span>Mobile bridal</span> <span>makeup &amp; hair</span> <span>in Brisbane</span></h1>
    <div class="hero-foot"><p>Marike de Groot has spent 26 years in makeup and hair. She and her team come to you, across {AREA}.</p>
    <div class="acts">{label("Enquire about your date", "contact#enquire")}{link("See the price list", "our-pricing")}</div></div>
  </div>
</section>
<section class="say" data-veil="swag">
  <p class="say-big">We prepare skin thoughtfully, so it still looks and feels like skin. Then makeup that lasts, and hair styled to suit you: refined, with an editorial eye.</p>
  <div class="say-foot">{stitch("sprig", "say-sprig")}<p>Weddings, formals, events and editorial shoots. Different skin textures, ages and hair types. A calm, friendly approach, and a luxury professional kit.</p>{link("Meet the team", "about-us")}</div>
</section>
<section class="bridal">
  <figure class="b-main" data-veil="cover">{ph("056", "(max-aspect-ratio:1/1) 92vw, 48vw", widths=(700, 1105))}</figure>
  <div class="b-text"><h2>Bridal hair and makeup</h2>
    <p>For brides, bridal party and mothers. Soft and natural or something more striking, suited to your features, and made to last all day and night.</p>
    <p>Every bridal appointment includes luxury skin prep, premium lashes, hair padding, body glow and a touch-up kit. We place your veil, too.</p>
    <div class="acts">{link("Bridal in detail", "our-services#bridal")}{link("Bridal portfolio", "make-up-hair#bridal")}</div></div>
  <figure class="b-side through">{ph("046", "(max-aspect-ratio:1/1) 56vw, 24vw")}</figure>
  <figure class="b-low through">{ph("139", "(max-aspect-ratio:1/1) 80vw, 34vw")}</figure>
</section>
<section class="swatches"><h2>Five kinds of work</h2><ul>{sw}</ul></section>
<section class="words"><h2>Kind words</h2>{stitch("line", "words-line")}<div class="notes">{quotes}</div></section>
<section class="hands">
  <figure class="through">{img("img/team-marike.jpg", "team-marike", TEAM[0][4], (668,), "(max-aspect-ratio:1/1) 84vw, 36vw")}</figure>
  <div><h2>Marike, Alyssa, Darlene and Emma</h2><p>{e(TEAM[0][5][0])}</p><p>Alyssa, Marike’s daughter, has worked alongside her since she was 16. Darlene and Emma complete the team.</p><p class="acts">{link("Our MDG story", "about-us")}</p>
  <p class="kit">In the kit: {e(brands)}.</p></div>
</section>
{closing("Tell us about your day", "The date, the place and who we are looking after. We will come to you.")}''')

# ------------------------------------------------------------------ about
def about():
    team = ""
    for i, (k, n, role, _f, alt, ps) in enumerate(TEAM):
        team += f'''<article class="who w{i}"><figure class="through">{img(f"img/team-{k}.jpg", f"team-{k}", alt, (560, 1000), "(max-aspect-ratio:1/1) 86vw, 40vw")}</figure>
  <div><h3>{n}</h3><p class="role">{role}</p>{"".join(f"<p>{e(p)}</p>" for p in ps)}</div></article>'''
    return page("about-us", f'''<section class="story">
  <figure class="story-pic" data-veil="cover" data-from="scroll">{img("img/about-story.jpg", "about-story", "Black-and-white photo of the team touching up a model in a couture feathered bridal gown on a fashion shoot", (760, 1440), "(max-aspect-ratio:1/1) 100vw, 52vw", lazy=False)}</figure>
  <div class="story-text"><h1>Our MDG story</h1>
  <p class="lead">From understanding polish to something more striking, we begin with you: your features, your hair, your style.</p>
  <p>MDG is a mobile makeup and hair team led by Marike de Groot. We look after brides, formals, events and editorial shoots across {AREA}.</p></div>
</section>
<section class="thread-years"><h2>Twenty-six years on one thread</h2>
  <div class="places">{stitch("vine", "places-vine")}<ol><li><strong>South Africa</strong><span>Makeup and hair, and four years behind the camera at a photo studio.</span></li><li><strong>Melbourne</strong><span>The same work, a new city.</span></li><li><strong>Brisbane</strong><span>Home of MDG, and a team of four that travels to you.</span></li></ol></div>
</section>
<section class="team" data-veil="swag" data-knots="[[[0,0.52,0],[0.42,0.80,0.06],[1,1.08,-0.02]],[[0,0.3,0],[0.5,0.72,0.03],[1,1.12,-0.02]]]"><h2>The hands behind the work</h2>{team}</section>
<section class="kit-list"><h2>What we carry</h2><p>{" ".join(f"<span>{e(n)}</span>" for _, n in BRANDS)}</p></section>
{closing("We will come to you", "Trials are held on weekdays, and we travel across " + AREA + ".")}''', "About", mdg.people_ld())

# ------------------------------------------------------------------ services
def services():
    L = [("bridal", "tulle", "Bridal", "110", "Bridal makeup and hair for brides, bridal party and mothers, with trials on weekdays.",
          ["Makeup that lasts all day and night, suited to your features and style: natural and soft, or more striking.", "The appointment includes " + ", ".join(x.lower() for x in EXTRAS["bridal_includes"][:-1]) + " and a touch-up kit."],
          "Bride, hair and makeup $395", [("Bridal prices", "our-pricing#bridal"), ("Bridal portfolio", "make-up-hair#bridal")]),
         ("formals", "sequin", "Formals &amp; events", "091", "Formals, semi-formals, galas and corporate events.",
          ["End-of-year functions, conferences, glam bars, special occasions and birthdays. Polished, long-lasting looks, tailored to you.", "Luxury skin prep, long-wearing makeup, custom lashes and personalised styling are included, with a touch-up kit."],
          "Makeup $170, hair from $170, both from $340", [("Formal prices", "our-pricing#formals"), ("Formal portfolio", "make-up-hair#formal-event")]),
         ("editorial", "satin", "Editorial", "021", "Makeup and hair for fashion editorials, campaigns, modelling test shoots and branding shoots.",
          ["Marike’s own background takes in advertising and fashion campaigns, on both sides of the camera."],
          "Ask us for a quote", [("Ask about a shoot", "contact#enquire"), ("Editorial portfolio", "make-up-hair#editorial")]),
         ("hairstyling", "silk", "Hairstyling", "137", "Advanced styling for long hair and shorter hair.",
          ["We specialise in extensions, padding and fine hair: waves, updos and braids."],
          "From $170, clip-in placement +$30", [("Hair prices", "our-pricing#formals"), ("Hair portfolio", "make-up-hair#hair")]),
         ("photography", "linen", "Photography", None, "Photographs by Marike, on their own or together with makeup, hair and creative direction.",
          ["Branding and content, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots."],
          "One stop: makeup, hair and camera", [("See photography", "photography"), ("Ask about a shoot", "contact#enquire")])]
    out = ""
    for i, (id_, mat, name, num, lead, ps, price, links) in enumerate(L):
        pic = ph(num, "(max-aspect-ratio:1/1) 86vw, 26vw") if num else ph("016", "(max-aspect-ratio:1/1) 86vw, 26vw", group="photography")
        out += f'''<article class="length m-{mat}" id="{id_}" data-m="{i}"><h2><button type="button" aria-expanded="true" aria-controls="{id_}-in"><span>{name}</span></button></h2>
  <div class="inner" id="{id_}-in"><div class="inner-w"><figure>{pic}</figure><div class="tx"><p class="lead">{lead}</p>{"".join(f"<p>{p}</p>" for p in ps)}<p class="price">{price}</p><p class="acts">{"".join(link(t, h) for t, h in links)}</p></div></div></div></article>'''
    return page("our-services", f'''<section class="svc-top" data-veil="swag" data-knots="[[[0,0.44,-0.02],[0.45,0.74,0.05],[1,1.05,-0.03]],[[0,0.2,0],[0.5,0.7,0.03],[1,1.12,-0.03]]]"><h1>Makeup &amp; hair services in Brisbane</h1><p>Five kinds of work, one team. We come to you, across {AREA}.</p></section>
<section class="lengths" aria-label="Services">{out}</section>
<section class="svc-note"><p class="svc-big">We bring a luxury professional kit, a calm and friendly approach, and care for different skin textures, ages and hair types.</p><p class="acts">{label("Enquire about your date", "contact#enquire")}{link("See the price list", "our-pricing")}</p></section>
{closing("Not sure what you need?", "Tell us the occasion and how many people we are looking after, and we will help you plan it.")}''', "Services", scripts=f'\n<script src="js/fabric.js?v={VER}" defer></script>')

# ------------------------------------------------------------------ pricing
def table(cap, rows, id_=""):
    tr = ""
    for r in rows:
        n, p, u = r[0], r[1], r[2] if len(r) > 2 else ""
        a = f'<small>{u}</small> ' if u == "from" else ""; b = f' <small>{u}</small>' if u and u != "from" else ""
        tr += f'<tr><th scope="row">{e(n)}</th><td>{a}<b>{p}</b>{b}</td></tr>'
    return f'<table><caption class="vh">{cap}</caption><thead class="vh"><tr><th scope="col">Service</th><th scope="col">Price</th></tr></thead><tbody>{tr}</tbody></table>'

def pricing():
    X = EXTRAS; inc = lambda L: "<ul class=inc>" + "".join(f"<li>{e(x)}</li>" for x in L) + "</ul>"
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    return page("our-pricing", f'''<section class="price-top"><h1>Our price list</h1><p>2027 prices for makeup and hair, wherever we meet you in {AREA}.</p></section>
<section class="order" aria-label="Prices"><div class="card" data-veil="gather" data-at="1.012,-.012" data-spread=".075" data-lean=".02">{stitch("frame", "card-frame")}
  <div class="card-in">
  <section id="bridal" class="half"><h2>Bridal</h2><p class="sub">Hair and makeup for your wedding day.</p>{table("Bridal prices", mdg.BRIDAL_PRICES)}
    <h3>Included</h3>{inc(X["bridal_includes"])}<p class="fine">{X["bridal_minimum"]} {X["bridal_trials"]}</p></section>
  <section id="formals" class="half"><h2>Formals &amp; events</h2><p class="sub">Semi-formals, formals and special occasions.</p>{table("Formal and event prices", mdg.FORMAL_PRICES)}
    <h3>Included</h3>{inc(X["formal_includes"])}</section>
  <section id="travel" class="wide"><h2>Travel &amp; booking</h2><div class="three">
    <div><h3>Travel</h3>{table("Travel", X["travel"])}<p class="fine">{X["travel_note"]}</p></div>
    <div><h3>Bridal extras</h3>{table("Bridal extras", X["bridal_extras"])}</div>
    <div><h3>Early starts and public holidays</h3>{table("Early starts and public holidays", X["early"])}</div></div>
    <p class="deposit">{X["deposit"]}</p></section>
  </div></div></section>
<section class="faq" id="faq"><h2>Before you book</h2><div>{faq}</div></section>
{closing("Hold your date", "Send us the date and the place, and we will quote travel by location.")}''', "Pricing", [mdg.faq_ld()])

# ------------------------------------------------------------------ salon hang (portfolio, photography)
# Each row: size of every photograph against its neighbours, and how far it hangs below the rail (vw).
# The last list says how the same row breaks into lines on a phone. Photographs are never cropped.
ROWS = [((1.45, .82, 1.0), (0, 7, 1.6), (1, 2)), ((.92, 1.12, .8, 1, .86, 1.08), (2.4, 0, 3.6, .8, 3, 1.2), (3, 3)),
        ((.84, 1.0, 1.3, .8), (4.4, 1.4, 0, 6), (2, 2)), ((1.1, .84, 1, .8, 1.16), (0, 3.4, 1, 4.6, .4), (3, 2)),
        ((.8, 1.06, .9, 1.14, .84, .96), (3, .6, 2.6, 0, 3.4, 1.4), (3, 3))]
LINES = {1: (1,), 2: (2,), 3: (1, 2), 4: (2, 2), 5: (3, 2), 6: (3, 3)}
def salon(photos):
    left = [dict(p) for p in photos]; out = ""; n = 0
    for p in left:
        with Image.open(mdg.fs(mdg.A + p["file"])) as im: p["w"], p["h"] = im.size
    while left:
        size, drop, lines = ROWS[n % len(ROWS)]; k = min(len(size), len(left)); n += 1
        if len(left) - k == 1: k = k - 1 if k > 3 else k + 1            # never leave one photograph alone on the last row
        size, drop = (size * 2)[:k], (drop * 2)[:k]; lines = lines if sum(lines) == k else LINES[k]
        big = max(range(k), key=lambda i: size[i]); best = max(range(min(k + 2, len(left))), key=lambda i: min(left[i]["w"], left[i]["h"] * 1.2))
        star = left.pop(best); row = [star if i == big else left.pop(0) for i in range(k)]
        room = 1 if k >= 3 else .62; tot = sum(p["w"] / p["h"] * z for p, z in zip(row, size)); cells = ""; i = 0
        for ln in lines:
            part = range(i, i + ln); mt = sum(row[j]["w"] / row[j]["h"] for j in part)
            for j in part:
                p = row[j]; d = p["w"] / p["h"] * size[j] / tot * room; m = p["w"] / p["h"] / mt
                cells += (f'<a class="ph through" href="{mdg.A + p["file"]}" style="--d:{d:.4f};--o:{drop[j]};--m:{m:.4f};--g:{ln - 1}">' + img(p["file"], os.path.splitext(os.path.basename(p["file"]))[0], p["alt"], (420, 860), f"(max-width:700px) {max(10, round(m * 93))}vw, {max(8, round(d * 88))}vw") + "</a>")
            i += ln
        out += f'<div class="row" style="--n:{k - 1}">{cells}</div>'
    return out

VIEWER = '''<dialog class="viewer" aria-label="Photo viewer"><figure><img alt="" width="1200" height="1600" src="data:image/gif;base64,R0lGODlhAQABAAAAACwAAAAAAQABAAA="><figcaption></figcaption></figure>
<button class="v-close" type="button">Close</button><button class="v-prev" type="button">Previous</button><button class="v-next" type="button">Next</button></dialog>'''

def portfolio():
    tabs = '<a href="#all" aria-current="true" data-f="all">All</a>' + "".join(f'<a href="#{k}" data-f="{k}">{e(l)}</a>' for k, l, _ in mdg.CATS)
    groups = "".join(f'<section class="group" id="{k}"><header><h2>{e(l)}</h2><p>{e(s)}</p></header>{salon(mdg.by_cat(k))}</section>' for k, l, s in mdg.CATS)
    return page("make-up-hair", f'''<section class="port-top" data-veil="swag" data-knots="[[[0,-0.04,0.02],[0.46,0.42,0.10],[1,0.74,-0.03]],[[0,-0.1,0],[0.5,0.52,0.05],[1,1.1,-0.02]]]"><h1>Make-up &amp; hair portfolio</h1><p>Brides, bridal parties, formals, editorial and hair. Touch any photograph to see it whole.</p></section>
<nav class="filter" aria-label="Filter by category">{tabs}</nav><p class="vh" role="status" id="f-status"></p>
<div class="salon" id="all">{groups}</div>{VIEWER}
{closing("See yourself here?", "Send us a photo you love and the date, and we will take it from there.")}''', "Portfolio")

def photography():
    ORDER = ["029", "006", "020"]; P = [p for p in mdg.PHOTOGRAPHY if p["file"][-7:-4] != "029"]
    first = [photo(n, "photography") for n in ("016", "058", "007", "028", "056", "031", "003", "050", "013", "025")]; P = first + [p for p in P if p not in first]
    bw = photo("029", "photography")
    return page("photography", f'''<section class="ph-top"><figure data-veil="cover" data-from="scroll" data-side="right">{img(bw["file"], "photography-029", bw["alt"], (700, 1199), "(max-aspect-ratio:1/1) 100vw, 50vw", lazy=False)}</figure>
  <div class="ph-text"><h1>Photography</h1><p class="lead">Marike is behind the camera as well as the brush: four years in a photo studio in South Africa, and advertising and fashion campaigns.</p></div></section>
<section class="ph-what"><h2>What Marike photographs</h2><ul><li>Branding and content</li><li>Milestone birthdays</li><li>Formals</li><li>Family</li><li>Boudoir</li><li>Small weddings</li><li>Modelling test shoots</li></ul>
  <p>Book the camera on its own, or together with makeup, hair and creative direction, as a one-stop shop.</p><p class="acts">{label("Ask about a shoot", "contact#enquire")}</p></section>
<div class="salon">{salon(P)}</div>{VIEWER}
{closing("Sit for Marike", "Tell us what the pictures are for, and we will plan the makeup, the hair and the light.")}''', "Photography", night=True)

def contact():
    return page("contact", f'''<section class="inv-wrap"><div class="inv" data-veil="gather" data-at="-.012,-.01" data-spread=".075" data-train="-.30,1.3">
  <span class="emboss" aria-hidden="true"></span>
  <div class="inv-in"><h1>Contact us</h1><p class="lead">For your wedding, your formal, your event or your shoot. We come to you, across {AREA}.</p>
  <dl><div><dt>Call</dt><dd><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></dd></div><div><dt>Email</dt><dd><a href="mailto:{EMAIL}">info@<wbr>mdgmakeuphairbrisbane<wbr>.com.au</a></dd></div><div><dt>Instagram</dt><dd><a href="{INSTA}" rel="noopener">@mdg_makeup_hair</a></dd></div></dl></div>
</div></section>
<section class="reply" id="enquire"><div class="reply-card">{stitch("frame", "card-frame")}<h2>Your enquiry</h2><p class="lead">Tell us the date, the place and who we are looking after.</p>{mdg.form("Send enquiry", "label")}</div>
<aside><figure class="through">{ph("103", "(max-aspect-ratio:1/1) 86vw, 28vw")}</figure><p>A 50% deposit secures your booking. Trials are held on weekdays.</p>{link("See the price list", "our-pricing")}</aside></section>''', "Contact", scripts='\n<script src="../shared/enquiry.js" defer></script>')

mdg.write({"index": index, "about-us": about, "our-services": services, "our-pricing": pricing, "make-up-hair": portfolio, "photography": photography, "contact": contact})
