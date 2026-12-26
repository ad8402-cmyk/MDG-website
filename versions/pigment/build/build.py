#!/usr/bin/env python3
"""Builds the seven pages of the Pigment design. Facts come from ../shared/mdg.py; colours from palette.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared")); sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import mdg, palette
mdg.setup(__file__)
from mdg import e, href, PAGES, ORDER, A, V

ok, rows = palette.test()
assert ok, "\n".join(rows)
open(os.path.join(mdg.OUT, "css", "shades.css"), "w").write(palette.css())
SHADES = palette.SHADES

import pages
pages.main()
