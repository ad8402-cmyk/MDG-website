"""Where the films lie in the stills (build/places.json).

Every still shows the first frame of its film in an arch. Where the live picture cannot run, the page plays the film in
exactly that place, so the places have to be right to a fraction of a pixel. build.py compares still and film every time;
when a still has been photographed again and the arch has moved, find() looks for it and the new place is written down.

By hand, for all stills:   python3 build/places.py
"tall-cut" is an object that stands in front of an arch (the lid of the lipstick): middle and half size of an oval, as parts
of the arch. It is the only thing here that has to be set by eye.
"""
import json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); FILE = os.path.join(HERE, "places.json")
PLACES = json.load(open(FILE)); GOOD = .96

def save():
    with open(FILE + ".part", "w") as f: f.write("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in PLACES.items()) + "\n}\n")
    os.replace(FILE + ".part", FILE)

def open_still(shot, shape): return Image.open(os.path.join(OUT, "img", "still", f"{shot}-{shape}.webp")).convert("RGB")

def frame(poster, i, n):
    """Column i of the first frame of a film."""
    im = Image.open(os.path.join(OUT, "video", poster)).convert("RGB"); c = im.width / n
    return im.crop((round(i * c), 0, round((i + 1) * c), im.height))

def likeness(a, b): return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])

def alike(still, box, film):
    """How alike the still and the film are in the lower part of the arch (1 = the same picture)."""
    w, h = still.size; x, y, a, b = box; part = lambda im, l, t, r, u: np.asarray(im.convert("L").resize((24, 40), Image.BOX, box=(max(0, l), max(0, t), min(im.width, r), min(im.height, u))), float)
    return likeness(part(still, (x + a * .12) * w, (y + b * .3) * h, (x + a * .88) * w, (y + b * .93) * h), part(film, film.width * .12, film.height * .3, film.width * .88, film.height * .93))

def find(still, film):
    """Looks for the film in the whole still: (left, top, width, height as parts of the still), likeness."""
    W, H = still.size; ratio = film.height / film.width; tw, th = 24, round(24 * ratio); r0, r1, c0, c1 = int(th * .3), int(th * .92), 3, 21
    pattern = np.asarray(film.convert("L").resize((tw, th), Image.BOX), np.float32)[r0:r1, c0:c1]; pattern = pattern - pattern.mean(); pattern /= np.sqrt((pattern ** 2).sum()); best = (-1, None); part = .09
    while part < .75:                                                          # roughly: every size, every place
        k = tw / (part * W); w, h = round(W * k), round(H * k)
        if w > tw and h > th:
            grey = np.asarray(still.convert("L").resize((w, h), Image.BOX), np.float32)
            view = np.lib.stride_tricks.sliding_window_view(grey[r0:h - th + r1, c0:w - tw + c1], pattern.shape); flat = view.reshape(*view.shape[:2], -1); flat = flat - flat.mean(-1, keepdims=True)
            score = (flat @ pattern.ravel()) / np.maximum(np.sqrt((flat ** 2).sum(-1)), 1e-3); y, x = np.unravel_index(score.argmax(), score.shape)
            if score[y, x] > best[0]: best = (float(score[y, x]), [x / k, y / k, tw / k, th / k])
        part *= 1.05
    G = (120, round(120 * ratio)); ref = np.asarray(film.resize(G, Image.BICUBIC), float); v, u = np.mgrid[:G[1], :G[0]] / G[0]; m = (abs(u - .5) < .45) & (v < ratio * .95) & ((v > .5) | ((u - .5) ** 2 + (v - .5) ** 2 < .45 ** 2))     # the arch without its rim
    def score(q):                                                              # then finely, to a tenth of a pixel
        x, y, w, h = q; return likeness(np.asarray(still.resize(G, Image.BICUBIC, box=(max(0, x), max(0, y), min(W, x + w), min(H, y + h))), float)[m], ref[m])
    q = best[1]; s = score(q); step = best[1][2] / 24
    while step > .09:
        moved = False
        for d in (-step, step):
            for t in ([q[0] + d, q[1], q[2], q[3]], [q[0], q[1] + d, q[2], q[3]], [q[0] - d / 2, q[1] - d * ratio / 2, q[2] + d, q[3] + d * ratio], [q[0], q[1], q[2] + d, q[3]], [q[0], q[1], q[2], q[3] + d]):
                if t[2] > 20 and t[3] > 20 and t[0] < W - 20 and t[1] < H - 20 and (v := score(t)) > s + 1e-6: s, q, moved = v, t, True
        if not moved: step /= 2
    return [round(q[0] / W, 5), round(q[1] / H, 5), round(q[2] / W, 5), round(q[3] / H, 5)], s

if __name__ == "__main__":
    films = json.load(open(os.path.join(OUT, "video", "films.json")))
    for shot, p in PLACES.items():
        for shape in ("wide", "tall"):
            still = open_still(shot, shape); n = len(p[shape])
            for i, old in enumerate(p[shape]):
                box, s = find(still, frame(films[p["film"]]["poster"], i, n)); move = max(abs(a - b) * (still.width if k % 2 == 0 else still.height) for k, (a, b) in enumerate(zip(box, old)))
                print(f"{shot}-{shape} {i + 1}/{n}: likeness {s:.3f}, moved {move:.1f} px"); p[shape][i] = box if s >= GOOD else old
    save()
