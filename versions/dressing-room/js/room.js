/* Shared by every page: header, menu, and the rooms whose light moves as you scroll. */
(function () {
  "use strict";
  var d = document, w = window, root = d.documentElement, $ = function (s, c) { return (c || d).querySelector(s); }, $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; }, tall = w.matchMedia("(max-aspect-ratio: 4/5)"), moving = root.classList.contains("moving");

  /* ---- header steps aside while you read, returns when you look up */
  var top = $(".top"), last = 0, turned = false;
  function head() { var y = w.scrollY; if (turned) { turned = false; last = y; } top.classList.toggle("solid", y > w.innerHeight * .7); if (Math.abs(y - last) > 6) { top.classList.toggle("away", y > last && y > 160); last = y; } }
  w.addEventListener("scroll", head, { passive: true }); head();
  var menu = $(".menu");
  var opener = $(".menu-open"); opener.setAttribute("role", "button"); opener.setAttribute("aria-haspopup", "dialog");   /* without this script it is a link to the page list in the footer */
  opener.addEventListener("click", function (e) { if (!menu.showModal) return; e.preventDefault(); this.focus(); menu.showModal(); });
  opener.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); this.click(); } });
  $(".menu-close").addEventListener("click", function () { menu.close(); });
  $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { menu.close(); }); });

  /* ---- a reel: numbered stills drawn on one canvas, nearest first, blended between neighbours */
  function Reel(frame, urls, keep) {
    this.cv = $("canvas", frame); this.g = this.cv.getContext("2d", { alpha: false }); this.frame = frame; this.urls = urls; this.n = urls.length; this.blob = []; this.bmp = {}; this.busy = {}; this.queue = []; this.live = 0; this.keep = keep || 10; this.want = 0; this.drawn = "";
  }
  Reel.prototype.load = function (list) {
    var s = this; list.forEach(function (i) { if (!s.blob[i] && s.queue.indexOf(i) < 0) s.queue.push(i); }); s.pump();
  };
  Reel.prototype.pump = function () {
    var s = this; if (s.dead) return;
    while (s.live < 5 && s.queue.length) (function (i) {
      s.live++; fetch(s.urls[i]).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { s.blob[i] = b; if (s.onframe) s.onframe(i); }).catch(function () { }).then(function () { s.live--; s.pump(); });
    })(s.queue.shift());
  };
  Reel.prototype.near = function (f, dir, src) { for (var i = dir < 0 ? Math.floor(f) : Math.ceil(f); i >= 0 && i < this.n; i += dir) if (src[i]) return i; return -1; };
  Reel.prototype.decode = function (i) {
    var s = this; if (i < 0 || s.bmp[i] || s.busy[i] || !s.blob[i]) return; s.busy[i] = 1;
    createImageBitmap(s.blob[i]).then(function (b) { delete s.busy[i]; s.bmp[i] = b; for (var k in s.bmp) if (Math.abs(k - s.want) > s.keep) { s.bmp[k].close(); delete s.bmp[k]; } if (s.onframe) s.onframe(i); }, function () { delete s.busy[i]; });
  };
  Reel.prototype.draw = function (f, over) {
    var s = this, a, b, k, t; s.want = f; a = s.near(f, -1, s.blob); b = s.near(f, 1, s.blob); s.decode(a); s.decode(b);
    for (k = 1; k < 4; k++) { s.decode(s.near(Math.min(s.n - 1, Math.ceil(f) + k), 1, s.blob)); s.decode(s.near(Math.max(0, Math.floor(f) - k), -1, s.blob)); }
    a = s.near(f, -1, s.bmp); b = s.near(f, 1, s.bmp); if (a < 0) a = b; if (b < 0) b = a; if (a < 0) return false;
    t = b > a ? (f - a) / (b - a) : 0; if (b - a > 4) t = t < .5 ? 0 : 1;   /* far apart while the film is still arriving: the nearer one, never a double exposure */
    var g = s.g, A = s.bmp[a];
    if (s.cv.width !== A.width) { s.cv.width = A.width; s.cv.height = A.height; s.drawn = ""; }
    k = a + "|" + b + "|" + t.toFixed(3); if (k !== s.drawn || over) { s.drawn = k; g.globalAlpha = 1; g.drawImage(A, 0, 0); if (t > .004) { g.globalAlpha = t; g.drawImage(s.bmp[b], 0, 0); g.globalAlpha = 1; } }
    s.frame.classList.add("live"); return true;
  };
  Reel.prototype.stop = function () { this.dead = 1; this.queue = []; for (var k in this.bmp) this.bmp[k].close(); this.bmp = {}; this.frame.classList.remove("live"); };
  /* once the still in this frame is on screen, or after a second and a half */
  function soon(frame, fn) {
    var img = $("img", frame), done = false, go = function () { if (!done) { done = true; fn(); } };
    if (!img || img.complete) go(); else { img.addEventListener("load", go); img.addEventListener("error", go); setTimeout(go, 1500); }
  }
  w.Room = { soon: soon, Reel: Reel, clamp: clamp, tall: tall, moving: moving, $: $, $$: $$ };

  /* ---- a label near the edge of a small screen leans back into view */
  function fit(h, x, W) {
    var half = h._half || (h._half = h.firstElementChild.offsetWidth / 2), s = Math.max(half + 8 - x, 0) - Math.max(x + half + 8 - W, 0);
    if (Math.abs(s) > half * 1.6) s = 0; if (s !== h._s) { h._s = s; h.style.setProperty("--lx", s.toFixed(1) + "px"); }
  }
  function fitAll() { $$(".hot").forEach(function (h) { h._half = 0; if (!h.closest(".film")) fit(h, h.getBoundingClientRect().left, root.clientWidth); }); }
  w.Room.fit = fit; w.addEventListener("load", fitAll); w.addEventListener("resize", fitAll); if (d.fonts) d.fonts.ready.then(fitAll);

  /* ---- turn the phone, or resize the window, and stay at the same place on the page */
  var hold = null, wide = w.innerWidth, idle = 0;
  function mark() {
    var e = w.scrollY > 8 && d.elementFromPoint(w.innerWidth / 2, w.innerHeight * .4), s = e && e.closest(".film,.open"), r; if (s) e = s; else if (e && !e.closest("main,footer")) e = null; if (!e) { hold = null; return; }
    r = e.getBoundingClientRect(); if (s) { var H = $(".stage", s).offsetHeight, L = Math.max(1, r.height - H), y = -r.top; hold = { e: s, sec: true, k: y > L ? 1 + (y - L) / H : y / L }; } else hold = { e: e, k: (w.innerHeight * .4 - r.top) / Math.max(1, r.height) };
  }
  w.addEventListener("scroll", function () { clearTimeout(idle); idle = setTimeout(mark, 140); }, { passive: true }); setTimeout(mark, 600);
  w.addEventListener("resize", function () {
    if (w.innerWidth === wide) return; wide = w.innerWidth; clearTimeout(idle); idle = setTimeout(mark, 400); if (!hold || !hold.e.isConnected) return;
    var r = hold.e.getBoundingClientRect(), k = hold.k, H = hold.sec && $(".stage", hold.e).offsetHeight; turned = true; w.scrollTo(0, w.scrollY + r.top + (hold.sec ? Math.min(k, 1) * Math.max(1, r.height - H) + Math.max(0, k - 1) * H : k * r.height - w.innerHeight * .4));
  });

  /* ---- inner pages: scroll moves the sun */
  if (moving && w.createImageBitmap) $$("[data-reel]").forEach(function (sec) {
    var reel, on = false, cur = 0, raf = 0, frame = $(".frame", sec) || sec, first = $("img", frame), band = sec.dataset.span === "view";
    function start() {
      var kind = tall.matches ? "tall" : "wide", n = +sec.dataset[kind]; if (reel) reel.stop(); reel = null; if (n < 2) return;
      var u = []; for (var i = 0; i < n; i++) u.push("img/" + sec.dataset.reel + "-" + kind + "-" + (i < 10 ? "0" : "") + i + ".webp");
      reel = new Reel(frame, u, 12); reel.onframe = tick; reel.load(u.map(function (_, i) { return i; }));
    }
    function p() { var r = sec.getBoundingClientRect(); if (band) return clamp((w.innerHeight - r.top) / (w.innerHeight + r.height), 0, 1); return clamp(-r.top / Math.max(1, r.height - w.innerHeight * .75), 0, 1); }
    function step() { raf = 0; if (!reel || !on) return; var to = p() * (reel.n - 1); cur += (to - cur) * .16; if (Math.abs(to - cur) < .004) cur = to; if (cur > 0 || to > 0 || !first.naturalWidth) reel.draw(cur); else frame.classList.remove("live");   /* back at the top: the sharp still */ if (cur !== to) tick(); }
    function tick() { if (!raf && on) raf = requestAnimationFrame(step); }
    if (band) new IntersectionObserver(function (e, o) { if (e[0].isIntersecting) { o.disconnect(); start(); tall.addEventListener("change", start); } }, { rootMargin: "60%" }).observe(sec); else { w.Room.soon(frame, start); tall.addEventListener("change", start); }
    new IntersectionObserver(function (e) { on = e[0].isIntersecting; tick(); }).observe(sec); w.addEventListener("scroll", tick, { passive: true });
  });
})();
