"""The words and structure of each page."""
import mdg
from mdg import e, A, photo, PHONE_DISPLAY, PHONE_HREF, EMAIL, AREA

def build_pages(b):
    ph, still, cut, line, L, top = b.ph, b.still, b.cut, b.line, b.L, b.top
    F = lambda c: f'<span class="f">{c}</span>'

    def index():
        T = mdg.TESTIMONIALS
        quotes = "".join(f'<figure class="q q{i}"><blockquote><p>{e(t[2])}</p></blockquote><figcaption>{mdg.apic(f"img/testimonial-{t[0]}.jpg", t[3])}<span>{t[1]}</span></figcaption></figure>' for i, t in enumerate(T))
        team = "".join(f'<li class="t t{i}"><a href="about-us#{t[0]}">{mdg.pic(b.sized(f"img/team-{t[0]}.jpg", "team-" + t[0], 700), t[4])}<h3>{t[1]}</h3><p>{e(t[2])}</p></a></li>' for i, t in enumerate(mdg.TEAM))
        return b.head("index", preload='<link rel="preload" as="image" href="img/hair/home-hero-m.webp" media="(max-width: 760px)" type="image/webp"><link rel="preload" as="image" href="img/hair/home-hero-d.webp" media="(min-width: 1041px)" type="image/webp"><link rel="preload" as="image" href="img/hair/home-hero-t.webp" media="(min-width: 761px) and (max-width: 1040px)" type="image/webp">\n') + b.header("index") + f'''
<section class="hero" id="hero">{still("home-hero", True)}
  <h1><span class="ln">{F("Bridal")} <br class="m">{F("h")}{L("a", top(88, 78))}{F("i")}{L("r", top(74, 64))} <br class="d">{F("&amp;")} <br class="m">{F("makeu")}{L("p", top(76, 64))}</span> <span class="sub">mobile across Greater Brisbane</span></h1>
  <div class="hero-foot"><p>MDG is a mobile makeup and hair team led by Marike de Groot. We are specialists in extensions, padding and fine hair, and we come to you.</p>
  <p class="acts">{cut("Enquire about a date", "contact#enquire")}{line("See the portfolio", "make-up-hair")}</p></div>
</section>

<section class="craft" id="craft">{still("home-craft")}
  <h2>Makeup<br>and hair,<br>one craft</h2>
  <div class="craft-pic">{ph("003", 1100, crop=(0, .1, 1, .93))}</div>
  <div class="craft-a"><h3>Makeup</h3><p>Thoughtfully prepared skin that still looks and feels like skin, and makeup made to last all day and night.</p></div>
  <div class="craft-b"><h3>Hair</h3><p>Styled for long hair, shorter hair and fine hair, with padding and extensions where they help.</p></div>
  <p class="craft-end">One team brings both to wherever you are getting ready, anywhere in Greater Brisbane and surrounds.</p>
</section>

<section class="waves" id="waves">{still("home-waves")}
  <h2>{L("W", top(74, 58))}{L("a", top(60, 52))}ves</h2>
  <div class="w w1">{ph("029", 1000)}</div>
  <div class="w w2">{ph("062", 900)}</div>
  <div class="waves-t"><p>Brushed-out waves, wrapped ponytails and half-up styles, on long hair and on hair that needs a little more to work with.</p>{line("Hairstyling and extensions", "our-services#hairstyling")}</div>
  <div class="w w3">{ph("137", 900)}</div>
  <div class="w w4">{ph("001", 1000)}</div>
</section>

<section class="shades" id="shades">{still("home-shades")}
  <h2>Find your shade</h2><p>Six hair colours from our own portfolio. Choose the one nearest yours and the whole site changes with it.</p>
  <fieldset class="swatches"><legend class="vh">Hair colour of this site</legend>{b.picks("shade-home")}</fieldset>
  <div class="shade-photos">{"".join(f'<div data-shade-photo="{k}"{"" if k == "copper" else " hidden"}>{ph(n, 700)}</div>' for k, n in SHADE_PHOTOS)}</div>
</section>

<section class="strands" id="strands">{still("home-strands")}
  <h2>Bridal, formal and editorial hair and makeup</h2>
  <article class="s s1"><h3>Bridal</h3><div>{ph("076", 800, crop=(0, .02, 1, .86))}</div><p>For brides, bridal parties and mothers, with weekday trials. Natural, soft or full glam, suited to your features and style.</p><p class="from">Bride, hair and makeup <b>$395</b></p>{line("Bridal makeup and hair", "our-services#bridal")}</article>
  <article class="s s2"><h3>Formals <br class="d">and events</h3><div>{ph("050", 800, crop=(0, 0, 1, .86))}</div><p>Formals, galas, conferences, end-of-year functions and birthdays. Polished, long-lasting looks made for you.</p><p class="from">Hair and makeup <b>from $340</b></p>{line("Formals and events", "our-services#formals")}</article>
  <article class="s s3"><h3>Editorial</h3><div>{ph("117", 800, crop=(0, .05, 1, .92))}</div><p>Fashion editorials, campaigns, modelling test shoots and branding shoots, with Marike's editorial eye.</p><p class="from">Enquire for a price</p>{line("Editorial makeup and hair", "our-services#editorial")}</article>
  <p class="woven">Three services, one mobile team of four.</p>
</section>

<section class="pins" id="pins">{still("home-pins")}
  <h2>Pinne{L("d", top(64, 56))}</h2><i class="bun"></i>
  <div class="pins-t"><p>Low chignons, soft buns and twisted updos, finished with pearls, a hair vine or nothing at all. Hair padding and veil placement are part of the bridal appointment.</p>{line("See the hair portfolio", "make-up-hair#hair")}</div>
  <div class="n n1">{ph("046", 900)}</div><div class="n n2">{ph("017", 800)}</div><div class="n n3">{ph("061", 800)}</div><div class="n n4">{ph("124", 800)}</div>
</section>

<section class="team" id="team">{still("home-team")}
  <h2>Marike and her team</h2>
  <p class="team-t">Marike has worked in makeup and hair for 26 years, in South Africa, Melbourne and now Brisbane. Her daughter Alyssa has worked beside her since she was 16, and Darlene and Emma assist on weddings.</p>
  <ul>{team}</ul>
  {line("Our MDG story", "about-us")}
</section>

<section class="price" id="prices">{still("home-prices")}
  <h2>Prices for 2027</h2>
  <p class="big"><span>Bride, hair and makeup</span><b>$395</b></p>
  <dl><div><dt>Bridal party, hair and makeup</dt><dd>$275 <small>per person</small></dd></div><div><dt>Bridal trial, hair and makeup</dt><dd>$300</dd></div><div><dt>Formals and events, makeup</dt><dd>$170</dd></div><div><dt>Formals and events, hair and makeup</dt><dd><small>from</small> $340</dd></div><div><dt>Travel, quoted by location</dt><dd><small>from</small> $55</dd></div></dl>
  {line("The full price list", "our-pricing")}
</section>

<section class="words" id="words">{still("home-words")}
  <h2>From our clients</h2>{quotes}
</section>

<section class="book" id="book">{still("home-book")}
  <h2>Tell us your date</h2>
  <div class="book-t"><p>Let us know the day, the place and who we are looking after. A 50% deposit secures your booking.</p>
  <p class="acts">{cut("Send an enquiry", "contact#enquire")}</p><p class="tel"><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></p></div>
</section>
''' + b.footer("index")

    from inner import build_inner
    return {"index": index, **build_inner(b)}

SHADE_PHOTOS = [("copper", "003"), ("honey", "062"), ("ash", "061"), ("chestnut", "067"), ("espresso", "130"), ("black", "077")]
