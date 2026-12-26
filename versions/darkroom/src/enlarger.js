/* The enlarger: turn the focus until the projected picture is sharp, or look at it as a negative. */
const s = document.querySelector("[data-enl]"), r = s.querySelector("input"), b = s.querySelector("[data-neg]"), p = s.querySelector(".proj");
const DR = window.DR, set = v => { const o = Math.abs(v - 50) / 50; p.style.setProperty("--b", (o * o * 34 + o * 5).toFixed(2) + "px"); p.style.setProperty("--z", (1 + (v - 50) / 50 * .035 + o * .03).toFixed(4)); r.setAttribute("aria-valuetext", o < .06 ? "Sharp" : o < .4 ? "Slightly soft" : "Out of focus"); };
r.addEventListener("input", () => { p.classList.add("hand-on"); set(+r.value); });
b.addEventListener("click", () => { const on = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", String(on)); p.classList.toggle("negative", on); b.textContent = on ? "See the print" : "See the negative"; });
set(50);
/* the thumb rolls to the sharp point together with the picture */
if (!DR.reduce) { const t0 = performance.now(); r.value = 6; const go = t => { if (p.classList.contains("hand-on")) return; const k = Math.min(1, (t - t0) / 1700), e = 1 - Math.pow(1 - k, 3), over = Math.sin(k * Math.PI * 2.2) * (1 - k) * 12; r.value = 6 + 44 * e + over; if (k < 1) requestAnimationFrame(go); else r.value = 50; }; requestAnimationFrame(go); }
