/* The photo wall: filter, sort by hue, the lipstick spectrum, and the viewer. */
(function () {
  "use strict";
  var d = document, w = window, $ = function (s, c) { return (c || d).querySelector(s); }, $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  var wall = $("[data-wall]"); if (!wall) return;
  var shots = $$(".shot", wall), calm = w.matchMedia("(prefers-reduced-motion: reduce)").matches, bar = $("[data-bar]"), lips = $("[data-lips]"), count = $("[data-count]");
  var cats = ["bridal", "bridal-party", "formal-event", "editorial", "hair"], state = { filter: "all", sort: "hue" };
  var G = w.gsap, Flip = w.Flip; if (G && Flip) G.registerPlugin(Flip);

  function apply(moveTo) {
    var inView = shots.filter(function (s) { if (s.hidden) return false; var r = s.getBoundingClientRect(); return r.bottom > -200 && r.top < w.innerHeight + 200; });
    var snap = G && Flip && !calm && inView.length && inView.length < 60 ? Flip.getState(inView) : null, shown = 0;
    var order = shots.slice().sort(function (a, b) { return state.sort === "hue" ? a.dataset.n - b.dataset.n : cats.indexOf(a.dataset.cat) - cats.indexOf(b.dataset.cat) || a.dataset.n - b.dataset.n; });
    order.forEach(function (s) { var on = state.filter === "all" || s.dataset.cat === state.filter; s.hidden = !on; if (on) { s.classList.toggle("big", shown % 13 === 4); shown++; } wall.appendChild(s); });
    if (lips) $$("i", lips).forEach(function (i) { i.classList.toggle("off", state.filter !== "all" && i.dataset.cat !== state.filter); });
    if (count) count.textContent = shown + " photos";
    $$("[data-filter]", bar).forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filter === state.filter)); });
    $$("[data-sort]", bar).forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.sort === state.sort)); });
    if (moveTo) { var y = wall.getBoundingClientRect().top + w.scrollY - bar.offsetHeight; if (w.scrollY > y) w.scrollTo(0, y); }
    if (snap && !moveTo) Flip.from(snap, { duration: .6, ease: "power3.inOut", scale: true, stagger: .006, onEnter: function (els) { return G.fromTo(els, { scale: .6 }, { scale: 1, duration: .4 }); } });
    if (w.ScrollTrigger) w.ScrollTrigger.refresh();
  }
  if (bar) {
    bar.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; if (b.dataset.filter) { state.filter = b.dataset.filter; try { history.replaceState(null, "", b.dataset.filter === "all" ? location.pathname + location.search : "#" + b.dataset.filter); } catch (x) {} } else state.sort = b.dataset.sort; apply(w.scrollY > wall.offsetTop + 200); });
    var fromHash = function (go) { var h = location.hash.slice(1); if (cats.indexOf(h) < 0) return; state.filter = h; apply(); if (go) w.scrollTo(0, bar.offsetTop - 2); };
    fromHash(true); w.addEventListener("hashchange", function () { fromHash(true); });
  }

  /* the spectrum: run along it to find a photo by colour */
  if (lips) {
    var tubes = $$("i", lips), peek = d.createElement("img"), last = -1; peek.className = "lips-peek"; peek.alt = ""; peek.width = peek.height = 150; lips.appendChild(peek);
    var idx = function (e) { var r = lips.getBoundingClientRect(); return Math.max(0, Math.min(tubes.length - 1, Math.floor((e.clientX - r.left) / r.width * tubes.length))); };
    var over = function (e) { var i = idx(e); if (i === last) return; if (tubes[last]) tubes[last].classList.remove("on"); last = i; tubes[i].classList.add("on"); lips.classList.add("live"); var s = shots[i], im = $("img", s); peek.src = im.currentSrc || im.src; var r = lips.getBoundingClientRect(), x = (i + .5) / tubes.length * r.width; peek.style.left = Math.max(8, Math.min(r.width - 158, x - 75)) + "px"; };
    var out = function () { if (tubes[last]) tubes[last].classList.remove("on"); last = -1; lips.classList.remove("live"); };
    lips.addEventListener("pointermove", over); lips.addEventListener("pointerdown", over); lips.addEventListener("pointerleave", out);
    lips.addEventListener("click", function (e) { var s = shots[idx(e)]; if (s.hidden) { state.filter = "all"; apply(); } show(s); });
    if (G && !calm) G.from(tubes, { yPercent: 104, duration: .7, ease: "power3.out", stagger: { amount: .55 }, clearProps: "transform" });
  }

  /* graphite or colour */
  var tone = $("[data-tone]");
  if (tone) {
    tone.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; var c = "colour" in b.dataset; wall.classList.toggle("colour", c); $("[data-grey]", tone).setAttribute("aria-pressed", String(!c)); $("[data-colour]", tone).setAttribute("aria-pressed", String(c)); });
    if (w.matchMedia("(hover: none)").matches && !calm) { // on a phone the photo you stop on takes its colour back
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle("lit", e.isIntersecting); }); }, { rootMargin: "-42% 0px -42% 0px" }); shots.forEach(function (s) { io.observe(s); });
    }
  }

  /* viewer */
  var v = $("[data-view]"), pic = $("img", v), cap = $("figcaption", v), cur = null, back = null;
  var live = function () { return $$(".shot", wall).filter(function (s) { return !s.hidden; }); };
  function put(s) { cur = s; pic.src = s.href; pic.alt = $("img", s).alt; cap.textContent = $("img", s).alt; v.style.setProperty("--c", s.style.getPropertyValue("--c")); v.style.setProperty("--i", s.style.getPropertyValue("--i")); var l = live(), i = l.indexOf(s), n = l[(i + 1) % l.length]; if (n) new Image().src = n.href; }
  function show(s) { if (!v.showModal) { location.href = s.href; return; } back = s; put(s); v.showModal(); d.documentElement.style.overflow = "hidden"; }
  function step(k) { var l = live(), i = l.indexOf(cur); put(l[(i + k + l.length) % l.length]); }
  wall.addEventListener("click", function (e) { var s = e.target.closest(".shot"); if (!s || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); show(s); });
  $("[data-shut]", v).addEventListener("click", function () { v.close(); }); $("[data-prev]", v).addEventListener("click", function () { step(-1); }); $("[data-next]", v).addEventListener("click", function () { step(1); });
  v.addEventListener("keydown", function (e) { if (e.key === "ArrowRight") { e.preventDefault(); step(1); } if (e.key === "ArrowLeft") { e.preventDefault(); step(-1); } });
  v.addEventListener("close", function () { d.documentElement.style.overflow = ""; pic.removeAttribute("src"); var t = cur && !cur.hidden ? cur : back; if (t) { t.focus({ preventScroll: true }); t.scrollIntoView({ block: "nearest" }); } });
  var x0 = null, y0 = 0; v.addEventListener("pointerdown", function (e) { if (e.isPrimary) { x0 = e.clientX; y0 = e.clientY; } }); v.addEventListener("pointerup", function (e) { if (x0 == null) return; var dx = e.clientX - x0, dy = e.clientY - y0; x0 = null; if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) step(dx < 0 ? 1 : -1); });
  v.addEventListener("pointercancel", function () { x0 = null; });
})();
