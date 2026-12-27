// The live picture. One script, no dependencies: it finds the canvas and the sections by itself and answers on window.__set.
// Whenever anything is missing, slow or lost, html.live goes away and the page's own stills stand in its place.
import { context, texture, crisp, picture } from './gl.js';
import { Films } from './films.js';
import { World } from './world.js';
import { Path, WALK, WIDE, reach, clamp, lerp, smooth } from './path.js';
import { View, GRADE, SUN } from './view.js';
import { Strip } from './strip.js';

const W = window, D = document, root = D.documentElement, q = new URLSearchParams(location.search), here = D.currentScript?.src || location.href;
const site = new URL('..', here).href, base = { site, set: site + 'set/', films: site + 'video/', assets: new URL('../../assets/', site).href, tag: D.currentScript ? new URL(here).search : '' };   // tag: a new edition of this script never meets an old picture from the browser's store
const hush = p => p.catch(() => {}), json = u => fetch(u, { cache: 'no-cache' }).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
const canvas = D.getElementById('set'), els = [...D.querySelectorAll('[data-shot]')], freeze = q.has('shot') ? { shot: q.get('shot'), p: +q.get('p') || 0, h: q.has('h') ? +q.get('h') : 1, t: +(q.get('t') || 0) } : null;
const touch = W.matchMedia('(pointer:coarse)').matches, small = Math.min(screen.width, screen.height) < 700 || (touch && Math.min(W.innerWidth, W.innerHeight) < 700);
const mix3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));

// ------------------------------------------------------------------ what the page may ask before and after the picture exists
let engine = null, want = null, paused = false, covered = false, dead = false;
const safe = (f, or) => (...a) => { try { return f(...a); } catch (e) { fail(e); return or; } };
const api = W.__set = {
  ready: false,
  at: safe((shot, p = 0, h = 1) => { want = { shot, p: clamp(+p || 0), h: clamp(h ?? 1) }; engine?.aim(); }),
  tick: safe(ms => { engine?.tick(ms ?? performance.now()); }),
  cover: safe(b => { b = !!b; if (b !== covered) { covered = b; engine?.covered(b); } }),
  pause: safe(b => { paused = !!b; engine?.dirty(); if (paused) engine?.films.stop(); }),
  draw: safe(() => engine?.draw(true)),
  rect: safe(name => engine?.rect(name) || null, null),
  info: safe(() => engine ? engine.info() : { dead, why: api.why || null }, {}),
};
/** Anything unexpected: back to the stills for good, quietly. */
function fail(e) { api.why = String(e?.stack || e?.message || e).slice(0, 600); dead = true; api.ready = false; root.classList.remove('live'); try { engine?.films.free(); } catch { /* it was broken anyway */ } engine = null; }

// ------------------------------------------------------------------ where each place can be seen from: first and last moment of the walk
const DOOR = .17;                                             // of the first shot: from here on the middle door may open
const SPAN = { fore: [['forecourt', 0], ['court', .10]], court: [['forecourt', DOOR], ['gallery', .06]], gallery: [['forecourt', DOOR], ['arcade', .02]], arcade: [['gallery', 0], ['founder', 1]], objects: [['gallery', 0], ['founder', 1]], water: [['water', 0], ['water', 1]], dusk: [['dusk', 0], ['dusk', 1]] };

