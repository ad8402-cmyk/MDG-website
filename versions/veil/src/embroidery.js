// Embroidery. Motifs are lists of single stitches [x1, y1, x2, y2, width, tone, delay-group]; the same lists draw the
// lace edge of the veil, the sprigs that sew themselves as you read, and the still versions for no-JS.
export const rand = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const S = Math.sin, C = Math.cos, PI = Math.PI;

export class Sampler {
  constructor(seed = 7, w = 1.5) { this.s = []; this.r = rand(seed); this.w = w; }
  add(x1, y1, x2, y2, w = this.w, tone = 0) { this.s.push([x1, y1, x2, y2, w * (.92 + this.r() * .16), tone + (this.r() - .5) * .5]); return this; }
  // long-and-short stitch petal, sewn from the heart outwards
  petal(cx, cy, a, len, wid, r0 = .14, tone = 0) {
    const n = Math.max(5, Math.round(wid * 2 / (this.w * .80))), ca = C(a), sa = S(a);
    for (let row = 0; row < 2; row++) for (let k = 0; k <= n; k++) {
      const t = k / n * 2 - 1, rim = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(t), 2.6)), .5) * (1 - .10 * Math.exp(-t * t * 18)), j = this.r() * .1;
      const y0 = len * (row ? .46 - j : r0), y1 = len * (row ? .30 + .70 * rim : (.42 + .22 * this.r()) * (.4 + .6 * rim)); if (y1 - y0 < this.w) continue;
      const spread = y => t * wid * (.20 + .80 * S(Math.min(1, y / len) * PI * .62)), xa = spread(y0), xb = spread(y1);
      this.add(cx + ca * y0 - sa * xa, cy + sa * y0 + ca * xa, cx + ca * y1 - sa * xb, cy + sa * y1 + ca * xb, this.w, tone + t * .35 + (row ? .15 : -.2));
    }
    return this;
  }
  flower(cx, cy, R, n = 5, a0 = 0, wid = .56, stamen = 0) {
    for (let i = 0; i < n; i++) this.petal(cx, cy, a0 + i / n * 2 * PI, R * (.94 + this.r() * .1), R * wid, .14, i % 2 ? .1 : -.1);
    const k = Math.max(5, Math.round(R / 3.2)); for (let i = 0; i < k; i++) { const a = i / k * 2 * PI, d = R * .19; this.knot(cx + C(a) * d, cy + S(a) * d, R * .062, stamen); } this.knot(cx, cy, R * .09, stamen); return this;
  }
  knot(x, y, r, tone = 0) { this.s.push([x, y, x + .01, y, r * 2, tone || .55, 1]); return this; }
  // satin leaf: slanted stitches either side of a vein
  leaf(x, y, a, len, wid, bend = 0) {
    const n = Math.round(len / (this.w * .92)), pts = [];
    for (let i = 0; i <= n; i++) { const t = i / n, b = a + bend * (t - .5); pts.push([x += C(b) * len / n * (i ? 1 : 0), y += S(b) * len / n * (i ? 1 : 0), b, wid * Math.pow(S(PI * Math.pow(t, .72)), .9)]); }
    for (const [px, py, b, w] of pts) for (const s of [-1, 1]) if (w > this.w * .5) { const g = b + s * .95; this.add(px, py, px + C(g) * w, py + S(g) * w, this.w, s * .45); }
    return this;
  }
  // stem stitch along a cubic
  stem(p0, p1, p2, p3, w = this.w, step = 6) {
    const f = t => { const u = 1 - t; return [0, 1].map(k => u * u * u * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t * t * t * p3[k]); };
    let L = 0, q = p0; for (let i = 1; i <= 40; i++) { const r = f(i / 40); L += Math.hypot(r[0] - q[0], r[1] - q[1]); q = r; }
    const n = Math.max(2, Math.round(L / step)); for (let i = 0; i < n; i++) { const a = f(i / n), b = f(Math.min(1, (i + 1.35) / n)), nx = -(b[1] - a[1]), ny = b[0] - a[0], m = w * .28 / (Math.hypot(nx, ny) || 1); this.add(a[0] + nx * m, a[1] + ny * m, b[0] - nx * m, b[1] - ny * m, w, i % 2 ? .1 : -.1); }
    return f;
  }
  // running stitch along straight points
  run(x0, y0, x1, y1, len = 9, gap = 5, w = this.w) { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.round((L + gap) / (len + gap))), st = (L + gap) / n, ux = (x1 - x0) / L, uy = (y1 - y0) / L; for (let i = 0; i < n; i++) { const a = i * st, b = a + st - gap; this.add(x0 + ux * a, y0 + uy * a + (this.r() - .5) * .4, x0 + ux * b, y0 + uy * b + (this.r() - .5) * .4, w); } return this; }
}

