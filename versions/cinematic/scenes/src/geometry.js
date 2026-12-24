// geometry.js: procedural modelling helpers for the makeup kit. Everything is built from
// profiles with real fillets (lathe), extruded arches with bevels, and hand-built meshes
// for the lipstick bullet and the brush fibres; there are no bare primitives on show.
import { Vector2, Vector3, LatheGeometry, BufferGeometry, BufferAttribute, Color } from 'three';
import { rng, clamp, smooth, lerp } from './core.js';

// Turn a list of corners [radius, height, fillet] into a smooth lathe profile. Each corner
// with a fillet is rounded with a short curve; the list runs from the bottom centre,
// outwards and up, so surface normals face out.
export function profile(corners, steps = 6) {
  const pts = [], n = corners.length;
  for (let i = 0; i < n; i++) {
    const [r, y, f = 0] = corners[i];
    if (!f || i === 0 || i === n - 1) { pts.push(new Vector2(r, y)); continue; }
    const p = new Vector2(r, y), a = new Vector2(corners[i - 1][0], corners[i - 1][1]), b = new Vector2(corners[i + 1][0], corners[i + 1][1]);
    const da = a.clone().sub(p), db = b.clone().sub(p);
    const la = Math.min(f, da.length() * 0.48), lb = Math.min(f, db.length() * 0.48);
    const s = p.clone().add(da.normalize().multiplyScalar(la)), e = p.clone().add(db.normalize().multiplyScalar(lb));
    for (let k = 0; k <= steps; k++) {
      const t = k / steps, u = 1 - t;
      // rational curve through the corner: close to a true circular arc
      const w = 0.7071, d = u * u + 2 * w * u * t + t * t;
      pts.push(new Vector2((u * u * s.x + 2 * w * u * t * p.x + t * t * e.x) / d, (u * u * s.y + 2 * w * u * t * p.y + t * t * e.y) / d));
    }
  }
  return pts;
}
export const lathe = (corners, segments = 48, steps = 5) => new LatheGeometry(profile(corners, steps), segments);

// The lipstick bullet: a rounded cylinder whose top is cut on the classic slant, with the
// cut edge softened. Built as a lathe and then sheared smoothly above `y0`.
export function bulletGeometry(R = 0.068, H = 0.36, slope = 1.05) {
  const g = lathe([[0, 0], [R, 0, 0.004], [R, H, 0.014], [0, H + 0.004]], 48, 8);
  const p = g.attributes.position, y0 = H - slope * 2 * R - 0.03;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i); if (y <= y0) continue;
    const cut = H - slope * (R - p.getX(i));               // height of the slanted plane here
    p.setY(i, y0 + ((y - y0) * (cut - y0)) / (H - y0));
  }
  g.computeVertexNormals();
  weldSeam(g, 48);
  return g;
}
// A lathe's first and last columns coincide; average their normals so no seam shows.
function weldSeam(g, segments) {
  const n = g.attributes.normal, rows = n.count / (segments + 1), a = new Vector3(), b = new Vector3();
  for (let j = 0; j < rows; j++) {
    const i0 = j, i1 = segments * rows + j;
    a.fromBufferAttribute(n, i0); b.fromBufferAttribute(n, i1); a.add(b).normalize();
    n.setXYZ(i0, a.x, a.y, a.z); n.setXYZ(i1, a.x, a.y, a.z);
  }
}

