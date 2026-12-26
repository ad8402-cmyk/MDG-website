// Page behaviour: header, menu, embroidery, tulle over photographs, viewer, filter, and the loading of the veil itself.
import { MOTIFS, WHITE, PEARL, INK, sew } from "./embroidery.js";
const D = document, R = D.documentElement, $ = (s, c = D) => c.querySelector(s), $$ = (s, c = D) => [...c.querySelectorAll(s)];
const quiet = matchMedia("(prefers-reduced-motion: reduce)").matches || !!(navigator.connection && navigator.connection.saveData), night = R.classList.contains("night-page");
if (quiet) R.classList.add("quiet");
let veil = null, still = false; try { still = localStorage.getItem("veil-still") === "1"; } catch (e) { }

/* header: slips away while you read, returns when you turn back */
const top = $(".top"); let ly = scrollY; const onScroll = () => { const y = scrollY, h = innerHeight; if (!R.classList.contains("menu-open")) { top.classList.toggle("away", y > ly && y > 90); if (Math.abs(y - ly) > 4 || y < 20) { top.classList.toggle("solid", y > ($(".hero") ? h * 1.2 : 24)); } const f = $(".filter"); if (f) { f.classList.toggle("stuck", f.getBoundingClientRect().top < 90); f.style.top = top.classList.contains("away") || y < 90 ? "0" : top.offsetHeight + "px"; } } ly = y; };
addEventListener("scroll", onScroll, { passive: true }); onScroll();

/* menu: the veil drops and becomes the curtain behind the words */
const mb = $(".menu-btn"), menu = $("#menu"), others = [$("main"), $(".foot"), $(".still"), $(".skip")];
function setMenu(open) { if (open === R.classList.contains("menu-open")) return; R.classList.toggle("menu-open", open); mb.setAttribute("aria-expanded", open); others.forEach(o => o && (o.inert = open)); if (veil) veil.menu(open); if (open) { top.classList.remove("away"); const a = $("a", menu); setTimeout(() => a.focus({ preventScroll: true }), 60); } else mb.focus({ preventScroll: true }); }
mb.addEventListener("click", () => setMenu(!R.classList.contains("menu-open")));
D.addEventListener("keydown", e => { if (e.key === "Escape") setMenu(false); if (e.key === "Tab" && R.classList.contains("menu-open")) { const f = [$(".logo", top), mb, ...$$("a", menu)], i = f.indexOf(D.activeElement); e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus(); } });
menu.addEventListener("click", e => { const a = e.target.closest("a"); if (a && a.getAttribute("href").startsWith("tel:") === false && a.getAttribute("aria-current")) { e.preventDefault(); setMenu(false); scrollTo({ top: 0, behavior: quiet ? "auto" : "smooth" }); } });

