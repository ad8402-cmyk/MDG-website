"""Makes the right-sized pictures this design uses. Run once, and again when photos are added:

    python3 build/photos.py

img/s/  small frames for the film strips (webp, cover 360 x 480, or 720 x 480 for landscapes)
img/l/  large versions for the loupe and the viewer (webp, longest side 1300)
img/p/  the prints shown big on the pages (webp + jpg); add a number to PRINTS before using a new one
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
import mdg
from PIL import Image
OUT = mdg.setup(__file__)
IMG = os.path.join(OUT, "img")

def is_wide(w, h): return w / h > 1.2

# photos that only exist as a screenshot: keep the picture, leave the phone around it (left, top, right, bottom)
CROP = {"photography-023": (4, 209, 596, 950)}

def frame(p):
    src = os.path.join(mdg.ASSETS_DIR, p["file"])
    name = os.path.basename(p["file"]).rsplit(".", 1)[0]
    im = Image.open(src).convert("RGB")
    if name in CROP:
        k = im.width / 601; im = im.crop([round(v * k) for v in CROP[name]])
    w, h = im.size
    bw, bh = (720, 480) if is_wide(w, h) else (360, 480)
    k = min(1, max(bw / w, bh / h))
    s = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    s.save(os.path.join(IMG, "s", name + ".webp"), quality=72, method=5)
    k = min(1, 1300 / max(w, h))
    im.resize((round(w * k), round(h * k)), Image.LANCZOS).save(os.path.join(IMG, "l", name + ".webp"), quality=74, method=5)

# name: (source inside assets/, longest side)
PRINTS = {
    "marike": ("img/team-marike.jpg", 807), "alyssa": ("img/team-alyssa.jpg", 1000), "darlene": ("img/team-darlene.jpg", 866), "emma": ("img/team-emma.jpg", 1000),
    "story": ("img/about-story.jpg", 1800),
    "sarah": ("img/testimonial-sarah.jpg", 874), "emily": ("img/testimonial-emily.jpg", 874), "jessica": ("img/testimonial-jessica.jpg", 874), "olivia": ("img/testimonial-olivia.jpg", 874),
}
for n in (28, 46, 95, 129):
    PRINTS["m%03d" % n] = ("gallery/make-up-hair-%03d.jpg" % n, 1600)
for n in (4, 10, 11, 13, 16, 18, 20, 25, 29, 30, 39, 41, 48):
    PRINTS["p%03d" % n] = ("gallery/photography-%03d.jpg" % n, 1800)

def big(item):
    name, (src, side) = item
    path = os.path.join(mdg.ASSETS_DIR, src)
    im = Image.open(path).convert("RGB"); w, h = im.size
    for suffix, sz in (("", side), ("-m", 900)):
        k = min(1, sz / max(w, h)); r = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
        r.save(os.path.join(IMG, "p", name + suffix + ".webp"), quality=78, method=5)
        if not suffix: r.save(os.path.join(IMG, "p", name + ".jpg"), quality=78, progressive=True)

if __name__ == "__main__":
    for d in ("s", "l", "p"): os.makedirs(os.path.join(IMG, d), exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        list(ex.map(frame, mdg.PORTFOLIO + mdg.PHOTOGRAPHY)); list(ex.map(big, PRINTS.items()))
    # the texture that develops in the tray
    im = Image.open(os.path.join(mdg.ASSETS_DIR, "gallery/photography-035.jpg")).convert("RGB")
    im.crop((0, 0, 1199, 1700)).resize((900, 1276), Image.LANCZOS).save(os.path.join(IMG, "develop.webp"), quality=80, method=6)
