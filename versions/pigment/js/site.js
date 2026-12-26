/* Shades, menu, wipes and the small things every page needs. */
(function () {
  "use strict";
  var d = document, w = window, root = d.documentElement, $ = function (s, c) { return (c || d).querySelector(s); }, $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  var calm = w.matchMedia("(prefers-reduced-motion: reduce)").matches, save = navigator.connection && navigator.connection.saveData;
  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  if (save || !w.WebGL2RenderingContext) root.classList.add("powder-off");

  /* ---------- the shade you pick recolours everything, on every page ---------- */
  var used = {}; try { used = JSON.parse(store.get("mdg-worn") || "{}") || {}; } catch (e) {}
  function wear(k) { $$('[data-shades] input[value="' + k + '"]').forEach(function (i) { var p = i.parentElement, n = Math.min(3, used[k] || 0); p.classList.remove("worn-1", "worn-2", "worn-3"); if (n) p.classList.add("worn-" + n); }); }
  function tint() { var m = $('meta[name="theme-color"]'); if (m) m.content = getComputedStyle($(".top") || d.body).backgroundColor; }
  var now = root.dataset.shade || "coral";
  $$("[data-shades] input").forEach(function (i) { i.checked = i.value === now; wear(i.value); });
  tint();
  d.addEventListener("change", function (e) {
    var i = e.target; if (i.name !== "shade") return;
    root.dataset.shade = i.value; store.set("mdg-shade", i.value); used[i.value] = Math.min(3, (used[i.value] || 0) + 1); store.set("mdg-worn", JSON.stringify(used)); wear(i.value); tint();
    var r = i.parentElement.getBoundingClientRect(); d.dispatchEvent(new CustomEvent("mdg:shade", { detail: { from: [r.left + r.width / 2, r.top] } }));
  });
  var again = $("[data-dust]"); if (again) { if (root.classList.contains("powder-off")) again.hidden = true; again.addEventListener("click", function () { d.dispatchEvent(new Event("mdg:dust")); }); }

  /* ---------- menu ---------- */
  var panel = $("[data-menu-panel]"), opener = $("[data-menu]");
  if (panel && panel.showModal && opener) {
    opener.setAttribute("role", "button"); opener.setAttribute("aria-haspopup", "dialog");
    var open = function (e) { e.preventDefault(); panel.showModal(); root.style.overflow = "hidden"; };
    opener.addEventListener("click", open); opener.addEventListener("keydown", function (e) { if (e.key === " ") open(e); });
    $("[data-menu-shut]").addEventListener("click", function () { panel.close(); });
    panel.addEventListener("close", function () { root.style.overflow = ""; opener.focus(); });
    $$("a", panel).forEach(function (a) { a.addEventListener("click", function () { panel.close(); }); });
  }
  var top = $("[data-top]"), y0 = w.scrollY, ticking = false;
  w.addEventListener("scroll", function () { if (ticking) return; ticking = true; requestAnimationFrame(function () { ticking = false; var y = w.scrollY; if (Math.abs(y - y0) < 6) return; top.classList.toggle("away", y > y0 && y > 140); y0 = y; }); }, { passive: true });

  /* ---------- textures load as you come near them ---------- */
  var near = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("near"); near.unobserve(e.target); } }); }, { rootMargin: "900px 600px" });
  function arm(c) { $$(".mat", c).forEach(function (m) { if (!m.closest(".pan") && !m.closest(".paint") && !m.classList.contains("drift")) near.observe(m.closest(".edge") ? m : m); }); }
  arm(d); w.mdgArm = arm;
  var paints = $$(".paint .mat"); if (paints.length) (w.requestIdleCallback || setTimeout)(function () { paints.forEach(function (m) { m.classList.add("near"); }); });

  /* ---------- wipes ---------- */
  var g = w.gsap;
  if (g && w.ScrollTrigger && !calm) {
    g.registerPlugin(w.ScrollTrigger); w.ScrollTrigger.config({ ignoreMobileResize: true });
    var small = w.innerWidth < 900;
    $$("[data-cover]").forEach(function (c) {
      var inn = c.firstElementChild, nxt = c.nextElementSibling, h = 0; c.classList.add("live"); if (nxt) { nxt.style.position = "relative"; nxt.style.zIndex = 5; }
      var fit = function () { h = inn.offsetHeight; var v = w.innerHeight; inn.style.top = (v - h) + "px"; c.style.height = Math.round(h + v * (small ? .78 : .9)) + "px"; if (nxt) nxt.style.marginTop = -Math.round(v * .42) + "px"; };
      fit(); w.ScrollTrigger.addEventListener("refreshInit", fit);
      var tl = g.timeline({ scrollTrigger: { trigger: c, start: function () { return "top+=" + h + " bottom"; }, end: "bottom bottom", scrub: .25, invalidateOnRefresh: true } });
      $$(".paint i", c).forEach(function (s, i) { var r = i % 2; g.set(s, { scaleX: r ? -1 : 1 }); tl.fromTo(s, { x: function () { return (r ? 1 : -1) * w.innerWidth * (small ? 2.4 : 1.5); } }, { x: 0, duration: .46, ease: "power2.out" }, [.24, .36, .12, .06, 0][i]); });
      tl.fromTo($(".paint b", c), { opacity: 0 }, { opacity: 1, duration: .16, ease: "none" }, .84);
    });
    $$(".edge").forEach(function (e) { e.classList.add("live");
      var tl = g.timeline({ scrollTrigger: { trigger: e, start: "clamp(top-=" + (small ? 40 : 60) + " 102%)", end: "top 48%", scrub: .3 } });
      $$("i", e).forEach(function (s, i) { g.set(s, { scaleX: i ? -1 : 1 }); tl.fromTo(s, { x: function () { return (i ? 1 : -1) * w.innerWidth * (small ? 1.9 : 1.4); } }, { x: 0, duration: 1, ease: "power2.out" }, i * .35); });
    });
    $$(".sw-run").forEach(function (s) { g.fromTo(s, { xPercent: -104 }, { xPercent: 0, duration: 1.05, ease: "power3.out", clearProps: "transform", scrollTrigger: { trigger: s.closest(".sw") || s, start: "top 86%", once: true } }); });
    d.fonts && d.fonts.ready.then(function () { w.ScrollTrigger.refresh(); });
    w.addEventListener("load", function () { w.ScrollTrigger.refresh(); });
  }

  /* ---------- the reel ---------- */
  var v = $("[data-reel]"), t = $("[data-reel-toggle]");
  if (v && t) {
    t.hidden = false; var want = !calm && !save; var paintBtn = function () { t.textContent = v.paused ? "Play" : "Pause"; t.setAttribute("aria-label", v.paused ? "Play the video" : "Pause the video"); };
    paintBtn(); v.addEventListener("play", paintBtn); v.addEventListener("pause", paintBtn);
    t.addEventListener("click", function () { want = v.paused; if (v.paused) v.play(); else v.pause(); });
    new IntersectionObserver(function (es) { if (es[0].isIntersecting) { if (want) { var p = v.play(); p && p.catch(function () {}); } } else v.pause(); }, { threshold: .15 }).observe(v);
  }
})();
/* The list made on the price palette arrives in the enquiry form. */
(function () {
  var m = document.getElementById("f-msg"), l = ""; if (!m) return;
  try { l = sessionStorage.getItem("mdg-list") || ""; } catch (e) {}
  if (l && !m.value) m.value = "From the price list: " + l + "\n\n";
})();
