"""Builds the seven pages of Strand. Run:  python3 build/build.py
Facts, prices and photo descriptions come from ../shared/mdg.py; the hair colours from src/shades.json."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
import mdg
from mdg import e, A, photo, href, PAGES, ORDER, PHONE_DISPLAY, PHONE_HREF, EMAIL, INSTA, AREA
from PIL import Image
OUT = mdg.setup(__file__)
SHADES = json.load(open(os.path.join(OUT, "src", "shades.json")))

# ------------------------------------------------------------ pictures
def sized(src, name, w, crop=None):
    """A right-sized jpg + webp in img/, made once. `src` is relative to assets/. crop = (left, top, right, bottom) as fractions."""
    out = f"img/{name}-{w}.jpg"; f = os.path.join(OUT, out)
    if not os.path.exists(f):
        im = Image.open(os.path.join(mdg.ASSETS_DIR, src)).convert("RGB")
        if crop: im = im.crop(tuple(round(c * s) for c, s in zip(crop, im.size * 2)))
        if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(f, quality=82, optimize=True, progressive=True); im.save(f[:-3] + "webp", quality=78, method=6)
    return out
def ph(num, w=900, group="make-up-hair", cls="", crop=None, lazy=True, alt=None, tag=""):
    p = photo(num, group); n = ("p" if group == "make-up-hair" else "f") + num + tag
    return mdg.pic(sized(p["file"], n, w, crop), p["alt"] if alt is None else alt, cls=cls, lazy=lazy)
def still(name, eager=False):
    """The hair, rendered from the live scene, for browsers and visitors that don't run it."""
    d, m = f"img/hair/{name}-d.webp", f"img/hair/{name}-m.webp"
    if not os.path.exists(os.path.join(OUT, d)): return ""
    w, h = mdg.size(d)
    return f'<picture class="still" aria-hidden="true"><source media="(max-width: 760px)" srcset="{m}"><source media="(max-width: 1040px)" srcset="{m[:-7]}-t.webp"><img src="{d}" alt="" width="{w}" height="{h}" decoding="async" {"fetchpriority=high" if eager else "loading=lazy"}></picture>'

# ------------------------------------------------------------ shared parts
def tables():
    """Recolours the fallback hair pictures: brightness in, hair colour out."""
    rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; out = []
    for k, s in SHADES.items():
        if k == "copper": continue
        stops = [[c * .3 for c in rgb(s["root"])], rgb(s["root"]), rgb(s["mid"]), rgb(s["tip"]), rgb(s["shine"])]
        fn = "".join(f'<feFunc{c} type="table" tableValues="{" ".join(f"{t[i]:.3f}" for t in stops)}"/>' for i, c in enumerate("RGB"))
        out.append(f'<filter id="to-{k}" color-interpolation-filters="sRGB" x="0" y="0" width="1" height="1"><feColorMatrix values="{"0.42 0.62 0.26 0 -0.06 " * 3}0 0 0 1 0"/><feComponentTransfer>{fn}</feComponentTransfer></filter>')
    return f'<svg class="defs" width="0" height="0" aria-hidden="true" focusable="false">{"".join(out)}</svg>'

def picks(name, big=False):
    return "".join(f'<label class="swatch"><input type="radio" name="{name}" value="{k}" data-shade-pick{" checked" if k == "copper" else ""}>'
        f'<img src="img/hair/swatch-{k}.webp" alt="" width="120" height="{"200"}" loading="lazy" decoding="async"><span>{s["name"]}</span></label>' for k, s in SHADES.items())

def header(key):
    nav = "".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in ORDER if k not in ("contact",))
    return f'''<body data-page="{key}">
<a class="skip" href="#main">Skip to content</a>
{tables()}
<header class="top">
  <a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home"><img src="{A}img/logo.webp" alt="" width="600" height="300"></a>
  <nav class="links" aria-label="Main"><ul>{nav}</ul></nav>
  <div class="tools">
    <button class="shade-btn" type="button" data-shades-btn aria-expanded="false" aria-controls="shade-panel"><i aria-hidden="true"></i><span class="vh">Hair colour of this site: </span><span data-shade-name>Copper</span></button>
    <a class="enq" href="contact#enquire">Enquire</a>
    <button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="menu">Menu</button>
  </div>
  <div class="shade-panel" id="shade-panel" hidden><fieldset><legend>Pick a hair colour for the site</legend><div class="swatches">{picks("shade-top")}</div></fieldset></div>
</header>
<dialog id="menu" class="menu" aria-label="Menu"><button type="button" data-close>Close</button><ul>{"".join(f'<li><a href="{href(k)}"{" aria-current=page" if k == key else ""}>{PAGES[k]["nav"]}</a></li>' for k in ORDER)}</ul><p><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a></p></dialog>
<main id="main">'''

def footer(key, deep=True):
    return f'''</main>
<footer class="foot">
  <div class="foot-in">
    <p class="foot-call"><a href="{PHONE_HREF}">{PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL.replace("@", "<wbr>@")}</a></p>
    <ul>{"".join(f'<li><a href="{href(k)}">{PAGES[k]["nav"]}</a></li>' for k in ORDER)}</ul>
    <div><p>Mobile across {AREA}</p><p><a href="{INSTA}" rel="noopener">@mdg_makeup_hair</a></p>
    <button class="hold" type="button" data-pause aria-pressed="false" hidden><span>Hold the hair still</span></button></div>
    <img src="{A}img/logo.webp" alt="MDG Makeup &amp; Hair" width="600" height="300" loading="lazy" decoding="async">
    <p class="legal">© 2025 Marike De Groot. All Rights Reserved.</p>
  </div>
</footer>
</body>
</html>
'''
def head(key, crumb=None, ld=(), preload="", theme=None):
    js = os.path.join(OUT, "js", "strand.js"); css = os.path.join(OUT, "css", "site.css")
    v = lambda f: format(sum(open(f, "rb").read()) % 99991, "x") if os.path.exists(f) else "0"
    assets = f'''<script>(function(d){{try{{var k=localStorage.getItem("mdg-shade");if(k)d.dataset.shade=k}}catch(e){{}}if(!d.dataset.shade)d.dataset.shade="copper"}})(document.documentElement)</script>
<link rel="preload" href="fonts/rufina-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/karla-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="css/site.css?{v(css)}">
<script src="js/strand.js?{v(js)}" defer></script>{chr(10) + '<script src="../shared/enquiry.js" defer></script>' if key == "contact" else ""}'''
    return mdg.head(key, crumb, ld, theme=theme or SHADES["copper"]["ground"], scheme="light", assets=assets)

def L(ch, clip):
    """One letter the hair is threaded through: `clip` is the part that stays in front of the hair."""
    return f'<span class="l" data-l="{ch}" style="--c:{clip}">{ch}</span>'
TOP = "polygon(-20% -20%,120% -20%,120% {b}%,-20% {a}%)"
top = lambda a, b=None: TOP.format(a=a, b=a if b is None else b)
def cut(label, to, cls=""): return f'<a class="cut {cls}" href="{to}"><span>{label}</span></a>'
def line(label, to): return f'<a class="line" href="{to}">{label}</a>'

from pages import build_pages
if __name__ == "__main__":
    mdg.write(build_pages(sys.modules[__name__]))
