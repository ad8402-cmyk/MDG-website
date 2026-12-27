// Draws one frame: mirror, set, sky, light in the air, strip, and what the lens and the film add.
import { Program, Target, texture, crisp, M4 } from './gl.js';
import { SHADERS, LINES } from './shaders.js';
import { clamp, smooth, lerp } from './path.js';

export const SUN = [-.65329, .51471, .55430];
// skies as light: colour at the horizon first, then up to the zenith; the last number is the height (sine of the angle) where the colour is reached
const MORNING = [[1.75, 1.36, 1.14, 0], [1.22, 1.10, 1.04, .07], [.66, .86, 1.04, .24], [.44, .68, .94, .55], [.34, .56, .84, 1]];      // peach and pearl to powder blue
const POOLSIDE = [[1.72, 1.36, 1.16, 0], [1.40, 1.20, 1.09, .06], [1.02, 1.01, 1.06, .15], [.66, .86, 1.04, .30], [.42, .66, .94, 1]];       // the same morning over open water: the mist holds the light longer
const EVENING = [[1.95, 1.22, .86, 0], [1.45, .96, .86, .06], [1.02, .80, .96, .17], [.66, .72, 1.02, .38], [.44, .62, .96, 1]];         // apricot, lilac, powder blue
/** How each place is exposed. Air and sun are multiplied onto the bake (1 = as measured).
 *  light: how bright a place without its own sky is held (pearl, but the beams of the sun still read).
 *  pool: colour of the depth, height of the ripple, how much of a mirror; mist: where the far end melts into the air, and where the mirror gives way to clear water in front of the visitor. */
export const GRADE = {
  day: { amb: [1.13, 1.09, 1.11], sun: [.78, .90, 1.05], exp: .98, sky: MORNING, cloud: .30, vig: .05, bloom: .42 },
  gallery: { exp: .93, light: .95, vig: .05, bloom: .45 },
  water: { amb: [1.10, 1.07, 1.10], sun: [.78, .90, 1.05], exp: 1.0, sky: POOLSIDE, cloud: .30, vig: .05, bloom: .40, pool: { deep: [.76, .88, .92], wave: .7, glass: .66, mist: [11.6, 18.8, -4.5, 2.5] } },
  dusk: { amb: [2.5, 2.5, 2.8], sun: [0, 0, 0], exp: 1.02, sky: EVENING, cloud: .30, vig: .05, bloom: .55, pool: { deep: [.70, .66, .74], wave: .5, glass: 1, mist: [90, 99, 98, 99] } },
};

/** The openings between the places: left, right, foot, crown and the wall's front. What lies behind is painted only inside them, so no hair-thin edge of the next room can ever shine through a wall. */
const GATES = [[-1.12, 1.12, .43, 4.80, -.025, ['court', 'gallery']], [1.47, 4.13, .43, 4.87, 14.975, ['gallery', 'arcade', 'objects']], [1.37, 4.23, .43, 4.58, 38, ['arcade', 'objects']]];

const NOTHING = [0, 0, 0, 0], NOTHING3 = [0, 0, 0];
/** The light a petal wall throws back at whatever has no wall of its own. */
const PETAL = [1.35, 1.02, .94];

