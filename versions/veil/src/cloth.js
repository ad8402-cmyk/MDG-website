// The cloth: a grid of particles held together by distance constraints (Verlet + Gauss-Seidel).
// Units: 1 = 1000 px of the hero photograph. x right, y DOWN, z towards the viewer. No DOM in here, so the
// build can run it in Node to bake the resting pose.
export const PATTERN = { w: 2.5, short: 1.06, long: 2.05 };
const ss = t => (t = Math.min(1, Math.max(0, t)), t * t * (3 - 2 * t));
// length of the fabric at u (0..1): long train on the left, short over the face (a mantilla cut)
export const lengthAt = u => PATTERN.short + (PATTERN.long - PATTERN.short) * ss((0.62 - u) / 0.62);

export class Cloth {
  constructor(cols, rows) {
    this.cols = cols; this.rows = rows; const n = this.n = cols * rows;
    this.p = new Float32Array(n * 3); this.q = new Float32Array(n * 3);      // position, previous
    this.w = new Float32Array(n).fill(1);                                     // inverse mass (0 = held)
    this.f = new Float32Array(n * 3); this.scale = 1;
    const mx = new Float32Array(n), my = new Float32Array(n);
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const u = i / (cols - 1); mx[j * cols + i] = u * PATTERN.w; my[j * cols + i] = j / (rows - 1) * lengthAt(u); }
    this.mx = mx; this.my = my;
    const A = [], B = [], R = [], K = [], C = [];
    const add = (i, j, i2, j2, k, c) => {
      if (i2 < 0 || i2 >= cols || j2 >= rows) return;
      const a = j * cols + i, b = j2 * cols + i2; A.push(a); B.push(b); R.push(Math.hypot(mx[a] - mx[b], my[a] - my[b])); K.push(k); C.push(c);
    };
    const each = fn => { for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) fn(i, j); };
    each((i, j) => add(i, j, i, j + 1, 1, .5));              // warp
    each((i, j) => add(i, j, i + 1, j, 1, .35));             // weft
    each((i, j) => { add(i, j, i + 1, j + 1, .3, .05); add(i, j, i - 1, j + 1, .3, .05); });   // shear (net gives easily)
    each((i, j) => { add(i, j, i + 2, j, .35, .16); add(i, j, i, j + 2, .35, .12); });      // bend
    this.A = Uint16Array.from(A, x => x * 3); this.B = Uint16Array.from(B, x => x * 3); this.pa = Uint16Array.from(A); this.pb = Uint16Array.from(B); this.R = Float32Array.from(R); this.K = Float32Array.from(K); this.C = Float32Array.from(C);
    this.t = 0; this.wind = [0, 0, 0]; this.gust = .5; this.gravity = 2.3; this.drag = 5; this.damp = .992;
    this.bodies = []; this.off = [0, 0]; this.floor = -.34; this.pull = []; this.leash = 0; this.breath = null; this.substeps = 3; this.stretch = 1;
  }
  // write positions from a function (i, j, u, v) => [x, y, z]
  set(fn) { const { cols, rows, p, q } = this; for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const k = (j * cols + i) * 3, r = fn(i, j, i / (cols - 1), j / (rows - 1)); p[k] = q[k] = r[0]; p[k + 1] = q[k + 1] = r[1]; p[k + 2] = q[k + 2] = r[2]; } }
  shift(dx, dy, dz = 0) { const { p, q } = this; for (let k = 0; k < p.length; k += 3) { p[k] += dx; q[k] += dx; p[k + 1] += dy; q[k + 1] += dy; p[k + 2] += dz; q[k + 2] += dz; } }
  // air: only the part of the wind that hits the face of the cloth moves it, which is what makes tulle float
  air() {
    const { cols, rows, p, q, f, t } = this, inv = this.drag, [wx, wy, wz] = this.wind, G = this.gust, br = this.breath, h = this.h * 1;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const c = j * cols + i, k = c * 3, l = (i ? c - 1 : c) * 3, r = (i < cols - 1 ? c + 1 : c) * 3, a = (j ? c - cols : c) * 3, b = (j < rows - 1 ? c + cols : c) * 3;
      const ux = p[r] - p[l], uy = p[r + 1] - p[l + 1], uz = p[r + 2] - p[l + 2], vx = p[b] - p[a], vy = p[b + 1] - p[a + 1], vz = p[b + 2] - p[a + 2];
      let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const m = 1 / (Math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9); nx *= m; ny *= m; nz *= m;
      const x = p[k], y = p[k + 1];
      const s1 = Math.sin(x * 2.1 + t * .9) * Math.sin(y * 1.7 - t * .63 + 1.3), s2 = Math.sin(x * 4.3 - t * 1.31 + y * 2.2), s3 = Math.sin(y * 3.1 + t * .77 + x);
      let ax = wx + G * (.7 * s1 + .3 * s3), ay = wy + G * .45 * s2, az = wz + G * (1.1 * s1 + .5 * s2);
      if (br) { const dx = x - br.x, dy = y - br.y, g = Math.exp(-(dx * dx + dy * dy) / (br.r * br.r)); ax += br.vx * g; ay += br.vy * g; az += br.vz * g; }
      ax -= (x - q[k]) / h; ay -= (y - q[k + 1]) / h; az -= (p[k + 2] - q[k + 2]) / h;
      let d = (ax * nx + ay * ny + az * nz) * inv;
      f[k] = nx * d + ax * .55; f[k + 1] = ny * d + ay * .55 + this.gravity; f[k + 2] = nz * d + az * .55;
    }
  }
  step(dt = 1 / 60) {
    const { p, q, w, f, A, B, R, K, C, cols, rows, n, pa, pb } = this, S = this.substeps, h = dt / S; this.h = h; this.t += dt; this.air();
    const hh = h * h, damp = Math.pow(this.damp, 4 / S), sc = this.scale, bod = this.bodies, ox = this.off[0], oy = this.off[1], floor = this.floor;
    for (let s = 0; s < S; s++) {
      for (let c = 0, k = 0; c < n; c++, k += 3) {
        if (!w[c]) { q[k] = p[k]; q[k + 1] = p[k + 1]; q[k + 2] = p[k + 2]; continue; }
        const x = p[k], y = p[k + 1], z = p[k + 2]; let a = (x - q[k]) * damp + f[k] * hh, b = (y - q[k + 1]) * damp + f[k + 1] * hh, d = (z - q[k + 2]) * damp + f[k + 2] * hh;
        a = a > .08 ? .08 : a < -.08 ? -.08 : a; b = b > .08 ? .08 : b < -.08 ? -.08 : b; d = d > .08 ? .08 : d < -.08 ? -.08 : d;
        p[k] = x + a; p[k + 1] = y + b; p[k + 2] = z + d; q[k] = x; q[k + 1] = y; q[k + 2] = z;
      }
      for (const u of this.pull) { const k = u.c * 3, g = 1 - Math.pow(1 - u.k, 4 / S); p[k] += (u.x - p[k]) * g; p[k + 1] += (u.y - p[k + 1]) * g; p[k + 2] += (u.z - p[k + 2]) * g; }
      for (let e = 0, m = A.length; e < m; e++) {
        const wa = w[pa[e]], wb = w[pb[e]], ws = wa + wb; if (ws === 0) continue; const i = A[e], j = B[e];
        const dx = p[j] - p[i], dy = p[j + 1] - p[i + 1], dz = p[j + 2] - p[i + 2], d = Math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9, r = R[e] * sc, k = (d > r ? K[e] : C[e]) * (d - r) / (d * ws);
        const x = dx * k, y = dy * k, z = dz * k; p[i] += x * wa; p[i + 1] += y * wa; p[i + 2] += z * wa; p[j] -= x * wb; p[j + 1] -= y * wb; p[j + 2] -= z * wb;
      }
      // leash: nothing can be further from its own pin than the fabric is long (keeps few iterations stiff)
      if (this.leash) { const my = this.my, L = this.leash * sc; for (let c = cols, k = cols * 3; c < n; c++, k += 3) { const t = (c % cols) * 3, dx = p[k] - p[t], dy = p[k + 1] - p[t + 1], dz = p[k + 2] - p[t + 2], d = dx * dx + dy * dy + dz * dz, m = my[c] * L; if (d > m * m) { const g = m / Math.sqrt(d); p[k] = p[t] + dx * g; p[k + 1] = p[t + 1] + dy * g; p[k + 2] = p[t + 2] + dz * g; } } }
      if (bod.length) for (let c = 0, k = 0; c < n; c++, k += 3) {
        for (const o of bod) {
          const x = (p[k] - ox - o.x) / o.rx, y = (p[k + 1] - oy - o.y) / o.ry, z = (p[k + 2] - o.z) / o.rz, d = x * x + y * y + z * z;
          if (d < 1) {
            // slide out along the surface normal; near the rim prefer the side the cloth is on
            const g = 1 / Math.sqrt(d + 1e-6); p[k] = ox + o.x + x * g * o.rx; p[k + 1] = oy + o.y + y * g * o.ry; p[k + 2] = o.z + z * g * o.rz;
            const fr = .35; q[k] += (p[k] - q[k]) * fr; q[k + 1] += (p[k + 1] - q[k + 1]) * fr; q[k + 2] += (p[k + 2] - q[k + 2]) * fr;
          }
        }
      }
      for (let c = 0, k = 2; c < n; c++, k += 3) if (p[k] < floor) p[k] = floor; else if (p[k] > .75) p[k] = .75;
    }
  }
}

