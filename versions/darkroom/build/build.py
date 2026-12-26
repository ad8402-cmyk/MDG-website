"""Builds the seven pages of the Darkroom design from the shared facts:  python3 build/build.py"""
from parts import mdg, home
from pages import about, services, pricing, portfolio, photography, contact

mdg.write({"index": home, "about-us": about, "our-services": services, "our-pricing": pricing,
           "make-up-hair": portfolio, "photography": photography, "contact": contact})