export class View {
  constructor(gl, canvas, { par, aniso }) {
    Object.assign(this, { gl, canvas, par, aniso }); this.programs = {}; this.size = null;
    this.quad = this.mesh(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1])); this.none = gl.createVertexArray();
    // the strip: enough points for soft folds
    const X = 260, Y = 8, q = new Float32Array((X + 1) * (Y + 1) * 2), ix = new Uint16Array(X * Y * 6); let k = 0;
    for (let y = 0; y <= Y; y++) for (let x = 0; x <= X; x++) { q[k++] = x / X; q[k++] = y / Y; } k = 0;
    for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { const a = y * (X + 1) + x; ix.set([a, a + 1, a + X + 1, a + 1, a + X + 2, a + X + 1], k); k += 6; }
    this.cloth = this.mesh(q, ix); this.clothN = ix.length;
  }
  mesh(data, index) { const gl = this.gl, v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); if (index) { gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW); } gl.bindVertexArray(null); return v; }
  /** Asks for programs, a few at a time; true when all of them can be used without a wait. */
  have(names) {
    let ok = true, make = 3, link = 2; for (const n of names) { let p = this.programs[n]; if (p?.ok) continue; if (!p) { if (make-- > 0) this.programs[n] = new Program(this.gl, ...SHADERS[n]); ok = false; continue; } if (link > 0 && p.done(this.par)) { p.link(); link--; } if (!p.ok) ok = false; }
    return ok;
  }
  prog(n) { const p = this.programs[n] || (this.programs[n] = new Program(this.gl, ...SHADERS[n])); return (p.ok ? p : p.link()).use(); }
  bind(unit, tex) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); }
  full(p) { const gl = this.gl; gl.bindVertexArray(this.none); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  /** What the whole set is finished with, made on the card once: the tile of chance everything textured draws from, the skin of marble and plaster, and the light on every moulding. */
  craft(small) {
    const gl = this.gl, tile = (name, side) => { gl.activeTexture(gl.TEXTURE0); const t = new Target(gl, side, side, { mips: true }); this.bind(2, this.noise || null); t.begin(); this.prog(name).f('uSide', side).i('tNoise', 2); this.full(); t.end(); gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT); return t.tex; };
    gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); this.noise = tile('noise', 256); this.skin = tile('skin', small ? 512 : 1024); crisp(gl, this.aniso, small ? 2 : 4);
    const { w, h, n } = LINES, levels = 1 + Math.log2(w), t = this.lines = gl.createTexture(), fb = gl.createFramebuffer(), A = gl.TEXTURE_2D_ARRAY; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(A, t); gl.texStorage3D(A, levels, gl.RGBA8, w, h, n);
    gl.texParameteri(A, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(A, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(A, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(A, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const P = this.prog('lines'); gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    for (let k = 0; k < n; k++) for (let l = 0; l < levels; l++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, t, l, k); gl.viewport(0, 0, w >> l, Math.max(1, h >> l)); P.i('uWhich', k).f('uCells', w >> l); this.full(); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb); gl.bindTexture(A, null);
  }

  /** Pixel sizes. Everything that depends on them is made again here. */
  resize(w, h, { samples = 4, mirror = .5, bloom = true } = {}) {
    const k = [w, h, samples, mirror, bloom].join(); if (k === this.size) return; this.size = k; const gl = this.gl; this.w = w; this.h = h; if (this.canvas.width !== w) this.canvas.width = w; if (this.canvas.height !== h) this.canvas.height = h;
    this.scene?.free(); this.scene = new Target(gl, w, h, { samples, depth: true }); this.mirror?.free(); this.mirror = null; this.mirrorK = mirror; for (const b of this.halo || []) b.free(); this.halo = [];
    if (bloom) for (let i = 0, a = w / 4, b = h / 4; i < 5 && Math.min(a, b) > 6; i++, a /= 2, b /= 2) this.halo.push(new Target(gl, Math.max(4, Math.round(a)), Math.max(4, Math.round(b))));
  }
  glass() { if (!this.mirror) this.mirror = new Target(this.gl, Math.max(8, Math.round(this.w * this.mirrorK)), Math.max(8, Math.round(this.h * this.mirrorK)), { depth: true, mips: true }); return this.mirror; }

  /** cam = { x, y, z, f, sx, sy } in the set's axes; aspect of the composed picture; k = how much further the canvas goes on below it. */
  camera(cam, aspect, k = 1) {
    const e = [cam.x, cam.z, -cam.y], ax = aspect / cam.f, ay = k / cam.f, ox = 2 * cam.sx / cam.f, oy = (1 - k + 2 * cam.sy) / cam.f, n = .05, f = 220;
    const P = new Float32Array([1 / ax, 0, 0, 0, 0, 1 / ay, 0, 0, ox / ax, oy / ay, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]);
    return { eye: e, ray: [ax, ay, ox, oy], vp: M4.mul(P, M4.move(-e[0], -e[1], -e[2])), f: cam.f, aspect };
  }
  sees(C, p) { const d = p.centre, e = C.eye, z = e[2] - d[2], r = p.radius; if (z < -r) return false; const x = d[0] - e[0], y = d[1] - e[1], [ax, ay, ox, oy] = C.ray, m = r * 1.45; return x + m > (ox - ax) * z - m * ax && x - m < (ox + ax) * z + m * ax && y + m > (oy - ay) * z - m * ay && y - m < (oy + ay) * z + m * ay; }

  /** Limits the brush to the openings between the eye and a place; false when nothing of it can be seen. */
  gate(z, C) {
    const gl = this.gl, e = C.eye, [ax, ay, ox, oy] = C.ray; let on = false, x0 = 0, y0 = 0, x1 = this.w, y1 = this.h;
    for (const [l, r, b, t, y, of] of GATES) {
      const d = y + e[2]; if (d < .08 || !of.includes(z.name)) continue; on = true; const X = v => (((v - e[0]) / d - ox) / ax * .5 + .5) * this.w, Y = v => (((v - e[1]) / d - oy) / ay * .5 + .5) * this.h;
      x0 = Math.max(x0, Math.floor(X(l))); x1 = Math.min(x1, Math.ceil(X(r))); y0 = Math.max(y0, Math.floor(Y(b))); y1 = Math.min(y1, Math.ceil(Y(t)));
    }
    if (!on) gl.disable(gl.SCISSOR_TEST); else if (x1 <= x0 || y1 <= y0) return false; else { gl.enable(gl.SCISSOR_TEST); gl.scissor(x0, y0, x1 - x0, y1 - y0); } return true;
  }
  part(P, p, m = p.m) { const gl = this.gl; P.m('uM', m); gl.bindVertexArray(p.vao); if (!p.tint) gl.vertexAttrib4f(4, 1, 1, 1, 1); if (!p.light) gl.vertexAttrib2f(3, 0, 0); gl.drawElements(gl.TRIANGLES, p.n, p.type, p.first); this.calls++; }

  /** Common to everything that stands in the light. */
  lit(P, C, S, raw, clip) { const g = S.grade; return P.m('uVP', C.vp).v('uEye', C.eye).f('uExp', S.exp).f('uClip', clip).f('uTime', S.time).v('uAmb', g.amb).i('tAmb', 0).i('tSun', 1).i('tNoise', 2).i('tSkin', 7).i('tLines', 8); }
  /** What this part is made of, and the plaster work that runs over it. */
  finishOf(P, p) {
    const q = p.plan;
    if (q.slab) {                                                                    // of the walls behind a floor only those that can show in it: the three nearest
      const x = this.C.eye[0], b = this.backs ||= new Float32Array(12), t = this.tones ||= new Float32Array(9), off = w => Math.max(w[0] - x, x - w[1], 0); let n = 0; for (const w of q.backs.length > 3 ? [...q.backs].sort((v, w) => off(v) - off(w)).slice(0, 3) : q.backs) { b.set(w.slice(0, 4), n * 4); t.set(w[4], n * 3); n++; }
      P.v('uBand', q.band || NOTHING).v('uMedal', q.medal || NOTHING3).f('uSlab', q.slab[0], q.slab[1], q.slab[2], q.slab[3]).f('uInlay', q.slab[4]).i('uBacks', n).a('uBack[0]', 4, b).a('uTone[0]', 3, t);
    } else { P.i('uMoulded', q.wall ? 1 : 0); if (q.wall) { P.v('uWall', q.wall).a('uPanels[0]', 4, q.panels).a('uArches[0]', 4, q.arches); this.gl.uniform2i(P.u('uCount'), q.count[0], q.count[1]); } }
  }
  /** What a place brings to the light on it. */
  place(P, z, S) { const g = S.grade.sun, s = z.sun, o = GRADE[z.name]?.light || S.out; P.f('uScale', z.scale * o * (z.name === 'court' ? 1.12 : 1)).f('uTop', z.top).f('uSun', s[0] * g[0] * o, s[1] * g[1] * o, s[2] * g[2] * o); this.bind(0, z.tex.amb); this.bind(1, z.tex.sun || S.black); }
  leaves(P, S, on) { const L = S.leaf; P.f('uLeaf', on && L ? L.k : 0).i('tLeaf', 5).i('tLeaf2', 6); if (on && L) { P.v('uLeafA', L.a).v('uLeafB', L.b).v('uLeafC', L.c); this.bind(5, L.tex); this.bind(6, L.tex2); } }

  /** Walls, pictures, objects, script of the given places. raw = into the mirror. */
  set(S, C, raw = 0, clip = -99) {
    const gl = this.gl, zones = S.zones; this.bind(2, this.noise); this.bind(7, this.skin); gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D_ARRAY, this.lines);
    for (const z of zones) {
      if (!raw && !this.gate(z, C)) continue; const fore = z.name === 'fore', lamp = !!z.tex.lamp;
      for (const stone of [false, true]) {                                             // plaster first, then marble
        let P = null; for (const p of z.parts) {
          if (p.kind !== 'wall' || !!p.plan.slab !== stone || (!raw && p.leaf < 0 && !this.sees(C, p))) continue;
          if (!P) { P = this.lit(this.prog(fore ? stone ? 'steps' : 'fore' : lamp ? 'lamp' : stone ? 'floor' : 'wall'), C, S, raw, clip); this.place(P, z, S); P.f('uLift', 0); if (stone) { const g = !raw && this.shiny === z.floor ? S.gloss : 0; P.f('uGloss', g).i('tMirror', 3).f('uRes', this.w, this.h); this.bind(3, g ? this.mirror.tex : S.black); } if (fore) { P.f('uSpill', S.door * S.spill); this.leaves(P, S, true); } if (lamp) { P.i('tLamp', 4).f('uLamp', S.lamp).f('uLampScale', z.lampScale).v('uHaze', S.grade.haze); this.bind(4, z.tex.lamp); } }
          this.finishOf(P, p); if (p.leaf >= 0) P.f('uLift', p.leaf === 1 ? S.door : 0); this.part(P, p, p.leaf < 0 ? p.m : this.door(p, S)); if (p.leaf >= 0) P.f('uLift', 0);
        }
      }
    }
    // pictures
    { const P = this.lit(this.prog('picture'), C, S, raw, clip); P.i('tPic', 0).i('tFilm', 1).v('uTintSun', S.look.sun).v('uTintAir', S.look.air);
      for (const z of zones) if (raw || this.gate(z, C)) for (const p of z.parts) {
        if (p.kind !== 'picture' || !p.crop || !p.img?.tex || (!raw && p.leaf < 0 && !this.sees(C, p))) continue; const film = p.src.film, on = film?.live, k = S.shine(p);
        this.bind(0, p.img.tex); this.bind(1, on ? film.tex : S.black); this.leaves(P, S, z.name === 'fore');
        P.v('uCrop', S.drift(p)).v('uFrame', p.frame).f('uFlip', p.flip ? 1 : 0).f('uMix', on ? clamp((S.now - film.shown) / 350) : 0).f('uGlow', k.glow).f('uAir', k.air).f('uSunK', k.sun).f('uDim', k.dim);
        const h = p.hole; P.f('uHole', h ? h[0] : 0, h ? h[1] : 0, h ? h[2] : 0, h ? h[3] : 0).f('uDepth', h ? h[4] : 0);
        this.part(P, p, p.leaf < 0 ? p.m : this.door(p, S));
      } }
    // the kit, and the brass of the doors
    for (const z of zones) { let P = null; if (raw || this.gate(z, C)) for (const p of z.parts) if ((p.kind === 'object' || p.kind === 'brass') && (raw || p.leaf >= 0 || this.sees(C, p))) {
      if (!P) { P = this.lit(this.prog('object'), C, S, raw, clip); this.place(P, z, S); P.i('tCol', 3).f('uTime', S.time).a('uSky[0]', 4, S.skyArr).f('uCloud', S.grade.cloud).f('uPale', 0).f('uDrift', S.time + 400); this.bind(3, z.tex.col || S.white); }
      P.v('uMat', p.stuff).v('uWall', p.near || PETAL); this.part(P, p, p.leaf < 0 ? p.m : this.door(p, S));
    } }
    // what is small and round in the house: every corner carries its light
    for (const z of zones) { let P = null; if (z.fine && (raw || this.gate(z, C))) for (const p of z.parts) if (p.kind === 'fine' && (raw ? !p.soft || !S.lean : this.sees(C, p))) {
      if (!P) { P = this.lit(this.prog('fine'), C, S, raw, clip); this.place(P, z, S); P.f('uScale', z.fine * (GRADE[z.name]?.light || S.out) * (z.name === 'court' ? 1.12 : 1)).a('uSky[0]', 4, S.skyArr).f('uCloud', S.grade.cloud).f('uPale', 0).f('uDrift', S.time + 400).v('uWall', PETAL); }
      P.v('uMat', p.stuff); this.part(P, p);
    } }
    gl.disable(gl.SCISSOR_TEST);
    for (const z of zones) for (const p of z.parts) if (p.kind === 'script') { const P = this.lit(this.prog('script'), C, S, raw, clip); P.f('uWrite', S.write); this.part(P, p); }
    gl.bindVertexArray(null);
  }
  /** A door leaf turns about its own hinge. */
  door(p, S) { const [x, , z] = p.hinge[0] ? p.hinge : [[-4.075, -1.075, 1.925][p.leaf], 0, -.24], a = (p.leaf === 1 ? S.door * S.swing : 0) + S.sway(p.leaf); return M4.mul(M4.mul(M4.mul(M4.move(x, 0, z), M4.turnY(a)), M4.move(-x, 0, -z)), p.m); }
  sky(S, C, raw) { const gl = this.gl, P = this.prog('sky'), g = S.grade; P.v('uRay', C.ray).f('uExp', S.exp * S.out).a('uSky[0]', 4, S.skyArr).f('uCloud', g.cloud).f('uPale', g.sun[0] ? 0 : 1).f('uDrift', S.time + 400).i('tNoise', 2); this.bind(2, this.noise); gl.depthMask(false); this.full(); gl.depthMask(true); }

  /** The pictures once more, in the polish of the floor before them. */
  sheen(S, C) {
    const gl = this.gl, e = C.eye, at = this.feet ||= new Float32Array(12); let P = null;
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.depthMask(false); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-1, -2);
    for (const z of S.zones) if (z.floor !== undefined && this.gate(z, C)) for (const p of z.parts) {
      if (p.kind !== 'picture' || !p.crop || !p.img?.tex) continue; const c = p.centre, n = p.normal, r = p.right, shut = p.leaf === 1 ? 1 - S.door : 1, fl = z.floor, low = 2 * fl - e[1];
      if (shut < .02 || e[2] - c[2] < .4 || (e[0] - c[0]) * n[0] + (e[2] - c[2]) * n[2] < .1 || !this.sees(C, p)) continue;
      // each corner of the picture, seen from an eye as far below the floor as ours is above it
      let k = 0; for (const [a, b] of [[-1, 0], [1, 0], [-1, 1], [1, 1]]) { const x = a * (p.w / 2 + .2), y = Math.max(fl + .01, b ? c[1] + p.h / 2 : c[1] - p.h / 2 - .2), t = (fl - low) / (y - low); at[k++] = e[0] + (c[0] + r[0] * x - e[0]) * t; at[k++] = fl + .002; at[k++] = e[2] + (c[2] + r[2] * x - e[2]) * t; }
      if (!P) { P = this.prog('sheen'); P.m('uVP', C.vp).v('uEye', e).i('tPic', 0); gl.bindVertexArray(this.none); }
      const film = p.src.film, l = S.shine(p); this.bind(0, film?.live ? film.tex : p.img.tex);
      P.a('uFoot[0]', 3, at).v('uMid', c).v('uFace', n).v('uSide', r).v('uCrop', p.crop).f('uHalf', p.w / 2, p.h / 2).f('uRound', p.hole ? 1 : 0).f('uK', shut).f('uLight', l.glow + l.air + l.sun); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); this.calls++;
    }
    gl.disable(gl.SCISSOR_TEST); gl.disable(gl.POLYGON_OFFSET_FILL); gl.depthMask(true); gl.disable(gl.BLEND);
  }
  flares(S, C) {
    if (!S.flares.length) return; const gl = this.gl, P = this.prog('flare'); P.m('uVP', C.vp).f('uExp', S.exp); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE_MINUS_DST_COLOR, gl.ONE); gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(this.quad);
    for (const f of S.flares) { P.v('uO', f.at).f('uSize', f.size * Math.hypot(f.at[0] - C.eye[0], f.at[1] - C.eye[1], f.at[2] - C.eye[2])).f('uTint', f.c[0], f.c[1], f.c[2], f.k); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); this.calls++; } gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST);
  }
  water(S, C) {
    const gl = this.gl; let P = null;
    for (const z of S.zones) for (const p of z.parts) if (p.kind === 'water') { if (!P) { P = this.lit(this.prog('water'), C, S, 0, -99); P.a('uSky[0]', 4, S.skyArr).i('tMirror', 3).f('uRes', this.w, this.h).v('uDeep', S.pool.deep).f('uWave', S.pool.wave).f('uGlass', S.pool.glass).v('uMist', S.pool.mist); this.bind(3, this.mirror.tex); this.bind(2, this.noise); } this.part(P, p); }
  }
  cloth_(S, C) {
    const gl = this.gl, s = S.strip, P = this.prog('strip'); P.m('uVP', C.vp).v('uEye', C.eye).f('uExp', S.exp).f('uTime', S.time).v('uBand', s.band).v('uAt', s.at).f('uSlide', s.slide).f('uWordK', s.k).v('uInk', s.ink).f('uWords', s.words).i('tWords', 0).i('tNoise', 2);
    this.bind(0, s.tex); this.bind(2, this.noise); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA); gl.bindVertexArray(this.cloth); gl.drawElements(gl.TRIANGLES, this.clothN, gl.UNSIGNED_SHORT, 0); gl.disable(gl.BLEND); this.calls++;
  }

  /** The whole frame. S is the state of the picture (see index.js). */
  frame(S) {
    const gl = this.gl; this.calls = 0; const C = this.camera(S.cam, S.aspect, S.below); this.C = C;
    gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.CULL_FACE); gl.depthMask(true); gl.clearColor(0, 0, 0, 0);
    const wet = S.zones.some(z => z.parts.some(p => p.kind === 'water' && this.sees(C, p)));
    if (wet) {                                                                       // the same place seen from under the water
      const g = this.glass(), h = S.level, M = { ...C, vp: M4.mul(C.vp, new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * h, 0, 1])), ray: [C.ray[0], -C.ray[1], C.ray[2], -C.ray[3]] };
      g.begin(); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); this.set(S, M, 1, h - .02); this.sky(S, M, 1); g.end();
    }
    // a polished floor inside the house: the room once more, seen from below it
    this.shiny = null; const top = S.cam.y < -.3 ? 0 : .45; if (!wet && S.gloss > 0 && S.zones.some(z => z.floor === top)) {
      const g = this.glass(), M = { ...C, vp: M4.mul(C.vp, new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 2 * top, 0, 1])), ray: [C.ray[0], -C.ray[1], C.ray[2], -C.ray[3]] }, all = S.zones;
      if (all.length > 1) S.zones = all.filter(z => z.name === 'objects' ? S.cam.y > 34 : z.floor === top); g.begin(); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); this.set(S, M, 1, top + .012); this.sky(S, M, 1); g.end(); S.zones = all; this.shiny = top; gl.enable(gl.DEPTH_TEST);
    }
    this.scene.begin(); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    this.set(S, C); if (wet) this.water(S, C); this.sky(S, C, 0); if (this.shiny === null) this.sheen(S, C); this.flares(S, C); if (S.strip) this.cloth_(S, C);
    this.scene.end(); gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(this.none); this.finish(S);
  }
  finish(S) {
    const gl = this.gl, H = this.halo; let P;
    if (H.length && S.grade.bloom > 0) {
      H[0].begin(); P = this.prog('pick'); this.bind(0, this.scene.tex); P.i('tA', 0).f('uPx', 1 / this.w, 1 / this.h); this.full();
      for (let i = 1; i < H.length; i++) { H[i].begin(); P = this.prog('down'); this.bind(0, H[i - 1].tex); P.i('tA', 0).f('uPx', .75 / H[i - 1].w, .75 / H[i - 1].h); this.full(); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      for (let i = H.length - 1; i > 0; i--) { H[i - 1].begin(); P = this.prog('up'); this.bind(0, H[i].tex); P.i('tA', 0).f('uPx', .5 / H[i].w, .5 / H[i].h).f('uKeep', 0); this.bind(1, S.black); P.i('tB', 1); this.full(); }
      gl.disable(gl.BLEND);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.w, this.h); P = this.prog('final'); this.bind(0, this.scene.tex); this.bind(1, H.length ? H[0].tex : S.black); this.bind(2, this.noise);
    P.i('tA', 0).i('tB', 1).i('tNoise', 2).f('uSize', this.w, this.h).f('uBloom', H.length ? S.grade.bloom : 0).f('uVig', S.grade.vig).f('uGrain', .020).f('uSeed', S.seed).v('uDip', S.dip); this.full();
  }
  /** Screen box of a flat part in CSS pixels. */
  box(p, S, W, Hh) { const C = this.C; if (!C) return null; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; const c = p.centre, r = p.right || [1, 0, 0]; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { let q = [c[0] + r[0] * a * p.w / 2, c[1] + b * p.h / 2, c[2] + r[2] * a * p.w / 2]; const v = M4.on(C.vp, ...q); if (v[3] <= .05) return null; const X = (v[0] / v[3] * .5 + .5) * W, Y = (.5 - v[1] / v[3] * .5) * Hh; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); } return { x: x0, y: y0, w: x1 - x0, h: y1 - y0, on: x1 > 0 && x0 < W && y1 > 0 && y0 < Hh }; }
}
