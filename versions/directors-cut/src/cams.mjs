// Writes set/cams.json:  node src/cams.mjs [out]
// Every key says where the camera stands and what has to be where in the frame; the lens and the shift of the picture plane follow from that.
// Axes of the set: x right, y into the picture, z up, metres. The camera always looks straight ahead, so uprights stay upright.
// u, v = place in the frame, 0..1 from the top left. H = how many metres of the set fill the height of the frame at the depth of the point, W = its width.
// Wide windows carry the words on a plaster panel beside the picture. While they are read the camera may come closer, but the edge of the window on their side stays on the same spot
// of the wall (L or R): so the moulding round the words never drifts into them.
import { writeFileSync, renameSync } from 'node:fs';
import { ARC, FOUND, POOL } from './plan.js';
const GX = 2.8, DUSK = 160, r = v => +v.toFixed(4);
const key = (a, p, [x, y, z], [X, Y, Z], [u, v], H) => { const d = Y - y, f = 2 * d / H; return { p, pos: [r(x), r(y), r(z)], look: [r(x), r(y + 10), r(z)], fov: r(2 * Math.atan(1 / f) * 180 / Math.PI), shift: [r(((X - x) * f / d - (2 * u - 1) * a) / 2), r(((Z - z) * f / d - (1 - 2 * v)) / 2)] }; };
const max = Math.max, min = Math.min;
/** A number that was found by eye at a few shapes of window, [shape, value], and runs evenly between them. */
const by = (a, ...q) => { const i = q.findIndex(k => k[0] >= a); if (i < 0) return q[q.length - 1][1]; if (!i) return q[0][1]; const [A, u] = q[i - 1], [B, v] = q[i]; return u + (v - u) * (a - A) / (B - A); };