// one stitch, lit from the upper left. pal = { d: shadow, b: body, h: highlight, x: accent }
export function sew(g, s, pal, k = 1, dpr = 1) {
  const [x1, y1, x2, y2, w, tone, knot] = s, X = x1 + (x2 - x1) * k, Y = y1 + (y2 - y1) * k, W = w;
  g.lineCap = "round";
  const ln = (dx, dy, lw, st) => { g.lineWidth = lw; g.strokeStyle = st; g.beginPath(); g.moveTo(x1 + dx, y1 + dy); g.lineTo(X + dx, Y + dy); g.stroke(); };
  const red = tone > 5, o = pal;
  ln(W * .42, W * .62, W * 1.05, o.d);
  ln(0, 0, W, red ? o.x[0] : tone > 0 ? o.b : o.b2);
  ln(-W * .17, -W * .2, W * .40, red ? o.x[1] : o.h);
}
export const WHITE = { d: "rgba(78,70,72,.20)", b: "#f1eeea", b2: "#e2ddd8", h: "rgba(255,255,255,.95)", x: ["#a8112a", "rgba(246,120,130,.75)"] };
export const PEARL = { d: "rgba(70,62,64,.26)", b: "#ddd7d1", b2: "#c9c2bc", h: "rgba(255,255,255,.92)", x: ["#a8112a", "rgba(246,120,130,.75)"] };
export const INK = { d: "rgba(0,0,0,.5)", b: "#5c5a60", b2: "#47454b", h: "rgba(178,176,186,.6)", x: ["#a8112a", "rgba(246,120,130,.75)"] };

