/* Home: runs the developer tray, and turns the lights on. */
import { Tray } from "./tray.js";
const d = document, w = window, root = d.documentElement, DR = w.DR, $ = (s, c = d) => c.querySelector(s);
const hero = $("[data-hero]"), pin = $(".hero-pin"), canvas = $(".hero-gl"), still = $(".still"), text = $(".hero-text"), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const CUT = .66;
let tray = null, p = 0, auto = .30, forced = null, paused = false, seen = true, raf = 0, last = 0, scale = 1, slow = 0, frames = 0, idle = 0, lastPt = null, lit = false, dirty = true;

const light = on => { if (on === lit) return; lit = on; root.classList.toggle("lit", on); if (on) { $(".ul").classList.add("drawn"); } if (tray) { tray.white = on ? 1 : 0; tray.burst = on ? .92 : 0; } dirty = true; wake(); };
const canGL = () => { if (DR.reduce || DR.save) return false; const c = d.createElement("canvas"), g = c.getContext("webgl2"); if (!g) return false; const ok = !!(g.getExtension("EXT_color_buffer_float") || g.getExtension("EXT_color_buffer_half_float")); const l = g.getExtension("WEBGL_lose_context"); l && l.loseContext(); return ok; };
const live = canGL(); root.classList.toggle("live", live); root.classList.toggle("flat", !live); if (!live) $(".ul").classList.add("drawn");

DR.cordHandler = () => { forced = !lit; light(forced); DR.setSafe(!forced); return true; };
if (root.classList.contains("safe")) forced = false;

DR.ticks.push((y, h) => { const total = hero.offsetHeight; root.classList.toggle("past", y > total - h + 24); root.classList.toggle("hero-on", y < total - 60); if (!live) return;
  p = clamp(y / Math.max(1, total - h), 0, 1); if (forced === null || (tray && !forced && !root.classList.contains("safe"))) light(p > CUT && !!tray); if (y > total) forced = root.classList.contains("safe") ? false : null; dirty = true; wake(); });

function size() { if (!tray) return; const W = pin.clientWidth, H = pin.clientHeight, cap = W < 800 ? 1.5 : 1.75; tray.layout(W, H, Math.min(w.devicePixelRatio || 1, cap) * scale, text.getBoundingClientRect().top - pin.getBoundingClientRect().top, Math.max(...[...text.querySelectorAll('h1 > span, p')].map(e => { const r = d.createRange(); r.selectNodeContents(e); return e.classList.contains('ul') ? 0 : r.getBoundingClientRect().right; })), 62); dirty = true; wake(); }
function wake() { if (tray && !raf && seen && !d.hidden) { last = performance.now(); raf = requestAnimationFrame(loop); } }
function loop(t) {
  raf = 0; const dt = Math.min(.05, (t - last) / 1000); last = t; if (!seen || d.hidden) return;
  if (!paused || tray.drops.length || dirty || tray.burst > .004) {
    if (!paused) { tray.time += dt; auto = Math.min(.66, auto + dt * .05); idle -= dt; if (idle < 0) { idle = 1.1 + Math.random() * 1.9; const a = [Math.random(), Math.random()]; tray.poke(a, a, .042, .0034, 0); } }
    tray.dev = clamp(auto + p / CUT * .85, 0, 1); tray.burst = tray.burst > .004 ? tray.burst * Math.exp(-dt * 6.5) : 0;
    const n = clamp(Math.round(dt * 120), 1, 3); for (let i = 0; i < n; i++) tray.step(paused ? 0 : 1);
    tray.render(); dirty = false;
    /* keep it fluid on slower phones: draw fewer pixels rather than fewer frames */
    if (dt > .026) slow++; if (++frames === 45) { if (slow > 24 && scale > .55) { scale *= .8; size(); tray.render(); /* resizing clears the canvas: redraw before it is shown */ } frames = slow = 0; }
  }
  if (!paused || dirty || tray.drops.length || tray.burst) raf = requestAnimationFrame(loop); 
}
function start() {
  const img = new Image(); img.src = "img/develop.webp";
  img.decode().then(() => {
    tray = new Tray(canvas, img); size(); tray.white = lit ? 1 : 0; for (let i = 0; i < 90; i++) { if (i % 22 === 4) { const a = [.25 + i * .006, .3 + (i * .37) % .5]; tray.poke(a, a, .042, .0034, 0); } tray.time += 1 / 120; tray.step(); } tray.dev = auto; tray.render(); root.classList.add("gl"); still.hidden = false; w.__tray = tray; DR.tick(); wake();
    w.addEventListener("resize", size); if (d.fonts) d.fonts.ready.then(size);
    canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); stop(); });
    new IntersectionObserver(es => { seen = es.pop().isIntersecting; wake(); }).observe(pin);
    d.addEventListener("visibilitychange", wake);
    pin.addEventListener("pointermove", e => { const r = pin.getBoundingClientRect(), a = tray.toTray((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height), b = lastPt || a, v = Math.hypot(a[0] - b[0], a[1] - b[1]); lastPt = a; if (v > .0015 && a[0] > -.05 && a[0] < 1.05) tray.poke(b, a, .040, Math.min(.0027, .0007 + v * .04), .030); if (paused) { dirty = true; wake(); } });
    pin.addEventListener("pointerleave", () => { lastPt = null; }); pin.addEventListener("pointerdown", e => { const r = pin.getBoundingClientRect(), a = tray.toTray((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); lastPt = a; tray.poke(a, a, .055, .005, .16); wake(); });
  }).catch(stop);
}
function stop() { tray = null; root.classList.remove("live", "gl", "lit"); root.classList.add("flat"); lit = false; still.hidden = true; $(".ul").classList.add("drawn"); DR.tick(); }
still.addEventListener("click", () => { paused = !paused; still.setAttribute("aria-pressed", String(paused)); still.setAttribute("aria-label", paused ? "Move the water" : "Still the water"); if (innerWidth > 860) still.textContent = paused ? "Move the water" : "Still the water"; dirty = true; wake(); });
if (live) { const go = () => (w.requestIdleCallback ? w.requestIdleCallback(start, { timeout: 700 }) : setTimeout(start, 120)); d.readyState === "complete" ? go() : w.addEventListener("load", go); }
/* for screenshots: DR.demo(developed 0-1, lights 0/1) */
DR.demo = (dev, on, steps = 60) => { paused = true; auto = dev; p = 0; forced = !!on; light(!!on); tray.burst = 0; for (let i = 0; i < steps; i++) { if (i % 26 === 3) { const a = [.2 + (i * .0137) % .65, .15 + (i * .021) % .7]; tray.poke(a, a, .042, .0038, 0); } tray.time += 1 / 120; tray.step(); } tray.dev = dev; tray.render(); };
DR.tick();
