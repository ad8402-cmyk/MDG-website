#!/usr/bin/env python3
"""Derive aspect-preserving medium images (webp + jpg) from the shared gallery for the
masonry layouts, the selected-work strip and feature images. Output: ../img/m and ../img/l.
Run once (or whenever the curated lists in build.py change):  python3 build/images.py"""
import json, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.normpath(os.path.join(ROOT, '..', '..', 'assets'))
sys.path.insert(0, HERE)
from curation import SELECTED, FEATURES, LARGE

def derive(rel, outdir, width):
    os.makedirs(outdir, exist_ok=True)
    name = os.path.splitext(os.path.basename(rel))[0]
    im = Image.open(os.path.join(ASSETS, rel)).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(outdir, name + '.jpg'), quality=80, optimize=True, progressive=True)
    im.save(os.path.join(outdir, name + '.webp'), quality=78, method=6)

photos = json.load(open(os.path.join(ASSETS, 'data', 'photos.json')))
medium = {p['file'] for p in photos if p['group'] == 'photography'}
medium |= {'gallery/%s.jpg' % n for n in SELECTED + FEATURES}
for rel in sorted(medium):
    derive(rel, os.path.join(ROOT, 'img', 'm'), 760)
for n in LARGE:
    derive('gallery/%s.jpg' % n, os.path.join(ROOT, 'img', 'l'), 1800)
print('derived', len(medium), 'medium +', len(LARGE), 'large')
