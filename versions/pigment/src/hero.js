/* Home screen: lays the powder out around the real headline and photograph, plays the burst, and turns the pointer into a brush. */
import { createPowder } from "./powder.js";

const d = document, w = window, root = d.documentElement;
const stage = d.querySelector("[data-powder]");
const still = w.matchMedia("(prefers-reduced-motion: reduce)").matches, save = navigator.connection && navigator.connection.saveData;

if (stage && !save) start();

function start() {
  const canvas = stage.querySelector("canvas"), photoEl = stage.querySelector("[data-powder-photo]"), lines = [...stage.querySelectorAll("[data-letter]")], keep = [...stage.querySelectorAll("[data-clear]")];
  const mono = stage.dataset.powder === "graphite", small = w.innerWidth < 760, cap = small ? 1.5 : 1.75;
  let P;
  try { P = createPowder(canvas, { small, shine: mono ? .35 : 1, keep: /[?&]grab/.test(location.search) }); } catch (e) { if (/[?&]debug/.test(location.search)) console.warn(e); P = null; }
  const off = () => { root.classList.add("powder-off"); root.classList.remove("powder-on"); const b = d.querySelector("[data-dust]"); if (b) b.hidden = true; };
  if (!P) { off(); return; }
  canvas.addEventListener("webglcontextlost", () => { off(); canvas.hidden = true; });
  const css = n => getComputedStyle(root).getPropertyValue(n).trim();
  const colours = now => P.colours(mono ? ["#4d4e55", "#74767e", "#1a1a1e"] : [css("--p1"), css("--p2"), css("--p3")], now);

  let W, H, box, ph, seen = true, raf = 0, last = 0, ghosts = [];
  const rel = r => [r.left - box.left, r.top - box.top, r.width, r.height];

  function letters() {
    const c = d.createElement("canvas"), k = .5; c.width = Math.ceil(W * k); c.height = Math.ceil(H * k);
    const x = c.getContext("2d"); x.fillStyle = "#000"; x.fillRect(0, 0, c.width, c.height); x.globalCompositeOperation = "lighter";
    const glyphs = [];
    lines.forEach(el => {
      const st = getComputedStyle(el), font = `${st.fontWeight} ${parseFloat(st.fontSize) * k}px ${st.fontFamily}`; x.font = font;
      const asc = x.measureText("M").fontBoundingBoxAscent, tw = d.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
      while ((n = tw.nextNode())) for (let i = 0; i < n.data.length; i++) { if (!n.data[i].trim()) continue;
        const r = d.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect(); glyphs.push([font, n.data[i], (b.left - box.left) * k, (b.top - box.top) * k + asc, parseFloat(st.fontSize), el.classList.contains("mid")]); }
    });
    const off = 4000, caught = glyphs.filter(g => !g[5] && g[4] > (small ? 80 : 120));
    x.fillStyle = "#000"; x.shadowColor = "#0f0";
    caught.forEach(g => { x.font = g[0]; x.shadowBlur = g[4] * .055; x.shadowOffsetX = off + g[4] * .028; x.shadowOffsetY = -g[4] * .03; x.fillText(g[1], g[2] - off, g[3]); });
    x.shadowColor = "transparent"; x.shadowBlur = 0; x.shadowOffsetX = x.shadowOffsetY = 0;
    x.globalCompositeOperation = "multiply"; x.fillStyle = "#f0f"; glyphs.forEach(g => { x.font = g[0]; x.fillText(g[1], g[2], g[3]); });
    x.globalCompositeOperation = "lighter"; x.fillStyle = "#f00"; glyphs.forEach(g => { x.font = g[0]; x.fillText(g[1], g[2], g[3]); if (g[5] || g[4] <= (small ? 80 : 120)) { x.strokeStyle = "#f00"; x.lineWidth = g[4] * .09 * k; x.lineJoin = "round"; x.strokeText(g[1], g[2], g[3]); } });
    keep.forEach(el => { const r = rel(el.getBoundingClientRect()); x.fillStyle = "#f0f"; const up = small ? -14 : 8; if (!small) { x.shadowColor = "#f0f"; x.shadowBlur = 34 * k; x.shadowOffsetX = off; x.fillRect((r[0] - 12) * k - off, (r[1] - up) * k, (r[2] + 24) * k, (r[3] + up + 8) * k); x.shadowColor = "transparent"; x.shadowBlur = x.shadowOffsetX = 0; } x.fillRect((r[0] - 12) * k, (r[1] - up) * k, (r[2] + 24) * k, (r[3] + up + 8) * k); });
    P.mask(c);
  }
  function measure() {
    box = stage.getBoundingClientRect(); W = Math.round(box.width); H = Math.round(box.height);
    ph = photoEl ? rel(photoEl.getBoundingClientRect()) : [0, 0, W, H];
    P.resize(W, H, Math.min(w.devicePixelRatio || 1, cap)); P.photo(ph); letters();
  }
  /* the finger that wipes the photograph clear after the powder lands */
  const wipes = () => { const [x, y, a, b] = ph, r = Math.min(a, b) * .15, at = (u, v) => [x + a * u, y + b * v];
    const paths = (stage.dataset.strokes || "").split("|").map(s => s.trim().split(/\s+/).map(q => at(...q.split(",").map(Number)))).filter(q => q.length > 1);
    return paths.map(pts => ({ pts, r })); };
  const along = (pts, t) => { // Catmull-Rom through the points
    const n = pts.length - 1, f = Math.min(t, .9999) * n, i = Math.floor(f), u = f - i, p = k => pts[Math.max(0, Math.min(n, k))], a = p(i - 1), b = p(i), c = p(i + 1), e = p(i + 2);
    return [0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * u * u * u)); };
  function ghostStep(dt) {
    if (!ghosts.length) return false;
    const g = ghosts[0]; if (g.wait > 0) { g.wait -= dt; return true; }
    const t0 = g.t, t1 = Math.min(1, t0 + dt / g.dur); g.t = t1; const ez = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2, n = Math.max(1, Math.ceil((t1 - t0) * 26));
    for (let i = 0; i < n; i++) { const a = along(g.pts, ez(t0 + (t1 - t0) * i / n)), b = along(g.pts, ez(t0 + (t1 - t0) * (i + 1) / n)); P.stroke(a[0], a[1], b[0], b[1], g.r, 1, .12); }
    if (t1 >= 1) { ghosts.shift(); P.lift(); } return true;
  }
  const queue = (wait, dur) => { ghosts = wipes().map((g, i) => ({ ...g, t: 0, wait: i ? .02 : wait, dur })); };

  function tick(now) {
    raf = 0; const dt = Math.min(.04, last ? (now - last) / 1000 : .016); last = now;
    const g = ghostStep(dt), m = P.step(dt); if ((g || m) && seen && !d.hidden) raf = requestAnimationFrame(tick); else last = 0;
  }
  const wake = () => { if (!raf && seen && !d.hidden) raf = requestAnimationFrame(tick); };
  const origin = () => ph[3] > H * .8 ? [ph[0] + ph[2] * .1, H * .62] : [W * .5, ph[1] + ph[3] * .35];
  function rest() { P.settle(...origin()); wipes().forEach(g => { for (let i = 0; i < 40; i++) P.stroke(...along(g.pts, i / 40), ...along(g.pts, (i + 1) / 40), g.r, 1, .12); P.lift(); }); P.step(0); }
  function burst(x, y) { const o = origin(); P.burst(x == null ? o[0] : x, y == null ? o[1] : y); queue(1.02, .85); wake(); }

  measure(); colours(true);
  if (still) rest(); else burst();
  root.classList.add("powder-on");
  // fonts arriving late move the letters
  d.fonts && d.fonts.ready.then(() => { letters(); if (still) rest(); });

  let rt, bw = W; w.addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(() => { const b = stage.getBoundingClientRect(); if (Math.round(b.width) === W && Math.round(b.height) === H) return; const wide = Math.round(b.width) !== bw; bw = Math.round(b.width); if (!wide && small) return; ghosts = []; measure(); rest(); }, 180); });
  new IntersectionObserver(es => { seen = es[0].isIntersecting; if (seen && (P.busy || ghosts.length)) wake(); }).observe(stage);
  d.addEventListener("visibilitychange", () => { if (!d.hidden && (P.busy || ghosts.length)) wake(); });

  /* the brush */
  let px = null, py, pid = null; const R = small ? 34 : 46;
  const at = e => { const b = stage.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
  stage.addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse" && e.pointerId !== pid) return;
    const [x, y] = at(e); if (px == null) { px = x; py = y; return; }
    const L = Math.hypot(x - px, y - py); if (L < 3) return; if (L < 500) P.stroke(px, py, x, y, R * (1 + Math.min(.5, L / 160)), e.buttons ? 1 : .8);
    px = x; py = y; if (e.pointerType === "mouse") P.glint((x / W - .5) * .5, (.5 - y / H) * .5); wake();
  }, { passive: true });
  stage.addEventListener("pointerdown", e => { if (e.pointerType === "mouse") return; pid = e.pointerId; [px, py] = at(e); });
  ["pointerup", "pointercancel", "pointerleave"].forEach(n => stage.addEventListener(n, e => { if (e.pointerType === "mouse" && n !== "pointerleave") return; pid = px = null; P.lift(); }));

  d.addEventListener("mdg:shade", e => { if (mono) return; const b = e.detail && e.detail.from; colours(still); if (still) { rest(); return; }
    if (b) { const s = stage.getBoundingClientRect(); burst(Math.max(0, Math.min(W, b[0] - s.left)), Math.max(0, Math.min(H, b[1] - s.top))); } else wake(); });
  d.addEventListener("mdg:dust", () => { if (still) rest(); else burst(); });

  /* for tests: freeze real time and move the scene by hand */
  w.__pigment = { P, stop() { cancelAnimationFrame(raf); raf = 1; }, play(s, fps = 30) { for (let i = 0; i < s * fps; i++) { ghostStep(1 / fps); P.step(1 / fps); } P.draw(); P.gl.finish(); }, burst: () => { const o = origin(); P.clear(); P.burst(...o); queue(1.02, .85); }, rest, idle: () => !raf };
}
