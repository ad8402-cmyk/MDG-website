// core.js: shared plumbing for the three scenes.
// One renderer per mount, colour-managed (sRGB output, ACES filmic tone mapping for the lit
// PBR materials; photo and video panels bypass tone mapping in their own shader so skin
// tones stay exactly as shot). Handles sizing, pixel-ratio caps, pausing when off-screen or
// hidden, pointer input that never steals vertical page scrolling, and full teardown.
import {
  WebGLRenderer, Scene, PerspectiveCamera, SRGBColorSpace, ACESFilmicToneMapping, Color
} from 'three';

export const BG = 0x121317;          // page charcoal: the canvas clears to exactly this
export const BLUSH = 0xfcbcb2;
export const CHAMPAGNE = 0xe3c9a1;

// ---------------------------------------------------------------- small maths helpers
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
export const easeInOutCubic = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const easeOutCubic = t => 1 - Math.pow(1 - t, 3);
export const easeInOutSine = t => -(Math.cos(Math.PI * t) - 1) / 2;
// Frame-rate independent exponential approach.
export const damp = (cur, target, lambda, dt) => lerp(cur, target, 1 - Math.exp(-lambda * dt));
export const wrapPi = a => { a = (a + Math.PI) % (Math.PI * 2); if (a < 0) a += Math.PI * 2; return a - Math.PI; };

