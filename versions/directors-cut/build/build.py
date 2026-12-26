"""Builds the seven pages of this version:   python3 build/build.py

Words, prices and search data come from versions/shared/mdg.py; the page texts are in build/pages.py.
Pictures are cropped and sized by build/pictures.py. Films (video/), the live 3D picture (js/set.min.js) and
sounds (sound/) are picked up when they are there and left out when they are not.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "shared"), HERE]
import mdg; mdg.setup(__file__)
import pictures
import pages

pictures.run(pages.BIG)
BUILDERS = {"index": pages.index, "about-us": pages.about_us, "our-services": pages.our_services, "our-pricing": pages.our_pricing, "make-up-hair": pages.make_up_hair, "photography": pages.photography, "contact": pages.contact}
for key, make in BUILDERS.items():
    out = make(); assert "Albany" not in out and "4035" not in out, key
    path = os.path.join(mdg.OUT, key + ".html")
    with open(path + ".part", "w") as f: f.write(out)
    os.replace(path + ".part", path); print(f"{key}: {len(out) // 1024} KB")