const shots = {
  // three doors, steps and a band of sky; words on the plaster at the left (wide) or on the pale floor (tall)
  forecourt: (a, w) => {
    const H = w ? min(max(9.4, 15.4 / a), 25.5 / a) : max(8.75 / a, 14.6), v = w ? .803 : .128 + 5.65 / H + by(a, [.4614, .042], [.56, 0]), y = w ? -14 : -15.4, L = min(.702 * H * a, 16.7),           // (the house is 26 m long: neither end comes into the widest windows)
       at = (p, y, k) => key(a, p, [0, y, w ? 1.9 : 2.2], [0, 0, .45], [w ? L / (H * k * a) : .5, v], H * k);
    return [at(0, y, 1), at(.17, y + .22, w ? .99 : .986), key(a, .60, [0, w ? -5.4 : -7.2, 2.25], [0, 0, 2.6], [.5, w ? .5 : .43], w ? 4.7 : max(6.6, 3.1 / a)), key(a, 1, [.05, -.7, 2.1], [.05, 15, 2.1], [.5, w ? .52 : .46], w ? 13.2 : max(17, 9.2 / a))];
  },
  // the powder-blue wall carries the words (wide); on phones it stands in the upper half
  court: (a, w) => {
    const H = w ? by(a, [2.004, 6.75], [2.4, 5.64], [2.5, 5.45], [2.72, 5.33], [2.9, 5.15]) : max(11.6, 5.6 / a);
    if (w) { const L = min((.445 + max(0, 1.6 - a) * .2) * H * a, 5.94), wall = (p, x, y, k, v) => key(a, p, [x, y, 2.15], [.35, 8.6, .45], [L / (H * k * a), v], H * k); return [wall(0, .9, 1.15, 1, .885), wall(.42, .98, 1.6, .975, .888), wall(.49, 1.2, 2.35, .93, .907), wall(.56, 1.42, 3.1, .885, .925), wall(.74, 1.485, 3.3, .875, .929), wall(.92, 1.55, 3.5, .865, .932), key(a, 1, [1.85, 5.0, 2.13], [2.8, 15, 2.6], [.66, .5], 8.6)]; }
    return [key(a, 0, [.4, .85, 2.15], [.35, 8.6, .45], [.52, .515], H), key(a, .42, [.46, 1.25, 2.15], [.35, 8.6, .45], [.51, .518], H * .95), key(a, .56, [1.0, 3.4, 2.15], [2.8, 15, .45], [.64, .515], max(15.5, 9.5 / a)), key(a, .92, [1.15, 3.85, 2.15], [2.8, 15, .45], [.63, .518], max(14.6, 9 / a)), key(a, 1, [1.6, 5.2, 2.13], [2.8, 15, .45], [.6, .53], max(12.4, 7.6 / a))];
  },
  gallery: (a, w) => { const H = w ? 9.6 : max(12.4, 6.6 / a), g = (p, y, h, v) => key(a, p, [GX, y, 2.1], [GX, y + 10, 2.1], [.5, v], h); if (w) return [g(0, 16.2, H, .50), g(.10, 16.55, H, .50), g(1, 35.4, H * .93, .54)];
    // a tall window is narrower than an arch: the camera strolls from one side to the other, so that a whole photograph stands in the middle again and again
    const see = (p, wall, s, back) => key(a, p, [GX + s * .95 * by(a, [.6, 1], [1.1, .45]), wall - back, 2.1], [GX + s * 2.385, wall, 2.47], [.5 + s * by(a, [.5, 0], [.9, .2]), .43], max(H * 1.09, 5.9 / a) * back / 10);
    return [g(0, 15.55, H, .50), g(.05, 15.9, H, .50), see(.17, 19.9, -1, 2.75), see(.23, 19.9, -1, 2.4), see(.41, 25.3, 1, 2.75), see(.47, 25.3, 1, 2.4), see(.65, 30.7, -1, 2.75), see(.71, 30.7, -1, 2.4), g(1, 35.4, H * .93, .5)]; },
  // five bays; the arch right of the words, its object beside it (wide), or both in the upper half (tall)
  // (wide: the window begins just inside the left end of the bay, so the whole panel is in the picture and nothing of the neighbour stands behind the words)
  // (the last one fits between the comb on its left and the brush on its right, so neither is cut by the edge of the frame; only the very widest windows take in the founder's arch, all of it)
  // (the wider the window, the lower the eye: so what stands on the floor in front of the wall keeps its feet in the picture. In windows of 4 to 3 the camera stands further right, and the objects come closer to the arch)
  arcade: (a, w) => ARC.flatMap((x, i) => {
    const far = i % 2, last = i === 4, L = 5.97, Y = w && far ? 50.9 : 50, z = w ? by(a, [1.78, 1.9], [2.12, 1.35], [2.5, 1.1]) : 2.2, c = w ? by(a, [1.34, -.28], [1.6, -.78]) : .72, push = !w ? .30 : last ? by(a, [1.6, .12], [2.02, .2]) : by(a, [1.5, .12], [1.7, .30], [2.02, .30], [2.12, .12]);
    const W = !w ? max(9.75, 4.52 / a) * (far ? .985 : 1) * a : last ? by(a, [1.34, 9.42], [1.71, 10.72], [2.05, 10.85], [2.19, 10.85], [2.21, 14.6]) : far ? by(a, [1.5, 9.42], [2.022, 12.7], [2.4, 12.95], [2.5, 13.4], [2.72, 13.6], [2.9, 14.3]) : by(a, [1.5, 9.42], [2.022, 12.7], [2.4, 12.85], [2.66, 12.88], [2.72, 13.2], [2.9, 14]), H = W / a;
    const v = w ? min(max(.893, .11 + 4.45 / H), .988 - (last ? .15 : .4) * (z - .45) / H, .96) : .522;      // v: the head of the panel stays clear of the page's header, and the object whole
    const at = (p, dx, dy) => { const k = 1 - dy / 10; return key(a, p, [x + c + dx, (w ? 40.2 : 39.6) + dy, z], [x, Y, .45], [w ? L / (W * k) : max(.045 + 1.25 / W, .5 - .82 / W), v], H * k); }; return [at(i * .2 + [.02, .042, .042, .042, .026][i], -.05, 0), at(i * .2 + .158, .05, push)];
  }),
  // the words right of the arch
  founder: (a, w) => { const H = w ? by(a, [1.15, 8.45], [1.25, 7.8], [1.34, 7.45], [1.5, 7.65], [2.27, 7.65], [2.4, 7.25], [2.9, 6]) : max(11.7, 5.5 / a), W = H * a, u = w ? min(.372, .497 - (a < 1.5 ? 1.45 : 1.55) / W) : .5 + .66 / W, R = (1 - u) * W, at = (p, dy) => { const k = 1 - dy / 11; return key(a, p, [FOUND + (w ? 2.3 : -.3), (w ? 39.9 : 39.4) + dy, 2.2], [FOUND, 50.9, .45], [w ? 1 - R / (W * k) : u, w ? by(a, [2.4, .885], [2.6, .905]) : .522], H * k); }; return [at(0, 0), at(1, w ? .8 : .6)]; },
  // one arch at a time, standing in its own reflection
  water: (a, w) => POOL.flatMap((x, i) => {
    const H = w ? (a > 1.9 ? by(a, [2.2, 7.7], [2.4, 7.4], [2.72, 7.05], [2.9, 6.9]) : max(8.3, 10.6 / a)) : max(12.7, 4.9 / a), u = w ? (a > 1.5 ? min(.69, 11.7 / (H * a)) : .705) : .5, c = w ? -1.6 : 0,          // (the arch before it stays outside the widest windows)
      at = (p, dx, dy) => key(a, p, [x + c + dx, (w ? -3 : -7.5) + dy, w ? 2.5 : 2.05], [x, 8, 0], [u, w ? by(a, [2.2, .70], [2.72, .735]) : .475], H * (1 - dy / 11)); return [at(i * .25 + (i ? .05 : .02), -.05, 0), at(i * .25 + .20, .06, .25)];
  }),
  // low at the water's edge: the whole word stands on its own mirror image, and the sky above it belongs to the page's words
  dusk: (a, w) => { const H = w ? max(15.6, 18.2 / a) : max(17.4 / a, 15), y = w ? -12.5 : -14, z = w ? 1.05 : 1.3, D = 8.8 - y, at = (p, d) => key(a, p, [DUSK, y + d, z], [DUSK, 8.8, 0], [.5, w ? .775 : .70], H * (1 - d / D)); return [at(0, 0), at(1, w ? 1.5 : 1.2)]; },
};
const W0 = 16 / 9, T0 = 860 / 1864, out = {};
for (const [name, f] of Object.entries(shots)) out[name] = { wide: f(W0, true), tall: f(T0, false), more: [...[1.15, 1.34, 1.5, 1.6, 1.71, 2.022, 2.12, 2.19, 2.21, 2.4, 2.5, 2.66, 2.72, 2.9].map(a => ({ a, wide: true, keys: f(a, true) })), ...[.42, .56, .66, .75, .9, 1.149].map(a => ({ a, wide: false, keys: f(a, false) }))] };
const file = process.argv[2] ? process.argv[2] : new URL('../set/cams.json', import.meta.url).pathname; writeFileSync(file + '.tmp', JSON.stringify(out)); renameSync(file + '.tmp', file); console.log(file, JSON.stringify(out).length, 'bytes');
