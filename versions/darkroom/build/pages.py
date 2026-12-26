"""The six inner pages of the Darkroom design."""
import random
from parts import *

BRIDAL, FORMAL = mdg.BRIDAL_PRICES, mdg.FORMAL_PRICES
P = lambda n, g="make-up-hair": photo(n, g)
def wash(items): return '<ul class="ticks">' + "".join(f'<li>{mark("tick", 44, 40, 6, 11 + i, "")}{e(x)}</li>' for i, x in enumerate(items)) + "</ul>"

# ---------------------------------------------------------------- about
def about():
    hang = ""
    for i, (k, n, role, full, alt, bio) in enumerate(mdg.TEAM):
        hang += f'''<li class="hang"><div class="peg" aria-hidden="true"></div><figure class="print card">{prnt(k, alt, sizes="(max-width: 860px) 70vw, 22vw", extra=' draggable="false"')}<span class="hand" aria-hidden="true">{n}</span></figure>
  <div class="bio"><h3>{n}</h3><p class="role">{role}</p>{"".join(f"<p>{e(b)}</p>" for b in bio)}</div></li>'''
    brands = "".join(f"<li>{e(b)}</li>" for _, b in mdg.BRANDS)
    body = f'''<section class="story" aria-labelledby="h1">{CORD}
  <h1 id="h1">Our MDG story</h1>
  <figure class="print story-pic" data-test>{prnt("story", "Black-and-white photo of the backstage team touching up a model in a couture feathered bridal gown", lazy=False, sizes="(max-width: 860px) 86vw, 42vw")}</figure>
  <div class="story-text">
    <p class="lead">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p>
    <p>I'm Marike, founder of MDG Makeup &amp; Hair. With 26 years in the industry, I've built my career through personal connections, word of mouth recommendations and a love for the craft. Long before there were followers, there were clients trusting me with their biggest occasions. That trust still means everything.</p>
    <p>Today, MDG is a Brisbane-based mobile hair and makeup team, working across bridal, formals, special occasions, corporate events and editorial shoots.</p>
  </div>
</section>
<section class="line" aria-labelledby="team-h"><h2 id="team-h">Meet the team</h2>
  <div class="line-wrap" data-line><svg class="line-svg" aria-hidden="true"></svg><ul class="hangs">{hang}</ul></div>
</section>
<section class="polish" aria-labelledby="pol-h">
  <h2 id="pol-h">Refined beauty with an editorial influence</h2>
  <div><p>Thoughtfully prepared skin, makeup that feels comfortable and looks stunning, with beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p>
  <p>We bring professional kits, an experienced eye and a calm presence to your preparations, understanding different skin textures, ages and hair types.</p>
  <p class="go"><a href="make-up-hair">Look through the portfolio</a> <a href="our-services">See what we do</a></p></div>
</section>
<section class="kit" aria-labelledby="kit-h"><h2 id="kit-h">What is in the kit</h2><ul>{brands}</ul></section>'''
    return page("about-us", body, crumb="About", extra_ld=mdg.people_ld(), scripts=("js/line.js",))

