/* First Light: the page side. Scrolling moves the hour; the hour sets the sky, the ink and the shadows. */
import { hour, wall as wallAt, hex, lum, clamp, smooth, sunAt, RISE, SET } from "./palette.js";
import { Light, HORIZON } from "./sky.js";
const d = document, root = d.documentElement, $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const live = root.classList.contains("live");

/* ---------------------------------------------------------------- menu, header */
(() => {
  const head = $(".head"), btn = $(".menu-btn"), nav = $(".nav"), rest = $$("main, footer, .sun-dial, .head .logo, .head .ask"); if (!btn) return;
  const set = o => { root.classList.toggle("nav-open", o); btn.setAttribute("aria-expanded", o); btn.firstChild.textContent = o ? "Close" : "Menu"; rest.forEach(e => e.inert = o); if (o) $("a", nav).focus({ preventScroll: true }); };
  btn.addEventListener("click", () => set(!root.classList.contains("nav-open")));
  d.addEventListener("keydown", e => { if (e.key === "Escape" && root.classList.contains("nav-open")) { set(false); btn.focus(); } });
  matchMedia("(min-width: 900px)").addEventListener("change", () => set(false));
  let last = scrollY; addEventListener("scroll", () => { const y = scrollY; if (Math.abs(y - last) < 6) return; head.classList.toggle("back", y < last && y > innerHeight * .8); if (y > last || y < 90) head.classList.remove("back"); last = y; }, { passive: true });
  head.addEventListener("focusin", () => { if (scrollY > innerHeight * .8) head.classList.add("back"); });
})();

/* ---------------------------------------------------------------- photo viewer */
(() => {
  const box = $("dialog.viewer"), links = $$("a[data-full]"); if (!box || !links.length) return;
  const img = $("img", box), cap = $(".v-cap", box), num = $(".v-num", box); let set = [], at = 0, from = null, x0 = null;
  const show = i => { at = (i + set.length) % set.length; const a = set[at], im = $("img", a); img.classList.add("wait"); img.width = a.dataset.w; img.height = a.dataset.h; img.alt = im.alt; img.src = a.href; cap.textContent = im.alt; num.textContent = `${at + 1} of ${set.length}`; const n = new Image(); n.src = set[(at + 1) % set.length].href; };
  img.addEventListener("load", () => img.classList.remove("wait"));
  links.forEach(a => a.addEventListener("click", e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); set = links.filter(l => !l.closest("[hidden]")); from = a; show(set.indexOf(a)); box.showModal(); }));
  $(".v-prev", box).addEventListener("click", () => show(at - 1)); $(".v-next", box).addEventListener("click", () => show(at + 1)); $(".v-close", box).addEventListener("click", () => box.close());
  box.addEventListener("click", e => { if (e.target === box) box.close(); });
  box.addEventListener("keydown", e => { const k = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (k) { e.preventDefault(); show(at + k); } });
  box.addEventListener("pointerdown", e => { x0 = e.clientX; }); box.addEventListener("pointerup", e => { if (x0 !== null && Math.abs(e.clientX - x0) > 45) show(at + (e.clientX < x0 ? 1 : -1)); x0 = null; });
  box.addEventListener("close", () => { const a = set[at] || from; a && a.focus(); });
})();

/* ---------------------------------------------------------------- portfolio filter */
(() => {
  const bar = $(".filter"); if (!bar) return; const items = $$("[data-cat]"), out = $(".filter-count");
  const go = (cat, push) => { let n = 0; items.forEach(i => { const on = cat === "all" || i.dataset.cat === cat; i.hidden = !on; n += on; }); $$("a", bar).forEach(a => a.setAttribute("aria-current", a.dataset.show === cat ? "true" : "false")); out.textContent = `${n} photographs`; if (push) history.replaceState(null, "", cat === "all" ? location.pathname : "#" + cat); dispatchEvent(new Event("resize")); };
  bar.addEventListener("click", e => { const a = e.target.closest("a"); if (!a) return; e.preventDefault(); go(a.dataset.show, true); });
  const h = () => { const k = location.hash.slice(1); if ($(`a[data-show="${k}"]`, bar)) { go(k); $("#wall").scrollIntoView(); } }; addEventListener("hashchange", h); h();
})();