// the sitter in make-up-hair-011, as a handful of ellipsoids
export const BODY = [
  { x: .795, y: .43, z: -.05, rx: .25, ry: .335, rz: .235 },     // head
  { x: .752, y: .13, z: -.10, rx: .135, ry: .125, rz: .13 },     // chignon
  { x: .72, y: .82, z: -.08, rx: .17, ry: .22, rz: .14 },        // neck
  { x: .60, y: 1.36, z: -.12, rx: .53, ry: .50, rz: .27 },       // shoulders
];
// the comb: the top edge is gathered into pleats along a short arc over the chignon
export function comb(cloth, k = 1) {
  const { cols } = cloth, out = [];
  for (let i = 0; i < cols; i++) {
    const u = i / (cols - 1), a = (u - .5) * 2, pl = Math.sin(u * Math.PI * 2 * 11) * .5 + .5;
    out.push([.742 + a * .118 * k, .012 + a * a * .06 + pl * .006, -.01 + pl * .085 - Math.abs(a) * .05]);
  }
  return out;
}
export function hold(cloth, pts) { for (let i = 0; i < cloth.cols; i++) { const k = i * 3, r = pts[i]; cloth.w[i] = 0; cloth.p[k] = cloth.q[k] = r[0]; cloth.p[k + 1] = cloth.q[k + 1] = r[1]; cloth.p[k + 2] = cloth.q[k + 2] = r[2]; } }

// resample a baked pose onto any grid
export function pose(cloth, data, W, H) {
  cloth.set((i, j, u, v) => {
    const x = u * (W - 1), y = v * (H - 1), a = Math.min(W - 2, x | 0), b = Math.min(H - 2, y | 0), s = x - a, t = y - b, r = [];
    for (let c = 0; c < 3; c++) { const g = (i, j) => data[(j * W + i) * 3 + c] / 8000; r.push((g(a, b) * (1 - s) + g(a + 1, b) * s) * (1 - t) + (g(a, b + 1) * (1 - s) + g(a + 1, b + 1) * s) * t); }
    return r;
  });
}
