/* Shared behaviour: header, menu, the light cord, pencil marks, test-strip reveals, negatives, viewer. */
const d = document, w = window, root = d.documentElement;
const $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const mq = q => w.matchMedia(q).matches;
const reduce = mq("(prefers-reduced-motion: reduce)");
const save = !!(navigator.connection && navigator.connection.saveData);
const DR = w.DR = { reduce, save, ticks: [], cordHandler: null };

/* one scroll/resize tick for everything */
let queued = false;
const run = () => { queued = false; const y = w.scrollY, h = w.innerHeight; for (const f of DR.ticks) f(y, h); };
DR.tick = () => { if (!queued) { queued = true; requestAnimationFrame(run); } };
w.addEventListener("scroll", DR.tick, { passive: true }); w.addEventListener("resize", DR.tick); w.addEventListener("load", DR.tick);

/* header steps aside when you scroll down, returns when you scroll up */
{ const top = $("[data-top]"); let last = w.scrollY;
  DR.ticks.push(y => { if (Math.abs(y - last) < 6) return; top.classList.toggle("up", y > last && y > 260 && !root.classList.contains("hero-on")); last = y; }); }

/* menu */
{ const m = $(".menu"), b = $(".menu-btn");
  if (m && m.showModal) {
    b.addEventListener("click", () => { m.showModal(); b.setAttribute("aria-expanded", "true"); root.style.overflow = "hidden"; });
    m.addEventListener("close", () => { b.setAttribute("aria-expanded", "false"); root.style.overflow = ""; b.focus(); });
    $(".menu-x").addEventListener("click", () => m.close());
    $$("a", m).forEach(a => a.addEventListener("click", () => m.close()));
  } }

/* the cord: white light or safelight, on every page */
DR.setSafe = on => {
  root.classList.toggle("safe", on); $$("[data-cord]").forEach(c => c.setAttribute("aria-pressed", String(on)));
  try { on ? sessionStorage.setItem("safe", "1") : sessionStorage.removeItem("safe"); } catch (e) {}
};
$$("[data-cord]").forEach(c => {
  const text = $(".cord-text", c); c.setAttribute("aria-label", "Darkroom safelight"); let y0 = null, pulled = 0, raf = 0;
  const spring = () => { cancelAnimationFrame(raf); if (reduce) { c.style.removeProperty("--pull"); return; }
    let x = pulled, v = 0, s = 0, sv = 26, t = performance.now(); pulled = 0;
    const go = n => { const dt = Math.min(.03, (n - t) / 1000); t = n; v += (-420 * x - 13 * v) * dt; x += v * dt; sv += (-60 * s - 1.8 * sv) * dt; s += sv * dt;
      c.style.setProperty("--pull", (1 + x).toFixed(4)); c.style.setProperty("--sw", s.toFixed(2) + "deg"); text.style.transform = `translate(${(-s * 3).toFixed(1)}px,${(x * 196).toFixed(1)}px)`;
      if (Math.abs(x) + Math.abs(v) + Math.abs(s) + Math.abs(sv) > .05) raf = requestAnimationFrame(go); else { c.style.removeProperty("--pull"); c.style.removeProperty("--sw"); text.style.transform = ""; } };
    raf = requestAnimationFrame(go); };
  c.addEventListener("pointerdown", e => { y0 = e.clientY; c.setPointerCapture(e.pointerId); cancelAnimationFrame(raf); });
  c.addEventListener("pointermove", e => { if (y0 === null) return; pulled = Math.max(0, Math.min(.3, (e.clientY - y0) / 260)); c.style.setProperty("--pull", 1 + pulled); text.style.transform = `translateY(${pulled * 196}px)`; });
  const up = () => { y0 = null; }; c.addEventListener("pointerup", up); c.addEventListener("pointercancel", () => { up(); spring(); });
  c.addEventListener("click", () => { if (!pulled) pulled = .12; spring(); if (!(DR.cordHandler && DR.cordHandler())) DR.setSafe(!root.classList.contains("safe")); });
});
try { if (sessionStorage.getItem("safe")) DR.setSafe(true); } catch (e) {}

/* pencil marks draw, prints expose, as they come into view */
const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add("drawn"); io.unobserve(x.target); } }), { rootMargin: "0px 0px -18% 0px", threshold: .35 });
DR.draw = el => io.observe(el);
$$(".fr:has(.gp), [data-test], [data-draw]").forEach(DR.draw);

/* the four quotes: a test strip that steps up to the right exposure */
$$("[data-bands] .band").forEach((b, i) => {
  if (reduce) return b.classList.add("s3");
  new IntersectionObserver((es, o) => { if (es.some(x => x.isIntersecting)) { o.disconnect(); [1, 2, 3].forEach(n => setTimeout(() => b.classList.add("s" + n), 240 + n * 330 + (3 - i) * 40)); } }, { threshold: .4 }).observe(b);
});

