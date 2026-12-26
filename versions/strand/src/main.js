import { Hair, SMAX } from './hair.js';
import { buildPath, windowInto, KEYS } from './path.js';
import SHADES from './shades.json';
import { ROUTES } from './routes.js';
import pages from './pages.js';

const d = document, root = d.documentElement, $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const page = d.body.dataset.page, q = new URLSearchParams(location.search);
const store = { get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} } };
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let live = null;

/* ---------- hair colour ---------- */
const setShade = (key, save) => {
  if (!SHADES[key]) return; const from = root.dataset.shade || 'copper'; root.dataset.shade = key;
  const m = $('meta[name="theme-color"]'); if (m && page !== 'photography') m.content = SHADES[key].ground;
  $$('input[data-shade-pick]').forEach(i => { i.checked = i.value === key; });
  $$('[data-shade-name]').forEach(n => { n.textContent = SHADES[key].name; });
  $$('[data-shade-photo]').forEach(p => { p.hidden = p.dataset.shadePhoto !== key; });
  if (save) store.set('mdg-shade', key); if (live && from !== key) live.recolour(from, key);
};
$$('input[data-shade-pick]').forEach(i => i.addEventListener('change', () => { if (i.checked) setShade(i.value, true); }));

/* ---------- menu and shade panel ---------- */
const menu = $('#menu'), mb = $('[data-menu]');
if (menu && mb) {
  mb.addEventListener('click', () => { menu.showModal(); mb.setAttribute('aria-expanded', 'true'); });
  menu.addEventListener('close', () => { mb.setAttribute('aria-expanded', 'false'); mb.focus(); });
  menu.addEventListener('click', e => { if (e.target.closest('[data-close]') || e.target === menu) menu.close(); });
}
const sb = $('[data-shades-btn]'), sp = $('#shade-panel');
if (sb && sp) {
  const show = v => { sp.hidden = !v; sb.setAttribute('aria-expanded', String(v)); if (v) (sp.querySelector('input:checked') || sp.querySelector('input')).focus({ preventScroll: true }); };
  sb.addEventListener('click', () => show(sp.hidden));
  d.addEventListener('keydown', e => { if (e.key === 'Escape' && !sp.hidden) { show(false); sb.focus(); } });
  d.addEventListener('pointerdown', e => { if (!sp.hidden && !sp.contains(e.target) && !sb.contains(e.target)) show(false); });
  sp.addEventListener('focusout', e => { if (e.relatedTarget && !sp.contains(e.relatedTarget) && e.relatedTarget !== sb) show(false); });
}

/* ---------- the live hair ---------- */
const phone = () => innerWidth <= 760;
const smooth = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };

class Live {
  constructor() {
    this.wrap = d.createElement('div'); this.wrap.className = 'strand'; this.wrap.setAttribute('aria-hidden', 'true');
    this.canvas = d.createElement('canvas'); this.wrap.append(this.canvas);
    const small = phone(), forced = q.has('gl');
    this.hair = new Hair(this.canvas, { force: forced, keep: forced, count: +q.get('n') || (small ? 9000 : 20000), width: small ? 1.15 : 1.3 });
    d.body.append(this.wrap);
    this.time = 0; this.paused = store.get('mdg-still') === '1'; this.auto = !q.has('hold'); this.dirty = true; this.mix = 1; this.ptr = [0, 1, 2].map(() => ({ x: -999, y: -999, vx: 0, vy: 0, s: 0, vs: 0 })); this.mouse = { x: -999, y: -999, on: 0, t: 0 }; this.sway = 0; this.vsway = 0; this.lastY = scrollY; this.slow = 0; this.good = 0; this.cap = small ? 1.5 : 1.75;
    const k = root.dataset.shade || 'copper'; this.hair.shade(SHADES[k], SHADES[k], SHADES[k].ground);
    this.measure();
    let t; const again = () => { clearTimeout(t); t = setTimeout(() => this.measure(), 120); };
    new ResizeObserver(again).observe(d.body); addEventListener('resize', again); d.fonts && d.fonts.ready.then(again); addEventListener('load', again);
    addEventListener('scroll', () => { this.dirty = true; this.wake(); }, { passive: true });
    d.addEventListener('visibilitychange', () => { if (!d.hidden) this.wake(); });
    addEventListener('pointermove', e => { if (e.pointerType !== 'touch') this.point(e.clientX, e.clientY); }, { passive: true });
    addEventListener('touchmove', e => { const p = e.touches[0]; this.point(p.clientX, p.clientY); }, { passive: true });
    addEventListener('touchend', () => { this.mouse.on = 0; }, { passive: true }); d.addEventListener('pointerleave', () => { this.mouse.on = 0; });
    this.canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.dead = true; this.wrap.remove(); root.classList.remove('live'); live = null; });
  }
  resolve(pts) {
    const small = phone(), W = root.clientWidth, U = small ? Math.min(1.2, W / 390) : Math.min(1.24, Math.max(.58, W / 1440)); this.U = U; const sy = scrollY, cache = {};
    const rect = sel => cache[sel] || (cache[sel] = (() => { const e = $(sel); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top + sy, w: r.width, h: r.height }; })());
    const back = this.route.scroller ? $(this.route.scroller).scrollLeft : 0;
    return pts.map(p => { const r = rect(p.on || 'main'); if (!r) return null; const o = { ...p, x: back + r.x + r.w * p.x + (p.dx || 0) * U, y: r.y + r.h * p.y + (p.dy || 0) * U }; for (const k of KEYS) if (p[k] !== undefined && !['twist', 'braid', 'loose', 'fine'].includes(k)) o[k] = p[k] * U; if (p.splitW !== undefined) o.split = p.splitW * r.w; if (p.wW !== undefined) o.w = p.wW * r.w; return o; }).filter(Boolean);
  }
  measure() {
    if (this.dead || this.capturing) return; const R = ROUTES[page]; if (!R) return; const small = phone();
    this.W = root.clientWidth; const H = innerHeight; this.m = Math.round(H * .12); this.H = H; const h = H + 2 * this.m, dpr = Math.min(this.cap, devicePixelRatio || 1);
    if (this.cw !== this.W || this.ch !== h || this.cd !== dpr) { this.cw = this.W; this.ch = h; this.cd = dpr; this.canvas.style.height = h + 'px'; this.hair.size(this.W, h, dpr); }
    const r = R(small); this.route = r; this.path = buildPath(this.resolve(r.points)); this.hair.end = r.open ? 1e9 : this.path.length; this.hair.tint = r.tint || 0;
    if (r.scroller && !this.sc) { this.sc = $(r.scroller); this.sc.addEventListener('scroll', () => { this.dirty = true; this.wake(); }, { passive: true }); } this.hair.tip = (r.tip === undefined ? 260 : r.tip) * this.U;
    this.comb = new Float32Array(this.path.n); this.pins = r.pins ? r.pins((sel, x, y) => { const e = $(sel).getBoundingClientRect(); return [e.left + e.width * x, e.top + scrollY + e.height * y]; }, this.U, small, this.path) : []; this.docH = root.scrollHeight; this.dirty = true; this.wake();
  }
  point(x, y) { const m = this.mouse, v = Math.hypot(x - m.x, y - m.y); if (!m.on) for (const p of this.ptr) { p.x = x; p.y = y; } m.x = x; m.y = y; m.on = 1; m.t = performance.now(); m.v = v; this.wake(); }
  shift() { return this.route.scroller ? [-$(this.route.scroller).scrollLeft, 0] : [0, 0]; }
  recolour(a, b) { this.hair.shade(SHADES[a], SHADES[b], SHADES[b].ground); this.mix = 0; this.wake(); }
  pause(v) { this.paused = v; store.set('mdg-still', v ? '1' : '0'); this.wake(); }
  wake() { if (!this.raf && !this.dead && this.auto && !d.hidden) { this.t0 = 0; this.raf = requestAnimationFrame(t => this.frame(t)); } }
  frame(t) {
    this.raf = 0; if (this.dead) return; const dt = this.t0 ? Math.min(.05, (t - this.t0) / 1000) : .016; const raw = this.t0 ? t - this.t0 : 16;
    const busy = this.step(dt);
    if (busy && !d.hidden) { this.t0 = t; this.raf = requestAnimationFrame(t => this.frame(t)); } else this.t0 = 0;
    // thin the hair a little on machines that struggle, before dropping resolution
    if (raw > 24) { this.slow++; this.good = 0; } else { this.good++; if (this.good > 20) this.slow = 0; }
    if (this.slow > 14) { this.slow = 0; const h = this.hair; if (h.n > h.max * .3) h.n = Math.floor(h.n * (raw > 50 ? .6 : .8)); else if (this.cap > 1) { this.cap = Math.max(1, this.cap - .25); this.measure(); } else if (raw > 70 && !forced) quit(); }
  }
  step(dt) {
    const y = scrollY, dy = y - this.lastY; this.lastY = y; let busy = this.dirty; this.dirty = false;
    if (!this.paused) this.time += dt;
    // weight: the hair lags the scroll, then settles
    this.vsway += (-this.sway * 38 - this.vsway * 6.5 + Math.max(-60, Math.min(60, dy)) * 2.2) * dt; this.sway += this.vsway * dt; if (Math.abs(this.sway) + Math.abs(this.vsway) > .003) busy = true; else this.sway = this.vsway = 0;
    if (this.mix < 1) { this.mix = Math.min(1, this.mix + dt / 1.5); busy = true; }
    // the pointer, as three teeth on springs
    const ms = this.mouse, H = this.hair, sh = this.shift(); const fresh = ms.on && performance.now() - ms.t < 900;
    this.ptr.forEach((p, i) => {
      const k = 150 - i * 45, c = 14 - i * 2; if (ms.on) { p.vx += ((ms.x - p.x) * k - p.vx * c) * dt; p.vy += ((ms.y - p.y) * k - p.vy * c) * dt; p.x += p.vx * dt; p.y += p.vy * dt; }
      const want = fresh ? [.95, .5, .3][i] : 0; p.vs += ((want - p.s) * 60 - p.vs * 7) * dt; p.s += p.vs * dt; if (Math.abs(p.s) + Math.abs(p.vs) > .004) busy = true; else if (!fresh) p.s = p.vs = 0;
      H.ptr.set([p.x, p.y + this.m, p.s, (phone() ? 46 : 74) * (1 + i * .25)], i * 4);
    });
    const O = this.path, C = this.comb; if (fresh || this.combing) {
      let any = false; const py = ms.y + y, px = ms.x; for (let i = 0; i < O.n; i++) { if (fresh && ms.v > 1 && Math.abs(O.y[i] + sh[1] - py) < 90 && Math.abs(O.x[i] + sh[0] - px) < O.w[i] * 1.2 + 30) { const f = 1 - Math.abs(O.y[i] + sh[1] - py) / 90; C[i] = Math.min(1, C[i] + f * dt * 7); } if (C[i] > 0) { C[i] = Math.max(0, C[i] - dt * .42); any = any || C[i] > 0; } }
      this.combing = any; busy = busy || any;
    }
    const seen = this.render(y, sh); if (seen && !this.paused) busy = true; return busy;
  }
  styled(v) { const y = scrollY; if (this.route.comb) { const c = this.combAt(); return smooth(-30, 6, c - (y + v * this.H)) * .25 + .75; } const left = Math.max(0, this.docH - this.H - y), f = 1 - smooth(.56, 1.06, v); return Math.max(f, 1 - smooth(0, this.H * .45, left)); }
  render(y, sh) {
    const H = this.hair, O = this.path, m = this.m; H.time = this.time; H.wind = 1; H.sway = this.sway; H.mix = this.mix;
    const S = windowInto(H.buf, SMAX, O, { x0: -sh[0], y0: y - m - sh[1], w: this.W, h: this.ch, m: 40 }, v => this.styled((v - m) / this.H), this.comb);
    const near = this.placePins(y, sh); if (!S && !near) { if (this.shown) { H.setRods([]); H.draw(0); this.shown = false; } this.canvas.style.transform = `translate3d(0,${y - m}px,0)`; return false; }
    H.draw(S, [sh[0], m - y + sh[1]]); this.canvas.style.transform = `translate3d(0,${y - m}px,0)`; this.shown = true;
    if (!this.ready) { this.ready = true; root.classList.add('live'); } return true;
  }
  /* the comb on the price page: it draws down through the hair as the page scrolls */
  combAt() { const [sel, a, b] = this.route.comb, e = $(sel).getBoundingClientRect(), f = this.capturing ? .3 : smooth(-.1, 1, scrollY / (this.H * .5)); return e.top + scrollY + e.height * (a + (b - a) * f); }
  placePins(y, sh, all) {
    const drop = this.route.comb ? this.combAt() - this.pins.base : 0; if (this.route.comb) all = true;
    let near = false; const out = []; for (const p of this.pins) {
      const v = (p.a[1] + drop + sh[1] - y) / this.H; if (Math.abs(v) > 2.2 && this.route.comb && !this.capturing) continue; if (!all && (v < -.4 || v > 1.4)) continue; near = true; const f = all ? 1 : Math.max(smooth(.98 - p.i * .012, .72 - p.i * .012, v) ** 1, 0), g = all ? 1 : Math.max(f, 1 - smooth(0, this.H * .4, Math.max(0, this.docH - this.H - y)));
      if (g < .01) continue; const up = (1 - g) * 160, k = .25 + .75 * g; const sx = (1 - g) * (p.sx || 0);
      out.push([p.a[0] + sx, p.a[1] + drop - up * .4, p.a[2] + up, p.r0 * k, p.b[0] + sx, p.b[1] + drop - up * .4, p.b[2] + up, p.r1 * k, p.mat, p.flat || 0, p.seed || 0, 0]);
    } this.hair.setRods(out); return near;
  }
  /* for the fallback pictures: draw the hair of one element on its own */
  async capture(sel, scale = 1, from = 0, to = 1) {
    this.auto = false; this.capturing = true; const e = $(sel), q = e.getBoundingClientRect(), r = { left: q.left + q.width * from, top: q.top, width: q.width * (to - from), height: q.height }, y = r.top + scrollY, H = this.hair, pad = 160 /* drawn with its surroundings, then trimmed, so hair and shadow carry on into the next picture */; H.size(Math.round(r.width) + 2 * pad, Math.round(r.height) + 2 * pad, scale); H.time = 2; H.sway = 0; H.ptr.fill(0); H.mix = 1; const sh = this.shift();
    const S = windowInto(H.buf, SMAX, this.path, { x0: r.left - pad - sh[0], y0: y - pad - sh[1], w: r.width + 2 * pad, h: r.height + 2 * pad, m: 60 }, this.route.comb ? v => { const c = this.combAt(); return smooth(-30, 6, c - (y - pad + v)) * .25 + .75; } : null, null); this.placePins(0, sh, true); H.draw(S, [sh[0] - r.left + pad, sh[1] - y + pad]);
    const o = d.createElement('canvas'); o.width = Math.round(Math.round(r.width) * scale); o.height = Math.round(Math.round(r.height) * scale); o.getContext('2d').drawImage(H.c, -Math.round(pad * scale), -Math.round(pad * scale)); const u = o.toDataURL('image/png'); this.capturing = false; return [u, S];
  }
  /* for screenshots: draw exactly one frame for the current scroll position */
  once(t = 2) { this.auto = false; this.time = t; this.lastY = scrollY; this.mix = this.mix || 1; this.render(scrollY, this.shift()); }
}

const pauseBtn = $('[data-pause]'), forced = q.has('gl');
/* back to the still pictures */
const quit = () => { if (!live) return; live.dead = true; live.wrap.remove(); live = null; root.classList.remove('live'); if (pauseBtn) pauseBtn.hidden = true; };
const start = () => {
  if (live || !ROUTES[page] || q.has('still')) return; const save = navigator.connection && navigator.connection.saveData;
  if (!q.has('gl') && (reduced.matches || save)) return;
  try { live = new Live(); } catch (e) { live = null; return; }
  window.strand = live; if (pauseBtn) { pauseBtn.hidden = false; const l = () => { pauseBtn.setAttribute('aria-pressed', String(live.paused)); $('span', pauseBtn).textContent = live.paused ? 'Let the hair move' : 'Hold the hair still'; }; l(); pauseBtn.addEventListener('click', () => { live.pause(!live.paused); l(); }); }
};
setShade(root.dataset.shade || 'copper');
reduced.addEventListener('change', () => { if (reduced.matches) quit(); });
const go = () => requestAnimationFrame(() => setTimeout(start, 30)); if (d.readyState === 'complete') go(); else addEventListener('load', go, { once: true });

pages({ $, $$, page, live: () => live, setShade, reduced });