# ---------------------------------------------------------------- services
def services():
    S = [
        ("bridal", "Bridal", "Bridal makeup and hair",
         ["For brides, the bridal party and mothers. Makeup is made to last all day and night, and to suit your features and your style.",
          "Trials are held on weekdays, and we can come to you for those too, with travel added."],
         EXTRAS["bridal_includes"], [("Bride, hair & makeup", "$395"), ("Bridal party, hair & makeup", "$275 each"), ("Trial, hair & makeup", "$300")], "our-pricing#bridal", "All bridal prices",
         [("014",), ("052",), ("003",), ("019",), ("056",), ("128",), ("072",), ("127",), ("079",), ("093",)]),
        ("formals", "Formals & events", "Formals, galas and corporate",
         ["Formals and semi-formals, end-of-year functions, conferences, glam bars, birthdays and every other special occasion.", "Polished, long-lasting looks tailored to you."],
         EXTRAS["formal_includes"], [("Makeup", "$170"), ("Hairstyling", "from $170"), ("Hair & makeup", "from $340")], "our-pricing#formals", "All formal and event prices",
         [("091",), ("031",), ("073",), ("050",), ("051",), ("095",), ("032",), ("125",), ("105",), ("120",), ("013",)]),
        ("editorial", "Editorial", "Editorial makeup and hair",
         ["Fashion editorials, campaigns, modelling test shoots and branding shoots.", "Marike can also photograph the shoot, with makeup, hair and creative direction in one booking."],
         None, None, "contact#enquire", "Tell us about your shoot",
         [("028",), ("022",), ("114",), ("121",), ("027",), ("113",), ("006",), ("117",), ("096",), ("024",), ("119",)]),
        ("hairstyling", "Hairstyling", "Hairstyling, extensions and padding",
         ["Advanced styling for long and shorter hair. Extensions, padding and fine hair are our speciality.", "Hair for formals and events is from $170, and clip-in placement is an extra $30."],
         None, [("Hairstyling", "from $170"), ("Clip-in extension placement", "+$30"), ("Extra-long / very thick hair", "+$30")], "our-pricing#formals", "All hairstyling prices",
         [("041",), ("062",), ("135",), ("046",), ("001",), ("130",), ("043",), ("061",), ("017",), ("122",), ("067",), ("137",)]),
        ("photography", "Photography", "Photography by Marike",
         ["Branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots.", "Book the photographs with makeup, hair and creative direction, and it is all taken care of in one place."],
         None, None, "photography", "See Marike's photographs",
         [("020", "p"), ("013", "p"), ("041", "p"), ("018", "p"), ("016", "p"), ("033", "p"), ("039", "p"), ("049", "p"), ("004", "p"), ("048", "p")]),
    ]
    out = ""
    for i, (id_, n, h2, paras, inc, prices, link, lt, pics) in enumerate(S):
        fs = "".join(fr(P(x[0], "photography" if len(x) > 1 else "make-up-hair"), lazy=i > 0) for x in pics)
        pr = f'<dl class="mini">{"".join(f"<div><dt>{e(a)}</dt><dd>{b}</dd></div>" for a, b in prices)}</dl>' if prices else ""
        inc_ = f"<h3>What is included</h3>{wash(inc)}" if inc else ""
        cls = "svc has-inc" if inc else "svc"
        out += f'''<section class="{cls}" id="{id_}" aria-labelledby="{id_}-h">
  <div class="run" data-run data-set tabindex="-1"><div class="run-in"><ul class="strip" aria-label="{e(n)} photos">{fs}</ul><i class="nw nw-inv" aria-hidden="true"></i><i class="nw nw-or" aria-hidden="true"></i><i class="nw nw-edge" aria-hidden="true"></i><i class="nw-line" aria-hidden="true"></i></div></div>
  <div class="svc-in"><h2 id="{id_}-h">{e(h2)}</h2><div class="svc-text">{"".join(f"<p>{e(x)}</p>" for x in paras)}{pr}<p class="go"><a href="{link}">{e(lt)}</a></p></div>{f'<div class="svc-inc">{inc_}</div>' if inc else ""}</div>
</section>'''
    body = f'''<section class="svc-top" aria-labelledby="h1">{CORD}<h1 id="h1">Makeup &amp; hair services in Brisbane</h1><p>We come to you across Greater Brisbane &amp; surrounds, whether it is one person getting ready or a whole bridal party.</p></section>
{out}'''
    return page("our-services", body, crumb="Services", scripts=("js/strips.js",))

