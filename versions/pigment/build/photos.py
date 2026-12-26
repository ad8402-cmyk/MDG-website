#!/usr/bin/env python3
"""Cuts right-sized webp + jpg copies of the photographs shown large, and works out each portfolio photo's accent colour.
    python3 build/photos.py            (writes img/<name>-<width>.webp|jpg and build/accents.json)"""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "shared")); sys.dont_write_bytecode = True
import mdg; mdg.setup(__file__)
G, I = "gallery/make-up-hair-", "img/"
CUT = {"hero": G + "089.jpg", "skin": G + "044.jpg", "bridal": G + "109.jpg", "formals": G + "123.jpg", "editorial": G + "132.jpg", "hair": G + "040.jpg", "veil": G + "056.jpg",
       "photography": "gallery/photography-021.jpg", "studio": "gallery/photography-020.jpg", "portrait": "gallery/photography-029.jpg", "mirror": G + "051.jpg", "story": I + "about-story.jpg", "peony": G + "103.jpg",
       "marike": I + "team-marike.jpg", "alyssa": I + "team-alyssa.jpg", "darlene": I + "team-darlene.jpg", "emma": I + "team-emma.jpg"}
def cut():
    for f in os.listdir(os.path.join(mdg.OUT, "img")):
        if f.split("-")[0] in CUT and f.split("-")[-1].split(".")[0].isdigit(): os.remove(os.path.join(mdg.OUT, "img", f))
    for n, src in CUT.items():
        im = Image.open(os.path.join(mdg.ASSETS_DIR, src)).convert("RGB")
        for w in sorted({min(w, im.width) for w in (560, 900, 1300)}):
            r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); p = os.path.join(mdg.OUT, "img", f"{n}-{w}")
            r.save(p + ".webp", quality=76, method=6); r.save(p + ".jpg", quality=78, optimize=True, progressive=True)

def oklch(a):
    a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    M = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
    N = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
    o = np.cbrt(a @ M.T) @ N.T; return o[:, 0], np.hypot(o[:, 1], o[:, 2]), np.degrees(np.arctan2(o[:, 2], o[:, 1])) % 360
def accent(path):
    """the colour you would name first: the most saturated hue that is not simply skin, hair or wall"""
    im = Image.open(path).convert("RGB").resize((120, 120), Image.LANCZOS); a = np.asarray(im, float) / 255
    y, x = np.mgrid[0:120, 0:120]; c = np.exp(-(((x - 60) / 52) ** 2 + ((y - 62) / 56) ** 2)).reshape(-1); a = a.reshape(-1, 3); L, C, H = oklch(a)
    skin = ((H > 35) & (H < 92) & (C < .125)); w = c * np.clip(C - .045, 0, None) ** 1.6 * np.where(skin, .10, 1) * ((L > .16) & (L < .95))
    if (C * c).sum() / c.sum() < .012 or w.sum() < 1e-3: m = np.average(a, 0, c); k = 0
    else:
        h = np.bincount((H // 10).astype(int), w, 36); h = h + .6 * (np.roll(h, 1) + np.roll(h, -1)); b = h.argmax(); d = np.abs((H - b * 10 - 5 + 180) % 360 - 180) < 15
        s = w * d; t = np.sort(C[s > 0])[::-1]; cut_ = np.quantile(C[s > 0], .6); s = s * (C >= cut_); m = np.average(a, 0, s); k = 1
    l, ch, hu = (float(v[0]) for v in oklch(m[None])); return "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in m), round(l, 3), round(ch, 3), round(hu, 1)
def accents():
    out = {}
    for p in mdg.PHOTOS:
        t = os.path.join(mdg.ASSETS_DIR, "gallery", "thumbs", os.path.basename(p["file"]).replace(".png", ".jpg"))
        if not os.path.exists(t): t = os.path.join(mdg.ASSETS_DIR, p["file"])
        out[p["file"]] = accent(t)
    json.dump(out, open(os.path.join(HERE, "accents.json"), "w"), indent=0)
if __name__ == "__main__": cut(); accents()