/* embroidery that sews itself as it comes into the window, one stitch after another */
const hoops = $$("[data-stitch]").map(el => ({ el, c: D.createElement("canvas"), done: 0, want: 0, on: false }));
function thread(h) {
  const w = h.el.clientWidth, H = h.el.clientHeight; if (!w || !H || (w === h.w && H === h.h)) return; h.w = w; h.h = H; const d = Math.min(2, devicePixelRatio || 1); h.c.width = w * d; h.c.height = H * d; h.g = h.c.getContext("2d"); h.g.scale(d, d); const had = h.s ? h.done / h.s.length : 0;
  h.s = MOTIFS[h.el.dataset.stitch](w, H, h.el.hasAttribute("data-accent")); h.pal = night ? INK : /line|frame/.test(h.el.dataset.stitch) ? PEARL : WHITE; h.done = 0; sewTo(h, Math.round(had * h.s.length)); if (!h.c.parentNode) h.el.append(h.c);
}
const sewTo = (h, n) => { for (; h.done < n && h.done < h.s.length; h.done++) sew(h.g, h.s[h.done], h.pal); };
let sewing = 0; function needle() { sewing = 0; let more = false; for (const h of hoops) { if (!h.on || !h.s) continue; const r = h.el.getBoundingClientRect(), p = Math.min(1, Math.max(0, (innerHeight * .96 - r.top) / Math.min(innerHeight * .62, r.height + innerHeight * .34))); h.want = Math.max(h.want, Math.round(p * h.s.length)); if (h.done < h.want) { sewTo(h, Math.min(h.want, h.done + Math.max(3, Math.ceil(Math.min(40, (h.want - h.done) * .06))))); more = more || h.done < h.want; } } if (more) sewing = requestAnimationFrame(needle); }
const ply = () => { if (!sewing) sewing = requestAnimationFrame(needle); };
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver(es => { for (const e of es) { const h = hoops.find(h => h.el === e.target); h.on = e.isIntersecting; if (h.on) { thread(h); if (quiet) sewTo(h, 1e9); else ply(); } } }, { rootMargin: "80px" }); hoops.forEach(h => io.observe(h.el));
  if (!quiet) { addEventListener("scroll", ply, { passive: true });
    /* photographs come up through tulle */
    const lift = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { const f = e.target, i = $("img", f); lift.unobserve(f); const go = () => requestAnimationFrame(() => f.classList.add("seen")); i.complete ? go() : (i.addEventListener("load", go, { once: true }), i.addEventListener("error", go, { once: true })); setTimeout(() => { const n = $(".net", f); if (n) n.remove(); }, 6000); } }, { rootMargin: "0px 0px -22% 0px" });
    $$(".through").forEach(f => { if (f.getBoundingClientRect().top < innerHeight * .5) return; const n = D.createElement("i"); n.className = "net"; n.setAttribute("aria-hidden", "true"); f.append(n); lift.observe(f); });
  }
}
let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(() => hoops.forEach(h => h.s && (thread(h), quiet && sewTo(h, 1e9))), 200); });

/* blind embossing turns with the light */
const inv = $(".inv"); if (inv && !quiet) { let q = 0; addEventListener("pointermove", e => { if (q) return; q = requestAnimationFrame(() => { q = 0; $(".emboss").style.setProperty("--tilt", (e.clientX / innerWidth).toFixed(2)); }); }, { passive: true }); }

/* portfolio filter: works as plain anchors without JS */
const filter = $(".filter"); if (filter) {
  const groups = $$(".group"), tabs = $$("a", filter); const show = (k, jump) => { if (k !== "all" && !groups.some(g => g.id === k)) return; groups.forEach(g => g.hidden = k !== "all" && g.id !== k); tabs.forEach(t => t.dataset.f === k ? t.setAttribute("aria-current", "true") : t.removeAttribute("aria-current")); $("#f-status").textContent = (k === "all" ? "Showing every photo" : "Showing " + $(`[data-f="${k}"]`).textContent.toLowerCase()); if (jump) { const y = $(".salon").getBoundingClientRect().top + scrollY - filter.offsetHeight; if (scrollY > y || jump === 2) scrollTo({ top: y, behavior: "auto" }); } dispatchEvent(new Event("scroll")); };
  filter.addEventListener("click", e => { const a = e.target.closest("a"); if (!a) return; e.preventDefault(); show(a.dataset.f, 1); history.replaceState(null, "", a.dataset.f === "all" ? location.pathname : "#" + a.dataset.f); });
  const fromHash = () => { const k = location.hash.slice(1); if (k && k !== "main" && k !== "top") show(k, 2); }; fromHash(); addEventListener("load", fromHash, { once: true }); addEventListener("hashchange", fromHash);
}