// ---- motifs (drawn in a w x h box, css pixels) ----
export const MOTIFS = {
  // a long branch with one open bloom
  bough(w, h, acc) {
    const m = new Sampler(11, 1.55), u = w / 420; const f = m.stem([12 * u, h * .86], [130 * u, h * .92], [220 * u, h * .60], [402 * u, h * .20], 2, 7);
    const at = t => f(t), lf = (t, a, l, wd, b = .5) => { const p = at(t); m.leaf(p[0], p[1], a, l * u, wd * u, b); };
    lf(.10, -1.25, 46, 13); lf(.17, .55, 40, 11, -.5); lf(.27, -1.45, 58, 16, .6); lf(.36, .35, 50, 13, -.6); lf(.74, .55, 46, 13, -.6); lf(.80, -1.75, 44, 12, .5); lf(.90, .1, 36, 10, -.5);
    const p = at(.54); m.flower(p[0], p[1] - 4 * u, 54 * u, 5, -.4, .60, acc ? 9 : 0);
    const e = at(1); m.petal(e[0], e[1], -.95, 25 * u, 9 * u, 0); m.petal(e[0], e[1], -.45, 23 * u, 8 * u, 0); m.petal(e[0], e[1], -1.45, 21 * u, 8 * u, 0);
    [[.62, -40], [.66, -52], [.70, -38]].forEach(([t, d], i) => { const q = at(t); m.stem(q, [q[0], q[1] - 10 * u], [q[0] + 5 * u, q[1] + d * .6 * u], [q[0] + (6 + i * 5) * u, q[1] + d * u], 1.2, 6); m.knot(q[0] + (6 + i * 5) * u, q[1] + d * u, 3 * u); });
    return m.s;
  },
  // upright sprig
  sprig(w, h, acc) {
    const m = new Sampler(23, 1.5), u = w / 160; const f = m.stem([w * .46, h - 4], [w * .60, h * .70], [w * .36, h * .42], [w * .54, h * .24], 1.8, 6);
    [[.16, -.55, 48, 12], [.24, -2.5, 46, 12], [.40, -.65, 44, 12], [.50, -2.55, 42, 11], [.66, -.7, 34, 9], [.74, -2.5, 32, 9]].forEach(([t, a, l, wd], i) => { const p = f(t); m.leaf(p[0], p[1], a, l * u, wd * u, i % 2 ? .5 : -.5); });
    const e = f(1); m.flower(e[0], e[1] - 6 * u, 32 * u, 5, .3, .58, acc ? 9 : 0); return m.s;
  },
  bloom(w, h, acc) { const m = new Sampler(31, 1.5), R = Math.min(w, h) * .34; for (let i = 0; i < 5; i++) { const a = i / 5 * 2 * PI + .63; m.leaf(w / 2 + C(a) * R * .55, h / 2 + S(a) * R * .55, a, R * .82, R * .20, .3); } m.flower(w / 2, h / 2, R, 5, 0, .60, acc ? 9 : 0); return m.s; },
  // the thread between three places: along the page when wide, down it when narrow
  vine(w, h, acc) {
    const m = new Sampler(13, 1.6), tall = h > w, L = tall ? h : w, X = tall ? w : h, at = (a, b) => tall ? [b, a] : [a, b], k = [.004, 1 / 3 + .004, 2 / 3 + .004].map(t => t * L + Math.min(46, X * .3) * (tall ? .6 : 1)); const mid = X * (tall ? .45 : .66), R = tall ? X * .34 : X * .20;
    for (let i = 0; i < 3; i++) {
      const q0 = at(k[i], mid); m.flower(q0[0], q0[1], R * (i === 2 ? 1.12 : .94), 5, i * .5 - .3, .60, acc && i === 2 ? 9 : 0);
      const a = k[i] + R * .9, b = i < 2 ? k[i + 1] - R * .9 : L - 4, d = b - a, f = m.stem(at(a, mid - X * .02), at(a + d * .33, mid - X * .42), at(a + d * .62, mid + X * .30), at(b, mid - (i < 2 ? 0 : X * .1)), 1.9, 7);
      const n = Math.max(3, Math.round(d / (tall ? 48 : 62))); for (let j = 1; j < n; j++) { const t = j / n, p = f(t), q = f(Math.min(1, t + .02)), g = Math.atan2(q[1] - p[1], q[0] - p[0]); m.leaf(p[0], p[1], g + (j % 2 ? -.95 : .95), (tall ? 30 : 44) * (.8 + .3 * S(t * PI)), tall ? 8 : 11.5, j % 2 ? .5 : -.5); }
    }
    return m.s;
  },
  // running stitch rule; long lines are one row
  line(w, h) { return new Sampler(5, 1.7).run(3, h / 2, w - 3, h / 2, 10, 6).s; },
  // a seam sewn right round the box
  frame(w, h) { const m = new Sampler(9, 1.5), p = 3; m.run(p, p, w - p, p); m.run(w - p, p + 8, w - p, h - p); m.run(w - p - 8, h - p, p, h - p); m.run(p, h - p - 8, p, p + 8); return m.s; },
  vline(w, h) { return new Sampler(5, 1.7).run(w / 2, 3, w / 2, h - 3, 10, 6).s; },
};

