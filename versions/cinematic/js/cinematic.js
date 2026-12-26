/* MDG Makeup & Hair, "Cinematic" version: page behaviour.
   Everything here is an enhancement: the pages are complete without it.
   - video clips: poster first, video attached only near the viewport, paused off-screen,
     nothing downloaded under Save-Data or reduced motion
   - scroll-driven chapters (hero, showreel, testimonials)
   - lazy 3D scenes (scenes/scenes.min.js), requested only after load and near the viewport
   - reels strip, The Looks, The Kit, galleries + lightbox, enquiry form */
(function () {
  "use strict";
  var d = document, root = d.documentElement, w = window;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var reduce = w.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var saveData = !!(navigator.connection && navigator.connection.saveData);
  var noFx = reduce || saveData;                         // no video and no 3D
  var phone = w.matchMedia("(max-width: 700px)").matches;
  var hasIO = "IntersectionObserver" in w;
  var paused = false;
  try { paused = sessionStorage.getItem("mdg-motion-paused") === "1"; } catch (e) {}
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var abs = function (u) { return new URL(u, d.baseURI).href; };

  /* ---------- navigation ---------- */
  var toggle = $(".nav-toggle"), nav = $("#site-nav");
  if (toggle && nav) {
    var setNav = function (open) {
      toggle.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("is-open", open);
      d.body.style.overflow = open ? "hidden" : "";
    };
    toggle.addEventListener("click", function () { setNav(toggle.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setNav(false); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("is-open")) { setNav(false); toggle.focus(); } });
  }

  /* ---------- chapters: letterbox bars open as you enter ---------- */
  var chapters = $$("[data-chapter]");
  if (hasIO) {
    var chIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("is-in"); chIO.unobserve(e.target); } });
    }, { threshold: 0.2 });
    chapters.forEach(function (c) { chIO.observe(c); });
  } else chapters.forEach(function (c) { c.classList.add("is-in"); });

  /* ---------- video clips ---------- */
  var clips = $$("[data-clip]").map(function (el) {
    return { el: el, v: $("video", el), vis: false, loaded: false, wait: el.hasAttribute("data-wait-scene") };
  });
  function attach(c) {
    if (c.loaded || noFx || c.wait) return;
    c.loaded = true;
    c.v.addEventListener("playing", function () { c.el.classList.add("is-playing"); });
    c.v.src = c.v.getAttribute("data-src");
    c.v.preload = "metadata";
  }
  function syncClip(c) {
    if (noFx || c.wait) return;
    if (c.vis && !paused && !d.hidden) {
      attach(c);
      var p = c.v.play(); if (p && p.catch) p.catch(function () {});
    } else if (c.loaded) c.v.pause();
  }
  function syncClips() { clips.forEach(syncClip); }
  if (clips.length && hasIO && !noFx) {
    var nearIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var c = clips.filter(function (x) { return x.el === e.target; })[0];
        if (c && !paused) attach(c);
      });
    }, { rootMargin: "300px 300px" });
    var visIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var c = clips.filter(function (x) { return x.el === e.target; })[0];
        if (c) { c.vis = e.isIntersecting; syncClip(c); }
      });
    }, { threshold: 0.3 });
    clips.forEach(function (c) { nearIO.observe(c.el); visIO.observe(c.el); });
    d.addEventListener("visibilitychange", syncClips);
  }
  function releaseHeroClip() {
    clips.forEach(function (c) { if (c.wait) { c.wait = false; syncClip(c); } });
  }

  /* ---------- 3D scenes (lazy) ---------- */
  var scenesUrl = root.getAttribute("data-scenes");
  var data = {};
  try { data = JSON.parse(($("#cine-data") || {}).textContent || "{}"); } catch (e) {}
  var hosts = $$("[data-scene]").map(function (el) { return { el: el, name: el.getAttribute("data-scene"), state: "idle", api: null, near: false }; });
  var hostBy = function (n) { return hosts.filter(function (h) { return h.name === n; })[0]; };
  var modP = null;
  var loaded = new Promise(function (res) {
    if (d.readyState === "complete") res(); else w.addEventListener("load", function () { res(); });
  });
  function loadModule() {
    if (!modP) modP = loaded.then(function () {
      return new Promise(function (res) { (w.requestIdleCallback || w.setTimeout)(res, w.requestIdleCallback ? { timeout: 1200 } : 120); });
    }).then(function () { return import(abs(scenesUrl)); }).then(function (m) {
      if (!m.supported()) throw new Error("3D not supported");
      return m;
    });
    return modP;
  }
  function live(h, on) {
    h.el.classList.toggle("is-live", on);
    h.el.parentElement.classList.toggle("has-live-scene", on);
  }
  function sceneOpts(h) {
    var ready = function () { if (h.state === "live" || h.state === "mounting") { live(h, true); if (h.name === "stage") setProgress(); } };
    if (h.name === "stage") return { items: (data.stage || []).map(function (i, n) {
      var it = { id: i.id, label: i.label, poster: abs(i.poster) };
      if (n < (phone ? 1 : 3)) it.video = abs(i.video);          // phones: only the centre panel moves, the rest stay stills
      return it;
    }), onReady: ready };
    if (h.name === "gallery") return {
      items: (data.looks || []).map(function (i) { return { id: i.id, label: i.label, poster: abs(i.poster), href: abs(i.href) }; }),
      onReady: ready,
      onSelect: function (a, b) {
        var o = (a && typeof a === "object") ? a : { index: a, reason: (b && b.reason) || b };
        if (typeof o.index !== "number") return;
        if (o.reason === "click" && o.index === lookIdx && looks[o.index]) { w.location.href = looks[o.index].getAttribute("data-href"); return; }
        goLook(o.index, "scene");
      }
    };
    return { onReady: ready, onChange: function (s) { if (s && s.object) selectKit(s.object, "scene"); } };
  }
  function mount(h) {
    if (h.state !== "idle") return;
    h.state = "mounting";
    loadModule().then(function (m) {
      if (h.state !== "mounting") return;
      var fn = { stage: m.mountStage, gallery: m.mountGallery, kit: m.mountKit }[h.name];
      return fn(h.el, sceneOpts(h)).then(function (api) {
        if (h.state !== "mounting") { api.destroy(); return; }
        h.api = api; h.state = "live";
        if (paused) api.pause();
        if (h.name === "gallery") api.select(lookIdx);
        if (h.name === "kit") { api.select(kitName); if (shadeHex) api.select("shade:" + shadeHex); }
        if (h.name === "stage") setProgress();
      });
    }).catch(function () {
      h.state = "failed"; live(h, false); if (h.name === "kit") kitStill();
      if (h.name === "stage") releaseHeroClip();
    });
  }
  function unmount(h) {
    if (h.state === "live" && h.api) { try { h.api.destroy(); } catch (e) {} }
    if (h.state === "live" || h.state === "mounting") { h.api = null; h.state = "idle"; live(h, false); if (h.name === "kit") kitStill(); }
  }
  function onScreen(h) { var r = h.el.getBoundingClientRect(); return r.bottom > 0 && r.top < w.innerHeight; }
  function arbitrate() {
    if (!phone) { hosts.forEach(function (h) { if (h.near) mount(h); }); return; }
    // phones: one live scene at a time, the one nearest the middle of the screen
    var current = hosts.filter(function (h) { return h.state === "live" || h.state === "mounting"; })[0];
    if (current && onScreen(current)) return;
    var best = null, bestD = Infinity, mid = w.innerHeight / 2;
    hosts.forEach(function (h) {
      if (!h.near || h.state === "failed") return;
      var r = h.el.getBoundingClientRect(), dist = Math.abs(r.top + r.height / 2 - mid);
      if (dist < bestD) { bestD = dist; best = h; }
    });
    hosts.forEach(function (h) { if (h !== best) unmount(h); });
    if (best) mount(best);
  }
  if (hosts.length) {
    if (scenesUrl && !noFx && hasIO) {
      var scIO = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          var h = hosts.filter(function (x) { return x.el === e.target; })[0];
          if (!h) return;
          h.near = e.isIntersecting;
          if (!phone && h.state === "live" && h.api) { if (h.near && !paused) h.api.resume(); else h.api.pause(); }
        });
        arbitrate();
      }, { rootMargin: phone ? "20% 0px" : "45% 0px" });
      hosts.forEach(function (h) { scIO.observe(h.el); });
    } else releaseHeroClip();
  }

  /* ---------- pause / play all motion ---------- */
  var mt = $("[data-motion-toggle]");
  function applyPaused() {
    root.classList.toggle("motion-paused", paused);
    if (mt) { mt.setAttribute("aria-pressed", String(paused)); $("[data-motion-label]", mt).textContent = paused ? "Play motion" : "Pause motion"; mt.setAttribute("aria-label", paused ? "Play motion" : "Pause motion"); }
    syncClips();
    hosts.forEach(function (h) { if (h.state === "live" && h.api) { if (paused) h.api.pause(); else if (h.near) h.api.resume(); } });
  }
  if (mt && !reduce) {
    mt.hidden = false;
    mt.addEventListener("click", function () {
      paused = !paused;
      try { sessionStorage.setItem("mdg-motion-paused", paused ? "1" : "0"); } catch (e) {}
      applyPaused();
    });
    applyPaused();
  }

  /* ---------- scroll-driven chapters ---------- */
  var hero = $("[data-hero]"), reel = $("[data-showreel]"), subs = $("[data-subs]");
  var subItems = subs ? $$("[data-sub]", subs) : [], subN = subs ? $("[data-subs-n]", subs) : null, subIdx = 0, hp = 0;
  function setProgress() { var s = hostBy("stage"); if (s && s.state === "live" && s.api) s.api.setProgress(hp); }
  function onScroll() {
    ticking = false;
    var vh = w.innerHeight, motion = root.classList.contains("motion");
    if (hero) {
      var range = Math.max(hero.offsetHeight - vh, vh * 0.6);
      var nhp = clamp(w.scrollY / range);
      if (nhp !== hp) { hp = nhp; hero.style.setProperty("--hp", hp.toFixed(3)); setProgress(); }
    }
    if (!motion) return;
    if (reel) {
      var r = reel.getBoundingClientRect();
      if (r.bottom > -vh && r.top < vh * 2) {
        var p = clamp((vh * 0.35 - r.top) / ((r.height - vh) * 0.7 + vh * 0.35));
        p = p * p * (3 - 2 * p);
        reel.style.setProperty("--p", p.toFixed(3));
      }
    }
    if (subs && subItems.length) {
      var sr = subs.getBoundingClientRect(), sp = clamp(-sr.top / Math.max(1, sr.height - vh));
      var idx = Math.min(subItems.length - 1, Math.floor(sp * subItems.length));
      if (idx !== subIdx) {
        subIdx = idx;
        subItems.forEach(function (el, i) { el.classList.toggle("is-active", i === idx); });
        if (subN) subN.textContent = String(idx + 1);
      }
    }
  }
  var ticking = false, lastArb = 0;
  function requestTick() {
    if (!ticking) { ticking = true; w.requestAnimationFrame(onScroll); }
    if (phone && hosts.length && scenesUrl && !noFx) { var t = Date.now(); if (t - lastArb > 250) { lastArb = t; arbitrate(); } }
  }
  if (hero || reel || subs) {
    w.addEventListener("scroll", requestTick, { passive: true });
    w.addEventListener("resize", requestTick);
    onScroll();
  }

  /* ---------- the reels: drag to scroll + arrows ---------- */
  var strip = $("[data-strip]");
  if (strip) {
    var step = function (dir) {
      var card = $(".reel", strip), gap = parseFloat(getComputedStyle(strip).columnGap) || 20;
      strip.scrollBy({ left: dir * ((card ? card.offsetWidth : 280) + gap) * (phone ? 1 : 2), behavior: reduce ? "auto" : "smooth" });
    };
    var sp = $("[data-strip-prev]"), sn = $("[data-strip-next]");
    if (sp) sp.addEventListener("click", function () { step(-1); });
    if (sn) sn.addEventListener("click", function () { step(1); });
    var ends = function () {
      if (sp) sp.disabled = strip.scrollLeft < 4;
      if (sn) sn.disabled = strip.scrollLeft > strip.scrollWidth - strip.clientWidth - 4;
    };
    strip.addEventListener("scroll", ends, { passive: true }); ends();
    var drag = null;
    strip.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0) return;
      drag = { x: e.clientX, left: strip.scrollLeft, moved: false };
    });
    w.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x;
      if (!drag.moved && Math.abs(dx) > 6) { drag.moved = true; strip.classList.add("is-dragging"); }
      if (drag.moved) strip.scrollLeft = drag.left - dx;
    });
    w.addEventListener("pointerup", function () {
      if (!drag) return;
      var moved = drag.moved; drag = null;
      if (moved) {
        w.setTimeout(function () { strip.classList.remove("is-dragging"); }, 0);
        var stop = function (ev) { ev.preventDefault(); ev.stopPropagation(); };
        strip.addEventListener("click", stop, { capture: true, once: true });
        w.setTimeout(function () { strip.removeEventListener("click", stop, { capture: true }); }, 60);
      }
    });
    strip.addEventListener("dragstart", function (e) { e.preventDefault(); });
  }

  /* ---------- the looks ---------- */
  var looksEl = $("[data-looks]"), looks = looksEl ? $$("[data-look]", looksEl) : [], lookIdx = 0;
  var track = looksEl ? $("[data-looks-track]", looksEl) : null;
  function goLook(i, from) {
    if (!looks.length) return;
    var n = looks.length; i = ((i % n) + n) % n;
    lookIdx = i;
    var it = looks[i], label = it.getAttribute("data-label");
    looks.forEach(function (el, k) { el.classList.toggle("is-front", k === i); });
    $("[data-looks-label]", looksEl).textContent = label;
    $("[data-looks-line]", looksEl).textContent = it.getAttribute("data-line");
    $("[data-looks-link]", looksEl).setAttribute("href", it.getAttribute("data-href"));
    $("[data-looks-linktext]", looksEl).textContent = "View " + label.toLowerCase() + " looks";
    var g = hostBy("gallery");
    if (g && g.state === "live" && g.api) { if (from !== "scene") g.api.select(i); }
    if (from !== "scroll" && track) track.scrollTo({ left: it.offsetLeft - (track.clientWidth - it.offsetWidth) / 2, behavior: (reduce || from === "init" || from === "scene") ? "auto" : "smooth" });
  }
  if (looksEl) {
    goLook(0, "init");
    $("[data-looks-prev]", looksEl).addEventListener("click", function () { goLook(lookIdx - 1); });
    $("[data-looks-next]", looksEl).addEventListener("click", function () { goLook(lookIdx + 1); });
    var st = 0;
    track.addEventListener("scroll", function () {
      w.clearTimeout(st);
      st = w.setTimeout(function () {
        var g = hostBy("gallery"); if (g && g.state === "live") return;
        var mid = track.scrollLeft + track.clientWidth / 2, best = 0, bd = Infinity;
        looks.forEach(function (el, k) { var c = el.offsetLeft + el.offsetWidth / 2, dd = Math.abs(c - mid); if (dd < bd) { bd = dd; best = k; } });
        if (best !== lookIdx) goLook(best, "scroll");
      }, 110);
    }, { passive: true });
    looks.forEach(function (el, k) { el.addEventListener("click", function (e) { if (k !== lookIdx) { e.preventDefault(); goLook(k); } }); });
  }

  /* ---------- the kit ---------- */
  var kitEl = $("[data-kit-chapter]"), kitName = "lipstick", shadeHex = "";
  // the matching Blender still, for when the live scene isn't running (reduced motion, no WebGL, data saver)
  function kitStill() {
    var img = kitEl && $("[data-kit-img]", kitEl), k = hostBy("kit"); if (!img || (k && k.state === "live")) return;
    var sw = $("[data-shade].is-active", kitEl), key = kitName === "lipstick" ? (sw ? sw.getAttribute("data-still") : "rose") : kitName;
    var src = "img/kit/" + key + ".webp"; if (img.getAttribute("src") === src) { img._want = null; return; } if (img._want === src) return;
    var next = new Image(); img._want = src;
    next.onload = function () {
      if (img._want !== src) return;
      img.classList.add("is-swapping");
      setTimeout(function () { img.classList.remove("is-swapping"); if (img._want === src) { img.src = src; img._want = null; } }, 300);
    };
    next.src = src;
  }
  function selectKit(name, from) {
    if (!kitEl || !$('[data-kit="' + name + '"]', kitEl)) return;
    kitName = name;
    $$("[data-kit]", kitEl).forEach(function (b) { var on = b.getAttribute("data-kit") === name; b.classList.toggle("is-active", on); b.setAttribute("aria-pressed", String(on)); });
    $$("[data-kit-note]", kitEl).forEach(function (n) { n.classList.toggle("is-active", n.getAttribute("data-kit-note") === name); });
    kitStill();
    var k = hostBy("kit");
    if (from !== "scene" && k && k.state === "live" && k.api) k.api.select(name);
  }
  if (kitEl) {
    selectKit("lipstick", "init");
    $$("[data-kit]", kitEl).forEach(function (b) { b.addEventListener("click", function () { selectKit(b.getAttribute("data-kit")); }); });
    $$("[data-shade]", kitEl).forEach(function (b) {
      b.addEventListener("click", function () {
        shadeHex = b.getAttribute("data-shade");
        $$("[data-shade]", kitEl).forEach(function (x) { var on = x === b; x.classList.toggle("is-active", on); x.setAttribute("aria-pressed", String(on)); });
        $("[data-shade-name]", kitEl).textContent = b.getAttribute("title");
        var k = hostBy("kit");
        if (k && k.state === "live" && k.api) { k.api.select("shade:" + shadeHex); }
        if (kitName !== "lipstick") selectKit("lipstick"); else kitStill();
      });
    });
  }

  /* ---------- galleries: filters, load more, lightbox ---------- */
  var gal = $("[data-gallery]");
  if (gal) {
    var items = $$("li", gal), PAGE = phone ? 12 : 24, shown = PAGE, filter = "all";
    var more = $("[data-more]"), status = $("[data-status]"), chips = $$("[data-filter]");
    var match = function () { return items.filter(function (li) { return filter === "all" || li.getAttribute("data-cat") === filter; }); };
    var render = function (announce) {
      var m = match();
      items.forEach(function (li) { li.hidden = true; });
      m.slice(0, shown).forEach(function (li) { li.hidden = false; });
      if (more) more.hidden = m.length <= shown;
      if (status && announce) status.textContent = "Showing " + Math.min(shown, m.length) + " of " + m.length + " photos";
    };
    var setFilter = function (f, announce) {
      if (!chips.some(function (c) { return c.getAttribute("data-filter") === f; })) f = "all";
      filter = f; shown = PAGE;
      chips.forEach(function (c) { var on = c.getAttribute("data-filter") === f; c.classList.toggle("is-active", on); c.setAttribute("aria-pressed", String(on)); });
      render(announce);
    };
    chips.forEach(function (c) { c.addEventListener("click", function () { setFilter(c.getAttribute("data-filter"), true); if (history.replaceState) history.replaceState(null, "", filter === "all" ? location.pathname : "#" + filter); }); });
    if (more) more.addEventListener("click", function () {
      var first = match()[shown]; shown += PAGE; render(true);
      if (first) { var a = $("a", first); if (a) a.focus({ preventScroll: true }); }
    });
    var fromHash = function () {
      var h = location.hash.slice(1);
      if (h && chips.some(function (c) { return c.getAttribute("data-filter") === h; })) { setFilter(h, true); var g = $("#gallery"); if (g) g.scrollIntoView(); }
    };
    setFilter("all", false); fromHash();
    w.addEventListener("hashchange", fromHash);

    var lb = $("#lightbox");
    if (lb && lb.showModal) {
      var holder = $("[data-lb-img]", lb), cap = $("[data-lb-cap]", lb), count = $("[data-lb-count]", lb), list = [], at = 0, opener = null;
      var show = function (i) {
        at = (i + list.length) % list.length;
        var a = $("a", list[at]), th = $("img", a), img = new Image();
        img.alt = th.alt; img.decoding = "async";
        img.width = th.width; img.height = th.height;
        img.onload = function () { img.width = img.naturalWidth; img.height = img.naturalHeight; };
        img.src = a.href;
        holder.textContent = ""; holder.appendChild(img);
        cap.textContent = th.alt; count.textContent = (at + 1) + " / " + list.length;
      };
      gal.addEventListener("click", function (e) {
        var a = e.target.closest("a[data-lb]"); if (!a) return;
        e.preventDefault(); opener = a; list = match();
        show(list.indexOf(a.parentElement)); lb.showModal();
      });
      $("[data-lb-prev]", lb).addEventListener("click", function () { show(at - 1); });
      $("[data-lb-next]", lb).addEventListener("click", function () { show(at + 1); });
      $("[data-lb-close]", lb).addEventListener("click", function () { lb.close(); });
      lb.addEventListener("click", function (e) { if (e.target === lb || e.target === holder || e.target.classList.contains("lb-fig")) lb.close(); });
      lb.addEventListener("keydown", function (e) { if (e.key === "ArrowLeft") show(at - 1); if (e.key === "ArrowRight") show(at + 1); });
      lb.addEventListener("close", function () { holder.textContent = ""; if (opener) opener.focus(); });
      var tx = null;
      lb.addEventListener("touchstart", function (e) { tx = e.touches[0].clientX; }, { passive: true });
      lb.addEventListener("touchend", function (e) { if (tx === null) return; var dx = e.changedTouches[0].clientX - tx; tx = null; if (Math.abs(dx) > 50) show(at + (dx < 0 ? 1 : -1)); });
    }
  }

  /* ---------- enquiry form (mailto; see the FORM SERVICE comment in the HTML) ---------- */
  $$("form[data-mailto]").forEach(function (form) {
    var statusEl = $(".form-status", form);
    var err = function (input, msg) {
      var id = input.id + "-err", el = d.getElementById(id);
      if (!msg) { input.removeAttribute("aria-invalid"); input.removeAttribute("aria-describedby"); if (el) el.remove(); return; }
      if (!el) { el = d.createElement("p"); el.id = id; el.className = "field-error"; input.parentElement.appendChild(el); }
      el.textContent = msg; input.setAttribute("aria-invalid", "true"); input.setAttribute("aria-describedby", id);
    };
    var check = function (input) {
      var v = input.value.trim(), msg = "";
      if (input.required && !v) msg = "Please fill in this field.";
      else if (input.type === "email" && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = "Please enter a valid email address.";
      err(input, msg); return !msg;
    };
    $$("input, textarea", form).forEach(function (i) { i.addEventListener("blur", function () { if (i.hasAttribute("aria-invalid")) check(i); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var fields = $$("input:not([type=checkbox]), textarea", form), bad = fields.filter(function (i) { return !check(i); });
      if (bad.length) { bad[0].focus(); statusEl.textContent = "Please check the highlighted fields."; return; }
      var lines = [], services = $$("input[type=checkbox]:checked", form).map(function (c) { return c.value; });
      fields.forEach(function (i) { if (i.value.trim()) lines.push(i.name + ": " + i.value.trim()); if (i.name === "Phone" && services.length) lines.push("Services: " + services.join(", ")); });
      var href = form.getAttribute("action") + "?subject=" + encodeURIComponent(form.getAttribute("data-mailto")) + "&body=" + encodeURIComponent(lines.join("\n"));
      statusEl.textContent = "Opening your email app. If nothing happens, email us at " + form.getAttribute("action").replace("mailto:", "") + ".";
      w.location.href = href;
    });
  });
})();