/* viewer */
const dlg = $(".viewer"); if (dlg && dlg.showModal) {
  const im = $("img", dlg), cap = $("figcaption", dlg); let list = [], at = 0, from = null, sx = null, pid;
  const put = i => { at = (i + list.length) % list.length; const a = list[at], t = $("img", a); dlg.classList.add("loading"); im.onload = im.onerror = () => dlg.classList.remove("loading"); im.src = a.href; im.alt = t.alt; cap.textContent = t.alt; };
  $$(".ph").forEach(a => a.addEventListener("click", e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); list = $$(".ph").filter(x => x.offsetParent); from = a; dlg.showModal(); put(list.indexOf(a)); }));
  $(".v-close", dlg).addEventListener("click", () => dlg.close()); $(".v-prev", dlg).addEventListener("click", () => put(at - 1)); $(".v-next", dlg).addEventListener("click", () => put(at + 1));
  dlg.addEventListener("keydown", e => { if (e.key === "ArrowRight") put(at + 1); if (e.key === "ArrowLeft") put(at - 1); });
  dlg.addEventListener("pointerdown", e => { sx = e.clientX; pid = e.pointerId; }); dlg.addEventListener("pointerup", e => { if (sx === null || e.pointerId !== pid) return; const d = e.clientX - sx; sx = null; if (Math.abs(d) > 48) put(at + (d < 0 ? 1 : -1)); }); dlg.addEventListener("pointercancel", () => sx = null);
  im.draggable = false; dlg.addEventListener("close", () => { const a = list[at] || from; (a || from).focus({ preventScroll: false }); im.removeAttribute("src"); });
}

/* services: lengths of cloth that open */
const lens = $(".lengths"); if (lens) {
  const A = $$(".length", lens), wide = matchMedia("(min-width:1001px)"), fine = matchMedia("(hover:hover) and (pointer:fine)"); let t;
  const open = (a, force) => { A.forEach(x => { const o = x === a && (force || !x.classList.contains("open") || wide.matches); x.classList.toggle("open", o); $("button", x).setAttribute("aria-expanded", o); }); dispatchEvent(new Event("lengths")); };
  A.forEach(a => { $("button", a).addEventListener("click", () => { clearTimeout(t); open(a); }); a.addEventListener("pointerenter", e => { if (wide.matches && fine.matches && e.pointerType === "mouse") { clearTimeout(t); t = setTimeout(() => open(a, 1), 170); } }); a.addEventListener("pointerleave", () => clearTimeout(t)); });
  const byHash = () => { const a = location.hash && $(location.hash, lens); if (a) { open(a, 1); requestAnimationFrame(() => (wide.matches ? lens : a).scrollIntoView({ block: "start" })); } return a; };
  if (!byHash()) open(A[0], 1); addEventListener("hashchange", byHash);
}

/* one switch for everything that moves by itself */
const sb = $(".still"), paint = () => { sb.setAttribute("aria-pressed", still); $(".t", sb).textContent = still ? "Let it move" : "Pause movement"; };
sb.addEventListener("click", () => { still = !still; paint(); try { localStorage.setItem("veil-still", still ? "1" : "0"); } catch (e) { } if (veil) veil.setStill(still); dispatchEvent(new CustomEvent("still", { detail: still })); });
window.__quiet = quiet; window.__still = () => still;

/* the switch is only shown while there is something moving to switch */
addEventListener("veilshown", e => sb.classList.toggle("off", !e.detail && !(lens && lens.getBoundingClientRect().bottom > 0)));

/* the veil itself arrives after the first paint; until then (and without WebGL2) its photograph hangs in its place */
if (!quiet && $("[data-veil]")) {
  const go = async () => { try { const m = await import("./veil.js"); veil = window.__veil = await m.startVeil(""); if (R.classList.contains("menu-open")) veil.menu(true); sb.hidden = false; paint(); } catch (e) { R.classList.add("no-gl"); const h = $(".hero"); if (h) h.style.height = "auto"; if (lens) { sb.hidden = false; paint(); } } };
  const idle = window.requestIdleCallback || (f => setTimeout(f, 200)); if (D.readyState === "complete") idle(go, { timeout: 600 }); else addEventListener("load", () => idle(go, { timeout: 600 }), { once: true });
}