// Deterministic random numbers so every visitor gets the same hand-tuned composition.
export function rng(seed) {
  let s = seed >>> 0;
  return () => { s += 0x6d2b79f5; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// A value that eases from where it is to a new target over a set time. Retargeting
// mid-flight starts from the current value, so reversing never jumps.
export class Anim {
  constructor(v = 0, ease = easeInOutCubic) { this.value = v; this.from = v; this.to = v; this.t = 1; this.dur = 1; this.ease = ease; }
  set(to, dur = 0.8, ease) { if (ease) this.ease = ease; if (to === this.to && this.t >= 1) return this; this.from = this.value; this.to = to; this.dur = Math.max(1e-3, dur); this.t = 0; return this; }
  jump(v) { this.value = this.from = this.to = v; this.t = 1; }
  get busy() { return this.t < 1; }
  update(dt) { if (this.t < 1) { this.t = Math.min(1, this.t + dt / this.dur); this.value = lerp(this.from, this.to, this.ease(this.t)); } return this.value; }
}

// ---------------------------------------------------------------- capability check
let gl2;
export function supported() {
  try {
    if (typeof window === 'undefined' || typeof document === 'undefined') return false;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return false;
    const c = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
    if (c && c.saveData) return false;
    if (gl2 === undefined) {
      const cv = document.createElement('canvas');
      const gl = cv.getContext('webgl2');
      gl2 = !!gl;
      if (gl) { const x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }
    }
    return gl2;
  } catch (e) { return false; }
}

// ---------------------------------------------------------------- the app shell
// createApp(el) appends one canvas that fills `el`, and returns the renderer, scene and
// camera plus a controller skeleton. A scene module supplies:
//   update(dt, time)  called every frame before rendering
//   render()          optional custom render (default: renderer.render(scene, camera))
//   layout(w, h)      called on resize (camera framing)
//   onPause/onResume  e.g. to pause video decoding
export function createApp(el, { fov = 30, exposure = 1, transparent = false, stencil = false } = {}) {
  const canvas = document.createElement('canvas');
  canvas.setAttribute('aria-hidden', 'true');
  canvas.tabIndex = -1;
  canvas.style.cssText = 'position:absolute;top:0;left:0;width:100%;height:100%;display:block;' +
    'touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;outline:none';

  let renderer;
  try {
    renderer = new WebGLRenderer({ canvas, antialias: true, alpha: transparent, premultipliedAlpha: true, stencil, powerPreference: 'high-performance' });
  } catch (e) { throw new Error('WebGL2 is not available'); }
  renderer.outputColorSpace = SRGBColorSpace;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = exposure;
  renderer.setClearColor(new Color(BG), transparent ? 0 : 1);   // transparent scenes sit straight on the page
  renderer.info.autoReset = false;   // so one frame's count includes shadow passes

  const scene = new Scene();
  const camera = new PerspectiveCamera(fov, 1, 0.1, 80);
  const app = { el, canvas, renderer, scene, camera, width: 1, height: 1, time: 0, hooks: {}, disposables: [], last: { calls: 0, triangles: 0 } };

  let raf = 0, lastNow = 0, destroyed = false, started = false, readyFired = false;
  let inView = true, userPaused = false, running = false;

  function resize() {
    if (destroyed) return;
    const w = Math.max(1, el.clientWidth), h = Math.max(1, el.clientHeight);
    app.width = w; app.height = h;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, w < 700 ? 1.25 : 1.75));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (app.hooks.layout) app.hooks.layout(w, h);
    camera.updateProjectionMatrix();
    if (started && !running) frame(0);   // keep a paused scene correctly sized
  }

  function frame(dt) {
    app.time += dt;
    renderer.info.reset();
    if (app.hooks.update) app.hooks.update(dt, app.time);
    if (app.hooks.render) app.hooks.render(); else renderer.render(scene, camera);
    app.last = { calls: renderer.info.render.calls, triangles: renderer.info.render.triangles };
  }

  function tick(now) {
    raf = 0;
    if (!running) return;
    const dt = lastNow ? Math.min(0.05, (now - lastNow) / 1000) : 1 / 60;
    lastNow = now;
    frame(dt);
    raf = requestAnimationFrame(tick);
  }

  function evaluate() {
    const want = started && !destroyed && inView && !userPaused && !document.hidden;
    if (want === running) return;
    running = want;
    if (running) { lastNow = 0; if (app.hooks.onResume) app.hooks.onResume(); raf = requestAnimationFrame(tick); }
    else { if (raf) cancelAnimationFrame(raf); raf = 0; if (app.hooks.onPause) app.hooks.onPause(); }
  }

  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => { inView = es[es.length - 1].isIntersecting; evaluate(); }, { rootMargin: '80px' }) : null;
  const ro = 'ResizeObserver' in window ? new ResizeObserver(resize) : null;
  const onVis = () => evaluate();
  const onWinResize = () => resize();

  // Called by the scene once its assets are in: draws the first complete frame (even when
  // off-screen, so the site can swap out its still image), then starts the loop.
  app.start = onReady => {
    if (destroyed) return;
    el.appendChild(canvas);
    started = true;
    resize();
    frame(0);
    if (io) io.observe(el);
    if (ro) ro.observe(el); else window.addEventListener('resize', onWinResize);
    document.addEventListener('visibilitychange', onVis);
    evaluate();
    const fire = () => { if (readyFired || destroyed) return; readyFired = true; if (onReady) { try { onReady(); } catch (e) { setTimeout(() => { throw e; }); } } };
    requestAnimationFrame(fire); setTimeout(fire, 200);
  };

  app.isRunning = () => running;

  app.controller = extra => Object.assign({
    setProgress() {}, select() {},
    pause() { userPaused = true; evaluate(); },
    resume() { userPaused = false; evaluate(); },
    resize,
    destroy() {
      if (destroyed) return;
      running = false; destroyed = true;
      if (raf) cancelAnimationFrame(raf);
      if (io) io.disconnect();
      if (ro) ro.disconnect(); else window.removeEventListener('resize', onWinResize);
      document.removeEventListener('visibilitychange', onVis);
      if (app.hooks.onPause) app.hooks.onPause();
      for (const d of app.disposables.splice(0)) { try { typeof d === 'function' ? d() : d.dispose(); } catch (e) { /* keep tearing down */ } }
      disposeTree(scene);
      renderer.renderLists.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
      if (canvas.parentNode) canvas.parentNode.removeChild(canvas);
      canvas.width = canvas.height = 1;
    },
    // Test hooks (used by demo.html and the verification scripts; harmless in production).
    _debug: {
      info: () => ({ ...app.last, geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures, running, pixelRatio: renderer.getPixelRatio() }),
      // Advance the simulation by `seconds` in small steps, then draw one frame.
      step(seconds = 1) { const n = Math.ceil(seconds / 0.04); for (let i = 0; i < n; i++) { app.time += 0.04; if (app.hooks.update) app.hooks.update(0.04, app.time); } frame(0); },
      state: () => (app.hooks.state ? app.hooks.state() : {}),
      app
    }
  }, extra);

  return app;
}

