/* The film on the home page. Scroll is the camera: 132 frames (84 on a phone) rendered in Blender are scrubbed on a canvas,
   words and links stay pinned to the place in the room they belong to, and the mirror opens into the first real photograph.
   track.json holds where everything is in every frame. Debug: Film.go(0..1), Film.state */
(function () {
  "use strict";
  var w = window, d = document, R = w.Room, root = d.documentElement; if (!R || !R.moving) return;
  var clamp = R.clamp, $ = R.$, $$ = R.$$, film = $("#film"), stage = $(".stage", film), frame = $(".reel", film);
  if (!w.createImageBitmap || !w.fetch) { w.goStill(); return; }
  var END = .84, ss = function (a, b, x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, mix = function (a, b, t) { return a + (b - a) * t; };
  var beats = $$(".beat", film).map(function (el) { return { el: el, say: $(".say", el), cue: $(".cue", el), things: $(".things", el), hots: $$(".hot", el), from: +el.dataset.from, to: +el.dataset.to, at: +el.dataset.at, anchor: el.dataset.anchor, hold: "hold" in el.dataset, on: null }; });
  var land = $(".land", film), landSay = $(".land-say", film), slot = $(".slot", film), match = $(".match", film), photo = $("img", match), hush = $(".hush", film), MW = 1200, MH = 799;
  var first = $("img", frame), T, K, kind, reel, air, N, W, H, fw, fh, fx, fy, box, cur = 0, goal = 0, raf = 0, on = false, still = false, breath = 0, lastT = 0, moved = 0, full = false, landed = null, grainAt = 0, resting = false, quit_ = false;

  var saved = $$(".say,.hot,.match,.match img,.land,.land-say,.cue,.hush", film).map(function (e) { return [e, e.getAttribute("style")]; }), bare = false;

  /* ---- dust, only where the sun is */
  var dust = d.createElement("canvas"), dg = dust.getContext("2d"), motes = [], SUN = [33 * Math.PI / 180, 14.6 * Math.PI / 180], WIN = [[-1.28, .56], [-3.15, .56], [-5.56, .6]];
  dust.className = "dust"; dust.setAttribute("aria-hidden", "true"); frame.appendChild(dust);
  function lit(x, y, z) { var s = (x + 2.45) / (Math.cos(SUN[1]) * Math.cos(SUN[0])), a = y - s * Math.cos(SUN[1]) * Math.sin(SUN[0]), b = z + s * Math.sin(SUN[1]), k = 0; if (b > .3 && b < 2.4) WIN.forEach(function (v) { k = Math.max(k, clamp((v[1] - Math.abs(a - v[0])) / .1, 0, 1)); }); return k; }
  for (var i = 0, s = 7, rnd = function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; i < 420; i++) motes.push([rnd() * 4.4 - 2.2, rnd() * -4.6, rnd() * 2.1 + .2, rnd() * 6.28, .5 + rnd()]);
  function drawDust(f, now) {
    var a = K.m[Math.floor(f)], b = K.m[Math.ceil(f)], t = f % 1, m = a.map(function (v, i) { return mix(v, b[i], t); }), foc = mix(K.focus[Math.floor(f)], K.focus[Math.ceil(f)], t), fade = 1 - ss(.72, .86, f / (N - 1)), C = dust.width, D = dust.height;
    dg.clearRect(0, 0, C, D); if (fade <= 0) return; dg.fillStyle = "#fffaf0"; now /= 1000;
    motes.forEach(function (q) {
      var x = q[0] + Math.sin(now * .11 * q[4] + q[3]) * .12, y = q[1] + Math.cos(now * .09 * q[4] + q[3] * 2) * .12, z = q[2] + Math.sin(now * .07 + q[3] * 3) * .10, v = m[8] * x + m[9] * y + m[10] * z + m[11]; if (v < .35) return;
      var X = ((m[0] * x + m[1] * y + m[2] * z + m[3]) / v * .5 + .5) * C, Y = (.5 - (m[4] * x + m[5] * y + m[6] * z + m[7]) / v * .5) * D; if (X < -20 || Y < -20 || X > C + 20 || Y > D + 20) return;
      var l = lit(x, y, z); if (!l) return; var r = Math.min(9, (.0012 / v + Math.abs(1 / v - 1 / foc) * .0042) * C) * q[4] + .6, o = Math.min(.75, 2.4 / (r * r) + .05) * l * fade * (.65 + .35 * Math.sin(now * .8 * q[4] + q[3]));
      dg.globalAlpha = Math.max(0, o); dg.beginPath(); dg.arc(X, Y, r, 0, 6.283); dg.fill();
    });
  }

  function url(i) { return "img/film/" + kind + "/" + ("00" + i).slice(-3) + ".webp"; }
  function pass(step) { var o = []; for (var i = 0; i < N; i += step) o.push(i); return o; }
  function setup() {
    if (quit_) return;
    kind = R.tall.matches ? "tall" : "wide"; K = T[kind]; N = K.n; if (reel) reel.stop(); if (air) { air.dead = 1; air.stop(); }
    var u = []; for (var i = 0; i < N; i++) u.push(url(i)); reel = new R.Reel(frame, u, w.innerWidth < 700 ? 8 : 12); reel.onframe = tick; reel.load(pass(16).concat(N - 1)); full = false;
    var b = [url(0)]; for (i = 1; i < 16; i++) b.push("img/film/" + kind + "/b" + ("0" + i).slice(-2) + ".webp"); b.push(url(0)); air = new R.Reel(frame, b, 17); air.onframe = tick; if (w.scrollY < 40) air.load(b.map(function (_, i) { return i; }));
    frame.style.setProperty("--edge", (K.veil[0] * 100 + 3.5).toFixed(1) + "%"); measure(); cur = where();
  }
  function rest() { if (full || !reel) return; full = true; reel.load(pass(8)); reel.load(pass(4)); reel.load(pass(2)); reel.load(pass(1)); }
  function measure() {
    if (quit_) return;
    W = stage.clientWidth; H = stage.clientHeight; var ar = kind === "tall" ? 576 / 1120 : 1408 / 792; fw = Math.max(W, H * ar); fh = fw / ar; fx = (W - fw) / 2; fy = (H - fh) / 2;
    var r = slot.getBoundingClientRect(), q = stage.getBoundingClientRect(); box = { x: r.left - q.left, y: r.top - q.top, w: r.width, h: r.height }; dust.width = Math.min(1400, fw); dust.height = dust.width / ar; beats.forEach(function (b) { b.x = b.say.offsetLeft; b.y = b.say.offsetTop; }); tick();
  }
  function at(list, f, j) { var a = list[Math.floor(f)], b = list[Math.ceil(f)], t = f % 1; return j === undefined ? mix(a, b, t) : mix(a[j], b[j], t); }
  /* the matrix that lays a flat picture onto four corners */
  function quad(p) {
    var x0 = p[0], y0 = p[1], x1 = p[2], y1 = p[3], x2 = p[4], y2 = p[5], x3 = p[6], y3 = p[7], dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3, D = dx1 * dy2 - dx2 * dy1, g = (sx * dy2 - dx2 * sy) / D, h = (dx1 * sy - sx * dy1) / D;
    return "matrix3d(" + [(x1 - x0 + g * x1) / MW, (y1 - y0 + g * y1) / MW, 0, g / MW, (x3 - x0 + h * x3) / MH, (y3 - y0 + h * y3) / MH, 0, h / MH, 0, 0, 1, 0, x0, y0, 0, 1].map(function (v) { return Math.abs(v) < 1e-9 ? 0 : v; }).join(",") + ")";
  }
  function length() { return film.offsetHeight - H; }
  function where() { return clamp(-film.getBoundingClientRect().top / Math.max(1, length()), 0, 1); }
  function show(el, o) { el.style.setProperty("--o", o.toFixed(3)); }

  function place(p) {
    var t = clamp(p / END, 0, 1), f = t * (N - 1), out = clamp((p - END) / (1 - END), 0, 1);
    beats.forEach(function (b) {
      var o0, o = ss(b.from, b.from + .035, t) * (1 - ss(b.to - .03, b.to, t)), dx = 0, dy = 0, n = Math.round(b.at * (N - 1)), first = b.from < 0;
      if (first) { o = 1 - ss(.085, .115, t); dx = (at(K.veil, Math.min(f, (N - 1) * .13)) - K.veil[0]) * fw; if (dx > 0) dx = 0; if (t > .13) o = 0; }
      var act = o > 0 || first && t < .3; if (act || b.act !== false) {   /* one more time after it leaves, so nothing lingers */
        b.act = act;
        if (b.anchor && !(b.hold && kind === "tall")) { dx = (at(K.hot[b.anchor], f, 0) - K.hot[b.anchor][n][0]) * fw; dy = (at(K.hot[b.anchor], f, 1) - K.hot[b.anchor][n][1]) * fh; if (b.hold && t < b.at) dy = 0; dx = Math.max(dx, (kind === "tall" ? 8 : 24) - b.x); if (kind === "tall") dx = Math.min(dx, 26); dy = Math.max(dy, Math.min(0, 76 - b.y)); }   /* the words drift with the room but never leave the screen */
        b.say.style.transform = "translate3d(" + dx.toFixed(1) + "px," + dy.toFixed(1) + "px,0)"; show(b.say, o); if (b.cue) show(b.cue, 1 - ss(.005, .03, t));
        b.hots.forEach(function (h) { var k = h.dataset.hot, x = at(K.hot[k], f, 0), y = at(K.hot[k], f, 1); h.style.setProperty(kind === "tall" ? "--tx" : "--x", x); R.fit(h, fx + x * fw, W); h.style.setProperty(kind === "tall" ? "--ty" : "--y", y); var sx = fx + x * fw, vis = sx > 24 && sx < W - 24; if (h.dataset.to) { o0 = 1 - ss(+h.dataset.to - .03, +h.dataset.to, t); h.classList.toggle("on", o0 > .4 && vis); } else o0 = o; show(h, vis ? o0 : 0); });
      }
      var live = o > .4; if (live !== b.on) { b.on = live; b.el.classList.toggle("on", live); }
    });
    /* the match cut */
    var see = ss(.84, .895, t);   /* the glass fills with light first, so the reflection is gone before the photograph comes up in it */
    photo.style.opacity = ss(.885, .965, t);
    if (see > 0) {
      var q = [0, 1, 2, 3].map(function (c) { return [fx + mix(K.quad[Math.floor(f)][c][0], K.quad[Math.ceil(f)][c][0], f % 1) * fw, fy + mix(K.quad[Math.floor(f)][c][1], K.quad[Math.ceil(f)][c][1], f % 1) * fh]; }), e = ss(.12, .86, out), B = [[box.x, box.y], [box.x + box.w, box.y], [box.x + box.w, box.y + box.h], [box.x, box.y + box.h]], P = [];
      q.forEach(function (c, i) { P.push(mix(c[0], B[i][0], e), mix(c[1], B[i][1], e)); }); match.style.transform = quad(P); match.style.opacity = see; match.style.boxShadow = e > 0 ? "0 1px 2px rgba(58,47,32," + .3 * e + "),14px 22px 40px -10px rgba(58,47,32," + .5 * e + ")" : "none";
      show(landSay, ss(.6, .95, out));
    } else { match.style.opacity = 0; show(landSay, 0); }
    land.style.setProperty("--paper", t >= 1 ? 1 : 0);
    var L = out > .6; if (L !== landed) { landed = L; land.classList.toggle("on", L); }
    hush.style.setProperty("--o", 1 - ss(.72, .8, t)); hush.style.visibility = t > .8 ? "hidden" : "visible"; return f;
  }
  function step(now) {
    raf = 0; if (!on || !reel || quit_) return; var dt = Math.min(60, now - lastT || 16); lastT = now;
    goal = where(); var fit = goal; if (goal < END && now - moved > 160) fit = Math.round(goal / END * (N - 1)) / (N - 1) * END;
    cur += (fit - cur) * (1 - Math.exp(-dt / 95)); if (Math.abs(fit - cur) < .00004) cur = fit;
    var f = place(cur), t = f / (N - 1), idle = t < .012 && !still, drew = false; if (f > .6) rest();
    if (f < N - 1 || !reel.drawn) drew = reel.draw(f, breath > 0 || idle);
    var lo = reel.near(f, -1, reel.bmp), hi = reel.near(f, 1, reel.bmp), gap = Math.min(lo < 0 ? f : f - lo, hi < 0 ? 999 : hi - f) > N * .11; if (gap !== bare) { bare = gap; frame.classList.toggle("bare", gap); }   /* no picture near this moment yet: plain plaster behind the words, never the wrong picture */
    var gr = Math.round(f); if (gr !== grainAt) { grainAt = gr; frame.style.setProperty("--g", (gr * 71 % 192) + "px " + (gr * 43 % 192) + "px"); }   /* fresh grain on every frame of film */
    breath = clamp(breath + (idle ? dt / 900 : -dt / 380), 0, 1);
    var rest_ = drew && cur < .0004 && now - moved > 260 && first.naturalWidth > 0; if (rest_ !== resting) { resting = rest_; frame.classList.toggle("rest", rest_); }   /* nobody is scrolling: only the drape is film, the rest is the sharp still */
    if (breath > 0 && air.bmp) { var z = (now / 430) % 16; air.want = 8; [0, 1, 2, 3].forEach(function (k) { air.decode((Math.floor(z) + k) % 17); }); var a = air.bmp[Math.floor(z)], b = air.bmp[Math.floor(z) + 1]; if (a && b && drew) { var g = reel.g; g.globalAlpha = breath; g.drawImage(a, 0, 0); g.globalAlpha = breath * (z % 1); g.drawImage(b, 0, 0); g.globalAlpha = 1; } }
    if (!still || cur !== fit) drawDust(f, still ? 0 : now);
    if (cur !== fit || goal !== fit || goal < END && now - moved < 240 || breath > 0 && !idle || (!still && t < .86)) tick();   /* long enough to settle on a whole frame */
  }
  /* a slow line: a third of a second of film is no film, so hand over to the stills */
  function quit() { quit_ = true; if (reel) reel.stop(); if (air) { air.dead = 1; air.stop(); } saved.forEach(function (p) { if (p[1] === null) p[0].removeAttribute("style"); else p[0].setAttribute("style", p[1]); }); w.goStill(); }
  function enough() { if (quit_ || !reel) return; if (pass(16).filter(function (i) { return reel.blob[i]; }).length < 4) quit(); }
  function tick() { if (!raf && on && !d.hidden) raf = requestAnimationFrame(step); }

  hush.addEventListener("click", function () { still = !still; hush.setAttribute("aria-pressed", still); hush.textContent = still ? "Play motion" : "Pause motion"; tick(); });
  film.addEventListener("focusin", function (e) {                 /* a link that is off camera brings the camera to it */
    var b = beats.filter(function (b) { return b.el.contains(e.target); })[0], to = b ? Math.max(0, b.at) * END : land.contains(e.target) ? 1 : null; if (to === null || (b ? b.on : landed)) return;
    w.scrollTo(0, film.offsetTop + to * length());
  });
  w.addEventListener("scroll", function () { moved = performance.now(); if (w.scrollY > 4) rest(); tick(); }, { passive: true }); w.addEventListener("resize", function () { if (T) measure(); }); d.addEventListener("visibilitychange", tick);
  function begin() {
    fetch("js/track.json").then(function (r) { return r.json(); }).then(function (j) { if (!root.classList.contains("moving")) return; T = j; setup(); setTimeout(enough, Math.max(2600, 5200 - performance.now())); R.tall.addEventListener("change", setup); new IntersectionObserver(function (e) { on = e[0].isIntersecting; tick(); }).observe(film); w.Film.ready = true; }).catch(function () { w.goStill(); });
  }
  w.Film = { go: function (p) { w.scrollTo(0, film.offsetTop + p * length()); cur = p; tick(); }, get state() { return { bare: bare, quit: quit_, p: cur, frame: cur / END * (N - 1), have: reel && reel.blob.filter(Boolean).length, n: N, kind: kind, still: still }; } };
  R.soon(frame, begin);
})();
