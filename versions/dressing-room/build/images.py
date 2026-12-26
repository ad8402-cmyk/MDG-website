"""Turns renders and photographs into web images.   python3 build/images.py <render folder> [film|rooms|photos ...]
Render folder layout: film/{wide,tall}/NNN.png + bNN.png + track-*.json, final/<scene>-<kind>[-NN].png + hot-*.json"""
import os, sys, json, glob
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); IMG = os.path.join(V, "img"); G = os.path.normpath(os.path.join(V, "..", "..", "assets", "gallery"))
def grade(im, close=0., bloom=.16):
    """The look of the film. `close` (0 to 1) opens the exposure for the close-ups on the table, as a camera would."""
    k = lambda a, b: a + (b - a) * close; warm = k(.35, .75)
    a = np.asarray(im.convert("RGB"), "f") / 255; b = np.asarray(im.convert("RGB").resize((im.width // 4, im.height // 4)).filter(ImageFilter.GaussianBlur(im.width / 90)).resize(im.size, Image.BICUBIC), "f") / 255
    a = 1 - (1 - a) * (1 - np.clip(b - .55, 0, 1) * bloom * 1.6); a = a * np.array([1 + .030 * warm, 1 + .004 * warm, 1 - .040 * warm], "f")
    x = np.clip(a, 0, 1) ** k(.86, .67); x = x + k(.07, .22) * (x * x * (3 - 2 * x) - x); l = x.mean(2, keepdims=True); x = l + (x - l) * k(1.10, 1.18)
    return Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype("u1"))
def save(im, path, q, w=None, jpg=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if w and im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(path + ".webp", quality=q, method=6)
    if jpg: im.save(path + ".jpg", quality=82, optimize=True, progressive=True)
def newer(src, dst): return "FORCE" in os.environ or not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst)
def film(R):
    for kind, q in (("wide", 89), ("tall", 86)):
        for f in sorted(glob.glob(f"{R}/film/{kind}/[0-9b][0-9][0-9].png")):
            n = os.path.basename(f)[:-4]; out = f"{IMG}/film/{kind}/{n}"
            t = 0 if n[0] == "b" else int(n) / (131 if kind == "wide" else 83); e = min(1, max(0, (t - .42) / .18))
            if newer(f, out + ".webp"): save(grade(Image.open(f), e * e * (3 - 2 * e)), out, 90 if n == "000" else q)
        T = json.load(open(f"{R}/film/track-{kind}.json")); json.dump(T, open(f"{HERE}/track-{kind}.json", "w"), separators=(",", ":"))
def rooms(R):
    for f in sorted(glob.glob(f"{R}/final/*.png")):
        n = os.path.basename(f)[:-4]
        if n.endswith(".part") or n.startswith(("seat", "lens")): continue
        step = n[-3] == "-" and n[-2:].isdigit(); out = f"{IMG}/room/{n}"
        if newer(f, out + ".webp"): im = grade(Image.open(f)); save(im, out, 86 if step or im.width > 1500 else 88, im.width)
    for kind in ("wide", "tall"):                          # the opening frame of the film again, half as sharp again, for a visitor who has not scrolled yet
        f = f"{R}/film/{kind}/still-0.00.png"; out = f"{IMG}/room/home-{kind}"
        if os.path.exists(f) and newer(f, out + ".webp"): save(grade(Image.open(f)), out, 86)
    hot = {os.path.basename(f)[4:-5]: json.load(open(f)) for f in glob.glob(f"{R}/final/hot-*.json")}; json.dump(hot, open(f"{HERE}/hot.json", "w"), indent=0)
def grain(R):
    """A tile of very light film grain: it keeps plaster looking like plaster after compression."""
    n = np.random.default_rng(8).normal(0, 1, (192, 192)); a = np.where(n > 0, np.clip(n * 4.2, 0, 12), np.clip(-n * 1.5, 0, 4)).round()   # white needs more than black on a pale wall to stay neutral
    Image.fromarray(np.dstack([np.where(n > 0, 255, 0), a]).astype("u1"), "LA").convert("RGBA").save(f"{IMG}/grain.webp", lossless=True, method=6, exact=True)
def photos(R):
    for f in sorted(glob.glob(f"{G}/*.jpg") + glob.glob(f"{G}/*.png")):
        n = os.path.splitext(os.path.basename(f))[0]; out = f"{IMG}/photo/{n}"
        if os.path.exists(f"{G}/clean/{n}.jpg"): f = f"{G}/clean/{n}.jpg"          # saved from a phone screen: use only the photograph inside it
        if n.startswith("home") or not newer(f, out + ".webp"): continue
        im = Image.open(f).convert("RGB"); s = min(1, (420 / im.height if im.width > im.height * 1.2 else 560 / im.height)); save(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS), out, 74)
    for n, w in LARGE.items(): save(Image.open(f"{G}/{n}.jpg").convert("RGB"), f"{IMG}/large/{n}", 80, min(w, Image.open(f"{G}/{n}.jpg").width), True)
LARGE = {f"make-up-hair-{n}": w for n, w in {"072": 1800, "076": 1100, "102": 1000, "084": 1000, "129": 1500, "103": 1000, "047": 1000, "117": 1000, "050": 1000, "073": 1000, "091": 1000, "001": 1000, "041": 1000, "137": 1000, "132": 1000, "069": 1500, "046": 1000, "056": 1000, "114": 640, "118": 1000, "101": 1500, "033": 1000, "028": 1200, "017": 1000}.items()}
LARGE.update({"photography-016": 1000, "photography-004": 1500, "photography-048": 1100, "photography-020": 1000, "photography-057": 1000, "photography-021": 1000})
if __name__ == "__main__":
    for k in sys.argv[2:] or ("film", "rooms", "grain", "photos"): globals()[k](sys.argv[1].rstrip("/"))
