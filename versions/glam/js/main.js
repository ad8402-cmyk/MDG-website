/* MDG Makeup & Hair: Dark Glam. Small, dependency-free progressive enhancement. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var EMAIL = "info@mdgmakeuphairbrisbane.com.au";

  /* ---------- header + mobile navigation ---------- */
  var header = $("[data-header]"), toggle = $(".nav-toggle"), nav = $("#site-nav");
  /* the condensed .is-scrolled state is set by the shared motion kit ([data-sticky-header]) */
  function setNav(open) {
    root.classList.toggle("nav-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    doc.body.style.overflow = open ? "hidden" : "";
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () { setNav(toggle.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setNav(false); });
    doc.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && root.classList.contains("nav-open")) { setNav(false); toggle.focus(); }
    });
    window.matchMedia("(min-width: 1100px)").addEventListener("change", function () { setNav(false); });
  }

  /* ---------- hero: cinematic drift while scrolling away (reveals, parallax, ticker, counters and flip cards
     come from the shared motion kit in assets/motion/) ---------- */
  var heroMedia = $("[data-hero-media]"), heroInner = $("[data-hero-inner]");
  if (heroMedia && heroInner && !reduceMotion.matches) {
    var heroTick = false, heroBox = heroMedia.parentNode;
    var heroDrift = function () {
      heroTick = false;
      var y = Math.max(0, window.scrollY), h = heroBox.offsetHeight;
      if (y > h) return;
      heroMedia.style.transform = y ? "translate3d(0," + (y * 0.2).toFixed(1) + "px,0)" : "";
      heroInner.style.transform = y ? "translate3d(0," + (y * -0.08).toFixed(1) + "px,0)" : "";
      heroInner.style.opacity = y ? Math.max(0, 1 - y / (h * 0.8)).toFixed(3) : "";
    };
    window.addEventListener("scroll", function () { if (!heroTick) { heroTick = true; requestAnimationFrame(heroDrift); } }, { passive: true });
    heroDrift();
  }

  /* ---------- hero video pause control ---------- */
  var video = $(".hero-video"), heroBtn = $("[data-hero-pause]");
  if (video && heroBtn) {
    var setHero = function (paused) {
      heroBtn.setAttribute("aria-pressed", String(paused));
      heroBtn.setAttribute("aria-label", paused ? "Play background video" : "Pause background video");
    };
    if (reduceMotion.matches) { video.removeAttribute("autoplay"); video.pause(); setHero(true); }
    heroBtn.addEventListener("click", function () {
      if (video.paused) { var p = video.play(); if (p && p.catch) p.catch(function () {}); setHero(false); }
      else { video.pause(); setHero(true); }
    });
  }

  /* ---------- shared dialog helpers ---------- */
  function swipe(el, handlers) {
    var sx = 0, sy = 0, st = 0, down = false;
    el.addEventListener("pointerdown", function (e) {
      if (e.button) return;
      down = true; sx = e.clientX; sy = e.clientY; st = Date.now();
      if (handlers.down) handlers.down(e);
    });
    var end = function (e) {
      if (!down) return; down = false;
      var dx = e.clientX - sx, dy = e.clientY - sy, dt = Date.now() - st;
      if (e.type === "pointercancel") { if (handlers.cancel) handlers.cancel(); return; }
      if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy)) handlers.swipe(dx < 0 ? "next" : "prev");
      else if (dy > 90 && Math.abs(dy) > Math.abs(dx)) handlers.swipe("down");
      else if (dt < 280 && Math.abs(dx) < 12 && Math.abs(dy) < 12) { if (handlers.tap) handlers.tap(e); }
      else if (handlers.cancel) handlers.cancel();
    };
    el.addEventListener("pointerup", end);
    el.addEventListener("pointercancel", end);
    el.addEventListener("pointerleave", function (e) { if (down) { down = false; if (handlers.cancel) handlers.cancel(); } });
  }
  function preload(src) { if (src) { var i = new Image(); i.src = src; } }
  function assetBase() {
    var l = $('link[rel="icon"]'); return l ? l.getAttribute("href").replace(/img\/logo\.png$/, "") : "../../assets/";
  }

  /* ---------- The Looks: story viewer ---------- */
  var story = $("#story"), looksData = $("#looks-data");
  if (story && looksData && story.showModal) {
    var looks = JSON.parse(looksData.textContent), order = Object.keys(looks), base = assetBase();
    var sImg = $(".story-img", story), sBg = $(".story-bg", story), sBars = $(".story-bars", story),
        sTitle = $("#story-title", story), sCount = $(".story-count", story), sCap = $(".story-caption", story),
        sLink = $(".story-link", story), sPause = $(".story-pause", story), sStage = $(".story-stage", story);
    var cur = null, idx = 0, userPaused = false, held = false, opener = null, DURATION = 5200;

    var applyState = function () {
      var paused = userPaused || held;
      sStage.style.setProperty("--story-state", paused ? "paused" : "running");
      sPause.setAttribute("aria-pressed", String(userPaused));
      sPause.setAttribute("aria-label", userPaused ? "Play story" : "Pause story");
      sCap.setAttribute("aria-live", userPaused ? "polite" : "off");
    };
    var show = function (i) {
      var items = looks[cur].items; idx = i;
      var bars = $$("i", sBars);
      bars.forEach(function (b, k) { b.className = k < i ? "is-done" : ""; });
      var item = items[i], src = base + item[0];
      sImg.classList.remove("is-ready");
      sCap.textContent = item[1];
      sCount.textContent = (i + 1) + " / " + items.length;
      var ready = function () {
        if (sImg.getAttribute("src") !== src) return;
        sImg.classList.toggle("is-wide", sImg.naturalWidth > sImg.naturalHeight * 0.95);
        sImg.classList.add("is-ready");
        sBg.style.backgroundImage = 'url("' + src + '")';
        void bars[i].offsetWidth;
        bars[i].className = "is-active" + (userPaused && reduceMotion.matches ? " is-static" : "");
      };
      sImg.onload = ready; sImg.onerror = ready;
      sImg.setAttribute("src", src);
      if (sImg.complete && sImg.naturalWidth) ready();
      if (items[i + 1]) preload(base + items[i + 1][0]);
    };
    var open = function (cat, from) {
      cur = cat; opener = from || opener;
      var items = looks[cat].items;
      sTitle.textContent = looks[cat].label;
      sLink.setAttribute("href", "make-up-hair#" + cat);
      sLink.firstChild.nodeValue = looks[cat].label + " portfolio ";
      sBars.innerHTML = new Array(items.length + 1).join("<i></i>");
      sStage.style.setProperty("--story-ms", DURATION + "ms");
      if (!story.open) { story.showModal(); userPaused = reduceMotion.matches; }
      applyState(); show(0);
    };
    var close = function () { if (story.open) story.close(); };
    var next = function () {
      var items = looks[cur].items;
      if (idx < items.length - 1) return show(idx + 1);
      var n = order.indexOf(cur) + 1;
      if (n < order.length) open(order[n]); else close();
    };
    var prev = function () {
      if (idx > 0) return show(idx - 1);
      var n = order.indexOf(cur) - 1;
      if (n >= 0) { open(order[n]); } else show(0);
    };
    sBars.addEventListener("animationend", function (e) { if (e.animationName === "storyFill" && story.open) next(); });
    story.addEventListener("close", function () {
      sImg.onload = sImg.onerror = null; sBars.innerHTML = ""; held = false;
      if (opener && opener.focus) opener.focus();
    });
    $(".story-close", story).addEventListener("click", close);
    $(".story-next", story).addEventListener("click", next);
    $(".story-prev", story).addEventListener("click", prev);
    sPause.addEventListener("click", function () { userPaused = !userPaused; applyState(); });
    story.addEventListener("click", function (e) { if (e.target === story || e.target === sBg) close(); });
    story.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); next(); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); prev(); }
      else if (e.key === " " && !e.target.closest("button, a")) { e.preventDefault(); userPaused = !userPaused; applyState(); }
    });
    swipe($("[data-story-tap]", story), {
      down: function () { held = true; applyState(); },
      cancel: function () { held = false; applyState(); },
      tap: function (e) {
        held = false; applyState();
        var r = sStage.getBoundingClientRect();
        if (e.clientX - r.left < r.width * 0.32) prev(); else next();
      },
      swipe: function (dir) { held = false; applyState(); if (dir === "down") close(); else if (dir === "next") next(); else prev(); }
    });
    doc.addEventListener("visibilitychange", function () { if (story.open) { held = doc.hidden; applyState(); } });
    $$("[data-look]").forEach(function (btn) {
      btn.addEventListener("click", function () { open(btn.getAttribute("data-look"), btn); });
    });
  }

  /* ---------- lightbox ---------- */
  var lb = $("#lightbox"), lbOpen = null;
  if (lb && lb.showModal) {
    var lImg = $(".lb-img", lb), lCap = $(".lb-caption", lb), lCount = $(".lb-count", lb);
    var set = [], at = 0, lbOpener = null;
    var lbShow = function (i) {
      at = (i + set.length) % set.length;
      var a = set[at], src = a.getAttribute("href"), alt = $("img", a).getAttribute("alt");
      lImg.classList.remove("is-ready");
      var ready = function () { if (lImg.getAttribute("src") === src) lImg.classList.add("is-ready"); };
      lImg.onload = ready; lImg.onerror = ready;
      lImg.removeAttribute("width"); lImg.removeAttribute("height");
      lImg.setAttribute("src", src); lImg.setAttribute("alt", alt);
      if (lImg.complete && lImg.naturalWidth) ready();
      lCap.textContent = alt; lCount.textContent = (at + 1) + " / " + set.length;
      preload(set[(at + 1) % set.length].getAttribute("href"));
    };
    lbOpen = function (links, link) { set = links; lbOpener = link; lb.showModal(); lbShow(links.indexOf(link)); };
    $(".lb-close", lb).addEventListener("click", function () { lb.close(); });
    $(".lb-next", lb).addEventListener("click", function () { lbShow(at + 1); });
    $(".lb-prev", lb).addEventListener("click", function () { lbShow(at - 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.classList.contains("lb-figure")) lb.close(); });
    lb.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); lbShow(at + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); lbShow(at - 1); }
    });
    lb.addEventListener("close", function () { if (lbOpener) lbOpener.focus(); });
    swipe(lImg, { swipe: function (d) { if (d === "down") lb.close(); else lbShow(at + (d === "next" ? 1 : -1)); } });
    lImg.addEventListener("dragstart", function (e) { e.preventDefault(); });
    doc.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[data-lb]");
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      var scope = a.closest("[data-gallery], [data-gallery-plain]");
      var links = $$("a[data-lb]", scope).filter(function (l) { return !l.closest("[hidden]"); });
      e.preventDefault(); lbOpen(links, a);
    });
  }

  /* ---------- portfolio grid: filter + load more ---------- */
  $$("[data-gallery]").forEach(function (grid) {
    var section = grid.closest("section"), items = $$(".pf-item", grid), more = $("[data-more]", section),
        status = $("[data-status]", section), chips = $$("[data-filter]", section);
    var STEP = 24, shown = STEP, filter = "all";
    var apply = function (announceNew) {
      var total = 0, n = 0;
      items.forEach(function (it) {
        var match = filter === "all" || it.getAttribute("data-cat") === filter;
        if (match) total++;
        var vis = match && n < shown;
        if (vis) n++;
        if (vis && it.hidden && announceNew) it.classList.add("is-new"); else it.classList.remove("is-new");
        it.hidden = !vis;
      });
      if (more) more.hidden = n >= total;
      if (status) status.textContent = "Showing " + n + " of " + total + " photos";
      return n;
    };
    var setFilter = function (f, scroll) {
      if (!chips.some(function (c) { return c.getAttribute("data-filter") === f; })) return;
      filter = f; shown = STEP;
      chips.forEach(function (c) {
        var on = c.getAttribute("data-filter") === f;
        c.classList.toggle("is-active", on); c.setAttribute("aria-pressed", String(on));
      });
      apply(false);
      if (scroll) section.scrollIntoView({ behavior: reduceMotion.matches ? "auto" : "smooth", block: "start" });
    };
    chips.forEach(function (c) { c.addEventListener("click", function () { setFilter(c.getAttribute("data-filter")); }); });
    if (more) more.addEventListener("click", function () {
      var before = shown; shown += STEP; apply(true);
      var vis = items.filter(function (it) { return !it.hidden; });
      var first = vis[before]; if (first) $("a", first).focus({ preventScroll: true });
    });
    var fromHash = function (scroll) {
      var h = decodeURIComponent(location.hash.slice(1));
      if (h && chips.length) setFilter(h, scroll);
    };
    apply(false); fromHash(true);
    window.addEventListener("hashchange", function () { fromHash(true); });
  });

  /* ---------- testimonial spotlight ---------- */
  $$("[data-slider]").forEach(function (sl) {
    var slides = $$("[data-slide]", sl), count = $("[data-count]", sl), pauseBtn = $("[data-pause]", sl);
    var i = 0, timer = null, paused = reduceMotion.matches, hover = false;
    /* data-slider-grid="(media query)": while it matches, every slide is shown side by side as a card grid */
    var gridQuery = sl.getAttribute("data-slider-grid"), gridMq = gridQuery ? window.matchMedia(gridQuery) : null;
    var isGrid = function () { return !!gridMq && gridMq.matches; };
    var go = function (n, user) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) {
        s.classList.toggle("is-active", k === i);
        if (k === i || isGrid()) { s.removeAttribute("aria-hidden"); } else { s.setAttribute("aria-hidden", "true"); }
      });
      count.textContent = (i + 1) + " / " + slides.length;
      count.setAttribute("aria-live", user ? "polite" : "off");
      schedule();
    };
    var schedule = function () {
      clearTimeout(timer);
      if (!paused && !hover && !isGrid()) timer = setTimeout(function () { go(i + 1, false); }, 7000);
    };
    var setPaused = function (p) {
      paused = p; pauseBtn.setAttribute("aria-pressed", String(p));
      pauseBtn.setAttribute("aria-label", p ? "Play testimonials" : "Pause testimonials"); schedule();
    };
    $("[data-prev]", sl).addEventListener("click", function () { go(i - 1, true); });
    $("[data-next]", sl).addEventListener("click", function () { go(i + 1, true); });
    pauseBtn.addEventListener("click", function () { setPaused(!paused); });
    sl.addEventListener("mouseenter", function () { hover = true; schedule(); });
    sl.addEventListener("mouseleave", function () { hover = false; schedule(); });
    sl.addEventListener("focusin", function () { hover = true; schedule(); });
    sl.addEventListener("focusout", function () { hover = false; schedule(); });
    sl.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") go(i + 1, true); else if (e.key === "ArrowLeft") go(i - 1, true);
    });
    swipe($(".t-track", sl), { swipe: function (d) { if (d === "next") go(i + 1, true); else if (d === "prev") go(i - 1, true); } });
    if (gridMq) gridMq.addEventListener("change", function () { go(i, false); });
    setPaused(paused); go(0, false);
  });

  /* ---------- team cards ---------- */
  $$("[data-member]").forEach(function (card) {
    var btn = $(".member-toggle", card);
    var set = function (open) { card.classList.toggle("is-open", open); btn.setAttribute("aria-expanded", String(open)); };
    card.addEventListener("click", function (e) {
      if (e.target.closest("a")) return;
      var open = !card.classList.contains("is-open");
      $$("[data-member].is-open").forEach(function (c) { if (c !== card) { c.classList.remove("is-open"); $(".member-toggle", c).setAttribute("aria-expanded", "false"); } });
      set(open);
    });
    card.addEventListener("keydown", function (e) { if (e.key === "Escape") { set(false); btn.blur(); } });
  });

  /* ---------- forms: polite validation, then mailto ---------- */
  $$("form[data-mailto]").forEach(function (form) {
    var status = $(".form-status", form);
    var message = function (el) {
      var label = (form.querySelector('label[for="' + el.id + '"]') || {}).textContent || "This field";
      label = label.replace("*", "").trim();
      if (el.validity.valueMissing) return "Please add your " + label.toLowerCase() + ".";
      if (el.validity.typeMismatch) return "Please check this email address looks right.";
      return "";
    };
    var check = function (el) {
      var msg = message(el), id = el.id + "-error", err = doc.getElementById(id);
      if (msg) {
        if (!err) { err = doc.createElement("span"); err.id = id; err.className = "field-error"; el.parentNode.appendChild(err); }
        err.textContent = msg; el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", id);
      } else { if (err) err.remove(); el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); }
      return !msg;
    };
    var fields = $$("input:not([type=checkbox]), textarea", form);
    fields.forEach(function (el) {
      el.addEventListener("blur", function () { if (el.value || el.getAttribute("aria-invalid")) check(el); });
      el.addEventListener("input", function () { if (el.getAttribute("aria-invalid")) check(el); });
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var bad = fields.filter(function (el) { return !check(el); });
      if (bad.length) { status.textContent = "Almost there: please check the highlighted field" + (bad.length > 1 ? "s" : "") + "."; bad[0].focus(); return; }
      var lines = [], seen = {};
      $$("input, textarea", form).forEach(function (el) {
        if (el.type === "checkbox") {
          if (seen[el.name]) return; seen[el.name] = 1;
          var vals = $$('input[name="' + el.name + '"]:checked', form).map(function (c) { return c.value; });
          if (vals.length) lines.push(el.name + ": " + vals.join(", "));
        } else if (el.value.trim()) lines.push(el.name + ": " + el.value.trim());
      });
      /* FORM SERVICE: replace this mailto hand-off with fetch(form.action, { method: "POST", body: new FormData(form) })
         once a form endpoint (e.g. Formspree) is set on the <form>. */
      var url = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(form.getAttribute("data-mailto")) + "&body=" + encodeURIComponent(lines.join("\n"));
      status.textContent = "Thank you. Your email app should now open with your enquiry ready to send. If it doesn't, email us at " + EMAIL + ".";
      window.location.href = url;
    });
  });
})();
