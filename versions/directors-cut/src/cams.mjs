// Writes set/cams.json:  node src/cams.mjs [out]
// Every key says where the camera stands and what has to be where in the frame; the lens and the shift of the picture plane follow from that.
// Axes of the set: x right, y into the picture, z up, metres. The camera always looks straight ahead, so uprights stay upright.
// u, v = place in the frame, 0..1 from the top left. H = how many metres of the set fill the height of the frame at the depth of the point.
import { writeFileSync, renameSync } from 'node:fs';
const GX = 2.8, ARC = [2.8, 11.8, 20.8, 29.8, 38.8], FOUND = 46.2, DUSK = 160, r = v => +v.toFixed(4);
export const POOL = [79, 93, 107, 121];              // the four arches in the water stand this far apart (the engine moves them there)
const key = (a, p, [x, y, z], [X, Y, Z], [u, v], H) => { const d = Y - y, f = 2 * d / H; return { p, pos: [r(x), r(y), r(z)], look: [r(x), r(y + 10), r(z)], fov: r(2 * Math.atan(1 / f) * 180 / Math.PI), shift: [r(((X - x) * f / d - (2 * u - 1) * a) / 2), r(((Z - z) * f / d - (1 - 2 * v)) / 2)] }; };
const max = Math.max, min = Math.min;