/* ---------------------------------------------------------------- turn the phone, or resize the window, and stay at the same place on the page */
(() => {
  const EYE = .42; let hold = null, wide = innerWidth, idle = 0, own = false;
  const pinned = e => { for (; e && e !== d.body; e = e.parentElement) if (getComputedStyle(e).position === "fixed") return true; return false; };
  // remember the words or the photograph nearest to eye level; between two sections with nothing to hold on to, remember how far through the section we are
  const mark = () => { hold = null; if (scrollY < 8) return; const y = innerHeight * EYE; let near = innerHeight * .3; $$("main :is(h1, h2, h3, p, li, dt, dd, img, label, blockquote), footer a").forEach(e => { const r = e.getBoundingClientRect(), q = Math.abs(clamp(y, r.top, r.bottom) - y); if (r.height && q < near && !pinned(e)) { near = q; hold = [e, clamp((y - r.top) / r.height), clamp(y, r.top, r.bottom) - y]; } });
    if (!hold) { const e = d.elementFromPoint(innerWidth / 2, y), s = e && e.closest("section, footer"); if (s) { const r = s.getBoundingClientRect(); hold = [s, (y - r.top) / Math.max(1, r.height), 0]; } } };
  addEventListener("scroll", () => { if (own) { own = false; return; } clearTimeout(idle); idle = setTimeout(mark, 140); }, { passive: true }); setTimeout(mark, 600);   // our own correction is not a new place: turning back returns to the same words
  addEventListener("resize", () => { if (innerWidth === wide) return; wide = innerWidth; if (!hold || !hold[0].isConnected) return; clearTimeout(idle); own = true; const r = hold[0].getBoundingClientRect(); scrollTo({ top: scrollY + r.top + hold[1] * r.height - hold[2] * .5 - innerHeight * EYE, behavior: "instant" }); });
})();

if (live) start();

