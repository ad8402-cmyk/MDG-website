/* Portfolio filter and the large view. Without this script every photograph is still a plain link to its full file. */
(function () {
  "use strict";
  var d = document, w = window, $ = function (s, c) { return (c || d).querySelector(s); }, $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); }, cats = $$(".cat"), btns = $$("[data-filter]"), box = $(".viewer"), img = $("img", box), cap = $("figcaption", box), list = [], n = 0, from = null;
  function filter(c, go) {
    cats.forEach(function (s) { s.hidden = c !== "all" && s.dataset.cat !== c; });
    btns.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.filter === c); });
    $(".sr").textContent = $$(".cat:not([hidden]) [data-view]").length + " photographs shown";
    if (go) { var y = $(".gal").getBoundingClientRect().top + w.scrollY + 40; if (w.scrollY > y) w.scrollTo(0, y); }
  }
  btns.forEach(function (b) {                                      /* links to each category until this script turns them into filters */
    b.setAttribute("role", "button"); b.setAttribute("aria-pressed", b.dataset.filter === "all");
    b.addEventListener("click", function (e) { e.preventDefault(); filter(b.dataset.filter, true); }); b.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); b.click(); } });
  });
  $$(".framed").forEach(function (a) { a.addEventListener("click", function () { filter("all"); }); });
  function show(i) {
    n = (i + list.length) % list.length; var a = list[n], t = $("img", a);
    img.src = a.href; img.width = a.dataset.w; img.height = a.dataset.h; img.alt = t.alt; cap.textContent = t.alt;
    img.style.backgroundImage = "url(" + t.src + ")"; img.style.backgroundSize = "100% 100%";
    [n + 1, n - 1].forEach(function (k) { new Image().src = list[(k + list.length) % list.length].href; });
  }
  d.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-view]"); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || !box.showModal) return;
    e.preventDefault(); list = $$("[data-view]").filter(function (x) { return x.offsetParent; }); from = a;
    show(list.indexOf(a)); box.showModal(); d.documentElement.style.overflow = "hidden";
  });
  $(".v-close").addEventListener("click", function () { box.close(); });
  $(".v-prev").addEventListener("click", function () { show(n - 1); });
  $(".v-next").addEventListener("click", function () { show(n + 1); });
  box.addEventListener("close", function () {
    d.documentElement.style.overflow = ""; img.removeAttribute("src"); var a = list[n] || from;
    if (a) { a.focus({ preventScroll: true }); a.scrollIntoView({ block: "nearest" }); }
  });
  box.addEventListener("keydown", function (e) { if (e.key === "ArrowRight") show(n + 1); else if (e.key === "ArrowLeft") show(n - 1); });
  box.addEventListener("click", function (e) { if (e.target === box || e.target.tagName === "FIGURE") box.close(); });
  var x0 = null, y0 = 0;
  box.addEventListener("pointerdown", function (e) { if (e.isPrimary) { x0 = e.clientX; y0 = e.clientY; } else x0 = null; });
  box.addEventListener("pointerup", function (e) {
    if (x0 === null) return; var dx = e.clientX - x0;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(e.clientY - y0) * 1.4) show(n + (dx < 0 ? 1 : -1)); x0 = null;
  });
  img.addEventListener("dragstart", function (e) { e.preventDefault(); });
})();