const shots = {
  // three doors, steps and a band of sky; words on the plaster at the left (wide) or on the pale floor (tall)
  forecourt: (a, w) => {
    const H = w ? max(9.4, 15.4 / a) : max(8.75 / a, 14.6), u = w ? .702 : .5, v = w ? .803 : .128 + 5.65 / H, y = w ? -14 : -15.4, at = (p, y, k) => key(a, p, [0, y, w ? 1.9 : 2.2], [0, 0, .45], [u, v], H * k);
    return [at(0, y, 1), at(.17, y + .22, .986), key(a, .60, [0, w ? -5.4 : -7.2, 2.25], [0, 0, 2.6], [.5, w ? .5 : .43], w ? 4.7 : max(6.6, 3.1 / a)), key(a, 1, [.05, -.7, 2.1], [.05, 15, 2.1], [.5, w ? .52 : .46], w ? 13.2 : max(17, 9.2 / a))];
  },
  // the charcoal wall carries the words (wide); on phones it stands in the upper half
  court: (a, w) => {
    const H = w ? min(6.75, 6.02 / .445 / a) : max(11.6, 5.6 / a);
    if (w) return [key(a, 0, [.9, 1.15, 2.15], [.35, 8.6, .45], [.445, .885], H), key(a, .42, [.98, 1.6, 2.15], [.35, 8.6, .45], [.445, .888], H * .955), key(a, .56, [1.5, 3.5, 2.15], [.35, 8.6, .45], [.45, .97], 4.7), key(a, .92, [1.62, 3.85, 2.15], [.35, 8.6, .45], [.45, .985], 4.45), key(a, 1, [1.85, 5.0, 2.13], [2.8, 15, 2.6], [.66, .5], 8.6)];
    return [key(a, 0, [.4, .85, 2.15], [.35, 8.6, .45], [.52, .515], H), key(a, .42, [.46, 1.25, 2.15], [.35, 8.6, .45], [.51, .518], H * .95), key(a, .56, [1.0, 3.4, 2.15], [2.8, 15, .45], [.64, .515], max(15.5, 9.5 / a)), key(a, .92, [1.15, 3.85, 2.15], [2.8, 15, .45], [.63, .518], max(14.6, 9 / a)), key(a, 1, [1.6, 5.2, 2.13], [2.8, 15, .45], [.6, .53], max(12.4, 7.6 / a))];
  },
  gallery: (a, w) => { const H = w ? 9.6 : max(12.4, 6.6 / a), g = (p, y, h, v) => key(a, p, [GX, y, 2.1], [GX, y + 10, 2.1], [.5, v], h); return [g(0, 15.55, H, .50), g(.10, 16.1, H, .50), g(1, 35.4, H * .93, w ? .54 : .5)]; },
  // five bays; the arch right of the words, its object beside it (wide), or both in the upper half (tall)
  // (wide: the bay of the arch begins left of the words, so no letter ever stands on the neighbour's wall)
  // (the last one fits between the comb on its left and the brush on its right, so neither is cut by the edge of the frame)
  arcade: (a, w) => ARC.flatMap((x, i) => {
    const far = i % 2, u0 = a > 1.5 ? .567 - max(0, a - 1.85) * .07 : .592, last = w && i === 4 && a < 2.2, H = w ? min(max(6.4, 8.3 / a), (far ? 5.7 : 6.1) / (u0 - .035) / a, last ? 10.94 / a : 99) : max(9.75, 4.52 / a) * (far ? .985 : 1), W = H * a, u = w ? last ? min(max(u0, 1 - 4.67 / W), 6.27 / W) : u0 : max(.045 + 1.25 / W, .5 - .82 / W), v = w ? .885 : .522, z = w ? 1.9 : 2.2, c = w ? -.78 : .72;
    const at = (p, dx, dy) => key(a, p, [x + c + dx, (w ? 40.2 : 39.6) + dy, z], [x, 50, .45], [u, v], H * (1 - dy / 10)); return [at(i * .2 + [.02, .042, .042, .042, .026][i], -.05, 0), at(i * .2 + .158, .05, .30)];
  }),
  founder: (a, w) => { const H = w ? max(7.65, 9.66 / a) : max(11.7, 5.5 / a), W = H * a, u = w ? min(.372, .497 - 1.55 / W) : .5 + .66 / W, at = (p, dy) => key(a, p, [FOUND + (w ? 2.3 : -.3), (w ? 39.9 : 39.4) + dy, 2.2], [FOUND, 50.9, .45], [u, w ? .885 : .522], H * (1 - dy / 11)); return [at(0, 0), at(1, w ? .8 : .6)]; },
  // one arch at a time, standing in its own reflection
  water: (a, w) => POOL.flatMap((x, i) => {
    const H = w ? (a > 1.9 ? 7.7 : max(8.3, 10.6 / a)) : max(12.7, 4.9 / a), u = w ? (a > 1.5 ? .69 : .705) : .5, c = w ? -1.6 : 0, at = (p, dx, dy) => key(a, p, [x + c + dx, (w ? -3 : -7.5) + dy, w ? 2.5 : .95], [x, 8, 0], [u, w ? .70 : .475], H * (1 - dy / 11)); return [at(i * .25 + (i ? .05 : .02), -.05, 0), at(i * .25 + .20, .06, .25)];
  }),
  // low at the water's edge: the whole word stands on its own mirror image
  dusk: (a, w) => { const H = w ? max(14.6, 17.6 / a) : max(17.4 / a, 15), y = w ? -12.5 : -14, z = w ? 1.05 : 1.3, D = 8.8 - y, at = (p, d) => key(a, p, [DUSK, y + d, z], [DUSK, 8.8, 0], [.5, w ? .742 : .645], H * (1 - d / D)); return [at(0, 0), at(1, w ? 1.5 : 1.2)]; },
};
const W0 = 16 / 9, T0 = 860 / 1864, out = {};
for (const [name, f] of Object.entries(shots)) out[name] = { wide: f(W0, true), tall: f(T0, false), more: [...[1.15, 1.34, 1.6, 2.05, 2.4].map(a => ({ a, wide: true, keys: f(a, true) })), ...[.42, .56, .66, .75, .9, 1.149].map(a => ({ a, wide: false, keys: f(a, false) }))] };
const file = process.argv[2] ? process.argv[2] : new URL('../set/cams.json', import.meta.url).pathname; writeFileSync(file + '.tmp', JSON.stringify(out)); renameSync(file + '.tmp', file); console.log(file, JSON.stringify(out).length, 'bytes');