/* negatives slide through a gate of light and come out positive */
$$("[data-gate]").forEach(sec => {
  if (reduce || w.innerHeight < 420) return; root.classList.add("scrub");
  const pin = $(".gate-pin", sec), track = $(".gate-track", sec), pics = $$(".neg-pic", sec), pos = $$(".neg-p", sec); let W, vw, xs, top, run, on = false;
  const measure = () => { vw = w.innerWidth; track.style.transform = ""; pin.scrollLeft = 0; W = track.scrollWidth; xs = pics.map(p => { const r = p.getBoundingClientRect(); return [r.left - pin.getBoundingClientRect().left, r.width]; }); const r = sec.getBoundingClientRect(); top = r.top + w.scrollY; run = r.height - w.innerHeight; };
  measure(); w.addEventListener("resize", measure); w.addEventListener("load", measure); if (d.fonts) d.fonts.ready.then(measure);
  DR.ticks.push((y, h) => { const near = y > top - h * 1.2 && y < top + run + h * 1.2; if (!near && !on) return; on = near;
    const p = Math.max(0, Math.min(1, (y - top) / run)), tx = -(W - vw) * p, a = vw * (vw < 860 ? .10 : .26), b = vw * (vw < 860 ? .90 : .76);
    track.style.transform = `translate3d(${tx.toFixed(1)}px,0,0)`;
    xs.forEach(([x, wd], i) => { const L = Math.max(0, Math.min(wd, a - x - tx)), R = Math.max(0, Math.min(wd, x + tx + wd - b)); pos[i].style.clipPath = L + R >= wd ? "inset(0 0 0 100%)" : `inset(0 ${R.toFixed(1)}px 0 ${L.toFixed(1)}px)`; }); });
  sec.addEventListener("focusin", e => { const li = e.target.closest(".neg"); pin.scrollLeft = 0; if (!li || !e.target.matches(":focus-visible")) return; const i = $$(".neg", sec).indexOf(li); w.scrollTo({ top: top + run * Math.max(0, Math.min(1, (xs[i][0] + xs[i][1] / 2 - vw / 2) / (W - vw))), behavior: "auto" }); });
  pin.addEventListener("scroll", () => { pin.scrollLeft = 0; });
});

/* showreel */
$$("[data-reel]").forEach(r => { const v = $("video", r), b = $(".reel-btn", r); let user = false;
  const label = () => { b.textContent = v.paused ? "Play" : "Pause"; }; v.addEventListener("play", label); v.addEventListener("pause", label);
  b.addEventListener("click", () => { user = true; v.paused ? v.play() : v.pause(); });
  new IntersectionObserver(es => { const on = es.pop().isIntersecting; if (!on && !v.paused) { v.pause(); } else if (on && !user && !reduce && !save) v.play().catch(() => {}); }, { threshold: .35 }).observe(v); });

/* viewer: every photo link opens in it, arrows and swipes move along, focus goes back where it was */
{ const V = $(".viewer"); if (V && V.showModal) {
  const img = $("img", V), cap = $(".v-cap", V), n = $(".v-n", V), stage = $(".v-stage", V); let set = [], i = 0, from = null, token = 0;
  const show = k => { i = (k + set.length) % set.length; const a = set[i], t = ++token, al = $("img", a).alt, W = +a.dataset.w, H = +a.dataset.h, k0 = Math.min(stage.clientWidth / W, stage.clientHeight / H, 1.6);
    img.width = Math.round(W * k0); img.height = Math.round(H * k0); img.alt = al; img.src = $("img", a).currentSrc || $("img", a).src; cap.textContent = al; n.textContent = `${i + 1} of ${set.length}`;
    const big = new Image(); big.src = Math.max(img.width, img.height) * (w.devicePixelRatio || 1) > 1500 && !save ? a.href : a.dataset.l; big.decode().then(() => { if (t === token) img.src = big.src; }).catch(() => {});
    const nx = set[(i + 1) % set.length]; if (!save) new Image().src = nx.dataset.l; };
  DR.open = a => { const scope = a.closest("[data-set], .table") || d; set = $$("a[data-l]", scope).filter(x => !x.closest("[hidden]")); from = a; V.showModal(); root.style.overflow = "hidden"; show(set.indexOf(a));
    if (!reduce) { const r = a.getBoundingClientRect(), s = stage.getBoundingClientRect(), k = Math.max(.05, r.height / Math.max(1, img.height)); img.animate([{ transform: `translate(${r.left + r.width / 2 - s.left - s.width / 2}px,${r.top + r.height / 2 - s.top - s.height / 2}px) scale(${k})` }, { transform: "none" }], { duration: 420, easing: "cubic-bezier(.2,.8,.2,1)" }); } };
  d.addEventListener("click", e => { const a = e.target.closest && e.target.closest("a[data-l]"); if (!a || e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || e.button) return; e.preventDefault(); DR.open(a); });
  V.addEventListener("close", () => { root.style.overflow = ""; token++; const back = set[i] && set[i] !== from ? set[i] : from; back && back.focus({ preventScroll: !!back.closest(".drag .table") }); });
  $(".v-x", V).addEventListener("click", () => V.close()); $(".v-prev", V).addEventListener("click", () => show(i - 1)); $(".v-next", V).addEventListener("click", () => show(i + 1));
  V.addEventListener("keydown", e => { if (e.key === "ArrowRight") show(i + 1); else if (e.key === "ArrowLeft") show(i - 1); else if (e.key === "Home") show(0); else if (e.key === "End") show(set.length - 1); else return; e.preventDefault(); });
  let x0 = null, y0; stage.addEventListener("pointerdown", e => { x0 = e.clientX; y0 = e.clientY; }); img.addEventListener("dragstart", e => e.preventDefault());
  V.addEventListener("pointermove", e => { if (x0 !== null) img.style.translate = `${e.clientX - x0}px`; });
  const end = e => { if (x0 === null) return; const dx = e.clientX - x0, dy = Math.abs(e.clientY - y0); x0 = null; img.style.translate = ""; if (e.type === "pointerup" && Math.abs(dx) > 48 && Math.abs(dx) > dy) show(i + (dx < 0 ? 1 : -1)); };
  V.addEventListener("pointerup", end); V.addEventListener("pointercancel", end);
} }
DR.tick();