// Free every geometry, material and texture under a node.
export function disposeTree(root) {
  const seen = new Set();
  const drop = x => { if (x && x.dispose && !seen.has(x)) { seen.add(x); x.dispose(); } };
  root.traverse(o => {
    drop(o.geometry);
    const mats = Array.isArray(o.material) ? o.material : o.material ? [o.material] : [];
    for (const m of mats) {
      for (const k in m) { const v = m[k]; if (v && v.isTexture) drop(v); }
      if (m.uniforms) for (const k in m.uniforms) { const v = m.uniforms[k].value; if (v && v.isTexture) drop(v); }
      drop(m);
    }
  });
  if (root.environment) drop(root.environment);
}

// ---------------------------------------------------------------- pointer input
// Horizontal drags are ours; vertical touch pans stay with the browser (touch-action:
// pan-y makes it send pointercancel when it takes over a scroll). No wheel handling.
export function attachPointer(canvas, h) {
  let id = null, sx = 0, sy = 0, lx = 0, ly = 0, t0 = 0, lt = 0, vx = 0, dragging = false;
  const pos = e => { const r = canvas.getBoundingClientRect(); return { x: ((e.clientX - r.left) / r.width) * 2 - 1, y: -((e.clientY - r.top) / r.height) * 2 + 1 }; };
  const down = e => {
    if (id !== null || (e.pointerType === 'mouse' && e.button !== 0)) return;
    id = e.pointerId; sx = lx = e.clientX; sy = ly = e.clientY; t0 = lt = performance.now(); vx = 0; dragging = false;
    if (e.pointerType === 'mouse') { try { canvas.setPointerCapture(id); } catch (err) { /* fine */ } }
    if (h.down) h.down(pos(e), e);
  };
  const move = e => {
    if (e.pointerId !== id) { if (id === null && h.hover) h.hover(pos(e), e); return; }
    const now = performance.now(), dx = e.clientX - lx, dy = e.clientY - ly, dt = Math.max(1, now - lt);
    lx = e.clientX; ly = e.clientY; lt = now;
    if (!dragging && Math.hypot(e.clientX - sx, e.clientY - sy) > 6) { dragging = true; canvas.style.cursor = 'grabbing'; if (h.dragStart) h.dragStart(e); }
    if (dragging) { vx = lerp(vx, (dx / dt) * 1000, 0.5); if (h.drag) h.drag(dx, dy, e); }
  };
  const end = (e, cancelled) => {
    if (e.pointerId !== id) return;
    try { canvas.releasePointerCapture(id); } catch (err) { /* fine */ }
    id = null;
    const now = performance.now();
    if (dragging) { dragging = false; canvas.style.cursor = 'grab'; if (h.dragEnd) h.dragEnd(cancelled || now - lt > 90 ? 0 : vx, e); }
    else if (!cancelled && now - t0 < 700 && h.click) h.click(pos(e), e);
  };
  const up = e => end(e, false), cancel = e => end(e, true);
  const leave = e => { if (id === null && h.leave) h.leave(e); };
  canvas.style.cursor = 'grab';
  canvas.addEventListener('pointerdown', down);
  canvas.addEventListener('pointermove', move);
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', cancel);
  canvas.addEventListener('pointerleave', leave);
  return () => {
    canvas.removeEventListener('pointerdown', down);
    canvas.removeEventListener('pointermove', move);
    canvas.removeEventListener('pointerup', up);
    canvas.removeEventListener('pointercancel', cancel);
    canvas.removeEventListener('pointerleave', leave);
  };
}