class Engine {
  constructor(gl, files) {
    Object.assign(this, { gl, files }); this.aniso = gl.getExtension('EXT_texture_filter_anisotropic'); this.par = gl.getExtension('KHR_parallel_shader_compile'); this.dbg = null;
    this.view = new View(gl, canvas, this); this.films = new Films(gl, base, files.films, small, this.aniso);
    this.world = new World(gl, { base, small, aniso: this.aniso, films: this.films, zones: files.zones, pics: PICS });
    this.strip = D.querySelector('[data-strip]') ? new Strip(gl, this.aniso, D.querySelector('[data-strip]')) : null;
    this.s = null; this.v = 0; this.goal = 0; this.last = 0; this.time = freeze ? freeze.t : 12; this.need = true; this.live = false; this.exp = null; this.write = null; this.px = this.py = this.ex = this.ey = 0; this.held = 0; this.level = 0; this.lag = 16; this.pace = []; this.leaf = []; this.shownAt = 0; this.frames = 0;
    this.measure(); this.view.have(FIRST); this.aim(true);
  }
  // ---------------------------------------------------------------- the page
  measure() {
    const cw = canvas.clientWidth || W.innerWidth, ch = canvas.clientHeight || W.innerHeight, st = els[0]?.querySelector('.stage'), sh = Math.min(ch, st?.offsetHeight || ch) || ch;
    this.cw = cw; this.ch = ch; this.sh = sh; this.aspect = cw / sh; this.below = ch / sh;
    const key = els.map(e => e.offsetHeight).join() + sh; if (key !== this.lay) { this.lay = key; const list = els.map((e, i) => ({ name: e.dataset.shot, len: Math.max(100.5, e.offsetHeight / sh * 100 || 220), cam: e.dataset.cam, joined: i > 0 && els[i - 1].nextElementSibling === e })); if (freeze && !list.some(o => o.name === freeze.shot)) list.push({ name: freeze.shot, len: 220 }); this.path = new Path(this.files.cams, list); this.shaped = 0; }
    if (this.shaped !== this.aspect) { this.shaped = this.aspect; this.lead = null; this.path.shape(this.aspect); this.spans(); this.panels(); this.stripKey = ''; }
    const dpr = Math.min(W.devicePixelRatio || 1, small || touch ? 1.5 : 1.75), k = dpr * [1, .84, .7, .58][this.level], big = Math.sqrt(Math.min(1, 5.4e6 / (cw * ch * k * k)));   // very large windows: soft enough at five million points
    this.ratio = +(q.get('dpr') || k * big); this.view.resize(Math.max(2, Math.round(cw * this.ratio)), Math.max(2, Math.round(ch * this.ratio)), { samples: this.level > 2 ? 2 : 4, mirror: [.6, .5, .4, .33][this.level] });
  }
  spans() {
    const P = this.path, order = [...WALK, 'water', 'dusk']; this.span = {};
    for (const [z, [[a, pa], [b, pb]]] of Object.entries(SPAN)) {
      const i = order.indexOf(a), j = order.indexOf(b), on = P.shots.filter(o => { const n = order.indexOf(o.base); return n >= i && n <= j; }); if (!on.length) continue;
      const f = on[0], l = on[on.length - 1], pos = (o, p) => o.s + clamp((p - o.from) / o.span) * o.L, m = P.shots[f.i - 1], n = P.shots[l.i + 1];      // where the walk itself goes on, the two places share the whole way; where the picture changes, each has its half
      this.span[z] = [f.base === a && pa > 0 ? pos(f, pa) : f.s - (m ? m.run === f.run ? 1 : .5 : 0) - .001, l.base === b && pb < 1 ? pos(l, pb) : l.s + l.L + (n && n.run !== l.run ? .5 : 0) + .001];
    }
  }
  aim(first) {
    const w = freeze || want || (els[0] ? { shot: els[0].dataset.shot, p: 0 } : null); if (!w) return; const o = this.path.find(w.shot); if (!o) return; const at = this.cam?.q;
    this.goal = this.path.s(o, w.p, w.h ?? 1);
    // a cut happens where nobody sees it: behind solid ground, or when the last place has already left the window
    if (first || this.s === null || covered || this.cut || Math.abs(this.goal - this.s) > 2.6 || (at && at !== o && at.run !== o.run && !this.inView(at))) this.jump(); this.cut = false;
  }
  box(q) { return els[q.i]?.getBoundingClientRect(); }
  inView(q) { const r = this.box(q); return !!r && r.bottom > 4 && r.top < this.sh - 4; }
  jump() { if (this.s === this.goal) return; this.part(); this.s = this.goal; this.v = 0; this.exp = null; this.write = null; this.need = true; }
  covered(b) { if (b) this.films.stop(); else { this.cut = true; this.jump(); this.last = 0; if (this.live && !this.whole()) this.show(false); } this.need = true; }
  dirty() { this.need = true; }

