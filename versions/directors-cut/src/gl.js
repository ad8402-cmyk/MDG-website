// The thin layer over WebGL2: context, programs, textures and targets. Nothing here knows about the set.

/** A context, or null. Software renderers are refused unless `soft` (the stills do that job better). */
export function context(canvas, soft) {
  let gl = null;
  try { gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', failIfMajorPerformanceCaveat: !soft }); } catch { /* stays null */ }
  if (!gl || soft) return gl;
  let who = String(gl.getParameter(gl.RENDERER));
  if (/webkit webgl/i.test(who)) { const e = gl.getExtension('WEBGL_debug_renderer_info'); if (e) who = String(gl.getParameter(e.UNMASKED_RENDERER_WEBGL)); }
  if (/swiftshader|llvmpipe|softpipe|software|basic render/i.test(who)) { gl.getExtension('WEBGL_lose_context')?.loseContext(); return null; }
  return gl;
}

/** Compiles without waiting: ask done() before the first use, then link(). */
export class Program {
  constructor(gl, vs, fs) {
    this.gl = gl; this.at = new Map(); this.ok = false;
    const make = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    this.vs = make(gl.VERTEX_SHADER, vs); this.fs = make(gl.FRAGMENT_SHADER, fs); this.p = gl.createProgram();
    gl.attachShader(this.p, this.vs); gl.attachShader(this.p, this.fs); gl.linkProgram(this.p);
  }
  done(par) { return this.ok || !par || this.gl.getProgramParameter(this.p, par.COMPLETION_STATUS_KHR); }
  link() {
    if (this.ok) return this; const gl = this.gl;
    if (!gl.getProgramParameter(this.p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error('program: ' + (gl.getShaderInfoLog(this.vs) || '') + (gl.getShaderInfoLog(this.fs) || '') + (gl.getProgramInfoLog(this.p) || ''));
    gl.deleteShader(this.vs); gl.deleteShader(this.fs); this.ok = true; return this;
  }
  use() { this.gl.useProgram(this.p); return this; }
  u(name) { let l = this.at.get(name); if (l === undefined) { l = this.gl.getUniformLocation(this.p, name); this.at.set(name, l); } return l; }
  f(name, ...v) { const l = this.u(name); if (l) this.gl['uniform' + v.length + 'f'](l, ...v); return this; }
  v(name, a) { const l = this.u(name); if (l) this.gl['uniform' + a.length + 'fv'](l, a); return this; }
  i(name, v) { const l = this.u(name); if (l) this.gl.uniform1i(l, v); return this; }
  m(name, a) { const l = this.u(name); if (l) this.gl.uniformMatrix4fv(l, false, a); return this; }
  a(name, size, arr) { const l = this.u(name); if (l) this.gl['uniform' + size + 'fv'](l, arr); return this; }
}

export function texture(gl, { wrap = gl.CLAMP_TO_EDGE, mips = false, near = false } = {}) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, near ? gl.NEAREST : gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : near ? gl.NEAREST : gl.LINEAR);
  return t;
}
/** Sharper at grazing angles where the card can do it. The card is asked for its limit once: every question has to wait for all the work before it. */
const most = new WeakMap();
export function crisp(gl, ext, n = 8) { if (!ext) return; let m = most.get(gl); if (!m) { m = gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT) || 1; if (m > 1) most.set(gl, m); } gl.texParameterf(gl.TEXTURE_2D, ext.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(n, m)); }

/** A picture to draw into; with samples it is drawn smooth and resolved into `tex`. */
export class Target {
  constructor(gl, w, h, { samples = 0, depth = false, mips = false } = {}) {
    Object.assign(this, { gl, w, h, mips }); this.fb = gl.createFramebuffer(); this.tex = texture(gl, { mips });
    gl.texStorage2D(gl.TEXTURE_2D, mips ? 1 + Math.floor(Math.log2(Math.max(w, h))) : 1, gl.RGBA8, w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.tex, 0);
    this.draw = this.fb; this.bufs = [];
    const buf = (fmt, n) => { const b = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, b); n ? gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, fmt, w, h) : gl.renderbufferStorage(gl.RENDERBUFFER, fmt, w, h); this.bufs.push(b); return b; };
    samples = Math.min(samples, gl.getParameter(gl.MAX_SAMPLES));
    if (samples > 1) {
      this.draw = gl.createFramebuffer(); const c = buf(gl.RGBA8, samples); gl.bindFramebuffer(gl.FRAMEBUFFER, this.draw);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, c);
    }
    if (depth) { const d = buf(gl.DEPTH_COMPONENT24, samples > 1 ? samples : 0); gl.bindFramebuffer(gl.FRAMEBUFFER, this.draw); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d); this.depth = true; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  begin() { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.draw); gl.viewport(0, 0, this.w, this.h); }
  end() {
    const gl = this.gl;
    if (this.draw !== this.fb) {
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.draw); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.fb);
      gl.blitFramebuffer(0, 0, this.w, this.h, 0, 0, this.w, this.h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    }
    if (this.depth) { gl.bindFramebuffer(gl.FRAMEBUFFER, this.draw); gl.invalidateFramebuffer(gl.FRAMEBUFFER, this.draw !== this.fb ? [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT] : [gl.DEPTH_ATTACHMENT]); }
    if (this.mips) { gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.generateMipmap(gl.TEXTURE_2D); }
  }
  free() { const gl = this.gl; for (const b of this.bufs) gl.deleteRenderbuffer(b); gl.deleteTexture(this.tex); gl.deleteFramebuffer(this.fb); if (this.draw !== this.fb) gl.deleteFramebuffer(this.draw); }
}

// ------------------------------------------------------------------ files
/** Something that can be uploaded, decoded away from the main thread where the browser can do that. */
export async function picture(url, signal) {
  const r = await fetch(url, { signal }); if (!r.ok) throw new Error(url + ' ' + r.status);
  const b = await r.blob();
  try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); }
  catch { const i = new Image(), u = URL.createObjectURL(b); i.src = u; try { await i.decode(); } finally { setTimeout(() => URL.revokeObjectURL(u), 1e4); } return i; }
}
/** Gives the page a breath between two pieces of work. */
export const breathe = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });

// ------------------------------------------------------------------ matrices (column major, as WebGL wants them)
export const M4 = {
  id: () => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
  mul(a, b, o = new Float32Array(16)) { for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; },
  move: (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]),
  turnY(a) { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); },
  trs(t = [0, 0, 0], q = [0, 0, 0, 1], s = [1, 1, 1]) {
    const [x, y, z, w] = q, m = new Float32Array(16);
    m[0] = (1 - 2 * (y * y + z * z)) * s[0]; m[1] = 2 * (x * y + z * w) * s[0]; m[2] = 2 * (x * z - y * w) * s[0];
    m[4] = 2 * (x * y - z * w) * s[1]; m[5] = (1 - 2 * (x * x + z * z)) * s[1]; m[6] = 2 * (y * z + x * w) * s[1];
    m[8] = 2 * (x * z + y * w) * s[2]; m[9] = 2 * (y * z - x * w) * s[2]; m[10] = (1 - 2 * (x * x + y * y)) * s[2];
    m[12] = t[0]; m[13] = t[1]; m[14] = t[2]; m[15] = 1; return m;
  },
  on(m, x, y, z, w = 1) { return [m[0] * x + m[4] * y + m[8] * z + m[12] * w, m[1] * x + m[5] * y + m[9] * z + m[13] * w, m[2] * x + m[6] * y + m[10] * z + m[14] * w, m[3] * x + m[7] * y + m[11] * z + m[15] * w]; },
};
