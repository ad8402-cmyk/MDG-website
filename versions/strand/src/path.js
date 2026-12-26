/* Where the hair goes. A route is a list of points on the page; each says how the hair is being worn there.
   x y      centre, in page pixels
   w d      half the width and half the depth of the hair
   wave     how far it swings (px)      pitch   length of one wave, twist or plait (px)
   twist    0..1 two-strand rope        braid   0..1 three-strand plait       r   half the width of one strand of a twist or plait
   split    gap opened between three partings (px)
   ph       optional: be exactly this far round the wave, twist or plait here (radians)
   loose    0 combed flat .. 1 falling free      z   lift off the page       fine   strand thickness multiplier */
export const KEYS = ['w', 'd', 'r', 'wave', 'twist', 'braid', 'split', 'loose', 'pitch', 'fine', 'z'];
export const BASE = { w: 120, d: 46, r: 50, wave: 0, twist: 0, braid: 0, split: 0, loose: .8, pitch: 300, fine: 1, z: 0 };

export function buildPath(pts, du = 10) {
  // carry each setting forward until it changes
  let cur = { ...BASE }; const P = pts.map(p => { const o = { ...cur }; for (const k of KEYS) if (p[k] !== undefined) o[k] = p[k]; cur = { ...o }; o.x = p.x; o.y = p.y; o.at = p.at; o.ph = p.ph; return o; });
  const n = P.length, D = { x: [], y: [] }; for (const k of KEYS) D[k] = [];
  const at = (i) => i < 0 ? { x: 2 * P[0].x - P[1].x, y: 2 * P[0].y - P[1].y } : i >= n ? { x: 2 * P[n - 1].x - P[n - 2].x, y: 2 * P[n - 1].y - P[n - 2].y } : P[i];
  const marks = {}, first = [];
  for (let i = 0; i < n - 1; i++) {
    const a = at(i - 1), b = P[i], c = P[i + 1], d = at(i + 2), dist = (p, q) => Math.max(1e-3, Math.pow(Math.hypot(p.x - q.x, p.y - q.y), .5));
    const t0 = 0, t1 = t0 + dist(a, b), t2 = t1 + dist(b, c), t3 = t2 + dist(c, d), m = Math.max(6, Math.ceil(Math.hypot(b.x - c.x, b.y - c.y) / 4));
    first.push(D.x.length); if (b.at) marks[b.at] = D.x.length;
    for (let j = 0; j < m; j++) {
      const f = j / m, t = t1 + (t2 - t1) * f, L = (p, q, u, v) => [p[0] * (v - t) / (v - u) + q[0] * (t - u) / (v - u), p[1] * (v - t) / (v - u) + q[1] * (t - u) / (v - u)];
      const A = [a.x, a.y], B = [b.x, b.y], C = [c.x, c.y], E = [d.x, d.y];
      const A1 = L(A, B, t0, t1), A2 = L(B, C, t1, t2), A3 = L(C, E, t2, t3), B1 = L(A1, A2, t0, t2), B2 = L(A2, A3, t1, t3), R = L(B1, B2, t1, t2);
      D.x.push(R[0]); D.y.push(R[1]); const g = f * f * (3 - 2 * f); for (const k of KEYS) D[k].push(b[k] + (c[k] - b[k]) * g);
    }
  }
  first.push(D.x.length); D.x.push(P[n - 1].x); D.y.push(P[n - 1].y); for (const k of KEYS) D[k].push(P[n - 1][k]); if (P[n - 1].at) marks[P[n - 1].at] = D.x.length - 1;
  // resample: closer together where it bends or where a wave or plait is short
  const m = D.x.length, u = [0], s = [0];
  for (let i = 1; i < m; i++) {
    const dx = D.x[i] - D.x[i - 1], dy = D.y[i] - D.y[i - 1], l = Math.hypot(dx, dy); let k = 0;
    if (i < m - 1) { const ex = D.x[i + 1] - D.x[i], ey = D.y[i + 1] - D.y[i]; let a = Math.abs(Math.atan2(ey, ex) - Math.atan2(dy, dx)); if (a > Math.PI) a = 2 * Math.PI - a; k = a / Math.max(1, l); }
    const busy = Math.max(D.wave[i] > 1 ? 1 : 0, D.twist[i], D.braid[i]) * 26 / D.pitch[i];
    s.push(s[i - 1] + l); u.push(u[i - 1] + l * (.62 + Math.min(3, k * 110) + busy * 6));
  }
  const S = Math.max(4, Math.ceil(u[m - 1] / du)), step = u[m - 1] / (S - 1), O = { n: S, x: new Float32Array(S), y: new Float32Array(S), nx: new Float32Array(S), ny: new Float32Array(S), s: new Float32Array(S), ph: new Float32Array(S), rate: new Float32Array(S), marks: {} };
  for (const k of KEYS) O[k] = new Float32Array(S);
  let j = 0;
  for (let i = 0; i < S; i++) {
    const U = i * step; while (j < m - 2 && u[j + 1] < U) j++; const f = Math.min(1, (U - u[j]) / Math.max(1e-6, u[j + 1] - u[j])), q = a => a[j] + (a[j + 1] - a[j]) * f;
    O.x[i] = q(D.x); O.y[i] = q(D.y); O.s[i] = q(s); for (const k of KEYS) O[k][i] = q(D[k]);
    for (const k in marks) if (O.marks[k] === undefined && j >= marks[k]) O.marks[k] = i;
  }
  let ph = 0;
  for (let i = 0; i < S; i++) {
    const a = Math.max(0, i - 1), b = Math.min(S - 1, i + 1), dx = O.x[b] - O.x[a], dy = O.y[b] - O.y[a], l = Math.hypot(dx, dy) || 1; O.nx[i] = dy / l; O.ny[i] = -dx / l;
    O.rate[i] = 6.28318 / O.pitch[i]; if (i) ph += (O.s[i] - O.s[i - 1]) * O.rate[i]; O.ph[i] = ph;
  }
  // meet the phases that were asked for, easing the difference in between
  let i0 = 0, off = 0;
  P.forEach((p, k) => {
    if (p.ph === undefined && k < n - 1) return; const U = u[Math.min(m - 1, first[k])], i1 = Math.min(S - 1, Math.round(U / step)), T = 6.28318;
    const want = p.ph === undefined ? off : off + ((p.ph - O.ph[i1] - off) % T + T * 1.5) % T - T / 2;
    const len = Math.max(1e-3, O.s[i1] - O.s[i0]); for (let i = i0; i < i1; i++) { const f = (O.s[i] - O.s[i0]) / len; O.ph[i] += off + (want - off) * f; O.rate[i] = Math.max(1e-4, O.rate[i] + (want - off) / len); }
    if (k === n - 1) O.ph[i1] += want; off = want; i0 = i1;
  });
  O.length = O.s[S - 1]; return O;
}

