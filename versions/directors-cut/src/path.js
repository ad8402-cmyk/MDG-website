// The camera: keys from set/cams.json become one smooth walk.
// It never turns and never tilts. Whatever a key looks at is reached by shifting the picture plane, as with a view camera, so every upright stays upright.
export const WIDE = 1.15;                                   // from here on the words stand beside the picture (same border as in the page's CSS)
export const WALK = ['forecourt', 'court', 'gallery', 'arcade', 'founder'];
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };

/** x, y, z in the set's own axes; focal length in half heights; shift in frame heights */
function values(k) {
  const f = 1 / Math.tan(k.fov * Math.PI / 360), l = k.look || [k.pos[0], k.pos[1] + 1, k.pos[2]], d = Math.max(.01, l[1] - k.pos[1]), s = k.shift || [0, 0];
  return [k.pos[0], k.pos[1], k.pos[2], f, s[0] + (l[0] - k.pos[0]) / d * f / 2, s[1] + (l[2] - k.pos[2]) / d * f / 2];
}
/** The keys of one shot for this window: blended between the nearest two shapes that were composed by hand. */
function keysFor(cam, aspect) {
  const wide = aspect >= WIDE, all = [{ a: 16 / 9, wide: true, keys: cam.wide }, { a: 860 / 1864, wide: false, keys: cam.tall }, ...(cam.more || [])].filter(s => s.wide === wide).sort((x, y) => x.a - y.a);
  let j = all.findIndex(s => s.a >= aspect); if (j < 0) j = all.length - 1; const i = Math.max(0, j - 1), A = all[i], B = all[j], t = i === j ? 0 : clamp((aspect - A.a) / (B.a - A.a));
  return B.keys.map((k, n) => { const a = values(A.keys[n] || k), b = values(k); return { p: k.p, v: a.map((q, c) => lerp(q, b[c], t)) }; });
}
/** Smooth curve through points that never overshoots and rests where two neighbours agree (monotone cubic). */
function curve(X, Y) {
  const n = X.length; if (n === 1) return () => Y[0];
  const h = [], s = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) { h[i] = X[i + 1] - X[i]; s[i] = (Y[i + 1] - Y[i]) / h[i]; }
  m[0] = 0; m[n - 1] = 0;                                   // the walk starts and ends at rest
  for (let i = 1; i < n - 1; i++) if (s[i - 1] * s[i] > 0) { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / s[i - 1] + b / s[i]); }
  return x => {
    if (x <= X[0]) return Y[0]; if (x >= X[n - 1]) return Y[n - 1];
    let i = 0; while (x > X[i + 1]) i++;
    const t = (x - X[i]) / h[i], u = 1 - t; return Y[i] * (1 + 2 * t) * u * u + m[i] * h[i] * t * u * u + Y[i + 1] * t * t * (3 - 2 * t) - m[i + 1] * h[i] * t * t * u;
  };
}

/** shots = [{ name, len, joined }] in page order: len in hundredths of a window, joined = the shot before it touches it on the page. */
export class Path {
  constructor(cams, shots) {
    this.cams = cams; let s = 0;
    this.shots = shots.map((q, i) => {
      // the page may use a part of a shot only (a banner on an inner page): data-cam="from to"
      const [from, to] = (q.cam || '0 1').split(/[ ,]+/).map(Number), len = Math.max(.05, q.len / 100 - 1); if (i) s += 1;
      const o = { ...q, base: q.name, i, s, L: len, from, span: Math.max(.01, to - from), on: !!q.joined }; s += len; return o;
    });
  }
  /** Rebuilds the curves for this window shape. */
  shape(aspect) {
    this.aspect = aspect; this.runs = []; let run = null;
    for (const q of this.shots) {
      const cam = this.cams[q.base]; if (!cam) continue;
      const near = run && q.on && WALK.indexOf(q.base) === WALK.indexOf(run.last) + 1 && WALK.includes(q.base);
      if (!near) { run = { X: [], K: [], last: q.base }; this.runs.push(run); } run.last = q.base; q.run = run;
      const keys = keysFor(cam, aspect), a = q.from, b = q.from + q.span, all = keys.map(k => k.p), raw = [0, 1, 2, 3, 4, 5].map(c => curve(all, keys.map(k => k.v[c]))), P = [a, ...all.filter(p => p > a + 1e-4 && p < b - 1e-4), b];
      for (const p of P) { run.X.push(q.s + (p - a) / q.span * q.L); run.K.push(raw.map(f => f(p))); }
    }
    for (const r of this.runs) r.f = [0, 1, 2, 3, 4, 5].map(c => curve(r.X, r.K.map(k => k[c])));
  }
  find(name) { return this.shots.find(q => q.name === name) || this.shots.find(q => q.base === name); }
  /** Place on the whole walk: shot, its progress, and how far it has come into the window. */
  s(q, p, h = 1) { return q.s + clamp((p - q.from) / q.span) * q.L - (q.on && q.i ? 1 - clamp(h) : 0); }
  /** Which shot a place belongs to: { q, p, h }. Between two shots lies one unit of walk; when they do not touch on the page the picture changes in the middle of it. */
  where(s) { let q = this.shots[0]; for (const o of this.shots) if (s >= o.s - (o.i ? 1 : 0)) q = o; const p = clamp((s - q.s) / q.L); return { q, p: q.from + p * q.span, h: clamp(s - q.s + 1) }; }
  /** Camera at a place. `dip` rises to 1 in the middle of a change between two places that do not touch. */
  at(s) {
    const w = this.where(s); let { q } = w, dip = 0, x = s;
    if (w.h < 1 && q.i) { const b = this.shots[q.i - 1]; if (b.run !== q.run) { dip = 1 - Math.abs(w.h - .5) / .32; if (w.h < .5) { q = b; x = b.s + b.L; w.p = b.from + b.span; w.h = 1; } else x = q.s; w.q = q; } }
    const v = q.run.f.map(f => f(x)); return { ...w, dip: smooth(0, .92, dip), x: v[0], y: v[1], z: v[2], f: v[3], sx: v[4], sy: v[5] };
  }
}
/** What a window of this shape shows, in one moment of a shot, of a wall that stands at the depth y: its left and its right edge, in metres. */
export function reach(cams, shot, p, aspect, y) { if (!cams[shot]) return [-1e3, 1e3]; const o = new Path(cams, [{ name: shot, len: 200 }]); o.shape(aspect); const c = o.at(p), d = (y - c.y) / c.f; return [c.x + (2 * c.sx - aspect) * d, c.x + (2 * c.sx + aspect) * d]; }
