#!/usr/bin/env python3
"""Makes the tall 5:7 crops used by The Looks chapter (3D gallery panels and its still fallback).
Run once, or again after changing LOOK_PHOTOS in build.py:  python3 build/images.py"""
import os, sys
from PIL import Image, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
ASSETS = os.path.normpath(os.path.join(OUT, "..", "..", "assets"))
sys.path.insert(0, HERE)
from build import LOOK_PHOTOS
for num, _cat, focus in LOOK_PHOTOS:
    im = Image.open(os.path.join(ASSETS, "gallery", f"make-up-hair-{num}.jpg")).convert("RGB")
    im = ImageOps.fit(im, (640, 896), Image.LANCZOS, centering=focus)
    im.save(os.path.join(OUT, "img", "looks", f"look-{num}.jpg"), quality=80, optimize=True, progressive=True)
    im.save(os.path.join(OUT, "img", "looks", f"look-{num}.webp"), quality=76, method=6)
    print("look", num)