const sm = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };

/* Copy the visible part of the path into the texture buffer. `styled(y)` 0..1 says how finished the hair is at that height on screen. */
export function windowInto(buf, SMAX, O, view, styled, comb) {
  const { x0, y0, w, h, m } = view; let a = -1, b = -1;
  for (let i = 0; i < O.n; i++) { const e = O.w[i] + O.wave[i] + Math.abs(O.split[i]) + m; if (O.x[i] > x0 - e && O.x[i] < x0 + w + e && O.y[i] > y0 - e && O.y[i] < y0 + h + e) { if (a < 0) a = i; b = i; } }
  if (a < 0) return 0; a = Math.max(0, a - 2); b = Math.min(O.n - 1, b + 2); const S = Math.min(SMAX - 1, b - a + 1), W = SMAX * 4;
  for (let j = 0; j <= S; j++) {
    const i = Math.min(O.n - 1, a + j), extra = a + j > O.n - 1 ? 1 : 0, q = j * 4, f = styled ? styled(O.y[i] - y0) : 1, u = 1 - f;
    buf[q] = O.x[i] - x0 - (extra ? O.ny[i] * 8 : 0); buf[q + 1] = O.y[i] - y0 + (extra ? O.nx[i] * 8 : 0); buf[q + 2] = O.z[i]; buf[q + 3] = O.ph[i];
    buf[W + q] = O.nx[i]; buf[W + q + 1] = O.ny[i]; buf[W + q + 2] = O.w[i] + u * Math.min(16, O.w[i] * .1); buf[W + q + 3] = O.d[i] * (1 + u * .12);
    buf[2 * W + q] = O.wave[i] * (1 - u * .72); buf[2 * W + q + 1] = O.twist[i]; buf[2 * W + q + 2] = O.braid[i]; buf[2 * W + q + 3] = O.split[i];
    buf[3 * W + q] = Math.min(1.5, O.loose[i] + u * .7); buf[3 * W + q + 1] = comb ? comb[i] : 0; buf[3 * W + q + 2] = O.s[i] + (extra ? 8 : 0); buf[3 * W + q + 3] = O.r[i] * (1 + u * .22);
    buf[4 * W + q] = O.rate[i]; buf[4 * W + q + 1] = O.fine[i]; buf[4 * W + q + 2] = O.s[i] / O.length; buf[4 * W + q + 3] = 0;
  }
  return S;
}
