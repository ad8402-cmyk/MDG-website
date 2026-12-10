/* MDG Makeup & Hair: Soft Minimal. Vanilla, deferred, no dependencies. */
(function () {
  "use strict";
  var d = document, $ = function (s, c) { return (c || d).querySelector(s); },
    $$ = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); },
    calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- mobile navigation ---- */
  var burger = $(".burger"), nav = $("#nav"), mq = matchMedia("(min-width:1100px)");
  function setNav(open) {
    nav.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open);
    burger.setAttribute("aria-label", open ? "Close menu" : "Menu");
    d.documentElement.style.overflow = open ? "hidden" : "";
    $$("main,footer").forEach(function (el) { el.inert = open; });
  }
  if (burger) {
    burger.addEventListener("click", function () { setNav(!nav.classList.contains("open")); });
    d.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { setNav(false); burger.focus(); }
    });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setNav(false); });
    mq.addEventListener("change", function () { setNav(false); });
  }

  /* ---- hero video: only on capable connections, never with reduced motion ---- */
  var vid = $(".hero-media video");
  if (vid) {
    var c = navigator.connection || {}, tog = $(".v-toggle");
    if (!calm && !c.saveData && !/(^|-)2g$/.test(c.effectiveType || "")) {
      var start = function () {
        vid.src = vid.getAttribute("data-src");
        vid.addEventListener("playing", function () { vid.classList.add("on"); tog.hidden = false; }, { once: true });
        var p = vid.play(); if (p) p.catch(function () {});
      };
      if (d.readyState === "complete") start(); else addEventListener("load", start);
      tog.addEventListener("click", function () {
        var off = !vid.paused;
        if (off) vid.pause(); else vid.play();
        tog.classList.toggle("paused", off);
        tog.setAttribute("aria-label", off ? "Play video" : "Pause video");
      });
    }
  }

  /* ---- flip cards: a second tap turns the card back even where the tap left focus inside it ---- */
  $$(".flip").forEach(function (card) {
    card.addEventListener("click", function (e) {
      if (e.detail && !e.target.closest("a")) setTimeout(function () {
        if (!card.classList.contains("is-flipped") && card.contains(d.activeElement)) d.activeElement.blur();
      });
    });
  });

  /* ---- home gallery strip arrows ---- */
  var strip = $(".strip");
  $$("[data-strip]").forEach(function (b) {
    b.addEventListener("click", function () {
      strip.scrollBy({ left: b.getAttribute("data-strip") * strip.clientWidth * 0.8, behavior: calm ? "auto" : "smooth" });
    });
  });

  /* ---- testimonials crossfade ---- */
  $$("[data-slides]").forEach(function (root) {
    var s = $$(".t-slide", root), n = s.length, i = 0, timer, count = $(".t-count", root), pause = $(".t-pause", root), auto = !calm, hold = false,
      grid = matchMedia("(min-width:760px)");   // from tablet up the four quotes sit side by side (CSS)
    function show(k) {
      i = (k + n) % n;
      s.forEach(function (el, j) { el.classList.toggle("is-active", j === i); el.inert = !grid.matches && j !== i; });
      count.textContent = (i + 1) + " / " + n;
    }
    function tick() { clearInterval(timer); if (auto && !hold && !grid.matches) timer = setInterval(function () { show(i + 1); }, 7000); }
    $$("[data-t]", root).forEach(function (b) {
      b.addEventListener("click", function () { show(i + +b.getAttribute("data-t")); root.setAttribute("aria-live", "polite"); tick(); });
    });
    if (auto) {
      pause.hidden = false;
      pause.addEventListener("click", function () { auto = !auto; pause.textContent = auto ? "Pause" : "Play"; root.setAttribute("aria-live", auto ? "off" : "polite"); tick(); });
      ["mouseenter", "focusin"].forEach(function (ev) { root.addEventListener(ev, function () { hold = true; tick(); }); });
      ["mouseleave", "focusout"].forEach(function (ev) { root.addEventListener(ev, function () { hold = false; tick(); }); });
    }
    grid.addEventListener("change", function () { show(i); tick(); });
    show(0); tick();
  });

  /* ---- gallery "Load more" ---- */
  $$("[data-more]").forEach(function (btn) {
    var grid = d.getElementById(btn.getAttribute("data-more")), step = +grid.getAttribute("data-page"),
      total = grid.children.length, status = $(".grid-status", btn.parentNode);
    function update(say) {
      var left = $$(".more-item:not(.show)", grid).length;
      btn.hidden = !left;
      if (say) status.textContent = "Showing " + (total - left) + " of " + total + " photos";
    }
    btn.addEventListener("click", function () {
      var next = $$(".more-item:not(.show)", grid).slice(0, step);
      next.forEach(function (li) { li.classList.add("show"); });
      update(true);
      if (next[0]) $("a", next[0]).focus({ preventScroll: true });
    });
    update(true);
  });

  /* ---- lightbox: one native <dialog>, built on first use ---- */
  var lb, lbImg, lbCap, lbCount, set = [], at = 0;
  function build() {
    lb = d.createElement("dialog");
    lb.className = "lb";
    lb.setAttribute("aria-label", "Photo viewer");
    var arrow = function (dir) { return '<svg viewBox="0 0 28 12" width="24" height="12" aria-hidden="true"><path d="' + (dir < 0 ? "M28 6H2M7 1L2 6l5 5" : "M0 6h26M21 1l5 5-5 5") + '" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>'; };
    lb.innerHTML = '<div class="lb-top"><span class="lb-count" aria-live="polite"></span><button type="button" data-x aria-label="Close photo viewer"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M2 2l12 12M14 2L2 14" stroke="currentColor" stroke-width="1.2"/></svg></button></div>' +
      '<figure class="lb-fig"><button type="button" data-go="-1" aria-label="Previous photo">' + arrow(-1) + '</button><div class="lb-img"><img alt="" width="1200" height="1500" decoding="async"></div><button type="button" data-go="1" aria-label="Next photo">' + arrow(1) + '</button></figure><p class="lb-cap"></p>';
    d.body.appendChild(lb);
    lbImg = $("img", lb); lbCap = $(".lb-cap", lb); lbCount = $(".lb-count", lb);
    lbImg.addEventListener("load", function () { lbImg.width = lbImg.naturalWidth; lbImg.height = lbImg.naturalHeight; lbImg.classList.remove("wait"); });
    lb.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (b && b.hasAttribute("data-go")) go(at + +b.getAttribute("data-go"));
      else if (b || e.target === lb || e.target.classList.contains("lb-img") || e.target.classList.contains("lb-fig")) lb.close();
    });
    lb.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") go(at + 1); else if (e.key === "ArrowLeft") go(at - 1);
    });
    var x0 = null;
    lb.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) go(at + (dx < 0 ? 1 : -1));
    });
    lb.addEventListener("close", function () { d.documentElement.style.overflow = ""; lbImg.removeAttribute("src"); });
  }
  function go(k) {
    at = (k + set.length) % set.length;
    var a = set[at], alt = $("img", a).alt;
    lbImg.classList.add("wait");
    lbImg.src = a.href; lbImg.alt = alt;
    lbCap.textContent = alt;
    lbCount.textContent = (at + 1) + " / " + set.length;
  }
  $$("[data-lb]").forEach(function (root) {
    root.addEventListener("click", function (e) {
      var a = e.target.closest("a.g");
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || !("HTMLDialogElement" in window)) return;
      e.preventDefault();
      if (!lb) build();
      set = $$("a.g", root);
      d.documentElement.style.overflow = "hidden";
      lb.showModal();
      go(set.indexOf(a));
    });
  });

  /* ---- forms: polite validation, then a pre-filled email (no backend yet) ----
     To use a form service instead, give the <form> an action/method and remove
     data-mailto: forms without data-mailto are left alone by this script. */
  var EMAIL = "info@mdgmakeuphairbrisbane.com.au";
  function check(el) {
    var v = el.value.trim(), msg = "", name = $('label[for="' + el.id + '"]').firstChild.textContent.trim().toLowerCase();
    if (el.required && !v) msg = "Please add your " + name + ".";
    else if (v && el.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) msg = "Please check this email address, for example name@example.com.";
    else if (v && el.type === "tel" && v.replace(/\D/g, "").length < 8) msg = "Please check this phone number.";
    var err = d.getElementById(el.id + "-err");
    if (msg) {
      if (!err) { err = d.createElement("p"); err.className = "err"; err.id = el.id + "-err"; el.parentNode.appendChild(err); }
      err.textContent = msg;
      el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", err.id);
    } else if (err) { err.remove(); el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); }
    return !msg;
  }
  $$("form[data-mailto]").forEach(function (form) {
    var fields = $$("input,select,textarea", form), status = $(".form-status", form);
    fields.forEach(function (el) {
      el.addEventListener("blur", function () { if (el.value || el.hasAttribute("aria-invalid")) check(el); });
      el.addEventListener("input", function () { if (el.hasAttribute("aria-invalid")) check(el); });
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var bad = fields.filter(function (el) { return !check(el); });
      if (bad.length) { status.textContent = "Please check the highlighted field" + (bad.length > 1 ? "s" : "") + " above."; bad[0].focus(); return; }
      var lines = fields.filter(function (el) { return el.value.trim(); }).map(function (el) {
        return $('label[for="' + el.id + '"]').firstChild.textContent.trim() + ": " + el.value.trim();
      });
      location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(form.getAttribute("data-mailto")) + "&body=" + encodeURIComponent(lines.join("\n"));
      status.textContent = "Thank you. Your email app should now open with your message ready to send. If it doesn't, please email " + EMAIL + " or call 0410 616 408.";
    });
  });
})();