// Brush head. The silhouette: leaves the ferrule, swells, then tapers to a soft dome.
export function brushEnvelope(t, r0, rMax) {
  return lerp(r0, rMax, smooth(0, 0.42, t)) * (1 - 0.8 * Math.pow(smooth(0.36, 1.0, t), 1.35));
}
// Thousands of individual tapered fibres following that silhouette, each a slim
// three-sided tube with its own length, lean and tone (dark roots, pale tips).
export function fibreGeometry({ count = 1700, r0 = 0.056, rMax = 0.15, len = 0.5, seed = 5 } = {}) {
  const R = rng(seed), K = 5, S = 3, vPer = (K + 1) * S;
  const pos = new Float32Array(count * vPer * 3), nor = new Float32Array(count * vPer * 3), col = new Float32Array(count * vPer * 3);
  const idx = new Uint32Array(count * K * S * 6);
  const root = new Color(0x241a18), mid = new Color(0x8c6453), tip = new Color(0xf6e3d6), c = new Color();
  const P = new Vector3(), Q = new Vector3(), T = new Vector3(), A = new Vector3(), B = new Vector3(), up = new Vector3(0, 0, 1);
  let vi = 0, ii = 0;
  for (let f = 0; f < count; f++) {
    const rho = Math.pow(R(), 0.42), phi = R() * Math.PI * 2;      // biased to the outside, where they show
    const L = len * (1 - 0.1 * rho * rho) * (0.93 + 0.07 * R());
    const stray = (R() < 0.03 ? 0.022 : 0.01) * R(), sphi = R() * Math.PI * 2, tone = 0.85 + R() * 0.3, w0 = 0.0042 + R() * 0.0015;
    const at = (t, out) => {
      const e = brushEnvelope((t * L) / len, r0, rMax) * rho + stray * t * t;
      return out.set(Math.cos(phi) * e + Math.cos(sphi) * stray * t * t, t * L, Math.sin(phi) * e + Math.sin(sphi) * stray * t * t);
    };
    const base = vi;
    for (let k = 0; k <= K; k++) {
      const t = k / K; at(t, P); at(Math.min(1, t + 0.02), Q); at(Math.max(0, t - 0.02), T);
      T.subVectors(Q, T).normalize(); A.crossVectors(T, up).normalize(); B.crossVectors(T, A);
      const w = w0 * (1 - 0.8 * t);
      if (t < 0.3) c.lerpColors(root, mid, t / 0.3); else c.lerpColors(mid, tip, smooth(0.3, 0.9, t));
      for (let s = 0; s < S; s++) {
        const a = (s / S) * Math.PI * 2, cx = Math.cos(a), sx = Math.sin(a);
        const nx = A.x * cx + B.x * sx, ny = A.y * cx + B.y * sx, nz = A.z * cx + B.z * sx;
        pos[vi * 3] = P.x + nx * w; pos[vi * 3 + 1] = P.y + ny * w; pos[vi * 3 + 2] = P.z + nz * w;
        // lean the shading normal towards the head's surface so the mass reads as one soft form
        const ox = Math.cos(phi), oz = Math.sin(phi), m = 0.55;
        let x = nx * (1 - m) + ox * m, y = ny * (1 - m) + (t - 0.55) * 0.6 * m, z = nz * (1 - m) + oz * m; const l = Math.hypot(x, y, z) || 1;
        nor[vi * 3] = x / l; nor[vi * 3 + 1] = y / l; nor[vi * 3 + 2] = z / l;
        col[vi * 3] = c.r * tone; col[vi * 3 + 1] = c.g * tone; col[vi * 3 + 2] = c.b * tone;
        vi++;
      }
    }
    for (let k = 0; k < K; k++) for (let s = 0; s < S; s++) {
      const a = base + k * S + s, b = base + k * S + ((s + 1) % S), d = a + S, e = b + S;
      idx[ii++] = a; idx[ii++] = d; idx[ii++] = b; idx[ii++] = b; idx[ii++] = d; idx[ii++] = e;
    }
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(pos, 3));
  g.setAttribute('normal', new BufferAttribute(nor, 3));
  g.setAttribute('color', new BufferAttribute(col, 3));
  g.setIndex(new BufferAttribute(idx, 1));
  return g;
}
// The dense core behind the fibres (so the head is never see-through), same tones.
export function fibreCoreGeometry({ r0 = 0.056, rMax = 0.15, len = 0.5 } = {}) {
  const pts = [];
  for (let i = 0; i <= 26; i++) { const t = i / 26; pts.push(new Vector2(Math.max(0.0005, brushEnvelope(t, r0, rMax) * 0.9 * (t > 0.96 ? (1 - t) / 0.04 : 1)), t * len * 0.95)); }
  const g = new LatheGeometry(pts, 32), p = g.attributes.position, col = new Float32Array(p.count * 3);
  const root = new Color(0x1c1413), mid = new Color(0x6f4f42), tip = new Color(0xd9c2b4), c = new Color();
  for (let i = 0; i < p.count; i++) {
    const t = clamp(p.getY(i) / len);
    if (t < 0.3) c.lerpColors(root, mid, t / 0.3); else c.lerpColors(mid, tip, smooth(0.3, 0.9, t));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new BufferAttribute(col, 3));
  return g;
}

// Paint a geometry one colour per vertex (for merged pans that share a material).
export function tint(g, hex) {
  const c = new Color(hex), n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; }
  g.setAttribute('color', new BufferAttribute(a, 3));
  return g;
}
