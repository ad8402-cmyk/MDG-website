/* MDG "Signature" version: site behaviour (the shared motion kit handles reveals, parallax,
   ticker, counters, flip cards and the sticky-header class). No dependencies, no external requests. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };
  var desktop = window.matchMedia("(min-width: 1100px)");

  /* ---------- Mega-menu + mobile menu ---------- */
  var megaLi = $(".nav__mega"), megaBtn = $(".nav__megabtn"), mega = $("#mega");
  var burger = $(".burger"), nav = $("#site-nav"), closeTimer = null;
  function setMega(open) {
    if (!megaLi) return;
    clearTimeout(closeTimer);
    megaLi.classList.toggle("is-open", open);
    megaBtn.setAttribute("aria-expanded", String(open));
  }
  if (megaLi) {
    var hoverAt = 0;
    megaBtn.addEventListener("click", function () {
      // a mouse click straight after hover-opening should not close the panel again
      if (desktop.matches && Date.now() - hoverAt < 600) { setMega(true); return; }
      setMega(megaBtn.getAttribute("aria-expanded") !== "true");
    });
    megaLi.addEventListener("mouseenter", function () { if (desktop.matches) { if (megaBtn.getAttribute("aria-expanded") !== "true") hoverAt = Date.now(); setMega(true); } });
    megaLi.addEventListener("mouseleave", function () { if (desktop.matches) closeTimer = setTimeout(function () { setMega(false); }, 180); });
    megaLi.addEventListener("focusout", function (e) {
      if (desktop.matches && !megaLi.contains(e.relatedTarget)) setMega(false);
    });
    megaBtn.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); setMega(true); var first = $("a", mega); if (first) first.focus(); }
    });
    doc.addEventListener("click", function (e) { if (desktop.matches && !megaLi.contains(e.target)) setMega(false); });
  }
  function setNav(open) {
    root.classList.toggle("nav-open", open);
    burger.setAttribute("aria-expanded", String(open));
    if (open) { var first = $("button, a", nav); if (first) first.focus(); }
    else setMega(false);
  }
  if (burger) {
    burger.addEventListener("click", function () { setNav(burger.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a") && root.classList.contains("nav-open")) setNav(false); });
    desktop.addEventListener("change", function () { if (root.classList.contains("nav-open")) setNav(false); setMega(false); });
    // keep keyboard focus inside the open full-screen menu
    doc.addEventListener("keydown", function (e) {
      if (e.key !== "Tab" || !root.classList.contains("nav-open")) return;
      var f = [burger].concat($$("a, button", nav).filter(function (el) { return el.offsetParent !== null; }));
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && doc.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && doc.activeElement === last) { e.preventDefault(); first.focus(); }
    });
  }
  doc.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    if (megaLi && megaLi.classList.contains("is-open")) { var had = megaLi.contains(doc.activeElement); setMega(false); if (had) megaBtn.focus(); return; }
    if (root.classList.contains("nav-open")) { setNav(false); burger.focus(); }
  });

  /* ---------- Carousels ---------- */
  $$("[data-carousel]").forEach(function (car) {
    var track = $(".car__track", car), slides = $$(".car__slide", car);
    var prev = $("[data-car-prev]", car), next = $("[data-car-next]", car), dotsBox = $("[data-car-dots]", car);
    if (!track || slides.length < 2) return;
    var dots = slides.map(function (s, i) {
      var b = doc.createElement("button");
      b.type = "button"; b.className = "car__dot"; b.setAttribute("aria-label", "Go to slide " + (i + 1) + " of " + slides.length);
      b.addEventListener("click", function () { go(i); });
      dotsBox.appendChild(b); return b;
    });
    function max() { return track.scrollWidth - track.clientWidth; }
    function current() {
      if (track.scrollLeft >= max() - 4) {
        // at the very end: the last slide that can still be the leading one
        for (var k = 0; k < slides.length; k++) if (slides[k].offsetLeft - slides[0].offsetLeft >= max() - 4) return k;
        return slides.length - 1;
      }
      var best = 0, d = Infinity;
      slides.forEach(function (s, i) { var x = Math.abs(s.offsetLeft - slides[0].offsetLeft - track.scrollLeft); if (x < d) { d = x; best = i; } });
      return best;
    }
    function go(i) {
      i = Math.max(0, Math.min(slides.length - 1, i));
      track.scrollTo({ left: Math.min(slides[i].offsetLeft - slides[0].offsetLeft, max()), behavior: reduce ? "auto" : "smooth" });
    }
    function update() {
      var c = current(), atEnd = track.scrollLeft >= max() - 4;
      dots.forEach(function (d, i) {
        var on = i === c || (atEnd && i > c);
        if (on) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current");
      });
      prev.disabled = track.scrollLeft <= 4; next.disabled = atEnd;
      car.setAttribute("data-index", String(c));
    }
    prev.addEventListener("click", function () { go(current() - 1); });
    next.addEventListener("click", function () { go(current() + 1); });
    track.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); go(current() + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); go(current() - 1); }
      else if (e.key === "Home") { e.preventDefault(); go(0); }
      else if (e.key === "End") { e.preventDefault(); go(slides.length - 1); }
    });
    var t; track.addEventListener("scroll", function () { clearTimeout(t); t = setTimeout(update, 60); }, { passive: true });
    window.addEventListener("resize", update); update();
  });

  /* ---------- Tabs ("You'll love us if...") ---------- */
  $$("[data-tabs]").forEach(function (box) {
    var tabs = $$('[role="tab"]', box);
    function select(i, focus) {
      tabs.forEach(function (t, k) {
        var on = k === i, panel = doc.getElementById(t.getAttribute("aria-controls"));
        t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1;
        if (on) { panel.removeAttribute("data-tab-hidden"); panel.querySelectorAll("[data-reveal]").forEach(function (el) { el.classList.add("is-revealed"); }); }
        else panel.setAttribute("data-tab-hidden", "");
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(i); });
      t.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowDown") { e.preventDefault(); select((i + 1) % tabs.length, true); }
        if (e.key === "ArrowLeft" || e.key === "ArrowUp") { e.preventDefault(); select((i - 1 + tabs.length) % tabs.length, true); }
      });
    });
  });

  /* ---------- Gallery: filter chips (URL hash), Load more ---------- */
  var gallery = $("[data-gallery]");
  var visibleLinks = function () { return []; };
  if (gallery) {
    var items = $$(".g-item", gallery), pageSize = parseInt(gallery.getAttribute("data-page"), 10) || 24;
    var more = $("[data-load-more]"), chips = $$("[data-filter]"), status = $("[data-gallery-status]");
    var filter = "all", shown = pageSize;
    var valid = chips.map(function (c) { return c.getAttribute("data-filter"); });
    var matching = function () { return items.filter(function (it) { return filter === "all" || it.getAttribute("data-cat") === filter; }); };
    visibleLinks = function () { return matching().map(function (it) { return $("a", it); }); };
    function render(animateFrom) {
      var m = matching();
      items.forEach(function (it) { it.hidden = true; it.classList.remove("is-in"); });
      m.forEach(function (it, i) {
        it.hidden = i >= shown;
        if (!it.hidden && animateFrom != null && i >= animateFrom && !reduce) { it.style.animationDelay = Math.min((i - animateFrom) * 35, 500) + "ms"; it.classList.add("is-in"); }
      });
      if (more) more.hidden = shown >= m.length;
      chips.forEach(function (c) { if (c.getAttribute("data-filter") === filter) c.setAttribute("aria-current", "true"); else c.removeAttribute("aria-current"); });
      if (status) status.textContent = "Showing " + Math.min(shown, m.length) + " of " + m.length + " photos";
    }
    function fromHash(scroll) {
      var h = location.hash.replace("#", "");
      if (valid.indexOf(h) === -1) return false;
      filter = h; shown = pageSize; render(0);
      if (scroll) { var s = $("#portfolio"); if (s) s.scrollIntoView({ behavior: "instant", block: "start" }); }
      return true;
    }
    chips.forEach(function (c) {
      c.addEventListener("click", function (e) {
        e.preventDefault();
        filter = c.getAttribute("data-filter"); shown = pageSize;
        history.replaceState(null, "", filter === "all" ? location.pathname + location.search : "#" + filter);
        render(0);
      });
    });
    if (more) more.addEventListener("click", function () {
      var from = shown; shown += pageSize; render(from);
      var m = matching(); if (m[from]) { var a = $("a", m[from]); if (a) a.focus({ preventScroll: true }); }
    });
    window.addEventListener("hashchange", function () { fromHash(true); });
    if (!fromHash(true)) render(null);
  }

  /* ---------- Lightbox ---------- */
  var triggers = $$("a[data-lightbox]");
  if (triggers.length && typeof HTMLDialogElement !== "undefined") {
    var lb = doc.createElement("dialog");
    lb.className = "lb"; lb.setAttribute("aria-label", "Photo viewer");
    var arrow = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15M13.5 6.5L19 12l-5.5 5.5"/></svg>';
    var plus = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>';
    lb.innerHTML = '<div class="lb__stage"><img class="lb__img" alt="" width="1200" height="1500"></div><p class="lb__cap"><span class="lb__count"></span><span class="lb__text"></span></p>' +
      '<button type="button" class="lb__btn lb__close" aria-label="Close">' + plus + '</button>' +
      '<button type="button" class="lb__btn lb__prev" aria-label="Previous photo">' + arrow + '</button>' +
      '<button type="button" class="lb__btn lb__next" aria-label="Next photo">' + arrow + '</button>';
    doc.body.appendChild(lb);
    var lbImg = $(".lb__img", lb), lbText = $(".lb__text", lb), lbCount = $(".lb__count", lb), set = [], at = 0, opener = null;
    function show(i) {
      at = (i + set.length) % set.length;
      var a = set[at], img = $("img", a);
      var caption = (img && img.getAttribute("alt")) || (a.getAttribute("aria-label") || "").replace(/^View larger: /, "");
      lbImg.src = a.getAttribute("href"); lbImg.alt = caption;
      lbText.textContent = caption; lbCount.textContent = (at + 1) + " / " + set.length;
      $(".lb__prev", lb).hidden = $(".lb__next", lb).hidden = set.length < 2;
    }
    triggers.forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault(); opener = a;
        var inGallery = a.closest("[data-gallery]");
        set = inGallery ? visibleLinks() : $$("a[data-lightbox]", a.closest("ul") || doc);
        show(Math.max(0, set.indexOf(a)));
        lb.showModal(); $(".lb__close", lb).focus();
      });
    });
    $(".lb__close", lb).addEventListener("click", function () { lb.close(); });
    $(".lb__prev", lb).addEventListener("click", function () { show(at - 1); });
    $(".lb__next", lb).addEventListener("click", function () { show(at + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.classList.contains("lb__stage")) lb.close(); });
    lb.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") show(at + 1);
      if (e.key === "ArrowLeft") show(at - 1);
    });
    var x0 = null;
    lb.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) show(at + (dx < 0 ? 1 : -1));
    });
    lb.addEventListener("close", function () { lbImg.removeAttribute("src"); if (opener) opener.focus(); });
  }

  /* ---------- Enquiry forms (mailto) ---------- */
  // FORM SERVICE: if a form-service endpoint replaces the mailto action, remove data-mailto from the <form>
  // and this handler will leave the normal POST alone (validation still runs).
  $$("form.form").forEach(function (form) {
    var err = $(".form__err", form), ok = $(".form__ok", form);
    form.addEventListener("submit", function (e) {
      var bad = [];
      $$("input, textarea, select", form).forEach(function (f) {
        var v = f.value.trim(), invalid = false;
        if (f.required && !v) invalid = true;
        if (f.type === "email" && v && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) invalid = true;
        if (invalid) { f.setAttribute("aria-invalid", "true"); bad.push(f); } else f.removeAttribute("aria-invalid");
      });
      if (bad.length) {
        e.preventDefault();
        err.textContent = bad.length === 1 && bad[0].type === "email" && bad[0].value.trim()
          ? "Please check your email address so we can reply to you."
          : "Please fill in the highlighted field" + (bad.length > 1 ? "s" : "") + " so we can reply to you.";
        err.hidden = false; ok.hidden = true; bad[0].focus(); return;
      }
      err.hidden = true;
      var to = form.getAttribute("data-mailto");
      if (!to) return;                                   // a real endpoint: let the browser post the form
      e.preventDefault();
      var lines = [], seen = {};
      $$("input, textarea, select", form).forEach(function (f) {
        if (f.type === "checkbox") {
          if (seen[f.name]) return; seen[f.name] = 1;
          var picked = $$('input[name="' + f.name + '"]:checked', form).map(function (c) { return c.value; });
          if (picked.length) lines.push(f.name + ": " + picked.join(", "));
        } else if (f.value.trim()) lines.push(f.name + ": " + f.value.trim());
      });
      var url = "mailto:" + to + "?subject=" + encodeURIComponent(form.getAttribute("data-subject")) + "&body=" + encodeURIComponent(lines.join("\n"));
      form.setAttribute("data-last-mailto", url);
      ok.hidden = false;
      window.location.href = url;
    });
    form.addEventListener("input", function (e) { if (e.target.getAttribute && e.target.getAttribute("aria-invalid")) e.target.removeAttribute("aria-invalid"); });
  });
})();