function start() {
  const canvas = d.createElement("canvas"); canvas.className = "sky"; canvas.setAttribute("aria-hidden", "true"); d.body.prepend(canvas);
  const phone = Math.min(screen.width, innerWidth) < 760, small = phone || innerWidth < 1100;
  let sky; try { sky = new Light(canvas, { small }); } catch (e) { canvas.remove(); root.classList.remove("live", "from"); if (window.__debug) console.warn(e); return; }
  const cap = phone ? 1.5 : 1.75;
  let W = 0, H = 0, way = [], inks = [], casts = [], stands = [], notes = [], foot = null, docH = 0;
  const S = { t: 5, tilt: 0, veil: 0, wall: 0, pan: 0, petals: 0, lift: 0 }, KEYS = ["t", "tilt", "wall", "veil", "pan", "petals"];

  // what the page looked like before the light took over, in case the light has to be switched off again
  const inkWas = $$("[data-ink]").map(e => [e, e.classList.contains("lt")]), opening = $(".still:not(.later)");
  let shown = false; const show = () => { if (!shown) { shown = true; canvas.classList.add("on"); } };

  let quiet = false, calm = false, last = 0, seen = "", ready = false, paused = false, running = false, raf = 0, slow = 0, frames = 0, tick = 0, intro = null;
  let dirty = true; const next = () => { if (!raf && ready) raf = requestAnimationFrame(frame); };

  /* ---- measure once, then never touch layout while scrolling */
  function measure() {
    W = root.clientWidth; H = innerHeight; const sy = scrollY, top = e => e.getBoundingClientRect().top + sy;
    docH = root.scrollHeight; way = [];
    $$("[data-day]").forEach(s => { const a = top(s), b = a + s.offsetHeight; JSON.parse(s.dataset.day).forEach(([p, ...v]) => { const y = typeof p === "string" ? b + parseFloat(p.slice(1)) * H : a + p * H; way.push([y, ...KEYS.map((_, i) => v[i] || 0)]); }); });
    way.sort((a, b) => a[0] - b[0]);
    inks = $$("[data-ink]").map(e => { const r = e.getBoundingClientRect(), f = e.dataset.ink === "fixed"; return { e, y: f ? r.top : r.top + sy, h: r.height, f, on: e.classList.contains("lt") ? 1 : 0 }; });
    casts = $$(".cast, .sh").map(e => { const p = e.parentElement; return { e: p, y: top(p), h: p.offsetHeight, k: "" }; });
    stands = $$(".standing").map(e => { e.style.transform = "none"; const s = e.closest("section"); const im = $("img", e); return { e, im, a: top(s), r: [e.offsetLeft, e.offsetTop, e.offsetWidth, e.offsetHeight], from: +(e.dataset.from || -1) }; });
    notes = $$("[data-note]").map(e => { const s = e.closest("section"), [a, b] = JSON.parse(e.dataset.note); return { e, a: top(s) + a * H, b: top(s) + b * H, k: -1 }; });
    foot = $(".foot"); const fh = foot.offsetHeight; foot = { h: fh };
    sky.resize(W, H, Math.min(devicePixelRatio || 1, cap));
  }
  const target = (y, o) => { let i = 0; while (i < way.length - 2 && way[i + 1][0] <= y) i++; const a = way[i], b = way[i + 1] || a, f = b[0] > a[0] ? clamp((y - a[0]) / (b[0] - a[0])) : 0, s = f * f * (3 - 2 * f); KEYS.forEach((k, j) => { o[k] = a[j + 1] + (b[j + 1] - a[j + 1]) * (j ? s : f); }); return o; };

  /* ---- the hour the visitor chooses themselves (contact page) */
  const dial = $("[data-dial]"); let chosen = dial ? +dial.dataset.dial : null, held = false;
  const arc = t => { const k = (t - RISE) / (SET - RISE), x = W < 760 ? .5 - .40 * Math.sin((k - .5) * 1.9) / Math.sin(.95) : .54 - .33 * Math.sin((k - .5) * 1.9) / Math.sin(.95); return [clamp(x, .06, .94) * W, (HORIZON - (W < 760 ? .40 : .50) * Math.sin(Math.PI * clamp(k, -.24, 1.24)) * (k < 0 || k > 1 ? .42 : 1)) * H]; };
  const words = t => t < 4.8 ? "Before dawn" : t < 5.75 ? "First light" : t < 6.6 ? "Sunrise" : t < 8.5 ? "Early morning" : t < 11 ? "Morning" : t < 13.2 ? "Noon" : t < 16 ? "Afternoon" : t < 17.7 ? "Golden hour" : t < 18.2 ? "Sunset" : t < 19 ? "Dusk" : "Night";
  let grip, trackPath; const T0 = 4.4, T1 = 20.8;
  if (dial) {
    grip = $(".grip", dial); trackPath = $("path", dial); dial.hidden = false;
    const set = (t, snap) => { chosen = clamp(t, T0, T1); grip.setAttribute("aria-valuenow", chosen.toFixed(1)); grip.setAttribute("aria-valuetext", words(chosen)); $(".hour-name").textContent = words(chosen); wake(); };
    const nearest = (x, y) => { let b = T0, m = 1e9; for (let t = T0; t <= T1; t += .05) { const q = arc(t), e = (q[0] - x) ** 2 + ((q[1] - y) * .6) ** 2; if (e < m) { m = e; b = t; } } return b; };
    grip.addEventListener("pointerdown", e => { held = true; grip.setPointerCapture(e.pointerId); grip.classList.add("held"); e.preventDefault(); grip.focus({ preventScroll: true }); });
    grip.addEventListener("pointermove", e => { if (held) { const o = dial.getBoundingClientRect(); set(nearest(e.clientX - o.left, e.clientY - o.top)); } });
    const drop = () => { held = false; grip.classList.remove("held"); }; grip.addEventListener("pointerup", drop); grip.addEventListener("pointercancel", drop);
    grip.addEventListener("keydown", e => { const k = { ArrowRight: .25, ArrowUp: .25, ArrowLeft: -.25, ArrowDown: -.25, PageUp: 1.5, PageDown: -1.5 }[e.key]; if (k) set(chosen + k); else if (e.key === "Home") set(T0); else if (e.key === "End") set(T1); else return; e.preventDefault(); });
    set(chosen);
  }
  const drawDial = () => { const o = dial.getBoundingClientRect(); let p = ""; for (let t = T0; t <= T1 + .01; t += .2) { const q = arc(t); p += (p ? "L" : "M") + q[0].toFixed(1) + " " + q[1].toFixed(1); } trackPath.setAttribute("d", p); };

  /* ---- shadows of leaves, petals */
  const petals = makePetals();

  /* ---- one frame */

  const want = {}; const px = (v, n = 2) => +v.toFixed(n);
  function apply() {
    const L = sky.layout(S.tilt, S.lift, S.pan), h = hour(S.t), wl = wallAt(h), y = scrollY;
    const shore = lum(h.at(.18)) * .8, lumAt = v => { const e = (L.hz - v) / H, near = 1 - smooth(.10, .17, e), s = (lum(h.at(clamp(e - .045, 0, 1.7))) + .02) * (1 - near) + shore * (1 - .3 * smooth(.02, -.03, e)) * near; return s + (lum(wl) * .9 - s) * S.wall; };
    inks.forEach(i => { const v = i.f ? i.y : i.y - y; if (v > H + 200 || v + i.h < -200) return; const a = clamp(v + i.h * .2, 0, H), b = clamp(v + i.h * .8, 0, H), l = (lumAt(a) + lumAt(b)) / 2, on = 1.05 / (l + .05) >= (l + .05) / .0544 ? 1 : 0; if (on !== i.on) { i.on = on; i.e.classList.toggle("lt", !!on); i.e.classList.toggle("dk", !on); } });
    const sh = h.shadow, key = [px(sh.reach), px(sh.lean, 1), px(sh.strength), sh.col].join();
    casts.forEach(c => { const v = c.y - y; if (v > H + 300 || v + c.h < -500 || c.k === key) return; c.k = key; const s = c.e.style; s.setProperty("--reach", px(sh.reach)); s.setProperty("--lean", px(sh.lean, 1) + "deg"); s.setProperty("--shade", px(sh.strength)); s.setProperty("--sc", sh.col); s.setProperty("--noon", px(sh.noon * h.day)); });
    const g = hex(S.wall > .5 ? wl : h.at(clamp((L.hz - H * .5) / H, .05, 1.7))), g0 = hex(S.wall > .5 ? wl : h.at(clamp((L.hz - 40) / H, .05, 1.7))), k = g + g0;
    if (k !== seen) { seen = k; root.style.setProperty("--g", g); root.style.setProperty("--g0", g0); root.style.setProperty("--earth", hex(h.earth)); }
    notes.forEach(n => { const f = 1 * (y > n.a && y < n.b); if (f !== n.k) { n.k = f; n.e.classList.toggle("off", !f); } });
    let print = null; const drop = S.tilt * H * 1.12 - S.lift * .72;
    stands.forEach(s => { const near = y > s.a + (s.from) * H && y < s.a + H * 2.6, on = near && s.r[1] + drop < H * 1.02 && s.r[1] + s.r[3] + drop > -20; if (on !== s.on) { s.on = on; s.e.style.visibility = on ? "visible" : "hidden"; } if (on) { s.e.style.transform = `translate3d(0,${drop.toFixed(1)}px,0)`; const u = s.im.currentSrc || s.im.src; if (s.im.complete && u) { sky.print(u); print = { url: u, rect: [s.r[0], s.r[1] + drop, s.r[2], s.r[3]], on: 1 }; } } });
    let sun; if (dial && S.tilt < .9) { const q = arc(S.t); sun = [q[0], q[1] + S.tilt * H - S.lift * .62]; grip.style.transform = `translate3d(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px,0)`; }
    const m = $(".mini-sun"); if (m && S.t) { const q = clamp((S.t - 4.4) / 16.4), a = Math.PI * q; m.setAttribute("cx", (24 + 15 * Math.cos(a)).toFixed(1)); m.setAttribute("cy", (25 - 13 * Math.sin(a)).toFixed(1)); }
    petals.level(S.petals);
    sky.render({ ...S, hang: hangs && S.lift < 1 ? hangs[W / H < .8 ? 0 : 1] * (1 - clamp(S.tilt)) : 0, print, sun, wind: 1, grain: Math.floor(sky.time * 12) / 97, clouds: 1 - .35 * smooth(.4, 1, S.tilt), shade: .8, soft: 1.2 + 2.2 * (1 - smooth(.3, 1.2, h.sun.up)) });
  }
  const hangs = dial ? [.07, .13] : d.body.classList.contains("p-photography") ? [0, .22] : null; // string lights hung lower, clear of the words
  function frame(now) {
    raf = 0; if (d.hidden) { running = false; return; }
    const dt = Math.min(.1, (now - last) / 1000 || .016), gap = now - last; last = now;
    target(scrollY, want); if (chosen !== null) want.t = chosen;
    if (!shown && scrollY > H * .3) { show(); if (intro && intro.at === Infinity) intro = null; }
    if (intro) { const f = clamp((now - intro.at) / intro.ms), s = f * f * (3 - 2 * f); want.t = intro.from + (want.t - intro.from) * s; if (f >= 1) intro = null; }
    want.lift = Math.max(0, scrollY + H - (docH - foot.h));
    let moving = !!intro && intro.at < Infinity; const k = held ? 1 - Math.exp(-dt * 18) : 1 - Math.exp(-dt * 7.5);
    KEYS.forEach(n => { const g = want[n] - S[n]; if (Math.abs(g) > .0008) { S[n] += g * (intro && n === "t" ? 1 : k); moving = true; } else S[n] = want[n]; });
    if (Math.abs(want.lift - S.lift) > .2) moving = true; S.lift = want.lift;
    // on phones the air only stirs while the river is in view; over open sky the light waits for your thumb
    const still = calm || (phone && S.tilt > .85 && !held); if (still !== quiet) { quiet = still; $(".sun-dial").classList.toggle("away", still && !calm); }
    if (!paused && (!still || moving)) sky.time += dt;
    tick++;
    if (moving || held || (!paused && !still && tick % 2 === 0) || dirty) { dirty = false; apply(); }
    if (sky.ready && sky.grow < 1) { sky.grow = Math.min(1, sky.grow + dt / 1.2); moving = dirty = true; }
    if (petals.step(paused ? 0 : dt, W, H)) moving = true;
    // if the device struggles, paint fewer pixels rather than drop frames
    if (gap < 1500 && tick > 3) { frames++; slow += gap; if (frames === 40 || slow > 1600) { const avg = slow / frames; if (avg > 24 && !window.__debug) { if (sky.scale > .5) { sky.scale *= avg > 70 ? .6 : .8; sky.resize(W, H, Math.min(devicePixelRatio || 1, cap)); apply(); } else if (avg > 60) calm = true; } frames = slow = 0; } }
    if (moving || (!paused && !still) || held || dirty) next(); else running = false;
  }
  function wake() { if (!ready) return; if (!running) { running = true; last = performance.now(); } next(); }

  /* ---- start: the photograph and words are already on the page; the light arrives behind them */
  let prev = null; try { prev = parseFloat(sessionStorage.getItem("first-light")); } catch (e) { }
  measure(); target(scrollY, S); if (chosen !== null) S.t = chosen;
  const goal = S.t; if (prev && !isNaN(prev) && root.classList.contains("from")) intro = { from: prev, ms: 500 + Math.min(2000, Math.abs(prev - goal) * 260) }; else if (d.body.dataset.wake && scrollY < 60) intro = { from: +d.body.dataset.wake, ms: 5200 };
  if (intro) { S.t = intro.from; intro.at = root.classList.contains("from") ? performance.now() : Infinity; }
  // the sky needs no download, so it is drawn at once; over the opening, a still picture stands in until the river has arrived
  ready = true; apply(); if (!opening || root.classList.contains("from") || scrollY > H * .3) show(); wake();
  const arrive = () => { if (!ready) return; if (sky.ready && shown) sky.grow = 0; if (intro && intro.at === Infinity) intro.at = performance.now(); apply(); show(); dirty = true; wake(); setTimeout(() => { if (ready) root.classList.add("lit"); root.classList.remove("from"); }, 900); if (dial) drawDial(); };
  sky.load("img/land/").then(arrive, arrive); // no landscape? the sky carries on without it
  // the graphics chip was taken away: put the page back to its still pictures
  const stop = () => { ready = false; cancelAnimationFrame(raf); raf = 0; canvas.remove(); if (petals.canvas) petals.canvas.remove(); inkWas.forEach(([e, l]) => { e.classList.toggle("lt", l); e.classList.toggle("dk", !l); }); stands.forEach(s => { s.e.style.transform = s.e.style.visibility = ""; }); notes.forEach(n => n.e.classList.remove("off"));
    casts.forEach(c => ["--reach", "--lean", "--shade", "--sc", "--noon"].forEach(k => c.e.style.removeProperty(k))); ["--g", "--g0", "--earth"].forEach(k => root.style.removeProperty(k)); if (dial) dial.hidden = true; const b = $(".sun-dial"); if (b) b.hidden = true; root.classList.remove("live", "lit", "from"); };
  addEventListener("scroll", wake, { passive: true });
  let rz; const again = () => { clearTimeout(rz); rz = setTimeout(() => { if (!ready || innerHeight > 3200) return; if (phone && innerWidth === W && root.scrollHeight === docH && Math.abs(innerHeight - H) < 130) { return; } measure(); inks.forEach(i => { i.on = i.e.classList.contains("lt") ? 1 : 0; }); casts.forEach(c => c.k = ""); if (dial) drawDial(); if (ready) apply(); dirty = true; wake(); }, 120); };
  addEventListener("resize", again); addEventListener("load", again); d.fonts && d.fonts.ready.then(again); if (window.ResizeObserver) new ResizeObserver(again).observe(d.body);
  d.addEventListener("visibilitychange", () => { if (!d.hidden) { running = false; wake(); } });
  addEventListener("pagehide", () => { try { sessionStorage.setItem("first-light", S.t.toFixed(2)); const h = hour(S.t); sessionStorage.setItem("first-light-sky", `linear-gradient(${[1, .7, .4, .2].map(e => hex(h.at(e))).join()})`); } catch (e) { } });
  addEventListener("pageshow", e => { if (e.persisted) { running = false; wake(); } });
  canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); stop(); });

  const btn = $(".sun-dial"); if (btn) { btn.hidden = false; btn.addEventListener("click", () => { paused = !paused; btn.setAttribute("aria-pressed", paused); btn.classList.toggle("is-paused", paused); wake(); }); }

  /* used by the tests and the still exporter: jump the light to an exact moment */
  window.firstLight = { sky, S, hour, choose(t) { chosen = t; }, go(y) { window.__debug = 1; intro = null; sky.grow = 1; show(); scrollTo(0, y); target(scrollY, S); if (chosen !== null) S.t = chosen; S.lift = Math.max(0, scrollY + H - (docH - foot.h)); dirty = true; apply(); sky.gl.finish(); return { ...S }; }, paint(st, time) { window.__debug = 1; sky.grow = 1; if (time) sky.time = time; sky.render(st); sky.gl.finish(); }, petals, get way() { return way; }, get stands() { return stands; } };

  /* Jacaranda flowers, falling only in the golden hour. */
  function makePetals() {
    let c, g, list = [], lev = 0, sprites; const rnd = (a, b) => a + Math.random() * (b - a);
    const sprite = blur => { const s = d.createElement("canvas"); s.width = s.height = 72; const q = s.getContext("2d"); q.translate(36, 36); if (blur) q.filter = `blur(${blur}px)`;
      const gr = q.createLinearGradient(0, -24, 0, 26); gr.addColorStop(0, "#7d5aa6"); gr.addColorStop(.45, "#a982c9"); gr.addColorStop(1, "#e3b9d6"); q.fillStyle = gr; q.beginPath(); q.moveTo(-3, -24); q.bezierCurveTo(-9, -8, -10, 4, -16, 12); q.bezierCurveTo(-20, 19, -12, 24, -7, 20); q.bezierCurveTo(-4, 28, 5, 28, 7, 20); q.bezierCurveTo(13, 24, 20, 18, 15, 11); q.bezierCurveTo(10, 3, 9, -8, 3, -24); q.closePath(); q.fill();
      q.globalAlpha = .4; q.fillStyle = "#fff0dc"; q.beginPath(); q.ellipse(0, 16, 6, 5, 0, 0, 7); q.fill(); return s; };
    const seed = (W, H, any) => { const z = Math.random() ** 1.6; return { z, x: rnd(-.05, 1.15) * W, y: any ? rnd(-.1, 1) * H : -40, r: rnd(0, 6.3), v: rnd(.5, 1.4), f: rnd(0, 6.3), s: 7 + 11 * z + (z > .82 ? 16 : 0), b: z > .82 ? 2 : z > .4 ? 0 : 1 }; };
    return { level(v) { lev = v; }, get canvas() { return c; }, step(dt, W, H) {
      if (lev < .02 && !list.length) return false;
      if (!c) { c = d.createElement("canvas"); c.className = "petals"; c.setAttribute("aria-hidden", "true"); d.body.append(c); g = c.getContext("2d"); sprites = [sprite(0), sprite(1.2), sprite(5)]; }
      const r = Math.min(devicePixelRatio || 1, 1.5); if (c.width !== Math.round(W * r) || c.height !== Math.round(H * r)) { c.width = Math.round(W * r); c.height = Math.round(H * r); }
      const n = lev * (W < 760 ? 16 : 30); if (list.length < n && dt && Math.random() < .25) list.push(seed(W, H, false));
      if (!list.length && lev > .3) for (let i = 0; i < n * .7; i++) list.push(seed(W, H, true));
      g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, W, H);
      list = list.filter(p => { p.f += dt * p.v * 1.7; p.y += dt * (26 + 62 * p.z) * (1 + .3 * Math.sin(p.f)); p.x -= dt * (14 + 26 * p.z + 34 * Math.sin(p.f * .8)); p.r += dt * p.v * (.6 + .8 * Math.sin(p.f));
        const sq = .35 + .65 * Math.abs(Math.cos(p.f * .9)); g.save(); g.globalAlpha = (.55 + .4 * p.z) * Math.min(1, lev * 3 + .2) * (p.b === 2 ? .6 : 1); g.translate(p.x, p.y); g.rotate(p.r); g.scale(p.s / 30 * sq, p.s / 30); g.drawImage(sprites[p.b], -36, -36); g.restore(); return p.y < H + 40 && (lev > .02 || p.y > 0); });
      if (lev < .02) { list = []; g.clearRect(0, 0, W, H); } c.style.display = list.length ? "" : "none"; return true; } };
  }
}
