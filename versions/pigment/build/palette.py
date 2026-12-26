"""The shades. One table of cosmetic colours, one table of shade themes, and the arithmetic that keeps every
pairing readable: each field colour gets an ink (body text, at least 4.5:1, aiming higher) and a pop (large type, at least 3:1).

Run on its own to test every theme:  python3 build/palette.py
"""
SHADES = {  # key: (name on the pan, colour)
    "oxblood":   ("Oxblood",   "#5b0d1d"),
    "brick":     ("Brick",     "#a5341d"),
    "coral":     ("Hot coral", "#ff5d47"),
    "peach":     ("Peach",     "#ffb08a"),
    "tangerine": ("Tangerine", "#ff7d1f"),
    "raspberry": ("Raspberry", "#c41150"),
    "plum":      ("Plum",      "#4c1640"),
    "bronze":    ("Bronze",    "#875125"),
    "nude":      ("Nude",      "#e8bfa4"),
}
PAPER = "#f6e6db"       # the bare paper the swatches are smeared on
GRAPHITE = "#26262a"
DARK = ["#2b0410", "#260720", "#2a0f04"]          # inks for light grounds: oxblood, plum, bronze, taken nearly to black
LIGHT = ["#ffe9dc", "#fff0ea", "#ffffff"]         # inks for dark grounds, palest first choice

# Five fields per theme, in the order the pages use them. The first is the shade you picked.
THEMES = {
    "coral":     ["coral", "oxblood", "peach", "raspberry", "tangerine"],
    "oxblood":   ["oxblood", "coral", "nude", "brick", "peach"],
    "brick":     ["brick", "peach", "oxblood", "tangerine", "nude"],
    "peach":     ["peach", "raspberry", "tangerine", "plum", "coral"],
    "tangerine": ["tangerine", "plum", "peach", "raspberry", "coral"],
    "raspberry": ["raspberry", "peach", "plum", "coral", "nude"],
    "plum":      ["plum", "tangerine", "nude", "raspberry", "peach"],
    "bronze":    ["bronze", "nude", "oxblood", "tangerine", "peach"],
    "nude":      ["nude", "brick", "coral", "oxblood", "bronze"],
}
# Loose powder on the home screen: main pigment, second pigment, accent. The headline is set in the ink of the first field, so the
# first two (which drift against the letters) must hold 3:1 against that ink. The accent is kept away from the letters.
POWDER = {
    "coral": ("raspberry", "peach", "oxblood"), "oxblood": ("raspberry", "brick", "peach"), "brick": ("oxblood", "raspberry", "peach"),
    "peach": ("coral", "tangerine", "raspberry"), "tangerine": ("raspberry", "peach", "plum"), "raspberry": ("plum", "brick", "coral"),
    "plum": ("raspberry", "bronze", "tangerine"), "bronze": ("oxblood", "brick", "nude"), "nude": ("coral", "tangerine", "brick"),
}
# Large type on each colour. Checked below; a pairing under 3:1 stops the build.
POP = {
    "oxblood": "coral", "brick": "peach", "coral": "#3a0512", "peach": "raspberry", "tangerine": "plum",
    "raspberry": "peach", "plum": "tangerine", "bronze": "peach", "nude": "brick",
}

def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def lum(h):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    r, g, b = (f(c / 255) for c in rgb(h)); return .2126 * r + .7152 * g + .0722 * b
def cr(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
def hexof(k): return SHADES[k][1] if k in SHADES else k

def ink(bg):
    """The first ink that is comfortable (7:1), else the strongest one there is."""
    pool = LIGHT if lum(bg) < .18 else DARK
    for c in pool:
        if cr(c, bg) >= 7: return c
    return max(LIGHT + DARK, key=lambda c: cr(c, bg))
def pop(key): return hexof(POP[key])

def test():
    rows, ok = [], True
    for k, (n, c) in SHADES.items():
        a, b = cr(ink(c), c), cr(pop(k), c)
        ok &= a >= 4.5 and b >= 3
        rows.append(f"{n:10} {c}  ink {ink(c)} {a:5.2f}   pop {pop(k)} {b:5.2f}")
    a = cr(ink(PAPER), PAPER); rows.append(f"paper {a:.2f}"); ok &= a >= 4.5
    for t, f in THEMES.items():
        assert f[0] == t and len(f) == 5 and len(set(f)) == 5, t
        assert t not in POWDER[t], t
        c = [cr(hexof(k), ink(hexof(t))) for k in POWDER[t][:2]]
        rows.append(f"powder on {t:10} {c[0]:5.2f} {c[1]:5.2f}"); ok &= min(c) >= 3
    return ok, rows

def css():
    out = []
    for t, fields in THEMES.items():
        sel = f':root,[data-shade="{t}"]' if t == "coral" else f'[data-shade="{t}"]'
        v = []
        for i, k in enumerate(fields, 1):
            c = SHADES[k][1]; v += [f"--f{i}:{c}", f"--f{i}i:{ink(c)}", f"--f{i}p:{pop(k)}"]
        v += [f"--p{i}:{SHADES[k][1]}" for i, k in enumerate(POWDER[t], 1)]
        v.append("--logo:" + ("brightness(0) invert(1)" if lum(hexof(t)) < .18 else "brightness(0)"))
        out.append(sel + "{" + ";".join(v) + "}")
    for k, (n, c) in SHADES.items():
        out.append(f".s-{k}{{--bg:{c};--ink:{ink(c)};--pop:{pop(k)}}}")
    out.append(f".paper{{--bg:{PAPER};--ink:{ink(PAPER)};--pop:{hexof('oxblood')}}}")
    return "/* Written by build/palette.py. Edit the tables there, not this file. */\n" + "\n".join(out) + "\n"

if __name__ == "__main__":
    ok, rows = test(); print("\n".join(rows)); print("all pairs pass" if ok else "A PAIR FAILS")
