// The places of the set: loading, letting go, and which picture hangs where.
import { texture, crisp, picture, breathe, M4 } from './gl.js';
import { readGLB, upload, floats } from './glb.js';
import { plan, POOL } from './plan.js';

const FOCUS = { 'portrait-1': [.42, .5], 'portrait-2': [.52, .5], 'portrait-3': [.5, .5], 'portrait-4': [.62, .5] };
/** A slightly tighter section of one photo: its lower right corner carries a caption that the arch would cut in two. Centre across, centre down, zoom. */
const TIGHT = { 'portrait-2': [.52, 0, 1.065] };
const PLAN = [91.6, 97.2, 102.8, 108.4];                   // where the arches of the pool stand in the file; the page moves them apart (POOL)
const CLIENT = ['sarah', 'emily', 'jessica', 'olivia'];
/** metal, roughness, strength at the edge, kind (see the object shader): 0 plain, 1 pearl, 2 mirror, 3 glass, 4 soft, 5 shell */
export const STUFF = { brass: [1, .30, .04, 0], pearl: [0, .20, .05, 1], gold: [1, .17, .04, 0], lacquer: [0, .09, .05, 0], bullet: [0, .30, .045, 0], matte: [0, .90, .02, 0], powder: [0, .95, .02, 4], mirror: [1, 0, 1, 2], shell: [0, .12, .05, 5], silver: [1, .28, .04, 0], satin: [0, .35, .04, 0], leather: [0, .50, .04, 0], glass: [0, .02, .06, 3], hair: [0, .75, .03, 4],
  plaster: [0, .85, .025, 0], stone: [0, .62, .035, 0], petal: [0, .95, .02, 4], leaf: [0, .50, .035, 0], velvet: [0, .95, .02, 4], wool: [0, .95, .02, 4], lamp: [0, .5, .04, 6] };

/** The light the wall behind each object throws back at it: petal, powder blue, lilac, champagne, celadon, pearl. */
const WALLS = { pearls: [1.42, 1.16, 1.08], lipstick: [1.05, 1.16, 1.26], compact: [1.20, 1.10, 1.26], comb: [1.42, 1.27, 1.02], camera: [1.14, 1.22, 1.06], brush: [1.40, 1.34, 1.24] };

