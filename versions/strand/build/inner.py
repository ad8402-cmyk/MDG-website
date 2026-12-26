"""About, services, pricing, portfolio, photography and contact."""
import os
import mdg
from mdg import e, A, photo, PHONE_DISPLAY, PHONE_HREF, EMAIL, INSTA, AREA

def build_inner(b):
    ph, still, cut, line, L, top = b.ph, b.still, b.cut, b.line, b.L, b.top
    X = mdg.EXTRAS
    items = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)

    def book(slug, words="Let us know the day, the place and who we are looking after. A 50% deposit secures your booking."):
        return f'''
<section class="book" id="book">{still(slug + "-book")}
  <h2>Tell us your date</h2>
  <div class="book-t"><p>{words}</p><p class="acts">{cut("Send an enquiry", "contact#enquire")}</p><p class="tel"><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></p></div>
</section>
'''

    # -------------------------------------------------- about
    def about():
        people = ""
        for i, (k, name, role, full, alt, bio) in enumerate(mdg.TEAM):
            people += f'''<article class="who who{i}" id="{k}"><div class="who-pic">{mdg.pic(b.sized(f"img/team-{k}.jpg", "team-" + k, 1000), alt)}</div>
  <div class="who-t"><h2>{full}</h2><p class="role">{e(role)}</p>{"".join(f"<p>{e(x)}</p>" for x in bio)}</div></article>'''
        return b.head("about-us", "About", mdg.people_ld()) + b.header("about-us") + f'''
<section class="places" id="places">{still("about-places")}
  <h1>Our MDG Story</h1>
  <div class="pl pl0"><h2>South Africa</h2><p>Marike worked here in makeup and hair, with four years at a photo studio and various advertising and fashion campaigns.</p></div>
  <div class="pl pl1"><h2>Melbourne</h2><p>Her next home as an artist. It is where Darlene, the newest member of the team, comes from too.</p></div>
  <div class="pl pl2"><h2>Brisbane</h2><p>Where it all comes together: a mobile team of four, travelling across Greater Brisbane and surrounds.</p></div>
</section>
<section class="intro" id="intro">{still("about-intro")}
  <div class="intro-t"><p class="lead">Beautiful hair and makeup starts with understanding the person in the chair. Your style, your features, how you want to feel.</p>
  <p>Marike has built her career through personal connections, word-of-mouth recommendations and a love for the craft. MDG's signature is refined beauty with an editorial influence: thoughtfully prepared skin, makeup that feels comfortable and beautifully styled hair. From understanding polish to something more striking, every look is personalised to suit you.</p>
  <p>We bring professional kits, an experienced eye and a calm presence, and we understand different skin textures, ages and hair types.</p></div>
</section>
<section class="people" id="people">{still("about-people")}{people}</section>
<section class="kit" id="kit">{still("about-kit")}<h2>In our kit</h2><ul>{"".join(f"<li>{e(n)}</li>" for _, n in mdg.BRANDS)}</ul></section>
''' + book("about-us") + b.footer("about-us")

    # -------------------------------------------------- services
    def services():
        S = [
         ("bridal", "Bridal makeup and hair", ["Makeup and hair for brides, bridal parties and mothers, made to last all day and night and suited to your features and style. Natural, soft or full glam: a weekday trial is the time to decide.",
            "The bridal appointment includes luxury skin prep, premium lashes, hair padding, veil and clip-in placement, body glow and a touch-up kit."], "Bride, hair and makeup", "$395", "our-pricing#bridal", "Bridal prices", [("056", (0, .02, 1, .84)), ("017", None)]),
         ("formals", "Formals, galas and corporate", ["Formals and semi-formals, end-of-year functions, conferences, glam bars, special occasions and birthdays. Polished, long-lasting looks tailored to you.",
            "Your appointment includes luxury skin prep, long-wearing makeup and custom lashes, personalised styling, face-framing trimming if needed and a touch-up kit."], "Hair and makeup", "from $340", "our-pricing#formals", "Formal and event prices", [("070", (0, 0, 1, .86)), ("073", None)]),
         ("editorial", "Editorial makeup and hair", ["Fashion editorials, campaigns, modelling test shoots and branding shoots. Marike brings an eye shaped by years of advertising and fashion campaigns."], "Tell us about the shoot", "", "contact#enquire", "Enquire about a shoot", [("132", (0, .04, 1, .9)), ("107", None)]),
         ("hairstyling", "Hairstyling and extensions", ["Advanced styling for long and shorter hair, from brushed-out waves to a braided updo. We are specialists in extensions, padding and fine hair, so there is a way to the style you have in mind.",
            "Clip-in placement is +$30 for formals and events, and +$35 per person for the bridal party."], "Formal and event hairstyling", "from $170", "make-up-hair#hair", "See the hair portfolio", [("041", None), ("130", None)]),
         ("photography", "Photography", ["Marike is a photographer too: branding and content shoots, milestone birthdays, formals, family, boudoir, small weddings and modelling test shoots. Makeup, hair and creative direction can all be part of the same booking."], "", "", "photography", "See the photography", [("p025", None), ("p048", None)])]
        nav = "".join(f'<li><a href="#{s[0]}">{s[1]}</a></li>' for s in S); out = ""
        for i, (id_, h, ps, pl, pv, to, tl, pics) in enumerate(S):
            im = [ph(n.lstrip("p"), 900 if j == 0 else 700, "photography" if n[0] == "p" else "make-up-hair", crop=c, tag="s" if c else "") for j, (n, c) in enumerate(pics)]
            price = f'<p class="from">{pl} <b>{pv}</b></p>' if pl and pv else ""
            out += f'''<section class="clip clip{i}" id="{id_}">{still("services-" + id_)}<h2>{h}</h2><div class="clip-a">{im[0]}</div><div class="clip-t">{"".join(f"<p>{x}</p>" for x in ps)}{price}{line(tl, to)}</div><div class="clip-b">{im[1]}</div></section>
'''
        return b.head("our-services", "Services") + b.header("our-services") + f'''
<section class="sv-top" id="sv-top">{still("services-top")}<h1>Makeup &amp; Hair Services in Brisbane</h1>
  <div class="sv-t"><p>Five services, one mobile team. We come to you for all of them, anywhere in Greater Brisbane and surrounds.</p><ul>{nav}</ul></div></section>
{out}''' + book("our-services") + b.footer("our-services")

    # -------------------------------------------------- pricing
    def pricing():
        def rows(xs):
            o = ""
            for x in xs:
                n, p, q = x[0].replace(" · ", ", ").replace(" & ", " and "), x[1], x[2] if len(x) > 2 else ""
                o += f'<div><dt>{e(n)}</dt><dd>{f"<small>{q}</small> " if q == "from" else ""}<b>{p}</b>{f" <small>{q}</small>" if q and q != "from" else ""}</dd></div>'
            return f"<dl>{o}</dl>"
        faq = "".join(f"<div><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in mdg.FAQ)
        return b.head("our-pricing", "Pricing", [mdg.faq_ld()]) + b.header("our-pricing") + f'''
<section class="sheet" id="sheet">{still("pricing-sheet")}
  <div class="curtain" id="curtain"></div>
  <h1>Our Price List</h1><p class="sheet-t">For 2027. We travel to you across Greater Brisbane and surrounds.</p>
  <div class="cols">
  <section class="col c0" id="bridal"><h2>Bridal</h2><p>Hair and makeup for your wedding day.</p>{rows(mdg.BRIDAL_PRICES)}
    <h3>Included in the bridal appointment</h3><ul>{items(X["bridal_includes"])}</ul><h3>Bridal extras</h3>{rows(X["bridal_extras"])}
    <p class="note">{X["bridal_minimum"]}</p><p class="note">{X["bridal_trials"]}</p></section>
  <section class="col c1" id="formals"><h2>Formals and events</h2><p>Semi-formals, formals and special occasions.</p>{rows(mdg.FORMAL_PRICES)}
    <h3>Included in your appointment</h3><ul>{items(X["formal_includes"])}</ul></section>
  <section class="col c2" id="travel"><h2>Travel and booking</h2><p>We come to you.</p>{rows(X["travel"])}<p class="note">{X["travel_note"]}</p>
    <h3>Early starts and public holidays</h3>{rows(X["early"])}
    <h3>Securing your date</h3><p>{X["deposit"]}</p><p class="acts">{cut("Enquire about a date", "contact#enquire")}</p></section>
  </div>
</section>
<section class="faq" id="faq"><h2>Good to know before you book</h2><div>{faq}</div></section>
''' + b.footer("our-pricing")

    # -------------------------------------------------- grids
    def tile(p, i):
        n = os.path.splitext(os.path.basename(p["file"]))[0]; f = f"img/grid/{n}.webp"; full = os.path.join(b.OUT, f)
        if not os.path.exists(full):
            os.makedirs(os.path.dirname(full), exist_ok=True); im = mdg.Image.open(os.path.join(mdg.ASSETS_DIR, p["file"])).convert("RGB"); im.thumbnail((900, 520), mdg.Image.LANCZOS); im.save(f"{full}", quality=74, method=6)
        w, h = mdg.size(f)
        return f'<li style="--r:{w / h:.3f}"><a href="{A}{p["file"]}" data-view><img src="{f}" alt="{e(p["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async"></a></li>'
    VIEWER = '''<dialog class="viewer" id="viewer" aria-label="Photo viewer"><button type="button" data-v="close">Close</button><button type="button" data-v="prev">Previous</button><button type="button" data-v="next">Next</button><figure><img alt="" width="3" height="4"><figcaption aria-live="polite"></figcaption></figure></dialog>'''

    def portfolio():
        hang = ["029", "003", "135", "076", "124", "050", "041", "132", "062", "046", "056", "067", "017", "118"]
        track = "".join(f'<li style="--i:{i}"><a href="{A}{photo(n)["file"]}" data-view>{ph(n, 700)}</a></li>' for i, n in enumerate(hang))
        groups = ""; c = 0
        for k, lab, short in mdg.CATS:
            ps = mdg.by_cat(k); groups += f'<section class="group" id="{k}" data-group="{k}"><h2>{lab}</h2><p>{short}</p><ul class="tiles">{"".join(tile(p, i) for i, p in enumerate(ps))}</ul></section>\n'; c += len(ps)
        btns = f'<button type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(f'<button type="button" data-filter="{k}" aria-pressed="false">{lab}</button>' for k, lab, _ in mdg.CATS)
        return b.head("make-up-hair", "Portfolio") + b.header("make-up-hair") + f'''
<section class="pf-top" id="pf-top"><h1><span class="nw">Make-up &amp;</span> Hair Portfolio</h1><p>Brides, bridal parties, formals, events and shoots, all made up and styled by MDG. Drag the hair to look along it, or go straight to the full collection.</p></section>
<section class="hang-wrap" id="hang-wrap" aria-label="Selected work"><div class="hang" id="hang" tabindex="0" role="group" aria-label="Selected photos, scroll sideways"><div class="rail">{still("portfolio-hang")}<ul class="track">{track}</ul></div></div></section>
<div class="filters" role="group" aria-label="Show"><div>{btns}</div></div>
{groups}{VIEWER}
<section class="end-line"><h2>Seen something you love?</h2><p>Send it with your enquiry and tell us about your day.</p><p class="acts">{cut("Enquire about a date", "contact#enquire")}{line("See the prices", "our-pricing")}</p></section>
''' + b.footer("make-up-hair")

    # -------------------------------------------------- photography
    def photography():
        fr = lambda n, cls, w=900, **k: f'<div class="fr {cls}"><a href="{A}{photo(n, "photography")["file"]}" data-view data-frame>{ph(n, w, "photography", **k)}</a></div>'
        tiles = "".join(tile(p, i) for i, p in enumerate(mdg.PHOTOGRAPHY))
        return b.head("photography", "Photography", theme="#F3F1EC") + b.header("photography") + f'''
<section class="ink" id="ink"><svg class="inkline" aria-hidden="true" focusable="false"><path class="k1"/><path class="k2"/><path class="k3"/></svg>
  <h1>Photography</h1>
  {fr("029", "f1", 1000, lazy=False)}
  <div class="ink-t t1"><p class="lead">Marike is also behind the camera.</p><p>Working among photographers, with four years at a photo studio in South Africa and various advertising and fashion campaigns, gave her a keen eye for a striking image. She began by photographing her own makeup and hair work, and it grew from there.</p></div>
  {fr("006", "f2", 900)}{fr("020", "f3", 900)}
  <div class="ink-t t2"><h2>What she photographs</h2><ul><li>Branding and content shoots</li><li>Milestone birthdays</li><li>Formals</li><li>Family</li><li>Boudoir</li><li>Small weddings</li><li>Modelling test shoots</li></ul></div>
  {fr("039", "f4", 900)}{fr("025", "f5", 900)}
  <div class="ink-t t3"><h2>One booking for the whole look</h2><p>A shoot can come with makeup, hair and creative direction, so you arrive in front of the lens ready. For something personal or for your brand, get in touch for a chat.</p>{cut("Enquire about a shoot", "contact#enquire")}</div>
  {fr("048", "f6", 900)}{fr("030", "f7", 1000)}
</section>
<section class="ph-all" id="all"><h2>All photographs</h2><p>Shown in black and white. Point at one, or open it, for colour.</p><ul class="tiles">{tiles}</ul></section>{VIEWER}
''' + b.footer("photography")

    # -------------------------------------------------- contact
    def contact():
        return b.head("contact", "Contact") + b.header("contact") + f'''
<section class="say" id="say">{still("contact-say")}
  <h1><span class="nw">Con{L('t', top(80, 70))}<span class="f">a</span><span class="f">c</span>t</span> Us</h1><i class="cbun"></i>
  <div class="say-t"><p class="tel"><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></p><p><a href="mailto:{EMAIL}">{EMAIL.replace("@", "<wbr>@")}</a></p><p><a href="{INSTA}" rel="noopener">@mdg_makeup_hair</a></p><p>Mobile across {AREA}</p></div>
  <div class="say-f" id="enquire"><h2>Send an enquiry</h2><p>Tell us about your day. A 50% deposit secures your booking.</p>{mdg.form("Send enquiry", "cut")}</div>
</section>
''' + b.footer("contact")

    return {"about-us": about, "our-services": services, "our-pricing": pricing, "make-up-hair": portfolio, "photography": photography, "contact": contact}
