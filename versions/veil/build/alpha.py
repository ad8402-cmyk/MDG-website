"""Turns the transparent PNG stills into small webp files (called by stills.mjs)."""
import os, glob
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../img")
for n in ("veil-wide", "veil-tall", "net", "net-black"):
    f = f"{D}/{n}.png"
    if os.path.exists(f):
        Image.open(f).save(f"{D}/{n}.webp", quality=74, alpha_quality=90 if n[0] == "v" else 62, method=6); os.remove(f); print(n, os.path.getsize(f"{D}/{n}.webp") >> 10, "KB")
Image.open(f"{D}/lace.png").convert("RGB").save(f"{D}/lace.webp", quality=90, method=6)      # the small copy the site loads; the png is the master
