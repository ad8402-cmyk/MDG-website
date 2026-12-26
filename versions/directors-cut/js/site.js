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
  const hold = on => {                                                       // behind an open menu or dialog nothing scrolls, no film runs, and nothing shifts where a scroll bar takes room
    root.style.scrollbarGutter = on && innerWidth > root.clientWidth ? "stable" : ""; d.body.style.overflow = on ? "hidden" : ""; if (lenis) on ? lenis.stop() : lenis.start(); films.hold(on);
  };

  /* ---------- whoever uses the keyboard sees every stop at once ---------- */
  addEventListener("keydown", e => { if (e.key === "Tab") root.classList.add("keys"); }); addEventListener("pointerdown", () => root.classList.remove("keys"));

  /* ---------- header and menu ---------- */
  const bar = $(".bar"), burger = $(".burger"), nav = $("#nav"), behind = $$("main, .foot, .skip");
  const condense = () => bar.classList.toggle("small", w.scrollY > 48);
  addEventListener("scroll", condense, { passive: true }); condense();
  function menu(open) {
    root.classList.toggle("menu", open); burger.setAttribute("aria-expanded", open); behind.forEach(n => { n.inert = open; }); hold(open); if (open) $("a", nav).focus({ preventScroll: true });
  }
  burger.addEventListener("click", () => menu(!has("menu")));
  addEventListener("keydown", e => { if (e.key === "Escape" && has("menu")) { menu(false); burger.focus(); } });
  matchMedia("(min-width: 1081px)").addEventListener("change", e => { if (e.matches && has("menu")) menu(false); });

  /* ---------- dialogs ---------- */
  let leave = null;
  function dialog(box, shut) {                                               // opens over everything, gives the focus back at the end
    const from = d.activeElement; box.showModal(); hold(true);
    const over = leave = () => { box.removeEventListener("close", over); leave = null; if (box.open) box.close(); hold(false); const to = shut && shut() || from; if (to && to.focus) to.focus({ preventScroll: true }); };
    box.addEventListener("close", over);
  }
  /* the browser may keep this page and show it again the way it was left: so nothing stays open, and nothing is seen closing on the way back */
  const atOnce = (n, f) => { n.style.transition = "none"; f(); void getComputedStyle(n).opacity; n.style.transition = ""; };
  addEventListener("pagehide", () => { if (leave) atOnce($("dialog[open]"), leave); if (has("menu")) atOnce(nav, () => menu(false)); });

  /* ---------- picture viewer: arrows, keys, swipe, neighbours loaded ahead ---------- */
  let viewer, list = [], at = 0, first = 0, opened = 0;
  function build() {
    viewer = el("dialog", "viewer", `<div class="v-pic"></div><div class="v-bar"><p class="v-cap" aria-live="polite"></p>
      <div class="v-nav"><button type="button" class="v-btn" data-by="-1" aria-label="Previous photo">${arrow("M14.5 5.5 8 12l6.5 6.5")}</button><span class="v-count"></span><button type="button" class="v-btn" data-by="1" aria-label="Next photo">${arrow("M9.5 5.5 16 12l-6.5 6.5")}</button></div>
      <button type="button" class="v-btn v-close" aria-label="Close">${arrow("M6.5 6.5l11 11M17.5 6.5l-11 11")}</button></div>`);
    viewer.setAttribute("aria-label", "Photos"); d.body.append(viewer);
    viewer.addEventListener("click", e => { const b = e.target.closest("button"); const t = performance.now() - opened; if (e.detail && t < (e.detail > 1 ? 1000 : 350)) return; if (!b) { if (!e.target.closest("img, .v-bar")) viewer.close(); return; } b.dataset.by ? show(at + +b.dataset.by) : viewer.close(); });
    viewer.addEventListener("keydown", e => { const by = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: list.length - 1 }[e.key]; if (by !== undefined) { e.preventDefault(); show(by); } });
    const pic = $(".v-pic", viewer); let x = null, y = 0;
    pic.addEventListener("pointerdown", e => { if (e.isPrimary) { x = e.clientX; y = e.clientY; } });
    addEventListener("pointerup", e => { if (x === null || !e.isPrimary) return; const dx = e.clientX - x, dy = e.clientY - y; x = null; if (viewer.open && Math.abs(dx) > 44 && Math.abs(dx) > 1.4 * Math.abs(dy)) { swiped = true; setTimeout(() => { swiped = false; }, 60); show(at + (dx < 0 ? 1 : -1)); } });
    pic.addEventListener("click", e => { if (swiped) e.stopPropagation(); }, true); pic.addEventListener("dragstart", e => e.preventDefault());
  }
  let swiped = false, coming = null;
  const words = a => (a.getAttribute("aria-label") || ($("img", a) || {}).alt || "").replace(/^Open the photo: /, "");
  function show(n) {
    at = (n + list.length) % list.length; const a = list[at], pic = $(".v-pic", viewer), img = coming = el("img"); img.alt = words(a); img.decoding = "async"; img.src = a.href;
    const soft = !calm && !!img.animate, go = () => $$("img", pic).forEach(o => { if (o === coming || o.leaves) return; o.leaves = true; if (!soft) return o.remove(); o.animate([{ opacity: 0 }], { duration: 300, easing: "ease-in-out", fill: "forwards" }).onfinish = () => o.remove(); });
    const late = setTimeout(go, 160), come = () => { clearTimeout(late); if (coming !== img) return; go(); pic.prepend(img); if (soft) img.animate([{ opacity: 0, transform: "scale(.985)" }, { opacity: 1, transform: "none" }], { duration: 420, easing: "cubic-bezier(.16,1,.3,1)" }); };
    (img.decode ? img.decode() : Promise.resolve()).then(come, come);         // if the next one is long in coming, the last one goes all the same
    const cap = words(a); $(".v-cap", viewer).textContent = cap.charAt(0).toUpperCase() + cap.slice(1); $(".v-count", viewer).textContent = `${at + 1} / ${list.length}`;
    $(".v-nav", viewer).hidden = list.length < 2; [1, -1].forEach(k => { new Image().src = list[(at + k + list.length) % list.length].href; });
  }
  const home = () => {                                                        // closed on another photo than it was opened with: the wall goes to the place of that photo
    const to = at !== first ? list[at] : null; if (!to || to.closest(".shot")) return to;
    const r = to.getBoundingClientRect(), y = r.top + r.height / 2 - (innerHeight + 66) / 2; if (r.height && (r.top < 80 || r.bottom > innerHeight - 8)) w.scrollTo({ top: Math.max(0, w.scrollY + y), behavior: "instant" });
    return to;
  };
  function open(a) {
    if (!viewer) build(); $(".v-pic", viewer).textContent = ""; list = $$(`a[data-view="${a.dataset.view}"]`).filter(n => { const li = n.closest("li"); return !li || !li.hidden; }); first = at = Math.max(0, list.indexOf(a)); show(at);
    opened = performance.now(); dialog(viewer, home);                             // the second half of a double click still belongs to the photo on the page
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
    const was = sound && sound.on; if (was) sound.hush(true); v.play().catch(() => {});
    dialog(box, () => { v.pause(); setTimeout(() => { v.removeAttribute("src"); v.load(); box.remove(); }, 400); if (was) sound.hush(false); });      // it may fade first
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
    const items = $$(".wall li:not(.end)"), note = $("[data-count]"); let going = null;
    filters.addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return; const cat = b.dataset.cat, same = b.getAttribute("aria-pressed") === "true"; if (same && going) return;
      $$("button", filters).forEach(n => n.setAttribute("aria-pressed", n === b));
      const run = () => { let n = 0; items.forEach(li => { li.hidden = cat !== "all" && li.dataset.cat !== cat; if (!li.hidden) n++; }); note.textContent = `${n} photos shown`; pack(); if (film) film.refresh(); };
      if (calm || same || !wall.animate) return run(); const from = getComputedStyle(wall).opacity; if (going) going.cancel();       // the old photos go, the new ones come; the page around them stands still
      going = wall.animate([{ opacity: from }, { opacity: 0 }], { duration: 150, easing: "ease-out", fill: "forwards" }); going.onfinish = () => { run(); going.cancel(); going = wall.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 420, easing: "ease-out" }); going.onfinish = () => { going = null; }; };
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
  if (keep("mdg-pause")) pause(true); matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", e => { if (e.matches) pause(true); });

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

  /* ---------- long jumps inside the page: a breath of light instead of a race through everything ---------- */
  const cut = el("div", "cut"), far = y => !calm && Math.abs(y) > innerHeight * 1.2; let pressed = null; d.body.append(cut);
  const lift = () => {                                                       // it lifts when the pictures under it are ready, but never keeps anyone waiting
    const here = $$("main img").filter(i => { const r = i.getBoundingClientRect(); return r.width && r.bottom > 0 && r.top < innerHeight; }).map(i => i.decode && i.decode());
    Promise.race([Promise.allSettled(here), new Promise(r => setTimeout(r, 500))]).then(() => setTimeout(() => cut.classList.remove("on"), 90));
  };
  const goY = y => { if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else w.scrollTo(0, y); };
  const topOf = n => n.getBoundingClientRect().top + w.scrollY;
  d.addEventListener("click", e => {
    const a = e.target.closest('a[href^="#"]'); if (!a || a.classList.contains("skip") || e.metaKey || e.ctrlKey) return; const to = d.getElementById(a.hash.slice(1)); if (!to) return; e.preventDefault(); if (location.hash !== a.hash) { history.pushState(null, "", a.hash); pressed = a; }      // before the jump, so that Back leads to the place it began
    const land = () => {                                                     // on a phone the pictures of a part stand above its words: then it is the words that count
      const h = $("h2,h3", to) || to, top = topOf(to) - (to.classList.contains("shot") ? 0 : 66), low = topOf(h) - 106; goY(Math.max(0, low - top > innerHeight * .4 ? low : top)); if (!h.hasAttribute("tabindex")) h.tabIndex = -1; h.focus({ preventScroll: true });
    };
    $$("img", to).forEach(i => { i.loading = "eager"; }); if (!far(to.getBoundingClientRect().top)) return land(); cut.classList.add("on"); const come = cut.getAnimations ? cut.getAnimations().map(a => a.finished) : []; Promise.race([Promise.allSettled(come), new Promise(r => setTimeout(r, 600))]).then(() => { land(); lift(); });
  });
  addEventListener("popstate", () => {                                       // Back and Forward inside the page arrive as softly, and the link that was pressed has the focus again
    const y = w.scrollY; requestAnimationFrame(() => {
      if (far(w.scrollY - y)) { cut.style.transition = "none"; cut.classList.add("on"); void cut.offsetWidth; cut.style.transition = ""; lift(); }
      if (pressed && !location.hash) { pressed.focus({ preventScroll: true }); pressed = null; }
    });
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
      /* the wheel over a long message moves the text. Text or page: whoever a turn of the wheel began with keeps it to the end, so neither runs away under the hand */
      let text = null, turned = 0;
      const virtualScroll = ({ deltaY: by, event: e }) => {
        if (e.type !== "wheel" || !by || e.ctrlKey) return true; const n = e.target.closest && e.target.closest("textarea"), room = n && (by > 0 ? n.scrollHeight - n.clientHeight - n.scrollTop > 1 : n.scrollTop > 0);
        if (e.timeStamp - turned > 400 || text && text !== n) text = room ? n : null; turned = e.timeStamp; if (text && !room) e.preventDefault(); return !text;
      };
      lenis = new Lenis({ lerp: .085, wheelMultiplier: .92, smoothWheel: true, autoRaf: false, anchors: false, virtualScroll, prevent: n => !!(n.closest && n.closest("dialog, .nav")) }); lenis.on("scroll", ScrollTrigger.update); if (leave || has("menu")) hold(true);
      addEventListener("keydown", e => { if (lenis.isScrolling === "smooth" && /^( |End|Home|Tab|Page(Up|Down)|Arrow(Up|Down))$/.test(e.key)) lenis.reset(); });      // these keys move the page themselves: the glide ends, their jump begins
    }
    gsap.ticker.lagSmoothing(0);

    /* ---------- shots ---------- */
    let vh = innerHeight, wide = !tall.matches;
    const num = (n, k, d_) => n.dataset[k] === undefined ? d_ : +n.dataset[k], lifts = new Map();
    const shots = $$(".shot").map(box => {
      const cam = (box.dataset.cam || "0 1").split(" ").map(Number), stage = $(".stage", box);
      const steps = $$(".step", box).map(n => ({ n, no: +n.dataset.step, a: num(n, "from", 0), b: num(n, "to", 1), lay: $(".lay", n), y: gsap.quickSetter($(".lay", n), "y", "px"), beats: $$(".beat", n).map(b => ({ n: b, a: num(b, "from", 0), b: num(b, "to", 1) })), on: n.classList.contains("on") }));
      return { box, stage, cam, name: box.dataset.shot, steps, stills: $$(".still", box), jump: $$(".jump button", box), links: $$("[data-rect]", box), slab: $(".slab", box), taps: null, still: 0, free: 0, near: box.classList.contains("near"), p: 0, h: 0, top: 0, len: 1 };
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
      if (st.on === on) { if (!on) st.due = 0; return; } const t = performance.now(), wait = on && s.steps.some(q => q !== st && (q.on || t - q.off < 300)) ? .3 : 0;       // the words of another stop are still going: these wait for them
      if (on && has("live") && !has("keys")) { const i = w.__set.info(); st.due = st.due || t; if (Math.abs(i.goal - i.s) > .3 && t - st.due < 900) return; }       // the camera is still far from this place: its words do not stand on another picture
      st.on = on; if (!on) st.off = t; st.n.style.transitionDelay = wait ? wait + "s" : ""; st.n.classList.toggle("on", on); if (on && ready) $$("[data-rise]", st.n).forEach((n, i) => rise(n, wait + .06 + i * .12));
    }
    function stillTo(s, i) {                                                  // the next still fades in over the last one, never through a hole
      const t = performance.now(), a = s.stills[s.still - 1], b = s.stills[i - 1]; if (s.still === i || a && b && t < s.free) return; s.free = t + 560; s.stills.forEach(n => n.classList.remove("was")); if (a) { a.classList.remove("on"); if (b) { a.classList.add("was"); setTimeout(() => a.classList.remove("was"), 620); } } if (b) b.classList.add("on"); s.still = i;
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
    const screens = new Map(); let reel = null, since = 0; reelPics.forEach(pic => $("img", pic).addEventListener("load", () => { const o = screens.get(pic); if (o) fit(o); })); afterLoad(() => { loaded = performance.now(); requestAnimationFrame(() => setTimeout(bring, 60)); });
    const alone = () => { if (!loaded) return false; if (flat) return true; const i = w.__set && w.__set.info ? w.__set.info() : {}; return Q.has("still") || !src || !!(i.why || i.dead) || performance.now() - loaded > 9000; };
    function fit(o) {                                                         // the arch moves and grows with the still
      const im = $("img", o.pic), W = im.offsetWidth, H = im.offsetHeight, up = /-tall\./.test(im.currentSrc), [nw, nh] = up ? [860, 1864] : [1920, 1080], k = Math.max(W / nw, H / nh), cs = getComputedStyle(im), m = cs.maskImage || cs.webkitMaskImage, dots = Math.min(devicePixelRatio || 1, 1.5); if (!W || !im.currentSrc) return;
      const [ox, oy] = cs.objectPosition.split(" ").map((v, i) => /%$/.test(v) ? parseFloat(v) / 100 * (i ? H - nh * k : W - nw * k) : parseFloat(v)), cut = up && o.pic.dataset.cut ? o.pic.dataset.cut.split(" ").map(Number) : null; o.box.style.cssText = `left:${im.offsetLeft}px;top:${im.offsetTop}px;width:${W}px;height:${H}px` + (m && m !== "none" ? `;-webkit-mask-image:${m};mask-image:${m}` : "");
      o.pic.dataset[up ? "tall" : "wide"].split(";").forEach((q, i) => {
        const [x, y, a, b] = q.split(" ").map(Number), c = o.parts[i], w_ = a * nw * k, h_ = b * nh * k; c.style.cssText = `left:${ox + x * nw * k}px;top:${oy + y * nh * k}px;width:${w_}px;height:${h_}px`; const A = c.width = Math.round(w_ * dots), B = c.height = Math.round(h_ * dots), e = Math.max(.5, 1.2 * k * dots), foot = B - 3.4 * k * dots, arch = c.arch = new Path2D(); arch.moveTo(e, foot); arch.lineTo(e, A / 2); arch.arc(A / 2, A / 2, A / 2 - e, Math.PI, 0); arch.lineTo(A - e, foot); arch.closePath();
        c.cut = null; if (cut) { c.cut = new Path2D(); c.cut.ellipse(cut[0] * A, cut[1] * B, cut[2] * A, cut[3] * B, 0, 0, 7); }
      }); draw(o);
    }
    function light(o, i) {                                                    // the still shows the first frame of the film as it looks in its place. Colour by colour: how strong is it there, and how much air lies over it?
      const im = $("img", o.pic), v = o.v, vw = v.videoWidth / o.parts.length, W = im.naturalWidth, H = im.naturalHeight, [x, y, a, b] = o.pic.dataset[/-tall\./.test(im.currentSrc) ? "tall" : "wide"].split(";")[i].split(" ").map(Number), c = el("canvas"), g = c.getContext("2d", { willReadFrequently: true });
      const sum = [0, 1, 2, 3, 4, 5].map(() => [0, 0]), rgb = f => `rgb(${k.map(f).map(q => Math.round(clamp(q) * 255)).join(" ")})`; let k; c.width = 32; c.height = 20;
      try {
        g.drawImage(im, (x + a * .2) * W, (y + b * .3) * H, a * .6 * W, b * .6 * H, 0, 0, 16, 20); g.drawImage(v, (i + .2) * vw, .3 * v.videoHeight, .6 * vw, .6 * v.videoHeight, 16, 0, 16, 20);
        g.getImageData(0, 0, 32, 20).data.forEach((q, n) => { if (n % 4 > 2) return; const t = sum[n % 4 + ((n >> 2) % 32 < 16 ? 0 : 3)]; t[0] += q / 320; t[1] += q * q / 320; });
      } catch (e) { return []; }
      const [still, reel_] = [0, 3].map(n => sum.slice(n, n + 3).map(([m, q]) => [m, Math.sqrt(Math.max(1, q - m * m))]));
      k = still.map(([m, s], n) => { const [fm, fs] = reel_[n], by = clamp(s / fs, .6, 1.6), air = m - by * fm; return air > 0 ? [by, air / 255] : [clamp(m / Math.max(1, fm), .6, 1.6), 0]; });
      return [["multiply", rgb(q => q[0])], ["color-dodge", rgb(q => 1 - 1 / Math.max(1, q[0]))], ["lighter", rgb(q => q[1])]];
    }
    function draw(o) {                                                        // one frame, in the light of the still, cut to the arch
      const v = o.v, n = o.parts.length, vw = v.videoWidth / n, from = $("img", o.pic).currentSrc; if (v.readyState < 2 || !vw) return; if (o.from !== from) { o.from = from; o.light = o.parts.map((c, i) => light(o, i)); }
      o.parts.forEach((c, i) => { const g = c.getContext("2d"), A = c.width, B = c.height; g.globalCompositeOperation = "source-over"; g.drawImage(v, i * vw, 0, vw, v.videoHeight, 0, 0, A, B); o.light[i].forEach(([how, col]) => { g.globalCompositeOperation = how; g.fillStyle = col; g.fillRect(0, 0, A, B); }); g.globalCompositeOperation = "destination-in"; g.fill(c.arch); if (c.cut) { g.globalCompositeOperation = "destination-out"; g.fill(c.cut); } });
    }
    function screen(pic) {
      let o = screens.get(pic); if (o) return o; const im = $("img", pic); if (!im.complete || !im.naturalWidth) return null;
      const v = player(small.matches ? pic.dataset.reelSmall : pic.dataset.reel); o = { pic, v, at: 0, box: el("div", "screens"), parts: pic.dataset.wide.split(";").map(() => el("canvas")) }; o.box.append(v, ...o.parts); screens.set(pic, o);
      v.addEventListener("error", () => { delete pic.dataset.reel; screens.delete(pic); o.box.remove(); }); pic.append(o.box); fit(o);
      if (screens.size > 3) for (const [k, q] of screens) if (k !== pic) { screens.delete(k); q.box.remove(); q.v.pause(); q.v.removeAttribute("src"); q.v.load(); break; }
      return o;
    }
    function reels(pic) {
      const t = performance.now(), want = pic && pic.dataset.reel && !calm && !thrifty && alone() ? pic : null;
      if (want !== reel) { const old = screens.get(reel); if (old) old.v.pause(); reel = want; since = t; } if (!reel || t - since < 240) return;
      const o = screen(reel); if (!o) return; const go = !has("paused") && !d.hidden && !films.held(); if (go && o.v.paused && !o.asked) { o.asked = true; o.v.play().then(() => { o.asked = false; }, () => setTimeout(() => { o.asked = false; }, 1500)); } else if (!go && !o.v.paused) o.v.pause();
      if (!o.v.paused && o.v.currentTime > 0 && t - o.at > 38) { o.at = t; draw(o); o.box.classList.add("plays"); }
    }

    let cur = null, loud = "", lastP = 0, aim = null;                        // aim: a name was pressed and the camera is on its way. Until it is there only this name is marked, and only its words may come
    function paper(y) {                                                       // the page flows: only the films need looking after
      let pic = null, most = .5; const m = y + innerHeight * .5, now = shots.find(s => m >= s.top && m < s.top + s.len), top = bar.offsetHeight;
      for (const n of reelPics) { const r = n.getBoundingClientRect(), part = (Math.min(r.bottom, innerHeight) - Math.max(r.top, top)) / Math.min(r.height, innerHeight - top); if (part > most) { most = part; pic = n; } }
      if (seen !== !!pic) { seen = !!pic; films.choose(); } reels(pic); if (w.__set && covered !== true) { covered = true; w.__set.cover(true); } if (sound) sound.mix(now ? now.name : "");
    }
    function frame() {
      const y = lastY = w.scrollY; let now = null; if (flat) return paper(y); if (aim && (Math.abs(y - aim.y) < 2 || performance.now() > aim.till)) aim = null;
      for (const s of shots) {
        const near = y + vh * 2.4 > s.top && y < s.top + s.len + vh * .8; if (near !== s.near) { s.near = near; s.box.classList.toggle("near", near); }
        if (s.top < y + vh - 1) now = s; if (!near) continue;
        s.h = clamp(1 - (s.top - y) / vh); s.p = clamp((y - s.top) / Math.max(1, s.len - vh)); const gone = s.next && s.next.top < y + vh * .96, came = s.h > s.come || !shots.indexOf(s);
        for (const st of s.steps) {
          const on = came && !gone && s.p >= st.a && (s.p < st.b || st.b === 1) && !(aim && aim.s === s && (aim.p < st.a || aim.p >= st.b)); turn(s, st, on);
          if (on || Math.abs(s.p - (st.a + st.b) / 2) < .3) { const t = st.a === 0 && !shots.indexOf(s) ? -s.p / st.b : .5 - (s.p - st.a) / (st.b - st.a), lift = Math.round(clamp(t, -1, .5) * vh * (wide ? .07 : .028) * 10) / 10; if (lifts.get(st) !== lift) { lifts.set(st, lift); st.y(lift); } }
          if (on && st.beats.length) { const two = !wide || low.matches; let any = st.beats.findIndex(b => s.p < b.b); if (any < 0) any = st.beats.length - 1; if (st.beat !== any) st.n.dataset.beat = st.beat = any; st.beats.forEach((b, i) => { const v = !two || i === any; if (b.on !== v) { b.on = v; b.n.classList.toggle("on", v); } }); }
        }
        const i = s.stills.length > 1 ? clamp(Math.floor(s.p * s.stills.length) + 1, 1, s.stills.length) : 1; stillTo(s, s.h > (s.walk ? .5 : 0) || !shots.indexOf(s) ? i : 0);
        if (s.slab && !wide && s.next) { const g = clamp(1 - (s.next.top - y) / vh), k = g ? Math.round(g * vh + clamp(g / .55) * s.slab.offsetHeight) : 0; if (s.sunk !== k) { s.sunk = k; s.slab.style.transform = k ? `translate3d(0,${k}px,0)` : ""; } }   // it sinks back as the walk goes on
        if (s.jump.length) { const k = aim && aim.s === s ? aim.i : clamp(Math.floor(s.p * s.jump.length), 0, s.jump.length - 1); if (s.k !== k) { s.k = k; s.jump.forEach((b, j) => j === k ? b.setAttribute("aria-current", "true") : b.removeAttribute("aria-current")); } const pl = s.h > .75 && s.top + s.len > y + 60; if (s.pl !== pl) { s.pl = pl; s.box.classList.toggle("playing", pl); } }
      }
      const atFoot = last && last.top < y + vh - 1, shown = !films.held() && (shots.some(s => s.top < y + vh + 320 && s.top + s.len > y - 320) || !!last && last.top < y + vh + 320); if (cur && cur !== now && cur.taps) cur.taps.forEach(o => { o.k = ""; o.t.style.cssText = ""; }); cur = now;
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
    let mine = null;                                                         // where the glide put the page last. If it is somewhere else now, a hand on the scroll bar, the search or a screen reader moved it: that counts
    gsap.ticker.add(t => { if (lenis) { if (mine !== null && Math.abs(w.scrollY - mine) > 1.5) lenis.reset(); lenis.raf(t * 1000); mine = lenis.isScrolling === "smooth" ? w.scrollY : null; } frame(); });
    shots.forEach(s => ScrollTrigger.create({ trigger: s.box, start: "top bottom", end: "bottom top" }));

    /* the five names under the arcade, and the keyboard: every stop can be reached without a wheel */
    const stop = (s, a, b) => s.top + (s.len - vh) * ((a + b) / 2);
    const glide = (s, i) => {                                                // stills change straight to the wanted one, the camera walks there
      const n = s.jump.length, y = stop(s, i / n, (i + 1) / n); if (!has("live")) return goY(y); aim = { s, i, p: (i + .5) / n, y, till: performance.now() + 2600 };
      if (lenis) lenis.scrollTo(y, { duration: clamp(.9 + Math.abs(y - w.scrollY) / vh * .35, 1.2, 2.2), easing: t => t < .5 ? 4 * t ** 3 : 1 - 4 * (1 - t) ** 3 }); else w.scrollTo({ top: y, behavior: "smooth" });
    };
    shots.forEach(s => s.jump.forEach((b, i) => b.addEventListener("click", () => glide(s, i)))); ["wheel", "touchstart", "keydown"].forEach(k => addEventListener(k, () => { aim = null; }, { passive: true }));
    const reach = to => {                                                    // the walk goes to where this link or this word can be seen
      const n = to.closest && to.closest(".step"), j = !n && !flat && shots.find(k => k.jump.includes(to)); if (j) { const i = j.jump.indexOf(to), m = j.jump.length, y = w.scrollY; if (!j.pl || y < j.top - 2 || y > j.top + j.len - vh + 2) { goY(stop(j, i / m, (i + 1) / m)); requestAnimationFrame(frame); } return; }
      if (!n || flat) return; const s = shots.find(k => k.box.contains(n)), st = s && s.steps.find(k => k.n === n); if (!st) return; s.stage.scrollTop = 0;
      const bt = st.beats.length && (!wide || low.matches) ? st.beats.find(b => b.n.contains(to)) : null, [a, b] = bt ? [bt.a, bt.b] : [st.a, st.b]; const y = w.scrollY, t = s.top + (s.len - vh) * a, u = s.top + (s.len - vh) * b;
      if (y < t - 2 || y > u + 2 || s.h < .98) goY(st.a === 0 && !shots.indexOf(s) && !bt ? 0 : stop(s, a, b)); requestAnimationFrame(frame);
    };
    d.addEventListener("focusin", e => reach(e.target));
    /* The browser's own search and links to a piece of text know the scene but not its steps. The search leaves the words it found selected when it is closed; the link still stands in the page's own timing entry. */
    let hand = 0; ["pointerdown", "pointermove", "pointerup"].forEach(k => addEventListener(k, () => { hand = performance.now(); }, { passive: true }));
    d.addEventListener("selectionchange", () => {
      const q = d.getSelection(), a = q && !q.isCollapsed && q.anchorNode.parentElement; if (a && a.closest(".step:not(.on), .beat:not(.on)") && performance.now() - hand > 900 && a.closest(".step") === (q.focusNode.parentElement || a).closest(".step")) reach(a);
    });
    const wish = ((performance.getEntriesByType("navigation")[0] || {}).name || "").split(":~:text=")[1], bare = t => t.toLowerCase().replace(/\s+/g, "");
    if (wish) try {                                                          // the browser goes to the scene more than once while the page loads: stay with the words until it is done, or until the visitor moves
      const q = bare(decodeURIComponent(wish.split("&")[0].replace("-,", "").split(",")[0])), holds = n => bare(n.textContent).includes(q), n = $$("main > :not(.shot), .step").find(holds), to = n && ($$(".beat", n).find(holds) || n);
      const till = new AbortController(), end = () => till.abort(), go = () => reach(to); if (to) { addEventListener("scroll", go, { signal: till.signal }); ["wheel", "touchstart", "pointerdown", "keydown"].forEach(k => addEventListener(k, end, { signal: till.signal, passive: true })); go(); afterLoad(() => { go(); setTimeout(end, 1500); }); }
    } catch (e) { /* then it stays with the scene */ }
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
