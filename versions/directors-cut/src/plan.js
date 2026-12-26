// What every surface is made of, and where the plaster work runs: panels, arches, skirting and cornice.
// The walls themselves come from set/*.glb; these numbers follow blender/sets.py. Metres, in the page's axes: x to the right, y up, z towards the visitor.
const F0 = .45, HEAD = 6.145;                               // floor behind the facade; the top of the high walls, with their coping
export const ARC = [2.8, 11.8, 20.8, 29.8, 38.8];           // the middle of each bay's arch
export const FOUND = 46.2;                                  // and of the founder's
export const POOL = [79, 93, 107, 121];                     // the arches in the pool stand this far apart, so that one at a time has the picture to itself (the file keeps them closer together)
export const GAP = .20;                                     // between the edge of the window and a panel that carries words

/** One wall: panels [left, foot, right, head], arches [middle, sill, width, height], its lowest and its highest line, and its ends.
 *  see(shot, z) says from where to where a window shows the wall at that depth. The great panels are the frame of the words: where a wall is longer than the window, its panel
 *  ends a hand's breadth inside the picture, so the words stand in a whole panel at every shape of window. */
const hold = (v, a, b) => Math.min(Math.max(v, a), b), flat = (list, n) => { const a = new Float32Array(n * 4); (list || []).forEach((v, i) => a.set(v, i * 4)); return a; };
const WALLS = [
  [/^wall-facade/, see => ({ panels: [[hold(see('forecourt', 0)[0] + GAP, -16.6, -9), .72, -4.52, 5.40]], arches: [-3, 0, 3].map(x => [x, F0, 2.2, 4.3]), foot: 0, head: HEAD })],
  [/^wall-free/, see => ({ panels: [[hold(see('court', -8.6)[0] + GAP, -5.42, -2), 1.0, -.05, 4.7]], foot: F0, head: 5.2 })],
  [/^wall-court-far/, () => ({ panels: [[-6.2, 1.0, 1.05, 5.6], [4.55, 1.0, 6.4, 5.6]], arches: [[2.8, F0, 2.6, 4.4]], foot: F0, head: HEAD })],
  [/^wall-court-/, () => ({ foot: F0, head: 6.1 })],
  [/^wall-(gal|fin)/, () => ({ foot: F0 })],
  [/^wall-bay(\d)/, (see, i) => { const c = ARC[i]; return { panels: [[c - 5.78, 1.0, c - 1.62, 4.86], [c + 1.72, 1.0, c + 2.78, 4.86]], arches: [[c, F0 + .05, 2.5, 3.85]], foot: F0, head: 5.395, ends: [c - (i ? 6 : 12), c + 3] }; }],
  [/^wall-founder/, see => ({ panels: [[42.36, 1.0, 44.24, 5.6], [48.16, 1.0, hold(see('founder', -50.9)[1] - GAP, 51.5, 57.4), 5.6]], arches: [[FOUND, F0 + .05, 3.1, 4.65]], foot: F0, head: HEAD, ends: [41.8, 57.8] })],
  [/^wall-arch(\d)/, (see, i) => ({ arches: [[POOL[i], .35, 2.5, 3.9]] })],
];
/** The powder on the walls, as light. */
const lin = h => [1, 3, 5].map(i => ((parseInt(h.slice(i, i + 2), 16) / 255 + .055) / 1.055) ** 2.4), PETAL = lin('#f5d4ca'), POWDER = lin('#c9dae7'), LILAC = lin('#dccfe6'), CHAMPAGNE = lin('#f6e3c4'), CELADON = lin('#d3e0cb'), PEARL = lin('#f8f3ea');
const SUNNY = [1.46, 1.25, 1.07], tone = (c, k = 1) => c.map((v, i) => v * SUNNY[i] * k);
/** Marble: the size of a slab, the place of one corner, 1 = with an inlay at the corners; and the walls it stands in front of, for its polish shows them: [left, right, depth, head, colour in the light]. */
const FACADE = [[-17, 9, 0, HEAD, tone(PETAL)]];
const SLABS = [
  [/^floor-fore/, [1.8, 1.8, -.9, 1.5, 1], FACADE], [/^floor-step/, [3.6, 1.8, -1.8, .3, 0], FACADE],
  [/^floor-court/, [1.625, 1.6, 0, -.6, 1], [[-6.9, 6.9, -15, HEAD, tone(PETAL)], [-5.7, .35, -8.6, 5.2, tone(POWDER, .7)]]],
  [/^floor-gallery/, [1.3, 1.3, 2.8, -15.5, 1], [[-99, 99, -38, 5.45, tone(PEARL, .8)]]],
  [/^floor-arcade/, [1.8, 1.8, 2.2, -38.5, 1], [...ARC.map((c, i) => [c - (i ? 6 : 12), c + 3, i % 2 ? -50.9 : -50, 5.395, tone([PETAL, POWDER, LILAC, CHAMPAGNE, CELADON][i])]), [41.8, 57.8, -50.9, HEAD, tone(PEARL)]]],
];

/** Everything the shader has to know about one part of the set, by its name: { slab, backs } for marble, { panels, arches, count, wall } for walls with mouldings, nothing for plain plaster. */
export function plan(part, see) {
  const n = part.name, s = SLABS.find(s => s[0].test(n)); if (s) return { slab: s[1], backs: s[2] };
  for (const [r, f] of WALLS) {
    const m = n.match(r); if (!m) continue; const w = f(see, m[1] - 1), ends = w.ends || [part.min[0], part.max[0]];
    return { panels: flat(w.panels, 2), arches: flat(w.arches, 3), count: [w.panels?.length || 0, w.arches?.length || 0], wall: [w.foot ?? -99, w.head ?? 99, ...ends] };
  }
  return {};
}