  // ---------------------------------------------------------------- loading
  /** Places needed for a true picture at this moment of the walk. */
  musts(s) { return Object.keys(this.span).filter(z => s >= this.span[z][0] && s <= this.span[z][1]); }
  feed(now) {
    const w = this.world, must = this.musts(this.goal), here = this.musts(this.s); for (const z of [...here, ...must]) this.load(z, now);
    if (this.live) this.view.have(INSIDE); if (!this.live || !(this.moved || now - this.shownAt > 2500)) return; this.view.have(REST);
    // one stop ahead, and on small machines the places left behind are let go
    const ahead = this.musts(this.goal + 1.15), soon = this.musts(this.goal + 2.2); if (this.moved || !small) for (const z of this.moved ? [...ahead, ...soon] : ahead.concat(this.goal < .3 ? ['court'].filter(z => this.span[z]) : [])) { if (Object.values([...w.zones.values()]).some(o => o.state === 'loading')) break; this.load(z, now); }
    const far = small ? 1.4 : 3.2; for (const [n, z] of w.zones) if (z.state !== 'loading' && !here.includes(n) && !must.includes(n) && !ahead.includes(n) && !soon.includes(n) && this.span[n] && Math.min(Math.abs(this.s - this.span[n][0]), Math.abs(this.s - this.span[n][1])) > far) w.free(n);
  }
  load(z, now) { const o = this.world.zones.get(z); if (o?.state === 'failed') { if (now - o.when > 20000 && !this.gaveUp?.[z]) { (this.gaveUp ||= {})[z] = 1; this.world.zones.delete(z); } else return; } if (!this.world.zones.has(z)) hush(this.world.load(z).wait.then(() => { this.need = true; })); }
  /** Leaves between sun and wall: the painted mask when it is there. */
  async shade() { for (const n of ['leaves', 'leaves2']) if (this.files.shade?.includes(n)) { const b = await picture(`${base.set}${n}.webp${base.tag}`), gl = this.gl; if (gl.isContextLost()) return; const t = texture(gl, { mips: true }); crisp(gl, this.aniso, 4); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); this.leaf.push(t); this.need = true; } }

  // ---------------------------------------------------------------- one step of the clock
  tick(ms) {
    if (dead || this.lost) return; const now = performance.now();
    // at rest a fast screen (120 a second and more) gets every second picture only: nobody sees the difference, the battery does
    if (this.live && !freeze && !this.need && !this.lead && this.s === this.goal && ms - this.last < 9.5) return;
    if (canvas.clientWidth !== this.cw || canvas.clientHeight !== this.ch) this.resize();
    if (covered || D.hidden) { this.last = 0; if (covered && !D.hidden) { this.s = this.goal; this.moved = true; this.feed(now); this.world.serve(2); } return; }
    const gap = this.last ? ms - this.last : 16; this.last = ms; const dt = clamp(gap / 1000, 0, .05); if (!freeze) this.measureTouch();
    if (!freeze) this.move(dt); if (!paused && !freeze && this.live) this.time += dt;      // the clock starts at the moment the stills were taken and runs once the picture is alive: leaves, clouds and waves match as well
    // one heavy piece of work per frame of the page: the new frame of one film, or one map of the next place (a page that hardly moves at all, not just once but all the time, takes whatever is there)
    this.lag += (Math.min(gap, 600) - this.lag) * .2; const calm = this.world.calm = this.live && !freeze, all = !calm || this.lag > 200, due = this.films.due(), map = this.world.serve(all ? 12 : 1, !all && due.length);
    this.feed(now); const ok = this.whole(); if (ok && !this.live && !freeze) this.meet(now); this.drive(dt);
    if (ok && this.world.zones.size) {
      this.watch(); const fresh = this.films.send(all ? due : map ? [] : due.slice(0, 1), now); this.pick();
      if (!freeze || this.need || fresh) if (!paused || this.need || fresh || Math.abs(this.goal - this.s) > 1e-4 || this.live !== true) { this.draw(); if (!this.live) this.show(true); }
    } else if (this.live && !this.waiting(now)) this.show(false);
    if (this.live && !freeze) this.quality(gap);
  }
  measureTouch() { const e = 1 - Math.exp(-.05); this.ex += (this.px - this.ex) * e; this.ey += (this.py - this.ey) * e; }
  /** The first live frame lies exactly on the still the page shows. Which one that is and how the page crops it is read from the page itself. When the still has faded, the camera goes
   *  to its own place by itself, softly; only over a long way (deep in the gallery) the picture simply changes. */
  meet(now) {
    this.part(); const w = want, o = w && this.path.find(w.shot), img = o && els[o.i]?.querySelector('.still.on img'), n = img?.naturalWidth && /([a-z]+)(?:-(\d))?-(?:wide|tall)\./.exec(img.currentSrc), p = n ? STILL[n[1]]?.[(n[2] || 1) - 1] : undefined; if (p === undefined || paused || w.h < 1) return;
    const shape = img.naturalWidth / img.naturalHeight, one = new Path(this.files.cams, STILLWALK.map(([name, len, joined]) => ({ name, len, joined }))); one.shape(shape); const own = this.path.at(this.s), its = this.path.at(this.path.s(o, p));
    const l = { img, shape, own, at: now, from: one.at(one.s(one.find(o.base), p)), d: {}, k: 1, away: 1 }; if (Math.hypot(its.x - own.x, its.y - own.y, its.z - own.z) < 3 && this.meets(l)) this.lead = l;
  }
  /** The camera of that still in this window: a picture drawn larger is a longer lens, a picture drawn beside the middle a shifted one. */
  meets(l) {
    const { img, from, own, d } = l, r = img.getBoundingClientRect(), w0 = img.naturalWidth, h0 = img.naturalHeight; if (!r.height) return false; const m = Math.max(r.width / w0, r.height / h0), room = [r.width - w0 * m, r.height - h0 * m], z = r.width / img.offsetWidth, [px, py] = getComputedStyle(img).objectPosition.split(' ').map((v, i) => v.endsWith('%') ? parseFloat(v) / 100 * room[i] : parseFloat(v) * z), k = l.k = h0 * m / this.sh;
    for (const n of LENS) d[n] = from[n] - own[n]; d.f = from.f * k - own.f; d.sx = from.sx * k - (r.left + px + w0 * m / 2 - this.cw / 2) / this.sh - own.sx; d.sy = from.sy * k + (r.top + py + h0 * m / 2 - this.sh / 2) / this.sh - own.sy; return true;
  }
  /** One step of the way from there to here. While the still fades it is followed to the pixel: its own opening may still be running. */
  leave() { const l = this.lead, t = performance.now() - l.at; if (t < 700) this.meets(l); l.away = 1 - smooth(700, 3400, t); if (l.away > 0) this.panels(l); else this.part(); }
  part() { if (this.lead) { this.lead = null; this.panels(); } }
  led(c) { const l = this.lead; if (l) for (const k of LENS) c[k] += l.d[k] * l.away; return c; }
  /** The panels that carry words end a hand's breadth inside the window, or, as long as it is on its way, where they ended in the still. */
  panels(l) { const see = a => (shot, z) => reach(this.files.cams, shot, 0, a, -z), own = see(this.aspect), its = l && see(l.shape); this.world.fit(l ? (shot, z) => { const a = own(shot, z), b = its(shot, z); return a.map((v, i) => lerp(v, b[i], l.away)); } : own); }
  /** Weight: the camera is pulled by a soft spring and never overshoots. It does not walk into a place that is not there yet. */
  move(dt) {
    let goal = this.goal; const wait = this.barrier(); if (wait !== null) goal = Math.min(goal, wait); this.stuck = goal !== this.goal; const T = .27, o = 2 / T, x = o * dt, e = 1 / (1 + x + .48 * x * x + .235 * x * x * x), d = this.s - goal, t = (this.v + o * d) * dt; this.v = (this.v - o * t) * e; let n = goal + (d + t) * e;
    if ((goal > this.s) === (n > goal) || (Math.abs(n - goal) < 4e-4 && Math.abs(this.v) < .01)) { n = goal; this.v = 0; } if (Math.abs(n - this.s) > 1e-5) this.moved = this.moved || Math.abs(this.goal) > .02; this.s = n;
  }
  barrier() { let b = null; for (const [z, [a]] of Object.entries(this.span)) if (a > this.s && a <= this.goal && !this.ready(z)) b = b === null ? a - .002 : Math.min(b, a - .002); return b; }
  /** A place can be drawn: its files are there, and the programs for its walls and floors. */
  ready(z) { return this.world.ready(z) && (z === 'fore' || this.view.have(INSIDE)); }
  waiting(now) { if (!this.holes) { this.holes = now; } return now - this.holes < 120; }
  /** Is everything there that this picture needs? */
  whole() {
    if (!this.view.have(FIRST)) return false; if (!this.view.noise) this.view.craft(small);
    if ((this.stuck && this.goal - this.s > .35 && (this.held ||= performance.now()) && performance.now() - this.held > 1400)) { this.jump(); this.held = 0; return false; } if (!this.stuck) this.held = 0;
    const z = this.musts(this.s); if (!z.every(n => this.ready(n)) || !this.view.have(z.includes('water') || z.includes('dusk') ? ['water', 'script', 'lamp'] : [])) return false;
    if (freeze && this.files.shade?.length && !this.leaf.length) return false; this.holes = 0; return true;
  }
  show(b) { if (this.live === b) return; this.live = b; api.ready = b; root.classList.toggle('live', b); if (b) this.shownAt ||= performance.now(); }

  // ---------------------------------------------------------------- the state of the picture at this moment
  drive(dt) {
    if (this.lead) this.leave(); const away = this.lead?.away || 0, c = this.cam = this.led(this.path.at(this.s)), S = this.S || (this.S = { zones: [], flares: [], skyArr: new Float32Array(20), dip: [0, 0, 0, 0], leaf: null, white: this.world.white, black: this.world.black }), t = this.time, n = c.q.base, y = c.y;
    // breath, and a few centimetres for the hand
    const br = freeze || paused ? 0 : 1 - away, near = n === 'gallery' ? .6 : 1; S.cam = { x: c.x + br * near * (.012 * Math.sin(t * .43) + .006 * Math.sin(t * .97 + 1)) + this.ex * .045 * near, y: c.y + br * .008 * Math.sin(t * .31 + 2), z: c.z + br * (.009 * Math.sin(t * .57 + .6)) - this.ey * .022, f: c.f, sx: c.sx, sy: c.sy };
    // a hand moves the eye, not the subject: the picture plane goes back by the same amount for things about nine metres away
    const back = n === 'gallery' ? 6 : 10; S.cam.sx -= (S.cam.x - c.x) / back * c.f / 2; S.cam.sy -= (S.cam.z - c.z) / back * c.f / 2;
    S.aspect = this.aspect; S.below = this.below; S.time = t; S.now = performance.now(); S.seed = freeze ? .37 : paused ? .5 : (Math.floor(t * 24) * .6180339) % 1;
    // exposure: the eye opens a little in the corridor, and on the way out the morning is a touch too bright for a moment
    const G = n === 'water' ? GRADE.water : n === 'dusk' ? GRADE.dusk : GRADE.day, inside = WALK.includes(n) ? smooth(12.8, 17.5, y) * (1 - smooth(35.5, 40.2, y)) : 0, aimE = lerp(G.exp, GRADE.gallery.exp, inside); this.exp = this.exp === null || freeze ? aimE : this.exp + (aimE - this.exp) * (1 - Math.exp(-dt / (aimE < this.exp ? .5 : .75)));
    const glare = clamp((this.exp - aimE) / (GRADE.gallery.exp - G.exp)), E = this.E ||= {}; S.exp = this.exp * (1 + .10 * glare); S.out = lerp(1, .88, inside); E.amb = G.amb; E.sun = G.sun; E.cloud = G.cloud; E.haze = G.sky[0].slice(0, 3); E.vig = lerp(G.vig, GRADE.gallery.vig, inside); E.bloom = lerp(G.bloom, GRADE.gallery.bloom, inside) * (1 - .55 * glare); S.grade = E; G.sky.forEach((v, i) => S.skyArr.set(v, i * 4));
    if (n === 'dusk') { const k = clamp(.28 + .87 * lerp(1, this.lead?.k || 1, away) / c.f, .5, 1); for (let i = 1; i < 4; i++) S.skyArr[i * 4 + 3] *= k; }                // the longer the lens, the closer together: every window shows the whole evening, from apricot to blue
    // the middle door
    const fore = this.path.find('forecourt'), pf = n === 'forecourt' ? c.p : WALK.indexOf(n) > 0 ? 1 : 0; S.door = fore ? smooth(DOOR, .60, pf) : 1; S.swing = 2.62; S.spill = .9; S.sway = i => paused || freeze ? 0 : .0042 * Math.sin(t * (.71 + i * .13) + i * 2.1) * (i === 1 ? 1 - S.door : 1);
    S.leaf = this.leaf.length ? { tex: this.leaf[0], tex2: this.leaf[1] || this.leaf[0], k: 1, ...this.boughs() } : null;
    S.zones = this.musts(this.s).map(z => this.world.get(z)).filter(z => z?.state === 'ready');
    // light of the pictures
    S.look = LOOK; S.shine = p => this.shine(p, S); S.drift = p => p.crop;
    // evening
    S.lamp = 1; if (n === 'dusk') {                                                       // the writing is drawn once, when enough of the place can be seen
      if (this.write === null) this.write = freeze || !c.q.i || c.p > .6 ? 1.1 : 0; if (paused || c.p > .8) this.write = 1.1;
      else if (this.write < 1.1 && (this.write > 0 || (this.box(c.q)?.top ?? 0) < this.sh * .45)) this.write = Math.min(1.1, this.write + dt / 2.6); S.write = this.write; S.lamp = smooth(.05, 1.05, this.write);
    }
    S.gloss = this.level > 2 || q.has('matt') ? 0 : 1; S.lean = small || this.level > 0; S.level = 0; S.pool = G.pool || GRADE.water.pool;
    S.dip[0] = .985; S.dip[1] = .965; S.dip[2] = .95; S.dip[3] = c.dip || .17 * glare;              // dazzled for a moment: a thin veil of light over everything
    S.flares.length = 0; this.flash(S); S.strip = this.satin(S);
  }
  boughs() { return this.aspect >= WIDE ? BOUGH.wide : BOUGH.tall; }
  shine(p, S) {
    const o = this.lamp ||= { glow: 0, air: 0, sun: 0, dim: 1 }, z = p.zone.name; o.dim = 1;
    if (z === 'gallery') { o.glow = 1.06; o.air = o.sun = 0; } else { o.glow = .60; o.air = .27; o.sun = .42; }      // the prints of the corridor hang in even light, the arches stand in the sun
    return o;
  }
  /** Once, as the camera passes, the compact's mirror throws the sun back. */
  flash(S) { const z = this.world.get('objects'); if (z?.state !== 'ready' || !S.zones.includes(z)) return; const m = z.parts.find(p => p.mirror); if (!m) return; const x = m.centre[0], k = Math.exp(-(((S.cam.x - x - .9) / .42) ** 2)); if (k > .01) S.flares.push({ at: [x - .20, m.centre[1] + .24, m.centre[2] + .06], size: .17, c: [1, .90, .76], k: k * 1.7 }); }
  satin(S) {
    const st = this.strip; if (!st || q.has('bare') || S.zones[0]?.name !== 'fore' || this.cam.q.base !== 'forecourt' || this.cam.p > .5) return null;
    const drop = Math.round(this.ch - this.sh + st.el.offsetHeight * .14), key = [this.cw, this.sh, drop, this.fonts].join(); if (!this.fonts) return null;
    if (key !== this.stripKey) { this.stripKey = key; if (!st.draw(drop, 2)) return null; }
    if (!st.tex) return null; const a = this.path.shots.find(o => o.base === 'forecourt'), k = this.led(this.path.at(a.s)), dist = 4.2, m = 2 * dist / k.f / this.sh, h = st.el.offsetHeight + drop, r = st.el.getBoundingClientRect(), stage = st.el.closest('.stage')?.getBoundingClientRect() || { top: 0 }, top = r.top - stage.top, wide = this.cw * 1.5;
    // the first live words lie exactly on the page's own, which fade away over them; only then the band begins to travel
    if (this.slide === undefined || (this.live && !this.took)) { this.took = this.live; this.slide = (-(wide - this.cw) / 2 - st.x0 - st.moved()) / st.period; }
    const o = this.band ||= { band: [0, 0, 0, 0], at: [0, 0, 0] }; if (!paused && !freeze) this.slide += 55 * (S.time - (this.slid || S.time)) * smooth(700, 2600, S.now - this.shownAt) / st.period; this.slid = S.time;
    const cx = k.x + 2 * k.sx * dist / k.f, cy = k.z + 2 * k.sy * dist / k.f, mid = top + h / 2; o.band[0] = wide * m; o.band[1] = h * m; o.band[2] = 1; o.band[3] = 1; o.at[0] = cx; o.at[1] = cy + (.5 - mid / this.sh) * 2 * dist / k.f; o.at[2] = -(k.y + dist); o.tex = st.tex; o.ink = st.ink; o.words = q.has('blank') ? 0 : clamp(2.1 / this.ratio, 1, 2.6);      // fine strokes get thin and pale on a coarse picture: there they are drawn fuller
    o.k = wide / st.period; o.slide = this.slide; return o;
  }

  // ---------------------------------------------------------------- films: what is in the picture plays, what comes next is fetched
  watch() {
    const V = this.view, S = this.S, C = V.camera(S.cam, S.aspect, S.below), seen = new Map(); V.C = C;
    for (const z of S.zones) for (const p of z.parts) if (p.src?.film && p.w) { const b = V.box(p, S, this.cw, this.ch); if (!b?.on || (z.name === 'arcade' && this.s < this.span.arcade[0] + .8 && b.w < this.cw * .06)) continue; const a = Math.max(0, Math.min(b.x + b.w, this.cw) - Math.max(b.x, 0)) * Math.max(0, Math.min(b.y + b.h, this.sh) - Math.max(b.y, 0)); if (a > this.cw * this.sh * .0025) seen.set(p.src.film.name, (seen.get(p.src.film.name) || 0) + a); }
    this.playing = [...seen].sort((a, b) => b[1] - a[1]).slice(0, 2).map(e => e[0]);
  }
  pick() {
    if (freeze && !q.has('films')) return; if (!this.live && !freeze) return; const next = [], c = this.cam, n = c.q.base;
    if (n === 'court' || (n === 'forecourt' && c.p > .5)) next.push('corridor'); if (n === 'gallery' && c.p > .45) next.push('bridal'); if (n === 'arcade') { const i = Math.floor(clamp(c.p + .1) * 5); next.push(['bridal', 'formals', 'editorial', 'hair', 'photography'][Math.min(4, i)]); if (c.p > .86) next.push('marike'); }
    this.films.want(paused ? [] : this.playing || [], next.filter(f => this.films.all.has(f)), this.playing || []);
  }

  // ---------------------------------------------------------------- drawing
  draw() { if (!this.S || this.lost) return; this.need = false; if (!this.S.zones.length) return; this.view.frame(this.S); this.frames++; if (this.gl.isContextLost()) this.lost = true; }
  resize() { this.measure(); this.aim(); if (freeze) this.jump(); if (this.live || freeze) { this.drive(0); if (this.whole()) this.draw(); } this.need = true; }
  /** Only ever downwards, one step at a time, and only when it really helps. */
  quality(gap) {
    if (gap > 250 || gap <= 0 || this.level > 2 || this.fixed) { this.pace.length = 0; return; } this.pace.push(gap); if (this.pace.length < 70) return; const a = [...this.pace].sort((x, y) => x - y), m = a[35]; this.pace.length = 0;
    if (this.before && m > this.before * .93) { this.fixed = true; this.level = Math.max(0, this.level - 1); this.before = 0; this.resize(); return; } if (m > 21.5) { this.before = m; this.level++; this.resize(); } else this.before = 0;
  }
  rect(name) { const k = name.replace(/__.*$/, ''); for (const z of this.S?.zones || []) for (const p of z.parts) if (p.w && p.key === k) return this.live ? this.view.box(p, this.S, this.cw, this.ch) : null; return null; }
  info() { const f = {}; for (const [n, z] of this.world.zones) f[n] = z.state + (z.why ? ': ' + z.why : ''); return { live: this.live, s: this.s, goal: this.goal, shot: this.cam?.q.name, p: this.cam?.p, h: this.cam?.h, cam: this.S?.cam, dip: this.cam?.dip, write: this.write, exp: this.exp, zones: f, need: this.s === null ? [] : this.musts(this.s), films: [...this.films.all.values()].filter(f => f.state !== 'none').map(f => `${f.name}:${f.state}${f.live ? '*' : ''}`), playing: this.playing, level: this.level, ratio: this.ratio, size: [this.view.w, this.view.h], aspect: this.aspect, frames: this.frames, calls: this.view.calls, stuck: !!this.stuck, small, paused, covered, pictures: this.world.pictures.size, time: this.time, leaf: this.leaf.length }; }
}
const INSIDE = ['wall', 'floor'], REST = ['flare', 'water', 'lamp', 'script'], LENS = ['x', 'y', 'z', 'f', 'sx', 'sy'];
/** Where each shot's stills were photographed, and the walk they were photographed on (name, length, joined to the one before): the same numbers as in the tool that takes them. */
const STILLWALK = [['forecourt', 220], ['court', 200, 1], ['gallery', 260, 1], ['arcade', 520, 1], ['founder', 160], ['water', 420, 1], ['dusk', 160]];
const STILL = { forecourt: [0], court: [.12], gallery: [.05], arcade: [.1, .3, .5, .7, .9], founder: [.4], water: [.125, .375, .625, .875], dusk: [.1] };
const FIRST = ['noise', 'skin', 'lines', 'fore', 'steps', 'picture', 'object', 'fine', 'sky', 'sheen', 'pick', 'down', 'up', 'final', 'strip'];
const LOOK = { sun: [1.0, .90, .80], air: [1, 1, 1] };
const BOUGH = { wide: { a: [-4.5, .5, 6.6, .10], b: [-3.2, 1.2, 5.0, -.5], c: [-3.2, -4.6, .72] }, tall: { a: [-1.6, 3.0, 6.0, .10], b: [-3.6, 1.6, 5.6, -.5], c: [40, 41, 1] } };
const PICS = {}; for (let i = 1; i <= 14; i++) PICS['print-' + String(i).padStart(2, '0')] = `img/pic/print-${String(i).padStart(2, '0')}.webp`; for (let i = 1; i <= 4; i++) PICS['portrait-' + i] = `img/pic/portrait-${i}.webp`; PICS.small = true;

