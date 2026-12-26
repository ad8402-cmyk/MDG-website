"""Builds the seven First Light pages.   python3 build/build.py
Facts, prices and search text come from ../shared/mdg.py; the colours of each hour from src/palette.js."""
import os, sys, json, subprocess, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
import mdg
from mdg import e, A, photo, href
from PIL import Image, ImageOps
OUT = mdg.setup(__file__)

# ------------------------------------------------------------------ pictures
PH = os.path.join(OUT, "img", "photos"); os.makedirs(PH, exist_ok=True)
def sized(src, key, widths):
    """Right-sized webp files (plus one jpg) for a source photo. Returns [(width, height, url)], jpg url."""
    im = None; got = []; full = os.path.join(mdg.ROOT, "assets", src)
    with Image.open(full) as t: W, H = t.size
    ws = sorted({min(w, W) for w in widths})
    for w in ws:
        f = f"{key}-{w}.webp"; h = round(H * w / W)
        if not os.path.exists(os.path.join(PH, f)):
            im = im or ImageOps.exif_transpose(Image.open(full)).convert("RGB"); im.resize((w, h), Image.LANCZOS).save(os.path.join(PH, f), quality=80, method=6)
        got.append((w, h, f"img/photos/{f}"))
    j = f"{key}-{ws[0]}.jpg"
    if not os.path.exists(os.path.join(PH, j)):
        im = im or Image.open(full).convert("RGB"); im.resize((ws[0], got[0][1]), Image.LANCZOS).save(os.path.join(PH, j), quality=74, optimize=True, progressive=True)
    return got, f"img/photos/{j}"

def picture(src, alt, sizes, lazy=True, widths=(480, 800, 1200), key=None):
    key = key or os.path.splitext(os.path.basename(src))[0]; got, jpg = sized(src, key, widths); w, h, _ = got[-1]
    ss = ", ".join(f"{u} {x}w" for x, _, u in got)
    return f'<picture><source type="image/webp" srcset="{ss}" sizes="{sizes}"><img src="{jpg}" alt="{e(alt)}" width="{w}" height="{h}" decoding="async" {"loading=lazy" if lazy else "fetchpriority=high"}></picture>'

SH = '<i class="sh" aria-hidden="true"></i>'
def pr(num, sizes, cls="", group="make-up-hair", lazy=True, alt=None, widths=(480, 800, 1200)):
    """A photographic print that stands in the light and casts a shadow."""
    p = photo(num, group); return f'<figure class="print {cls}">{SH}{picture(p["file"], alt or p["alt"], sizes, lazy, widths)}</figure>'
def pr_file(src, alt, sizes, cls=""):
    return f'<figure class="print {cls}">{SH}{picture(src, alt, sizes)}</figure>'
def standing(num, sizes, cls="", lazy=False, frm=-1, group="make-up-hair", src=None, alt=None):
    """A print that stands in the river."""
    p = None if src else photo(num, group)
    return f'<figure class="standing {cls}" data-from="{frm}">{picture(src or p["file"], alt or p["alt"], sizes, lazy, (480, 800, 1000))}</figure>'
def cast(*lines):
    """Large type whose letters stand up and throw shadows."""
    return "".join(f'<span class="cl"><i class="cast" aria-hidden="true" data-t="{e(l)}"></i>{l}</span> ' for l in lines).rstrip()
def rise(text, to, cls=""): return f'<a class="rise {cls}" href="{to}"><span>{text}</span><i aria-hidden="true"></i></a>'
def still(name, later=True):
    return (f'<picture class="still{" later" if later else ""}"><source media="(max-aspect-ratio: 4/5)" srcset="img/still/{name}-tall.webp"><img src="img/still/{name}-wide.webp" alt="" width="1600" height="1000" decoding="async" {"loading=lazy" if later else ""}></picture>')

# ------------------------------------------------------------------ sections and their hours
SECS = []; PAGE = ""
def sec(id, a, b, day, body, cls="", land=None, wall=0, label=None, first=False, tag="section"):
    """One stretch of the day. a, b: its hours. day: [scroll point, hour, tilt, wall, veil, pan, petals] steps for the live sky.
    A scroll point is in screen heights from the section's top ("e-0.5" counts from its end)."""
    hid = f"h-{PAGE}-{id}"; SECS.append(dict(id=hid, a=a, b=b, wall=wall, **({"e": .5} if land else {})))
    lab = f' aria-labelledby="{label}"' if label else ""
    return f'<{tag} class="day {hid} {cls}" id="{id}"{lab} data-day=\'{json.dumps(day)}\'>{still(land, not first) if land else ""}{body}</{tag}>'
INK = lambda s: s          # placeholders {ink:id} are filled in after the hours are known

