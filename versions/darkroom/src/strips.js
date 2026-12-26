/* Services: strips of negatives. A line of light travels along each one as you pass, leaving positives behind it. */
const DR = window.DR, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ease = t => t * t * (3 - 2 * t);
if (!DR.reduce) [...document.querySelectorAll("[data-run]")].forEach((el, i) => {
  const inner = el.querySelector(".run-in"); let user = false, top, H, W, vw, last = -1; el.classList.add("neg-on");
  const measure = () => { const r = el.getBoundingClientRect(); top = r.top + scrollY; H = r.height; W = inner.scrollWidth; vw = el.clientWidth; last = -1; };
  measure(); addEventListener("resize", measure); addEventListener("load", measure); document.fonts && document.fonts.ready.then(measure);
  for (const e of ["pointerdown", "touchstart", "focusin", "wheel"]) el.addEventListener(e, ev => { if (e === "wheel" && Math.abs(ev.deltaX) <= Math.abs(ev.deltaY)) return; user = true; }, { passive: true });
  DR.ticks.push((y, h) => {
    const p = (y + h - top) / (h + H); if (p < -.2 || p > 1.2) return; const q = clamp(p, 0, 1); if (Math.abs(q - last) < .0004) return; last = q;
    const span = W - vw; if (!user) el.scrollLeft = i % 2 ? span * (1 - q) * .9 : span * q * .9;
    /* measured from the visible window, so the light always crosses in front of you */
    const start = i ? .20 : -.02, w = ease(clamp((q - start) / .46, 0, 1)); inner.style.setProperty("--w", (el.scrollLeft + w * (vw + 40) - 20).toFixed(1) + "px"); inner.classList.toggle("done", w >= 1);
  });
  el.addEventListener("scroll", () => { if (user) { last = -1; DR.tick(); } }, { passive: true });
});
DR.tick();
