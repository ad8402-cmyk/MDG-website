// Where the veil hangs, and who is holding it.
const lerp = (a, b, t) => a + (b - a) * t;
// the short side is drawn across the far cheek
const corner = (o, c, k) => { const r = (c.rows - 1) * c.cols, r2 = Math.round((c.rows - 1) * .62) * c.cols; for (let i = c.cols - 5; i < c.cols; i += 2) { const d = (c.cols - 1 - i) * .03; o.push({ c: r + i, x: 1.09 - d, y: 1.04, z: .10, k: .05 * k, f: 1 }, { c: r2 + i, x: 1.085 - d, y: .62, z: .03, k: .05 * k, f: 1 }); } return o; };
// While it is worn, two unseen hands arrange the train: the long corner is laid out to the left, the short side falls over the face.
export const TRAIN = {
  wide: { wind: [-.35, .1, .25], pull: (c, k = 1) => { const o = [], r = (c.rows - 1) * c.cols; for (let i = 0; i < 30; i += 3) { const u = i / 29; o.push({ c: r + i, x: lerp(-1.12, -.16, u), y: lerp(1.06, 1.36, u) + Math.sin(u * 9) * .03, z: -.14 + .11 * Math.sin(u * 15), k: .08 * k }); } return corner(o, c, k); } },
  tall: { wind: [-.12, .1, .25], pull: (c, k = 1) => { const o = [], r = (c.rows - 1) * c.cols; for (let i = 0; i < 24; i += 3) { const u = i / 23; o.push({ c: r + i, x: lerp(-.10, .22, u), y: lerp(1.95, 1.85, u), z: -.05 + .10 * Math.sin(u * 13), k: .05 * k }); } return corner(o, c, k); } },
};

// The reveal. Two hands take the front hem at chest height, carry it forward and up, and lay it back over the crown.
const PATH = [[0, 0, 0], [.05, -.10, .12], [.07, -.52, .24], [.02, -1.02, .16], [-.05, -1.20, -.12], [-.10, -1.00, -.34], [-.14, -.72, -.36]];
export function lift(c, p, home, ox = 0, oy = 0) {
  if (p <= .002) return [];
  const o = [], r = (c.rows - 1) * c.cols, s = Math.min(.9999, p) * (PATH.length - 1), a = s | 0, f = s - a, cr = k => { const P = i => PATH[Math.max(0, Math.min(PATH.length - 1, i))][k], q0 = P(a - 1), q1 = P(a), q2 = P(a + 1), q3 = P(a + 2); return .5 * (2 * q1 + (q2 - q0) * f + (2 * q0 - 5 * q1 + 4 * q2 - q3) * f * f + (3 * q1 - q0 - 3 * q2 + q3) * f * f * f); };
  const dx = cr(0), dy = cr(1), dz = cr(2);
  for (let i = Math.round(c.cols * .50); i < c.cols; i += 2) {
    const u = i / (c.cols - 1), k = (r + i) * 3, near = Math.exp(-Math.pow((u - .62) / .07, 2)) + Math.exp(-Math.pow((u - .90) / .07, 2));
    // the last third lays the lace down behind the shoulder, clear of the face
    const e = Math.min(1, Math.max(0, (p - .62) / .38)), w = e * e * (3 - 2 * e), v = (u - .5) * 2, fx = .02 + v * .40, fy = .90 - v * .15, fz = -.30 + .04 * Math.sin(u * 40);
    const hx = home[k] + dx, hy = home[k + 1] + dy + (1 - Math.min(1, near)) * .06, hz = Math.max(-.34, home[k + 2] + dz);
    o.push({ c: r + i, x: lerp(hx, fx + ox, w), y: lerp(hy, fy + oy, w), z: lerp(hz, fz, w), k: Math.min(1, p * 8) * (.05 + .11 * Math.max(w, Math.min(1, near))) });
  }
  return o;
}

// Hanging arrangements. Each returns the resting place of every point along the top edge of the fabric, in cloth units.
const pleat = (u, n) => Math.sin(u * Math.PI * 2 * n) * .5 + .5;
// swag: knots = [[u, x, y], ...] pinned with pearls, fabric dipping in between
export function swag(cols, knots, sag = .17) {
  const o = []; for (let i = 0; i < cols; i++) { const u = i / (cols - 1); let a = 0; while (a < knots.length - 2 && u > knots[a + 1][0]) a++; const [u0, x0, y0] = knots[a], [u1, x1, y1] = knots[a + 1], t = Math.min(1, Math.max(0, (u - u0) / (u1 - u0)));
    const e = t < .5 ? .5 * Math.pow(2 * t, 1.35) : 1 - .5 * Math.pow(2 - 2 * t, 1.35), b = 4 * t * (1 - t), pl = pleat(u, 15); o.push([lerp(x0, x1, e), lerp(y0, y1, e) + sag * Math.pow(b, .8) + pl * .012, .02 + pl * .10 * (1 - b * .55)]); }
  return o;
}
// curtain: evenly gathered between two points, drawn aside as open goes 0..1
export function curtain(cols, x0, x1, y, open = 0, side = -1) {
  const o = [], w = lerp(x1 - x0, .16, open); for (let i = 0; i < cols; i++) { const u = i / (cols - 1), pl = pleat(u, 13), x = side < 0 ? x0 + w * u : x1 - w * (1 - u); o.push([x, y + pl * .006, .02 + pl * lerp(.10, .16, open)]); }
  return o;
}
// gathered to one pearl comb
export function gather(cols, x, y, spread = .10, lean = 0) {
  const o = []; for (let i = 0; i < cols; i++) { const u = i / (cols - 1), a = (u - .5) * 2, pl = pleat(u, 11); o.push([x + a * spread, y + a * a * .04 + a * lean + pl * .006, .03 + pl * .085 - Math.abs(a) * .04]); }
  return o;
}
