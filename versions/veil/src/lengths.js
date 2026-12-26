// Services page, wide screens: the five materials drawn live in one canvas behind the panels.
import { Fabric } from "./fabric.js";
const box = document.querySelector(".lengths"), wide = matchMedia("(min-width:1001px)");
if (box && !window.__quiet && wide.matches) {
  const c = document.createElement("canvas"); c.setAttribute("aria-hidden", "true"); let f;
  try { f = new Fabric(c); } catch (e) { f = null; }
  if (f) {
    const A = [...box.querySelectorAll(".length")]; let on = false, raf = 0, still = window.__still && window.__still(), t = 3, last = 0, busy = 0, lx = -.55, ly = -.6, slow = 0, q = 1; box.prepend(c);
    const draw = () => { const b = box.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 1.5) * q, w = Math.round(b.width * d), h = Math.round(b.height * d); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } f.light[0] += (lx - f.light[0]) * .08; f.light[1] += (ly - f.light[1]) * .08; f.draw(A.map((a, i) => { const r = a.getBoundingClientRect(); return { m: +a.dataset.m, x: r.left - b.left, y: 0, w: r.width, h: b.height, ox: 40 - r.width / 2 + 145 }; }), t, d); };
    const tick = n => { raf = 0; if (!on || document.hidden) return; const dt = Math.min(.1, (n - last) / 1000); if (dt > .030 || busy > n) { if (dt > .07) { if (++slow > 40 && q > .5) { q *= .75; slow = 0; } } last = n; if (!still) t += dt; draw(); } if (!still || busy > n) raf = requestAnimationFrame(tick); };
    const wake = ms => { busy = performance.now() + (ms || 0); if (!raf && on) { raf = requestAnimationFrame(tick); } };
    new IntersectionObserver(e => { on = e[0].isIntersecting; if (on) { last = performance.now(); wake(300); } }).observe(box); addEventListener("lengths", () => wake(1500)); addEventListener("still", e => { still = e.detail; wake(100); }); addEventListener("resize", () => wake(300)); document.addEventListener("visibilitychange", () => wake(200));
    box.addEventListener("pointermove", e => { const b = box.getBoundingClientRect(); lx = -(.5 - (e.clientX - b.left) / b.width) * 1.5; ly = -.25 - .6 * (1 - (e.clientY - b.top) / b.height); wake(700); }, { passive: true });
    draw(); box.classList.add("live"); window.__fabric = { draw, set: x => { t = x; draw(); } };
  }
}