// ------------------------------------------------------------------ start
async function start() {
  if (q.has('still') || !canvas || !(els.length || freeze) || (!freeze && root.classList.contains('calm'))) return;
  const shade = q.has('noleaf') ? [] : ['leaves', 'leaves2'], [cams, zones, films, kit] = await Promise.all([json(base.set + 'cams.json'), json(base.set + 'zones.json'), json(base.films + 'films.json').catch(() => ({})), json(base.set + 'objects.json').catch(() => null)]);
  if (kit) zones.objects = kit;
  for (const k of Object.keys(films)) if (!films[k]?.nodes?.length) delete films[k];
  const files = { cams, zones, films, shade };
  const gl = context(canvas, q.get('gl') === '1'); if (!gl) { api.why = 'no graphics'; return; }
  const born = () => { engine = new Engine(gl, files); if (api.debug) api.debug(engine); hush(engine.shade()); hush((D.fonts?.ready || Promise.resolve()).then(() => { if (engine) { engine.fonts = 1; engine.need = true; } })); };
  let losses = 0;
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); if (engine) { engine.lost = true; engine.show(false); engine.films.free(); } engine = null; api.ready = false; losses++; });
  canvas.addEventListener('webglcontextrestored', () => { if (losses < 4 && !dead) safe(born)(); });
  born();
  W.addEventListener('resize', () => safe(() => engine?.resize())()); D.addEventListener('visibilitychange', () => { if (D.hidden) engine?.films.stop(); else engine?.dirty(); });
  if (!touch) W.addEventListener('pointermove', e => { if (engine && e.pointerType === 'mouse') { engine.px = e.clientX / W.innerWidth * 2 - 1; engine.py = e.clientY / W.innerHeight * 2 - 1; } }, { passive: true });
  for (const n of ['pointerdown', 'touchend', 'keydown']) W.addEventListener(n, () => engine?.films.nudge(), { passive: true });
}
start().catch(fail);