def page(key, body, crumb=None, extra=(), wake=None, end=(20.3, 21.2), bodycls=""):
    """Wraps a page: header, main, the ground at the end of the day (footer) and the small sun control."""
    pre = '<link rel="preload" href="fonts/ysabeau-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="css/first-light.css">\n<link rel="stylesheet" href="css/hours.css">\n'
    pre += '''<script>(function(r){try{var c=document.createElement("canvas"),n=navigator.connection;if(!matchMedia("(prefers-reduced-motion: reduce)").matches&&!(n&&n.saveData)&&c.getContext("webgl2")){r.classList.add("live");var g=sessionStorage.getItem("first-light-sky"),h=location.href.replace(/[^/]*([?#].*)?$/,"");if(g&&document.referrer.indexOf(h)===0){r.classList.add("from");r.style.setProperty("--from",g)}}}catch(e){}})(document.documentElement)</script>
<script src="js/first-light.min.js" defer></script>'''
    if key == "contact": pre += '\n<script src="../shared/enquiry.js" defer></script>'
    hours = {"index": "The whole day", "about-us": "Early morning", "our-services": "Dawn to night", "our-pricing": "Noon", "make-up-hair": "Golden hour", "photography": "Dusk", "contact": "Night"}
    cur = lambda k: ' aria-current="page"' if k == key else ""
    nav = "".join(f'<li><a href="{href(k)}"{cur(k)}>{mdg.PAGES[k]["nav"]}<small>{hours[k]}</small></a></li>' for k in mdg.ORDER)
    fnav = "".join(f'<li><a href="{href(k)}"{cur(k)}>{mdg.PAGES[k]["nav"]}</a></li>' for k in mdg.ORDER)
    logo = f'<picture><source srcset="{A}img/logo.webp" type="image/webp"><img src="{A}img/logo.png" alt="MDG Makeup &amp; Hair" width="{mdg.size(A + "img/logo.png")[0]}" height="{mdg.size(A + "img/logo.png")[1]}"></picture>'
    w = f' data-wake="{wake}"' if wake else ""
    return mdg.head(key, crumb, extra, theme="#1b2345", scheme="light", assets=pre) + f'''<body class="p-{key} {bodycls}"{w}>
<a class="skip" href="#main">Skip to content</a>
<header class="head" data-ink="fixed">
<a class="logo" href="./" aria-label="MDG Makeup &amp; Hair, home">{logo}</a>
<nav class="nav" id="nav" aria-label="Main"><ul>{nav}</ul></nav>
<a class="ask" href="contact#enquire">Enquire</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav"><span>Menu</span></button>
</header>
<main id="main">
{body}
</main>
<footer class="foot lt">
<div class="foot-in"><p class="foot-lead"><a href="{mdg.PHONE_HREF}">{mdg.PHONE_DISPLAY}</a><a href="mailto:{mdg.EMAIL}">{mdg.EMAIL.replace("@", "@<wbr>")}</a></p>
<nav aria-label="Footer"><ul>{fnav}</ul></nav>
<div class="foot-end"><p>Mobile makeup and hair across {mdg.AREA}</p><p><a href="{mdg.INSTA}" rel="me">Instagram @mdg_makeup_hair</a></p><p>© 2025 Marike De Groot. All Rights Reserved.</p></div></div>
</footer>
<button class="sun-dial" type="button" hidden aria-pressed="false" aria-label="Pause the moving light" title="Pause the moving light"><svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true"><path d="M7 25h34" /><path class="arc" d="M9 25a15 13 0 0 1 30 0"/><circle class="mini-sun" cx="39" cy="25" r="3.4"/><g class="pp"><path d="M21.5 31v7M26.5 31v7"/></g><path class="pl" d="M21 30.5v8l7-4z"/></svg></button>
</body>
</html>
'''

exec(open(os.path.join(OUT, "build", "pages.py")).read())

# ------------------------------------------------------------------ write
pages = {}
for PAGE, make in BUILD.items(): pages[PAGE] = make()
r = json.loads(subprocess.run(["node", "--no-warnings", os.path.join(OUT, "src", "hours.mjs")], input=json.dumps(SECS), capture_output=True, text=True, check=True).stdout)
open(os.path.join(OUT, "css", "hours.css"), "w").write("/* Written by build/build.py from src/palette.js: each section's hour, for visitors without the live sky. */\n" + r["css"] + "\n")
def ink(key, html):
    """Every text block starts in the right ink for its hour; the live sky then keeps it right as the light moves."""
    cur = r["inks"][f"h-{key}-top"]; out = []
    for part in re.split(r'(<section class="day h-[^"]*"|data-ink="[a-z]*"|data-ink\b(?!=))', html):
        m = re.match(r'<section class="day (h-\S+)', part)
        if m: cur = r["inks"][m[1]]
        out.append(part)
        if part.startswith("data-ink"): out.append("\x00" + cur + "\x00")
    s = "".join(out)
    def fix(m):
        t = m[0]; c = re.search(r"\x00(\w+)\x00", t)[1]; t = re.sub(r"\x00\w+\x00", "", t)
        return re.sub(r'class="', f'class="{c} ', t, count=1) if 'class="' in t else re.sub(r"^<(\w+)", rf'<\1 class="{c}"', t)
    return re.sub("<[^<>]*\x00\\w+\x00[^<>]*>", fix, s)
mdg.write({k: (lambda k=k, h=h: ink(k, h)) for k, h in pages.items()})