// ---- the lace edge, one repeat, W x H px. y = H is the hem.
export function laceTile(W, H, make) {
  const m = new Sampler(3, W / 1024 * 5.2), u = W / 1024, wrap = (x, fn) => { for (const d of [-W, 0, W]) fn(x + d); };
  const scal = x => { const t = (x / W * 4) % 1; return H * (.86 + .115 * Math.pow(S(PI * ((t + 1) % 1)), .75)); };
  // running border of eyelets, cord and scallops
  const cover = make(), relief = make(), cut = make();
  cut.fillStyle = "#fff"; cut.fillRect(0, 0, W, H); cut.globalCompositeOperation = "destination-out"; cut.beginPath(); cut.moveTo(0, 0); for (let x = 0; x <= W; x += 2) cut.lineTo(x, scal(x) + 3 * u); cut.lineTo(W, 0); cut.fill();
  for (let x = 0; x < W; x += 4.4 * u) { const y = scal(x), d = scal(x + 2) - scal(x - 2), a = Math.atan2(d, 4) + PI / 2; m.add(x, y, x - C(a) * 22 * u, y - S(a) * 22 * u, 5.4 * u, .2); }
  for (let i = 0; i < 4; i++) { const cx = (i + .5) * W / 4, cy = H * .845; for (let k = 0; k < 22; k++) { const a = k / 22 * 2 * PI; m.add(cx + C(a) * 15 * u, cy + S(a) * 15 * u, cx + C(a) * 25 * u, cy + S(a) * 25 * u, 5 * u, S(a)); } for (const s of [-1, 1]) m.leaf(cx + s * 34 * u, cy + 2 * u, s > 0 ? -.35 : PI + .35, 62 * u, 14 * u, s * .5); }
  // garland: blossom, leaves, buds, repeating without a seam
  const flw = (x, y, R, n, a) => wrap(x, X => { m.r = rand(17); m.flower(X, y, R, n, a, .60); });
  const lf = (x, y, a, l, w, b) => wrap(x, X => { m.r = rand(19); m.leaf(X, y, a, l, w, b); });
  const st = (a, b, c, d, w = 6 * u) => { for (const o of [-W, 0, W]) { m.r = rand(29); m.stem([a[0] + o, a[1]], [b[0] + o, b[1]], [c[0] + o, c[1]], [d[0] + o, d[1]], w, 20 * u); } };
  const Y = H * .52, p = (x, y) => [x * W, y * H];
  st(p(0, .60), p(.14, .36), p(.30, .74), p(.5, .60)); st(p(.5, .60), p(.64, .36), p(.80, .74), p(1, .60));
  st(p(.25, .57), p(.28, .40), p(.33, .28), p(.31, .10), 5 * u); st(p(.75, .57), p(.73, .42), p(.67, .30), p(.70, .16), 5 * u);
  st(p(.12, .5), p(.14, .36), p(.10, .24), p(.15, .15), 4.4 * u); st(p(.88, .56), p(.90, .40), p(.86, .30), p(.90, .20), 4.4 * u);
  flw(.5 * W, Y, 84 * u, 5, -PI / 2); flw(0, Y * 1.03, 66 * u, 5, -PI / 2 + .3); 
  [[.09, .50, -.9, 78, 20], [.17, .50, 1.0, 66, 17], [.21, .54, -1.9, 74, 19], [.30, .585, .6, 74, 18], [.35, .62, -.75, 80, 20], [.61, .50, -.6, 78, 20], [.66, .50, .8, 74, 19], [.80, .585, -.5, 82, 20], [.86, .62, .35, 62, 16],
    [.29, .40, -.35, 56, 14], [.30, .30, -2.5, 56, 14], [.32, .22, -.6, 46, 12], [.72, .40, -2.6, 58, 14], [.695, .32, -.5, 54, 14], [.69, .25, -2.4, 42, 11], [.12, .33, -.6, 44, 11], [.12, .27, -2.5, 40, 10], [.885, .37, -2.4, 46, 11], [.88, .30, -.6, 40, 10]].forEach(([x, y, a, l, w], i) => lf(x * W, y * H, a, l * u, w * u, i % 2 ? .6 : -.6));
  [[.31, .10, 15], [.70, .16, 13], [.15, .15, 11], [.90, .20, 11]].forEach(([x, y, r]) => { for (let k = -1; k < 2; k++) { m.petal(x * W, y * H, -PI / 2 + k * .62, r * 2.6 * u, r * .85 * u, 0); } });
  for (let i = 0; i < 26; i++) { const r = rand(41 + i * 7); r(); m.knot(r() * W, H * (.06 + .24 * r()), 4.2 * u); }                                 // scattered seed pearls
  for (const s of m.s) {
    cover.lineCap = relief.lineCap = "round";
    const ln = (g, dx, dy, w, c) => { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.moveTo(s[0] + dx, s[1] + dy); g.lineTo(s[2] + dx, s[3] + dy); g.stroke(); };
    ln(cover, 0, 0, s[4], "#fff"); const v = Math.round(118 + s[5] * 26); ln(relief, 0, 0, s[4], `rgb(${v},${v},${v})`); ln(relief, s[4] * .24, s[4] * .28, s[4] * .4, "rgba(64,64,64,.6)"); ln(relief, -s[4] * .2, -s[4] * .22, s[4] * .42, "rgba(232,232,232,.85)");
  }
  return { cover, relief, cut };
}