export class World {
  constructor(gl, { base, small, aniso, films, zones, pics }) { Object.assign(this, { gl, base, small, aniso, films, info: zones, pics: pics || {} }); this.zones = new Map(); this.pictures = new Map(); this.line = []; this.passed = 0; this.calm = false; this.white = this.flat([255, 255, 255, 255]); this.black = this.flat([0, 0, 0, 255]); this.grey = this.flat([128, 128, 128, 128]); }
  flat(c) { const gl = this.gl, t = texture(gl); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(c)); return t; }
  get(name) { return this.zones.get(name); }
  /** While the picture is alive (calm), maps wait in line for the clock to let them through one by one: the walk never stumbles because the next place arrives. */
  turn() { return this.calm ? new Promise(r => this.line.push(r)) : breathe(); }
  /** Lets n of them through; when a film has something new as well, the two take turns. */
  serve(n, film) { if (film && this.line.length && !this.passed++) return 0; this.passed = 0; let k = 0; for (; k < n && this.line.length; k++) this.line.shift()(); return k; }
  ready(name) { return this.zones.get(name)?.state === 'ready'; }
  /** The panels that carry words follow the shape of the window. see(shot, z): what it shows of a wall at that depth. */
  fit(see) { this.see = see; for (const z of this.zones.values()) for (const p of z.parts || []) if (p.plan) p.plan = plan(p, see); }

  // ---------------------------------------------------------------- pictures
  /** Where the picture of a node comes from: { url, film, col, cols, focus } */
  source(name) {
    for (const f of this.films.all.values()) { const i = (f.d.nodes || []).indexOf(name); if (i >= 0) return { url: this.films.poster(f.name), film: f, col: i, cols: f.d.columns || 1, wide: f.d.w }; }
    const [kind, n] = name.split('-'), i = +n, own = this.pics[name]; if (own) return { url: new URL(this.small && this.pics.small ? own.replace('.webp', '-s.webp') : own, this.base.site).href + this.base.tag, focus: TIGHT[name], zoom: TIGHT[name]?.[2] };
    if (kind === 'print') return { url: this.base.assets + `img/slide-${i}.webp`, focus: [.5, .4] };
    if (kind === 'portrait') return { url: this.base.assets + `img/testimonial-${CLIENT[i - 1]}.webp`, focus: FOCUS[name] };
    return null;
  }
  async image(url, signal) {
    let p = this.pictures.get(url); if (p) { p.users++; return p; }
    p = { url, users: 1, tex: null, w: 1, h: 1 }; this.pictures.set(url, p);
    p.wait = (async () => {
      const b = await picture(url, signal), gl = this.gl; await this.turn(); if (gl.isContextLost()) throw new Error('lost');
      p.w = b.width; p.h = b.height; p.tex = texture(gl, { mips: true }); crisp(gl, this.aniso, 8); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); b.close?.(); await breathe();
    })();
    p.wait.catch(() => { if (this.pictures.get(url) === p) this.pictures.delete(url); });
    return p;
  }
  release(p) { if (p && --p.users <= 0) { this.pictures.delete(p.url); if (p.tex) this.gl.deleteTexture(p.tex); } }
  /** The part of the picture file this node shows, from its top left: x, y, w, h. Never stretched. */
  crop(part, src, img) {
    const inset = src.cols > 1 ? 3 / src.wide : 0, x0 = (src.film ? src.col / src.cols : 0) + inset, uw = (src.film ? 1 / src.cols : 1) - inset * 2, a = uw * img.w / img.h, b = part.w / part.h, [cx, cy] = src.focus || [.5, .5];
    let u = 1, v = 1; if (a > b) u = b / a; else v = a / b; if (src.zoom) { u /= src.zoom; v /= src.zoom; } const x = Math.min(Math.max(cx - u / 2, 0), 1 - u), y = Math.min(Math.max(cy - v / 2, 0), 1 - v); return [x0 + x * uw, y, u * uw, v];
  }

  // ---------------------------------------------------------------- places
  load(name) {
    let z = this.zones.get(name); if (z) return z;
    z = { name, state: 'loading', parts: [], stop: new AbortController(), since: performance.now() }; this.zones.set(name, z);
    z.wait = this.fetch(z).then(() => { z.state = 'ready'; }, e => { if (this.zones.get(name) === z) { this.free(name); this.zones.set(name, { name, state: 'failed', when: performance.now(), why: String(e?.message || e) }); } });
    return z;
  }
  async light(url, one, signal) {
    const b = await picture(url, signal), gl = this.gl; await this.turn(); if (gl.isContextLost()) throw new Error('lost'); const t = texture(gl, { mips: true }); crisp(gl, this.aniso, 4);
    one ? gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, b) : gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b);
    gl.generateMipmap(gl.TEXTURE_2D); gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MAX_LOD, 2); b.close?.(); return t;
  }
  async fetch(z) {
    const { gl } = this, set = this.base.set, q = { ...this.info[z.name] }, s = z.stop.signal, tail = this.small && q.small !== false ? '-s' : '', o = z.tex = {};
    if (!q.scale) throw new Error(z.name + ' unknown'); const at = (kind, end = kind + '.webp') => `${set}${z.name}${end}?${q.bytes?.[kind.slice(1)] || 0}`;   // the size in the address: light and shape always come from the same edition
    const need = [
      fetch(at('.glb', '.glb'), { signal: s }).then(r => { if (!r.ok) throw new Error(z.name + ' ' + r.status); return r.arrayBuffer(); }).then(readGLB),
      this.light(at('-amb' + tail), false, s).then(t => { o.amb = t; }), this.light(at('-sun' + tail), true, s).then(t => { o.sun = t; }, e => { if (z.name !== 'dusk') throw e; o.sun = null; }),
    ];
    if (q.lampScale) need.push(this.light(at('-lamp' + tail), false, s).then(t => { o.lamp = t; }));
    if (z.name === 'objects') need.push(this.light(at('-col' + tail), false, s).then(t => { o.col = t; }));
    let glb; try { [glb] = await Promise.all(need); } catch (e) { z.stop.abort(); await Promise.allSettled(need); throw e; }
    if (gl.isContextLost()) throw new Error('lost'); await breathe();
    const up = upload(gl, glb); z.drop = up.free; z.scale = q.scale || 1; z.fine = q.fine || 0; z.lampScale = q.lampScale || 0; z.sun = q.sun && q.sun[0] ? q.sun : [2.037, 1.285, .716]; z.top = q.top ? 1 : 0; z.floor = { fore: 0, court: .45, gallery: .45, arcade: .45 }[z.name]; const wait = [];
    for (const p of up.parts) {                              // (the edges of the pool only stand in the bake: here the water runs out into the morning on all sides)
      const n = p.name, k = n.replace(/__.*$/, ''); if (/^(wall-water-far|floor-pool)/.test(k)) continue; p.zone = z; p.key = k; p.leaf = /^door-/.test(k) ? 'lcr'.indexOf(k[5]) : -1; p.i = +(k.match(/(\d+)$/) || [0, 0])[1] - 1;
      p.kind = /^fine-/.test(k) ? 'fine' : /^obj-/.test(k) ? 'object' : p.of === 'brass' || /^wall-(frame|back|portback)/.test(k) ? 'brass' : /^water/.test(k) ? 'water' : /^script/.test(k) ? 'script' : (p.leaf >= 0 ? !/__(leaf|brass)/.test(n) : /^(print|arch|portrait)-\d/.test(k)) ? 'picture' : 'wall';
      if (z.name === 'water' && /^(portrait-|wall-arch|wall-portback)\d/.test(k)) { const d = POOL[p.i] - PLAN[p.i]; p.m = M4.mul(M4.move(d, 0, 0), p.m); for (const v of [p.min, p.max, p.centre]) v[0] += d; }
      if (k === 'water-pool') p.m = M4.mul(new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1.6, 0, 0, 0, 9.6, 1]), p.m);
      if (p.kind === 'picture') { this.measure(glb, p); const src = this.source(k); if (src) { p.src = src; wait.push(this.image(src.url, s).then(async i => { p.img = i; await i.wait; p.crop = this.crop(p, src, i); })); } p.hole = z.name === 'gallery' ? null : [p.centre[0], p.min[1] - .02, p.w + .04, p.h + .04, z.name === 'fore' ? .24 : .28]; }
      if (p.kind === 'object') { const m = (n.split('__')[1] || 'matte').replace(/[^a-z].*$/, ''); p.stuff = STUFF[m] || STUFF.matte; p.mirror = m === 'mirror'; p.near = WALLS[k.slice(4)]; }
      if (p.kind === 'fine') { p.stuff = STUFF[k.split('-')[1]] || STUFF.plaster; p.soft = /-(leaf|petal)-/.test(k); } if (p.kind === 'brass') p.stuff = STUFF.brass; if (p.kind === 'wall') p.plan = plan(p, this.see);
      if (p.kind === 'script' && p.prim.attributes.TEXCOORD_0 === undefined) this.write(gl, glb, p);
      z.parts.push(p);
    }
    await breathe(); await Promise.all(wait); if (this.zones.get(z.name) !== z) throw new Error('left');
  }
  /** Size, corners and picture axes of a plane. */
  measure(glb, p) {
    const pos = floats(glb, p.prim.attributes.POSITION), uv = p.prim.attributes.TEXCOORD_0 === undefined ? null : floats(glb, p.prim.attributes.TEXCOORD_0), m = p.m; let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9, A = null, B = null, L = null, R = null; const n = pos.length / 3;
    for (let i = 0; i < n; i++) {
      const u = uv ? uv[i * 2] : 0, v = uv ? uv[i * 2 + 1] : 0, x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], q = [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
      if (u < u0) { u0 = u; L = q; } if (u > u1) { u1 = u; R = q; } if (v < v0) { v0 = v; A = q; } if (v > v1) { v1 = v; B = q; }
    }
    p.frame = [u0, v0, u1 - u0 || 1, v1 - v0 || 1]; p.flip = B[1] > A[1]; p.h = p.max[1] - p.min[1]; p.w = Math.hypot(p.max[0] - p.min[0], p.max[2] - p.min[2]);
    const dx = R[0] - L[0], dz = R[2] - L[2], d = Math.hypot(dx, dz) || 1; p.right = [dx / d, 0, dz / d]; p.normal = [-p.right[2], 0, p.right[0]];   // the way it faces
  }
  /** Gives every point of the script its moment: left to right along the line, letters leaning as they are written. */
  write(gl, glb, p) {
    const pos = floats(glb, p.prim.attributes.POSITION), n = pos.length / 3, m = p.m, t = new Float32Array(n * 2), w = p.max[0] - p.min[0], h = p.max[1] - p.min[1];
    for (let i = 0; i < n; i++) { const X = m[0] * pos[i * 3] + m[4] * pos[i * 3 + 1] + m[8] * pos[i * 3 + 2] + m[12], Y = m[1] * pos[i * 3] + m[5] * pos[i * 3 + 1] + m[9] * pos[i * 3 + 2] + m[13]; t[i * 2] = ((X - p.min[0]) - (Y - p.min[1]) * .34 + h * .34) / (w + h * .34); }
    const b = gl.createBuffer(); gl.bindVertexArray(p.vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, t, gl.STATIC_DRAW); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
    const free = p.zone.drop; p.zone.drop = () => { free(); gl.deleteBuffer(b); };
  }
  free(name) {
    const z = this.zones.get(name); if (!z) return; this.zones.delete(name); z.stop?.abort(); const gl = this.gl;
    for (const t of Object.values(z.tex || {})) if (t) gl.deleteTexture(t); for (const p of z.parts || []) if (p.img) this.release(p.img); z.drop?.();
  }
}
