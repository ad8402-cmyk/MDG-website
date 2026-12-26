/* Director's Cut: everything on the page that moves or answers.
   Part 1 needs nothing but this file: menu, picture viewer, film player, filters, films in arches, pause, sound.
   Part 2 is the film: it starts once the animation library has arrived. Without it the page stays still and complete. */
(function () {
  "use strict";
  const d = document, w = window, root = d.documentElement, has = c => root.classList.contains(c);
  const $ = (s, c) => (c || d).querySelector(s), $$ = (s, c) => [...(c || d).querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), Q = new URLSearchParams(location.search);
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches, thrifty = !!(navigator.connection && navigator.connection.saveData);
  const small = matchMedia("(max-width: 760px)"), tall = matchMedia("(max-aspect-ratio: 115/100)"), low = matchMedia("(max-height: 560px)");
  const el = (tag, cls, html) => { const n = d.createElement(tag); if (cls) n.className = cls; if (html) n.innerHTML = html; return n; };
  const arrow = p => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${p}"/></svg>`;
  const afterLoad = f => { let done = false; const g = () => { if (!done) { done = true; f(); } }; d.readyState === "complete" ? g() : (addEventListener("load", g), setTimeout(g, 9000)); };     // after the first paint; a file that hangs does not hold it up for ever
  let lenis = null, film = null, sound = null;
  const hold = on => { if (lenis) on ? lenis.stop() : lenis.start(); };      // no scrolling behind an open menu or dialog

  /* ---------- whoever uses the keyboard sees every stop at once ---------- */
  addEventListener("keydown", e => { if (e.key === "Tab") root.classList.add("keys"); }); addEventListener("pointerdown", () => root.classList.remove("keys"));

  /* ---------- header and menu ---------- */
  const bar = $(".bar"), burger = $(".burger"), nav = $("#nav"), behind = $$("main, .foot, .skip");
  const condense = () => bar.classList.toggle("small", w.scrollY > 48);
  addEventListener("scroll", condense, { passive: true }); condense();
  function menu(open) {
    root.classList.toggle("menu", open); burger.setAttribute("aria-expanded", open); behind.forEach(n => { n.inert = open; }); hold(open);
    d.body.style.overflow = open ? "hidden" : ""; if (open) $("a", nav).focus({ preventScroll: true });
  }
  burger.addEventListener("click", () => menu(!has("menu")));
  addEventListener("keydown", e => { if (e.key === "Escape" && has("menu")) { menu(false); burger.focus(); } });
  matchMedia("(min-width: 1081px)").addEventListener("change", e => { if (e.matches && has("menu")) menu(false); });

  /* ---------- dialogs ---------- */
  function dialog(box, shut) {                                               // opens over everything, gives the focus back at the end
    const from = d.activeElement; box.showModal(); hold(true); d.body.style.overflow = "hidden";
    box.addEventListener("close", () => { hold(false); d.body.style.overflow = ""; const to = shut && shut() || from; if (to && to.focus) to.focus({ preventScroll: true }); }, { once: true });
  }

  /* ---------- picture viewer: arrows, keys, swipe, neighbours loaded ahead ---------- */
  let viewer, list = [], at = 0, first = 0;
  function build() {
    viewer = el("dialog", "viewer", `<div class="v-pic"><img alt="" decoding="async"></div><div class="v-bar"><p class="v-cap" aria-live="polite"></p>
      <div class="v-nav"><button type="button" class="v-btn" data-by="-1" aria-label="Previous photo">${arrow("M14.5 5.5 8 12l6.5 6.5")}</button><span class="v-count"></span><button type="button" class="v-btn" data-by="1" aria-label="Next photo">${arrow("M9.5 5.5 16 12l-6.5 6.5")}</button></div>
      <button type="button" class="v-btn v-close" aria-label="Close">${arrow("M6.5 6.5l11 11M17.5 6.5l-11 11")}</button></div>`);
    viewer.setAttribute("aria-label", "Photos"); d.body.append(viewer);
    viewer.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) { if (!e.target.closest("img, .v-bar")) viewer.close(); return; } b.dataset.by ? show(at + +b.dataset.by) : viewer.close(); });
    viewer.addEventListener("keydown", e => { const by = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: list.length - 1 }[e.key]; if (by !== undefined) { e.preventDefault(); show(by); } });
    const pic = $(".v-pic", viewer); let x = null, y = 0;
    pic.addEventListener("pointerdown", e => { if (e.isPrimary) { x = e.clientX; y = e.clientY; } });
    addEventListener("pointerup", e => { if (x === null || !e.isPrimary) return; const dx = e.clientX - x, dy = e.clientY - y; x = null; if (viewer.open && Math.abs(dx) > 44 && Math.abs(dx) > 1.4 * Math.abs(dy)) { swiped = true; setTimeout(() => { swiped = false; }, 60); show(at + (dx < 0 ? 1 : -1)); } });
    pic.addEventListener("click", e => { if (swiped) e.stopPropagation(); }, true); pic.addEventListener("dragstart", e => e.preventDefault());
  }
  let swiped = false;
  const words = a => (a.getAttribute("aria-label") || ($("img", a) || {}).alt || "").replace(/^Open the photo: /, "");
  function show(n) {
    at = (n + list.length) % list.length; const a = list[at], old = $("img", viewer), img = el("img"); img.alt = words(a); img.decoding = "async"; img.src = a.href; old.replaceWith(img);
    if (!calm && img.animate) img.animate([{ opacity: 0, transform: "scale(.985)" }, { opacity: 1, transform: "none" }], { duration: 280, easing: "cubic-bezier(.16,1,.3,1)" });
    const cap = words(a); $(".v-cap", viewer).textContent = cap.charAt(0).toUpperCase() + cap.slice(1); $(".v-count", viewer).textContent = `${at + 1} / ${list.length}`;
    $(".v-nav", viewer).hidden = list.length < 2; [1, -1].forEach(k => { new Image().src = list[(at + k + list.length) % list.length].href; });
  }
  function open(a) {
    if (!viewer) build(); list = $$(`a[data-view="${a.dataset.view}"]`).filter(n => { const li = n.closest("li"); return !li || !li.hidden; }); first = at = Math.max(0, list.indexOf(a)); show(at);
    dialog(viewer, () => at !== first ? list[at] : null);
  }
  if (w.HTMLDialogElement) d.addEventListener("click", e => {
    const a = e.target.closest("a[data-view]"), b = e.target.closest("[data-open]"); if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    if (a) { e.preventDefault(); open(a); } else if (b) open($(`a[data-view="${b.dataset.open}"]`));
  });

  /* ---------- the film with sound ---------- */
  d.addEventListener("click", e => {
    const a = e.target.closest("[data-watch]"); if (!a || !w.HTMLDialogElement || e.metaKey || e.ctrlKey) return; e.preventDefault();
    const up = innerHeight > innerWidth && a.dataset.tall, box = el("dialog", "player", `<video controls playsinline autoplay></video><button type="button" class="v-btn" aria-label="Close the film">${arrow("M6.5 6.5l11 11M17.5 6.5l-11 11")}</button>`), v = $("video", box);
    box.setAttribute("aria-label", "Watch the film"); v.poster = up ? a.dataset.tallPoster : a.dataset.poster; v.src = up || a.getAttribute("href"); d.body.append(box); $("button", box).addEventListener("click", () => box.close());
    const was = sound && sound.on; if (was) sound.hush(true); films.hold(true); v.play().catch(() => {});
    dialog(box, () => { v.pause(); v.removeAttribute("src"); v.load(); box.remove(); films.hold(false); if (was) sound.hush(false); });
  });

  /* ---------- photo walls: every photo takes the first free place it fits into, so no holes are left, whatever is filtered ---------- */
  const wall = $(".wall"), end = wall && $(".end", wall);
  function pack() {
    if (!end) return; const cols = getComputedStyle(wall).gridTemplateColumns.split(" ").length, all = $$("li:not(.end):not([hidden])", wall), size = li => li.classList.contains("x2") ? 4 : li.classList.contains("w2") ? 2 : 1;
    const lay = slim => {                                                    // slim = one wide photo that has to do with a single field
      const taken = new Set(), queue = [...all], out = []; let r = 0, c = 0; const key = (y, x) => y * 16 + x, free = (y, x) => x < cols && !taken.has(key(y, x));
      while (queue.length) {
        while (!free(r, c)) if (++c >= cols) { c = 0; r++; }
        const room = free(r, c + 1) ? 2 : 1, fits = li => { const s = li === slim ? 1 : size(li); return s === 1 || (room === 2 && (s === 2 || queue.length > 2 * cols)); }; let n = queue.findIndex(fits); if (n < 0 || n > 24) n = 0;
        const li = queue.splice(n, 1)[0], s = li !== slim && fits(li) ? size(li) : Math.min(room, li === slim ? 1 : 2), w_ = s > 1 ? 2 : 1, h_ = s === 4 ? 2 : 1;
        for (let y = 0; y < h_; y++) for (let x = 0; x < w_; x++) taken.add(key(r + y, c + x)); out.push([li, r, c, h_, w_]);
      }
      while (!free(r, c)) if (++c >= cols) { c = 0; r++; }
      return { out, r, c };
    };
    let res = lay(null); if (!res.c && cols > 2) { const wide = all.filter(li => size(li) === 2).pop(); if (wide) { const again = lay(wide); if (again.c) res = again; } }
    res.out.forEach(([li, r, c, h, w_]) => { li.style.gridArea = `${r + 1}/${c + 1}/span ${h}/span ${w_}`; }); end.style.gridArea = `${res.r + 1}/${res.c + 1}/span 1/-1`;
  }
  pack(); let packing = 0; addEventListener("resize", () => { cancelAnimationFrame(packing); packing = requestAnimationFrame(pack); });

  /* ---------- filters of the portfolio ---------- */
  const filters = $(".filters");
  if (filters) {
    const items = $$(".wall li:not(.end)"), note = $("[data-count]");
    filters.addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return; const cat = b.dataset.cat;
      const run = () => { $$("button", filters).forEach(n => n.setAttribute("aria-pressed", n === b)); let n = 0; items.forEach(li => { li.hidden = cat !== "all" && li.dataset.cat !== cat; if (!li.hidden) n++; }); note.textContent = `${n} photos shown`; pack(); if (film) film.refresh(); };
      if (d.startViewTransition && !calm) d.startViewTransition(run); else run();
    });
  }

  /* ---------- short films in arches: load near, play in view, two at most ---------- */
  const player = src => { const v = el("video"); v.muted = v.defaultMuted = v.loop = v.playsInline = true; v.preload = "auto"; v.tabIndex = -1; v.setAttribute("aria-hidden", "true"); v.disablePictureInPicture = true; v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.src = src; return v; };
  const films = (() => {
    const all = $$("[data-film]").map(box => ({ box, seen: 0, video: null })), of = box => all.find(f => f.box === box); let held = false;
    function make(f) {
      if (f.video || f.dead) return; const v = f.video = player(small.matches ? f.box.dataset.filmSmall : f.box.dataset.film); $("picture", f.box).after(v);
      const live = () => f.box.classList.add("plays"); v.addEventListener("playing", () => v.requestVideoFrameCallback ? v.requestVideoFrameCallback(live) : setTimeout(live, 120)); v.addEventListener("error", () => { f.dead = true; f.box.classList.remove("plays"); v.remove(); f.video = null; });
    }
    function choose() {
      const room = held || has("paused") || d.hidden ? 0 : film && film.showing() ? 1 : 2, best = all.filter(f => f.seen > .28 && f.video).sort((a, b) => b.seen - a.seen).slice(0, room);
      all.forEach(f => { if (!f.video) return; if (best.includes(f)) { if (f.video.paused) f.video.play().catch(() => {}); } else if (!f.video.paused) f.video.pause(); });
    }
    if (all.length && !calm && !thrifty && "IntersectionObserver" in w) {
      const near = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { make(of(e.target)); near.unobserve(e.target); } }), { rootMargin: "70% 0px" });
      const view = new IntersectionObserver(es => { es.forEach(e => { const f = of(e.target); f.seen = e.isIntersecting ? e.intersectionRatio : 0; if (e.isIntersecting) make(f); }); choose(); }, { threshold: [0, .15, .3, .45, .6, .75, .9] });
      let on = false; const start = () => { if (on) return; on = true; all.forEach(f => { near.observe(f.box); view.observe(f.box); }); }; afterLoad(start); d.addEventListener("visibilitychange", choose);
    }
    return { choose, hold: b => { held = b; choose(); }, held: () => held };
  })();

  /* ---------- pause motion ---------- */
  const pauseBtn = $("[data-pause]"), keep = (k, v) => { try { return v === undefined ? sessionStorage.getItem(k) : sessionStorage.setItem(k, v); } catch (e) { return null; } };
  function pause(on) { root.classList.toggle("paused", on); pauseBtn.setAttribute("aria-pressed", on); pauseBtn.title = on ? "Motion is paused" : "Pause motion"; if (w.__set) w.__set.pause(on); if (film) film.pause(on); films.choose(); }
  pauseBtn.addEventListener("click", () => { const on = !has("paused"); pause(on); keep("mdg-pause", on ? "1" : ""); });
  if (keep("mdg-pause")) pause(true);

  /* ---------- sound: nothing is loaded until it is asked for ---------- */
  const soundBtn = $("[data-sound]");
  if (soundBtn) {
    let ctx, out, layer = {}, once = {}, scene = "", asked = false;
    const get = async name => ctx.decodeAudioData(await (await fetch(`sound/${name}.m4a`)).arrayBuffer());
    const loop = async (name, s) => { const g = layer[name] = ctx.createGain(); g.gain.value = 0; g.connect(out); const n = ctx.createBufferSource(); n.buffer = await get(name); n.loop = true; n.loopStart = .2; n.loopEnd = .2 + s; n.connect(g); n.start(0, .2); mix(scene, true); };
    const MIX = { forecourt: [.5, 0], court: [.42, 0], gallery: [.1, 0], arcade: [.42, 0], founder: [.36, 0], water: [.24, .5], dusk: [.16, .3], "": [.1, 0] };
    const mix = (name, force) => { if (name === scene && !force) return; scene = name; if (!ctx) return; const m = MIX[name] || MIX[""]; ["air", "water"].forEach((k, i) => { if (layer[k]) layer[k].gain.setTargetAtTime(m[i], ctx.currentTime, .9); }); };
    const play = async (name, vol) => { if (!sound.on || !ctx) return; once[name] = once[name] || get(name); try { const n = ctx.createBufferSource(), g = ctx.createGain(); n.buffer = await once[name]; g.gain.value = vol; n.connect(g).connect(out); n.start(); } catch (e) { /* silence is fine */ } };
    const level = v => out && out.gain.setTargetAtTime(v, ctx.currentTime, .35);
    sound = { on: false, mix, play, hush: b => level(b ? 0 : .5) };
    soundBtn.addEventListener("click", async () => {
      sound.on = !sound.on; soundBtn.setAttribute("aria-pressed", sound.on); soundBtn.title = sound.on ? "Sound is on" : "Sound is off";
      if (!ctx) { ctx = new (w.AudioContext || w.webkitAudioContext)(); out = ctx.createGain(); out.gain.value = 0; out.connect(ctx.destination); }
      if (sound.on) { await ctx.resume(); if (!asked) { asked = true; loop("air", 12).catch(() => {}); loop("water", 9).catch(() => {}); } level(.5); } else { level(0); setTimeout(() => { if (!sound.on) ctx.suspend(); }, 1600); }
    });
    d.addEventListener("visibilitychange", () => { if (ctx && sound.on) d.hidden ? ctx.suspend() : ctx.resume(); });
  }

  /* ---------- long jumps inside the page: a short cut to dark instead of a race through everything ---------- */
  const cut = el("div", "cut"); d.body.append(cut);
  const goY = y => { if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else w.scrollTo(0, y); };
  const topOf = n => n.getBoundingClientRect().top + w.scrollY;
  d.addEventListener("click", e => {
    const a = e.target.closest('a[href^="#"]'); if (!a || a.classList.contains("skip") || e.metaKey || e.ctrlKey) return; const to = d.getElementById(a.hash.slice(1)); if (!to) return; e.preventDefault();
    const land = () => { goY(Math.max(0, topOf(to) - (to.classList.contains("shot") ? 0 : 66))); const h = $("h2,h3", to) || to; if (!h.hasAttribute("tabindex")) h.tabIndex = -1; h.focus({ preventScroll: true }); history.replaceState(null, "", a.hash); };
    if (calm || Math.abs(to.getBoundingClientRect().top) < innerHeight * 1.2) return land(); cut.classList.add("on"); setTimeout(() => { land(); setTimeout(() => cut.classList.remove("on"), 90); }, 210);
  });

  /* ================================================================ part 2: the film */
  function start() {
    const able = w.gsap && w.ScrollTrigger && !calm && !thrifty;
    if (able && !has("film") && w.scrollY < 8 && w.CSS && CSS.supports("height","1svh")) root.classList.add("film");       // it arrived late, but nobody has scrolled yet
    if (!able || !has("film")) { root.classList.remove("film", "opening"); return; }
    w.__film = true; const { gsap, ScrollTrigger, SplitText, CustomEase, Lenis } = w; gsap.registerPlugin(ScrollTrigger); if (SplitText) gsap.registerPlugin(SplitText);
    let ease = "power4.out"; if (CustomEase) { gsap.registerPlugin(CustomEase); CustomEase.create("plaster", ".16,1,.3,1"); ease = "plaster"; }
    ScrollTrigger.config({ ignoreMobileResize: true });
    if (Lenis && matchMedia("(hover: hover) and (pointer: fine)").matches) {
      lenis = new Lenis({ lerp: .085, wheelMultiplier: .92, smoothWheel: true, autoRaf: false, anchors: false, prevent: n => !!(n.closest && n.closest("dialog, .nav")) }); lenis.on("scroll", ScrollTrigger.update); if (has("menu")) hold(true);
    }
    gsap.ticker.lagSmoothing(0);

    /* ---------- shots ---------- */
    let vh = innerHeight, wide = !tall.matches;
    const num = (n, k, d_) => n.dataset[k] === undefined ? d_ : +n.dataset[k], lifts = new Map();
    const shots = $$(".shot").map(box => {
      const cam = (box.dataset.cam || "0 1").split(" ").map(Number), stage = $(".stage", box);
      const steps = $$(".step", box).map(n => ({ n, no: +n.dataset.step, a: num(n, "from", 0), b: num(n, "to", 1), lay: $(".lay", n), y: gsap.quickSetter($(".lay", n), "y", "px"), beats: $$(".beat", n).map(b => ({ n: b, a: num(b, "from", 0), b: num(b, "to", 1) })), on: n.classList.contains("on") }));
      return { box, stage, cam, name: box.dataset.shot, steps, stills: $$(".still", box), jump: $$(".jump button", box), links: $$("[data-rect]", box), slab: $(".slab", box), taps: null, still: 0, near: false, p: 0, h: 0, top: 0, len: 1 };
    });
    shots.forEach((s, i) => { s.walk = i > 0 && shots[i - 1].box.nextElementSibling === s.box; s.come = s.name === "dusk" ? .9 : s.walk ? .86 : .5; s.next = shots[i + 1] && s.box.nextElementSibling === shots[i + 1].box ? shots[i + 1] : null; });
    const foot = $(".foot[data-foot]"), last = foot ? { name: foot.dataset.foot, box: foot, top: 0 } : null, solid = $$("main > :not(.shot), .foot").map(box => ({ box, top: 0, len: 1 }));
    const lie = (o, n) => { const r = n.getBoundingClientRect(); o.top = r.top + w.scrollY; o.len = r.height; };
    const measure = () => { vh = shots.length && !flat ? shots[0].stage.offsetHeight : innerHeight; wide = !tall.matches; shots.forEach(s => { lie(s, s.box); if (flat) s.steps.forEach(st => lie(st, st.n)); }); solid.forEach(o => lie(o, o.box)); if (last) last.top = foot.getBoundingClientRect().top + w.scrollY; };

    /* Film or paper: in a very low window (a phone on its side with all its bars, strong zoom) the words would not fit beside the picture.
       Then the page flows like paper: every stop a full picture with all its words, nothing cut off. The films play in the pictures all the same.
       So it does in windows wider than 2.9 times their height, where the next arch of the live picture would stand behind the words. */
    let flat = false; const strip = $("[data-strip]"), reelPics = $$(".still[data-reel]");
    const cramped = () => shots.length > 0 && innerWidth > innerHeight * 2.9 || shots.some(s => s.steps.some(st => {
      const c = getComputedStyle(st.n), H = st.n.clientHeight, h = st.lay.offsetHeight; if (tall.matches) return h + parseFloat(c.paddingBottom) > H * (s.slab ? .8 : .56);
      return parseFloat(c.paddingTop) + h + (strip && st.n.matches(".hero") ? strip.offsetHeight : 0) > H - 3;
    }));
    function shape() {
      const was = flat; root.classList.add("film"); flat = cramped(); root.classList.toggle("film", !flat); if (flat === was) return;
      if (flat) { lifts.clear(); shots.forEach(s => { s.steps.forEach(st => st.y(0)); if (s.slab) { s.sunk = 0; s.slab.style.transform = ""; } }); } else bring();
    }
    /* the place in the page: a stop (and how far into it), or a part of the solid ground */
    let lastY = 0; const line = () => bar.offsetHeight + (vh - bar.offsetHeight) * .3;
    const keep = () => {
      const m = lastY + line(), s = shots.find(k => m >= k.top && m < k.top + k.len); if (lastY < 8) return null;
      if (s) { if (!flat) return { s, p: s.p }; const st = [...s.steps].reverse().find(k => m >= k.top) || s.steps[0]; return { s, p: (st.a + st.b) / 2 }; }
      const g = solid.find(k => m >= k.top && m < k.top + k.len); return g ? { g, f: (m - g.top) / g.len } : null;
    };
    const back = k => {
      if (lenis) lenis.resize(); if (k.g) return goY(k.g.top + k.f * k.g.len - line()); if (!flat) return goY(k.s.top + k.p * (k.s.len - vh));
      const st = k.s.steps.find(t => k.p >= t.a && k.p < t.b) || k.s.steps[k.s.steps.length - 1], pic = $(`.still[data-step="${st.no}"]`, k.s.box); goY(Math.min(st.top, pic ? pic.getBoundingClientRect().top + w.scrollY : st.top) - bar.offsetHeight);
    };
    const canvas = $("#set"), src = canvas && canvas.dataset.src; let brought = false, loaded = 0, covered = null;      // the live picture comes after the first paint
    function bring() { if (brought || flat || !src || !loaded || Q.has("still")) return; brought = true; const s = el("script"); s.src = src; s.async = true; s.onload = () => { covered = null; if (w.__set && has("paused")) w.__set.pause(true); }; d.head.append(s); }
    shape(); ScrollTrigger.addEventListener("refresh", measure); measure();

    const row = $(".strip-row"); if (row) row.lastElementChild.classList.add("tail"); if (row) [...row.children].forEach(n => { const c = n.cloneNode(true); c.setAttribute("aria-hidden", "true"); row.append(c); });     // a second round of words for the moving strip on small screens
    const split = !!SplitText; let ready = false;
    /* a heading arrives once: line by line, from behind an edge */
    function rise(n, delay = 0) {
      if (!split || n.dataset.risen) return; n.dataset.risen = "1"; $$("br", n).forEach(b => { if (getComputedStyle(b).display === "none") b.remove(); });
      const h = n.getBoundingClientRect().height; n.style.display = "flow-root"; n.style.height = h + "px"; const s = new SplitText(n, { type: "lines", mask: "lines", linesClass: "line" });      // the masks must not move anything below
      gsap.from(s.lines, { yPercent: 118, duration: 1.05, ease, stagger: .1, delay, onComplete: () => { s.revert(); n.style.display = n.style.height = ""; } });
    }
    function turn(s, st, on) {
      if (st.on === on) return; st.on = on; st.n.classList.toggle("on", on); if (!on || !ready) return;
      const h = $("[data-rise]", st.n); if (h) $$("[data-rise]", st.n).forEach((n, i) => rise(n, .06 + i * .12));
    }
    function stillTo(s, i) {                                                  // the next still fades in over the last one, never through a hole
      if (s.still === i) return; const a = s.stills[s.still - 1], b = s.stills[i - 1]; s.stills.forEach(n => n.classList.remove("was")); if (a) { a.classList.remove("on"); if (b) { a.classList.add("was"); setTimeout(() => a.classList.remove("was"), 620); } } if (b) b.classList.add("on"); s.still = i;
    }
    shots.forEach(s => { s.still = s.stills.findIndex(n => n.classList.contains("on")) + 1; });

    /* the live picture says where each arch is; a plain layer over it opens the same photo as the real link beside the words */
    function taps(s) {
      if (!w.__set || !w.__set.rect || !s.links.length) return;
      if (!s.taps) { const box = el("div", "taps"); s.taps = s.links.map(a => { const t = el("div", "tap", "<i></i>"); t.addEventListener("click", () => a.click()); box.append(t); return { t, a, st: s.steps.find(q => q.n.contains(a)), k: "" }; }); s.stage.append(box); }
      const live = has("live"); s.taps.forEach(o => {
        const r = live && w.__set.rect(o.a.dataset.rect), ok = r && r.on && r.w > 40 && (!o.st || o.st.on), k = ok ? [r.x, r.y, r.w, r.h].map(Math.round).join() : ""; if (k === o.k) return; o.k = k; o.t.style.cssText = ok ? `display:block;width:${Math.round(r.w)}px;height:${Math.round(r.h)}px;transform:translate3d(${Math.round(r.x)}px,${Math.round(r.y)}px,0)` : "";
      });
    }

    /* Where the live picture cannot run, the films play in the arches of the stills: every still shows the first frame of its film in exactly that place. */
    const screens = new Map(); let reel = null, since = 0; afterLoad(() => { loaded = performance.now(); requestAnimationFrame(() => setTimeout(bring, 60)); });
    const alone = () => { if (!loaded) return false; if (flat) return true; const i = w.__set && w.__set.info ? w.__set.info() : {}; return Q.has("still") || !src || !!(i.why || i.dead) || performance.now() - loaded > 9000; };
    function fit(o) {                                                         // the arch moves and grows with the still
      const im = $("img", o.pic), W = im.offsetWidth, H = im.offsetHeight, up = /-tall\./.test(im.currentSrc), [nw, nh] = up ? [860, 1864] : [1920, 1080], k = Math.max(W / nw, H / nh), cs = getComputedStyle(im), m = cs.maskImage || cs.webkitMaskImage, dots = Math.min(devicePixelRatio || 1, 1.5); if (!W || !im.currentSrc) return;
      const [ox, oy] = cs.objectPosition.split(" ").map((v, i) => /%$/.test(v) ? parseFloat(v) / 100 * (i ? H - nh * k : W - nw * k) : parseFloat(v)), cut = up && o.pic.dataset.cut ? o.pic.dataset.cut.split(" ").map(Number) : null; o.box.style.cssText = `left:${im.offsetLeft}px;top:${im.offsetTop}px;width:${W}px;height:${H}px` + (m && m !== "none" ? `;-webkit-mask-image:${m};mask-image:${m}` : "");
      o.pic.dataset[up ? "tall" : "wide"].split(";").forEach((q, i) => {
        const [x, y, a, b] = q.split(" ").map(Number), c = o.parts[i], w_ = a * nw * k, h_ = b * nh * k; c.style.cssText = `left:${ox + x * nw * k}px;top:${oy + y * nh * k}px;width:${w_}px;height:${h_}px`; const A = c.width = Math.round(w_ * dots), B = c.height = Math.round(h_ * dots), e = Math.max(1, A * .0065), arch = c.arch = new Path2D(); arch.moveTo(e, B - 1.6 * e); arch.lineTo(e, A / 2); arch.arc(A / 2, A / 2, A / 2 - e, Math.PI, 0); arch.lineTo(A - e, B - 1.6 * e); arch.closePath();
        c.cut = null; if (cut) { c.cut = new Path2D(); c.cut.ellipse(cut[0] * A, cut[1] * B, cut[2] * A, cut[3] * B, 0, 0, 7); }
      }); draw(o);
    }
    function draw(o) {                                                        // one frame, in the light of the still, cut to the arch
      const v = o.v, n = o.parts.length, vw = v.videoWidth / n; if (v.readyState < 2 || !vw) return;
      o.parts.forEach((c, i) => { const g = c.getContext("2d"), A = c.width, B = c.height; g.globalCompositeOperation = "source-over"; g.drawImage(v, i * vw, 0, vw, v.videoHeight, 0, 0, A, B); g.globalCompositeOperation = "color-dodge"; g.fillStyle = "rgb(27 23 14)"; g.fillRect(0, 0, A, B); g.globalCompositeOperation = "destination-in"; g.fill(c.arch); if (c.cut) { g.globalCompositeOperation = "destination-out"; g.fill(c.cut); } });
    }
    function screen(pic) {
      let o = screens.get(pic); if (o) return o; const im = $("img", pic); if (!im.complete || !im.naturalWidth) return null;
      const v = player(small.matches ? pic.dataset.reelSmall : pic.dataset.reel); o = { pic, v, at: 0, box: el("div", "screens"), parts: pic.dataset.wide.split(";").map(() => el("canvas")) }; o.box.append(v, ...o.parts); screens.set(pic, o);
      im.addEventListener("load", () => { if (screens.get(pic) === o) fit(o); }); v.addEventListener("error", () => { delete pic.dataset.reel; screens.delete(pic); o.box.remove(); }); pic.append(o.box); fit(o);
      if (screens.size > 3) for (const [k, q] of screens) if (k !== pic) { screens.delete(k); q.box.remove(); q.v.pause(); q.v.removeAttribute("src"); q.v.load(); break; }
      return o;
    }
    function reels(pic) {
      const t = performance.now(), want = pic && pic.dataset.reel && !calm && !thrifty && alone() ? pic : null;
      if (want !== reel) { const old = screens.get(reel); if (old) old.v.pause(); reel = want; since = t; } if (!reel || t - since < 240) return;
      const o = screen(reel); if (!o) return; const go = !has("paused") && !d.hidden && !films.held(); if (go && o.v.paused && !o.asked) { o.asked = true; o.v.play().then(() => { o.asked = false; }, () => setTimeout(() => { o.asked = false; }, 1500)); } else if (!go && !o.v.paused) o.v.pause();
      if (!o.v.paused && o.v.currentTime > 0 && t - o.at > 38) { o.at = t; draw(o); o.box.classList.add("plays"); }
    }

    let cur = null, loud = "", lastP = 0;
    function paper(y) {                                                       // the page flows: only the films need looking after
      let pic = null, most = .5; const m = y + innerHeight * .5, now = shots.find(s => m >= s.top && m < s.top + s.len), top = bar.offsetHeight;
      for (const n of reelPics) { const r = n.getBoundingClientRect(), part = (Math.min(r.bottom, innerHeight) - Math.max(r.top, top)) / Math.min(r.height, innerHeight - top); if (part > most) { most = part; pic = n; } }
      if (seen !== !!pic) { seen = !!pic; films.choose(); } reels(pic); if (w.__set && covered !== true) { covered = true; w.__set.cover(true); } if (sound) sound.mix(now ? now.name : "");
    }
    function frame() {
      const y = lastY = w.scrollY; let now = null; if (flat) return paper(y);
      for (const s of shots) {
        const near = y + vh * 2.4 > s.top && y < s.top + s.len + vh * .8; if (near !== s.near) { s.near = near; s.box.classList.toggle("near", near); }
        if (s.top < y + vh - 1) now = s; if (!near) continue;
        s.h = clamp(1 - (s.top - y) / vh); s.p = clamp((y - s.top) / Math.max(1, s.len - vh)); const gone = s.next && s.next.top < y + vh * .9, came = s.h > s.come || !shots.indexOf(s);
        for (const st of s.steps) {
          const on = came && !gone && s.p >= st.a && (s.p < st.b || st.b === 1); turn(s, st, on);
          if (on || Math.abs(s.p - (st.a + st.b) / 2) < .3) { const t = st.a === 0 && !shots.indexOf(s) ? -s.p / st.b : .5 - (s.p - st.a) / (st.b - st.a), lift = Math.round(clamp(t, -1, .5) * vh * (wide ? .07 : .028) * 10) / 10; if (lifts.get(st) !== lift) { lifts.set(st, lift); st.y(lift); } }
          if (on && st.beats.length) { const two = !wide || low.matches; let any = st.beats.findIndex(b => s.p < b.b); if (any < 0) any = st.beats.length - 1; if (st.beat !== any) st.n.dataset.beat = st.beat = any; st.beats.forEach((b, i) => { const v = !two || i === any; if (b.on !== v) { b.on = v; b.n.classList.toggle("on", v); } }); }
        }
        const i = s.stills.length > 1 ? clamp(Math.floor(s.p * s.stills.length) + 1, 1, s.stills.length) : 1; stillTo(s, s.h > (s.walk ? .5 : 0) || !shots.indexOf(s) ? i : 0);
        if (s.slab && !wide && s.next) { const g = clamp(1 - (s.next.top - y) / vh), k = g ? Math.round(g * vh + clamp(g / .55) * s.slab.offsetHeight) : 0; if (s.sunk !== k) { s.sunk = k; s.slab.style.transform = k ? `translate3d(0,${k}px,0)` : ""; } }   // it sinks back as the walk goes on
        if (s.jump.length) { const k = clamp(Math.floor(s.p * s.jump.length), 0, s.jump.length - 1); if (s.k !== k) { s.k = k; s.jump.forEach((b, j) => j === k ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current")); } const pl = s.h > .75 && s.top + s.len > y + 60; if (s.pl !== pl) { s.pl = pl; s.box.classList.toggle("playing", pl); } }
      }
      const atFoot = last && last.top < y + vh - 1, shown = shots.some(s => s.top < y + vh + 320 && s.top + s.len > y - 320) || (last && last.top < y + vh + 320); if (cur && cur !== now && cur.taps) cur.taps.forEach(o => { o.k = ""; o.t.style.cssText = ""; }); cur = now;
      const visible = shots.some(s => s.top < y + vh && s.top + s.len > y + 4) || atFoot; if (visible !== seen) { seen = visible; films.choose(); } reels(visible && !atFoot && now && now.h > .6 && !has("live") ? now.stills[now.still - 1] : null);
      const set = w.__set; if (set) {
        if (covered !== !shown) { covered = !shown; set.cover(covered); }
        if (atFoot) set.at(last.name, 1, 1); else if (now) set.at(now.name, now.cam[0] + (now.cam[1] - now.cam[0]) * now.p, now.walk ? now.h : 1);
        set.tick(gsap.ticker.time * 1000); if (now && !covered) taps(now);
      }
      if (sound) { const name = atFoot ? last.name : visible && now ? now.name : ""; sound.mix(name); if (now && now.name === "forecourt" && now.p > .55 && lastP <= .55) sound.play("chime", .32); if (now && now.name === "dusk" && now.h > .7 && loud !== "dusk") sound.play("light", .26); loud = now && now.h > .7 ? now.name : loud; lastP = now ? now.p : 1; }
    }
    let seen = null;
    film = { showing: () => seen, refresh: () => ScrollTrigger.refresh(), pause: () => {} };
    gsap.ticker.add(t => { if (lenis) lenis.raf(t * 1000); frame(); });
    shots.forEach(s => ScrollTrigger.create({ trigger: s.box, start: "top bottom", end: "bottom top" }));

    /* the five names under the arcade, and the keyboard: every stop can be reached without a wheel */
    const stop = (s, a, b) => s.top + (s.len - vh) * ((a + b) / 2);
    const glide = y => { if (lenis) lenis.scrollTo(y, { duration: 1.5, easing: t => 1 - Math.pow(1 - t, 4) }); else w.scrollTo({ top: y, behavior: "smooth" }); };
    shots.forEach(s => s.jump.forEach((b, i) => b.addEventListener("click", () => glide(stop(s, i / s.jump.length, (i + 1) / s.jump.length)))));
    d.addEventListener("focusin", e => {
      const n = e.target.closest && e.target.closest(".step"); if (!n || flat) return; const s = shots.find(k => k.box.contains(n)), st = s && s.steps.find(k => k.n === n); if (!st) return; s.stage.scrollTop = 0;
      const bt = st.beats.length && (!wide || low.matches) ? st.beats.find(b => b.n.contains(e.target)) : null, [a, b] = bt ? [bt.a, bt.b] : [st.a, st.b]; const y = w.scrollY, t = s.top + (s.len - vh) * a, u = s.top + (s.len - vh) * b;
      if (y < t - 2 || y > u + 2 || s.h < .98) goY(st.a === 0 && !shots.indexOf(s) && !bt ? 0 : stop(s, a, b)); requestAnimationFrame(frame);
    });
    const prints = $(".prints"); if (prints) { prints.addEventListener("focusin", e => { if (e.target.matches(":focus-visible")) prints.classList.add("row"); const a = e.target.getBoundingClientRect(), b = prints.getBoundingClientRect(); prints.scrollLeft += a.left + a.width / 2 - b.left - b.width / 2; }); prints.addEventListener("focusout", e => { if (!prints.contains(e.relatedTarget)) prints.classList.remove("row"); }); }
    let width = innerWidth; const mouse = matchMedia("(pointer: fine)");
    addEventListener("resize", () => {                                         // on phones the browser's own bars come and go: that alone changes nothing
      const turned = innerWidth !== width; width = innerWidth; const place = turned || mouse.matches ? keep() : null; if (turned || mouse.matches) shape(); measure(); if (place) back(place); frame(); screens.forEach(fit);
    });
    if (d.fonts) d.fonts.ready.then(() => { shape(); measure(); });

    /* ---------- the opening: bars part, lines settle, the strip comes to rest ---------- */
    if (flat) root.classList.remove("opening");
    if (has("opening")) {
      const lines = $$(".hero .ln>span, .title .h-0"), acts = $$(".hero .acts, .hero .eyebrow, .title .eyebrow"), bars = $$(".fbar"), pic = $(".still.on img"), ribbon = $(".strip-row"); if (bars.length) gsap.set(bars, { display: "block", y: 0, yPercent: 0 }); gsap.set(lines, { y: () => parseFloat(getComputedStyle(lines[0]).fontSize) * .24 }); gsap.set(acts, { y: 14 }); if (ribbon) gsap.set(ribbon, { yPercent: 46 }); root.classList.remove("opening");
      const tl = gsap.timeline({ defaults: { ease, duration: 1.1 }, delay: .12,  onComplete: () => gsap.set([...bars, ...lines, ...acts, pic, ribbon].filter(Boolean), { clearProps: "transform,display" }) });
      tl.addLabel("part"); if (bars.length) tl.to(bars[0], { yPercent: -101, duration: 1.2, ease: "power3.inOut" }, "part").to(bars[1], { yPercent: 101, duration: 1.2, ease: "power3.inOut" }, "part");
      if (pic) tl.fromTo(pic, { scale: 1.035 }, { scale: 1, duration: 1.7, ease: "power2.out" }, "part");
      tl.addLabel("words", "part+=.3").to(lines, { y: 0, stagger: .1 }, "words").to(acts, { y: 0, stagger: .08 }, "words+=.16"); if (ribbon) tl.to(ribbon, { yPercent: 0, duration: 1.3 }, "words+=.2");
    }

    /* ---------- solid ground ---------- */
    const mm = gsap.matchMedia(); (d.fonts ? d.fonts.ready : Promise.resolve()).then(() => {
      ready = true; mm.add({ wide: "(min-aspect-ratio: 115/100)", tall: "(max-aspect-ratio: 115/100)" }, () => {
        $$(".ground").forEach(g => {                                         // the sun moves on: one long shadow travels over every wall
          const b = $(".sun b", g); if (b) gsap.fromTo(b, { xPercent: -26 }, { xPercent: 26, ease: "none", scrollTrigger: { trigger: g, start: "top bottom", end: "bottom top", scrub: 1 } });
        });
        $$(".arch").filter(a => $(".leaf", a)).forEach(a => {                  // plaster doors open on the film
          if (a.dataset.opened || a.getBoundingClientRect().top < innerHeight) return; a.classList.add("doors");
          gsap.timeline({ scrollTrigger: { trigger: a, start: "top 74%", once: true }, onComplete: () => a.classList.remove("doors") }).to($(".leaf-l", a), { rotationY: 96, duration: 1.7, ease: "power3.inOut" }, 0).to($(".leaf-r", a), { rotationY: -96, duration: 1.7, ease: "power3.inOut" }, .06).call(() => { a.dataset.opened = "1"; });
        });
        const pic = $(".foot-pic"); if (pic) gsap.fromTo(pic, { yPercent: -12 }, { yPercent: 0, ease: "none", scrollTrigger: { trigger: ".foot", start: "top bottom", end: "top 12%", scrub: 1 } });
        return () => $$(".doors").forEach(a => a.classList.remove("doors"));
      });
      $$(".ground [data-rise]").forEach(n => { if (n.getBoundingClientRect().top < innerHeight || !split) return; n.classList.add("wait"); ScrollTrigger.create({ trigger: n, start: "top 86%", once: true, onEnter: () => { n.classList.remove("wait"); rise(n); } }); });
      ScrollTrigger.refresh();
    });
    addEventListener("load", () => ScrollTrigger.refresh(), { once: true });

    if (Q.has("shot")) { const go = () => { const s = shots.find(k => k.name === Q.get("shot")); if (s) { measure(); goY(s.top + (s.len - vh) * (+Q.get("p") || 0)); } }; go(); addEventListener("load", go, { once: true }); }
    frame();
  }
  let begun = false; const go = w.__go = () => { if (!begun) { begun = true; start(); } };           // called by the last animation file, whether it arrived or failed
  d.readyState === "complete" ? go() : d.addEventListener("DOMContentLoaded", go);
})();