# ---------------------------------------------------------------- pricing
def pricing():
    n_ = [0]
    def row(name_, price, data, note="", qty=0, frm=False, id_=""):
        n_[0] += 1; k = f"t{n_[0]}"
        step = f'''<span class="step" data-step hidden><button type="button" aria-label="One fewer: {e(name_)}">&minus;</button><output aria-label="How many">1</output><button type="button" aria-label="One more: {e(name_)}">+</button></span>''' if qty else ""
        return f'''<li class="row"><input type="checkbox" id="{k}" data-name="{e(name_)}" data-price="{data}"{' data-from="1"' if frm else ""}{f' data-k="{id_}"' if id_ else ""}><label for="{k}"><span class="bx" aria-hidden="true">{mark("tick", 50, 46, 8, n_[0] + 30, "")}</span><span class="nm">{e(name_)}{f"<small>{e(note)}</small>" if note else ""}</span><span class="pr">{price}</span></label>{step}</li>'''
    b = [row("Bride, hair & makeup", "$395", 395, id_="bridal"), row("Bridal party, hair & makeup", "$275", 275, "per person", 1, id_="bridal"), row("Mother, hair & makeup", "$260", 260, qty=1, id_="bridal"),
         row("Bride, makeup only", "$200", 200, "with a group booking", id_="single"), row("Bride, hair only", "$200", 200, "with a group booking", id_="single"), row("Bridal hair & makeup trial", "$300", 300, "weekdays", id_="trial")]
    bx = [row("Flower girl", "$95", 95, qty=1, id_="bridal"), row("Extra-long / very thick bridal hair", "+$35", 35, qty=1), row("Bridal party clip-in placement", "+$35", 35, "per person", 1)]
    f = [row("Makeup", "$170", 170, qty=1, id_="formal"), row("Hairstyling", "from $170", 170, qty=1, frm=True, id_="formal"), row("Hair & makeup", "from $340", 340, qty=1, frm=True, id_="formal"),
         row("Extra-long / very thick hair", "+$30", 30, qty=1), row("Clip-in extension placement", "+$30", 30, qty=1)]
    t = [row("Start before 6:00 am", "+$100", 100, "per artist", 1), row("Public holiday", "+15%", "15%")]
    ul = lambda r: f'<ul class="rows">{"".join(r)}</ul>'
    faq = "".join(f"<div><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in mdg.FAQ)
    body = f'''<section class="order" aria-labelledby="h1">{CORD}
  <div class="env"><div class="flap" aria-hidden="true"></div>
  <form class="sheet-form" data-est novalidate>
    <div class="env-head"><h1 id="h1">Our price list</h1><p>2027 prices for Greater Brisbane &amp; surrounds. <span class="js-only">Tick what you need and the estimate adds up as you go.</span></p></div>
    <div class="env-cols"><div class="env-form">
      <section id="bridal" aria-labelledby="pb"><h2 id="pb">Bridal</h2><p>Hair &amp; makeup for your wedding day.</p>{ul(b)}
        <p class="inc"><b>Every bridal appointment includes</b> {", ".join(x[0].lower() + x[1:] for x in EXTRAS["bridal_includes"])}.</p>
        <h3>Bridal extras</h3>{ul(bx)}
        <p class="inc">{e(EXTRAS["bridal_minimum"])} {e(EXTRAS["bridal_trials"])}</p></section>
      <section id="formals" aria-labelledby="pf"><h2 id="pf">Formals &amp; events</h2><p>Semi-formals, formals &amp; special occasions.</p>{ul(f)}
        <p class="inc"><b>Your appointment includes</b> {", ".join(x[0].lower() + x[1:] for x in EXTRAS["formal_includes"])}.</p></section>
      <section id="travel" aria-labelledby="pt"><h2 id="pt">Travel &amp; booking</h2>
        <dl class="plain"><div><dt>Mobile travel<small>quoted by location</small></dt><dd>from $55</dd></div></dl><p class="inc first">{e(EXTRAS["travel_note"])}</p>
        <h3>Early starts &amp; public holidays</h3>{ul(t)}
        <p class="inc"><b>Securing your date</b> {e(EXTRAS["deposit"])}</p></section>
    </div>
    <aside class="est" aria-labelledby="est-h"><div class="est-in"><h2 id="est-h">Your estimate</h2><ul class="est-list"></ul><p class="est-empty">Nothing ticked yet.</p>
      <p class="est-total"><span class="est-from">From</span> <output aria-live="polite">$0</output></p>
      <p class="est-warn" role="status" hidden>{e(EXTRAS["bridal_minimum"])}</p>
      <p class="est-note">An estimate from the prices listed here. Travel is extra, from $55, quoted by location, with parking and tolls additional.</p>
      <p class="est-act"><a class="btn" href="contact#enquire" data-send>Send with an enquiry</a><button type="button" data-clear>Clear</button></p></div></aside>
    </div>
  </form></div>
</section>
<section class="faq" id="faq" aria-labelledby="faq-h"><h2 id="faq-h">Asked before booking</h2><div class="faq-in">{faq}</div></section>'''
    return page("our-pricing", body, crumb="Pricing", extra_ld=[mdg.faq_ld()], scripts=("js/pricing.js",))

# ---------------------------------------------------------------- portfolio
PICKS = {"076": ringed("Veil", 51), "044": ticked(3), "093": ringed("", 52), "056": ticked(8), "109": ringed("Gold", 53), "138": ringed("Together", 54), "079": ringed("Bridal party", 55, True), "091": ringed("Formal", 56), "118": ringed("Waves", 57),
         "073": ticked(12), "032": ringed("Red lip", 58), "028": ringed("Editorial", 59), "114": ticked(14), "113": ringed("", 60, True), "041": ringed("Hair up", 61), "135": ringed("Fresh flowers", 62), "062": ticked(15), "077": ringed("Pinned", 63)}
def cells(frames): return sum(2 if 'class="fr wide"' in f else 1 for f in frames)
def portfolio():
    strips = []; first = {}
    for c, label, _ in mdg.CATS:
        ps = mdg.by_cat(c); tot = sum(2 if sz(f"img/s/{name(p)}.webp")[0] / sz(f"img/s/{name(p)}.webp")[1] > 1.2 else 1 for p in ps); k = max(1, round(tot / 12)); target = tot / k
        cur, n = [], 0
        for p in ps:
            f = fr(p, PICKS.get(name(p)[-3:], "")); cur.append(f)
            if cells(cur) >= target - .4 and n < k - 1: strips.append(strip(cur, c, f"{label}")); cur = []; n += 1
        if cur: strips.append(strip(cur, c, label))
    btn = '<button type="button" data-f="" aria-pressed="true">Everything</button>' + "".join(f'<button type="button" data-f="{c}" aria-pressed="false">{e(l)}</button>' for c, l, _ in mdg.CATS)
    seen = set()
    def anchor(s):
        c = s.split('data-cat="')[1].split('"')[0]
        if c in seen: return s
        seen.add(c); return s.replace('<ul class="strip"', f'<ul class="strip" id="{c}"', 1)
    strips = [anchor(s) for s in strips]
    body = f'''<section class="port" aria-labelledby="h1">{CORD}
  <h1 id="h1"><span class="nb">Make-up</span> &amp; hair portfolio</h1>
  <div class="port-bar"><div class="filters" role="group" aria-label="Show">{btn}</div>
  <p class="how"><span class="how-m">Drag the film around. Press a frame to open it.</span><span class="how-t">Swipe a strip, tap a frame, or press and hold for the loupe.</span><span class="how-p">Open any frame to see it full size.</span></p></div>
  <p class="sr" role="status" data-count></p>
  {table(strips, "all")}
</section>
<section class="next"><h2>Seen a look you like?</h2><p>Mention the number on the film when you enquire.</p><p class="go"><a href="contact#enquire">Enquire about your date</a> <a href="our-pricing">See the prices</a></p></section>'''
    return page("make-up-hair", body, crumb="Portfolio", scripts=("js/table.js", "js/filter.js"))

# ---------------------------------------------------------------- photography
def rough(seed, n=22, j=.55):
    """The edge a filed-out negative carrier leaves: a black border that is never quite straight"""
    r = random.Random(seed); pts = []
    side = lambda f: [f(i / n * 100, r.uniform(0, j)) for i in range(n)]
    pts += side(lambda t, k: (t, k)) + side(lambda t, k: (100 - k * .8, t)) + side(lambda t, k: (100 - t, 100 - k)) + side(lambda t, k: (k * .8, 100 - t))
    return "polygon(" + ",".join(f"{x:.2f}% {y:.2f}%" for x, y in pts) + ")"

def ph(n, cls="", sizes="(max-width: 860px) 92vw, 46vw", seed=None):
    p = P(n, "photography"); l = f"img/l/{name(p)}.webp"; W, H = sz(l)
    return f'<a class="ph {cls}" href="{A}{p["file"]}" data-l="{l}" data-w="{W}" data-h="{H}" style="--r:{rough(seed or int(n))}"><span>{prnt("p" + n, p["alt"], sizes=sizes)}</span></a>'

def photography():
    fs = [fr(p) for p in mdg.PHOTOGRAPHY]; strips, cur = [], []
    for f in fs:
        cur.append(f)
        if cells(cur) >= 13: strips.append(strip(cur, "", "Photographs by Marike")); cur = []
    if cur: strips.append(strip(cur, "", "Photographs by Marike"))
    w, h = sz("img/p/p013.jpg")
    body = f'''<section class="enl" data-enl aria-labelledby="h1">{CORD}
  <div class="proj"><picture><source media="(max-aspect-ratio: 1/1)" srcset="img/p/p029.webp" type="image/webp"><source srcset="img/p/p013.webp" type="image/webp"><img src="img/p/p013.jpg" alt="{e(ALT("013", "photography"))}" width="{w}" height="{h}" fetchpriority="high" decoding="async"></picture><i class="orange" aria-hidden="true"></i></div>
  <h1 id="h1">Photography</h1>
  <div class="enl-ctl"><label for="focus">Focus</label><input id="focus" type="range" min="0" max="100" value="50" step="1"><button type="button" aria-pressed="false" data-neg>See the negative</button></div>
</section>
<section class="ph-say" aria-labelledby="say-h"><h2 id="say-h">By Marike de Groot</h2><div>
  <p class="lead">Being surrounded by photographers, working at a photo studio in South Africa for four years, and on various advertising and fashion campaigns, I started developing a keen eye for capturing striking, impactful images.</p>
  <p>It grew further when I moved to the small coastal town of St Francis Bay to raise my daughter. Being more isolated, I needed to capture my own makeup and hair work, and that became modelling test shoots, milestone birthdays, formals, family shoots, small weddings and branding photography.</p></div></section>
<div data-set>
<section class="ph-a" aria-labelledby="pa"><h2 id="pa">Fashion and test shoots</h2>{ph("020", "a1", "(max-width: 860px) 92vw, 56vw")}{ph("016", "a2", "(max-width: 860px) 64vw, 30vw")}{ph("025", "a3", "(max-width: 860px) 64vw, 30vw")}</section>
<section class="ph-full">{ph("030", "", "100vw")}</section>
<section class="ph-b" aria-labelledby="pb"><h2 id="pb">Milestone birthdays</h2>{ph("039", "b1")}{ph("041", "b2")}</section>
<section class="ph-c" aria-labelledby="pc"><h2 id="pc">Branding and content</h2>{ph("004", "c1", "(max-width: 860px) 92vw, 62vw")}{ph("048", "c2", "(max-width: 860px) 64vw, 30vw")}</section>
<section class="ph-d" aria-labelledby="pd"><h2 id="pd">Small weddings and family</h2>{ph("018", "d1")}{ph("010", "d2")}</section>
</div>
<section class="ph-all light" aria-labelledby="all-h"><div class="light-head"><h2 id="all-h">The whole roll</h2><p class="how"><span class="how-m">Drag the film around. Press a frame to open it.</span><span class="how-t">Swipe a strip, tap a frame, or press and hold for the loupe.</span><span class="how-p">Open any frame to see it full size.</span></p></div>{table(strips, "roll")}</section>
<section class="next"><h2>One booking for the lot</h2><p>If you are interested in having your photos taken, for something personal or for your brand, we can bring makeup, hair and creative direction to the same shoot. Each shoot is quoted individually.</p><p class="go"><a href="contact#enquire">Talk to Marike about a shoot</a></p></section>'''
    return page("photography", body, crumb="Photography", scripts=("js/table.js", "js/enlarger.js"), theme="#0b0909")

# ---------------------------------------------------------------- contact
def contact():
    body = f'''<section class="back" aria-labelledby="h1">{CORD}
  <div class="wm" aria-hidden="true"></div>
  <div class="back-l"><h1 id="h1">Contact us</h1>
    <address class="stamp" data-stamp><span class="st-n">MDG Makeup &amp; Hair</span><a class="st-p" href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a><a class="st-e" href="mailto:{mdg.EMAIL}">{mdg.EMAIL}</a><span class="st-a">{mdg.AREA}</span></address>
    <p>We are a mobile team, so we come to you. Call, email, or fill in the back of this print and we will get back to you.</p>
    <p class="go"><a href="{mdg.INSTA}" rel="noopener">@mdg_makeup_hair on Instagram</a></p>
    <div class="flip" data-flip><div class="flip-in"><figure class="print flip-a">{prnt("m129", ALT("129"), sizes="(max-width: 860px) 88vw, 36vw")}</figure>
      <div class="flip-b"><h2>Good to know</h2><ul><li>{e(EXTRAS["deposit"])}</li><li>Trials are held on weekdays.</li><li>Travel starts from $55, quoted by location.</li></ul></div></div>
      <button type="button" class="flip-btn" aria-pressed="false">Turn the photo over</button></div>
  </div>
  <div class="back-r" id="enquire"><h2>Enquire about your date</h2>{mdg.form("Send enquiry", "btn")}</div>
</section>'''
    return page("contact", body, crumb="Contact", scripts=("../shared/enquiry.js", "js/contact.js"))
