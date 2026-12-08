/* MDG Makeup & Hair – static clone behaviour */
(function () {
  "use strict";
  var EMAIL = "info@mdgmakeuphairbrisbane.com.au";

  /* Mobile navigation */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      document.body.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  /* Reveal-on-scroll (mirrors the Wix entrance animations) */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Testimonials slideshow, as on the original: crossfades (1s) to the next
     testimonial every 5s, pauses while the mouse is over it, long arrows. */
  document.querySelectorAll("[data-slideshow]").forEach(function (show) {
    var slides = Array.prototype.slice.call(show.querySelectorAll(".t-slide"));
    var interval = (parseInt(show.getAttribute("data-interval"), 10) || 5000) + 1000;
    var current = 0, timer = null, hovering = false;
    function go(i) {
      current = (i + slides.length) % slides.length;
      slides.forEach(function (s, k) {
        s.classList.toggle("is-active", k === current);
        if (k === current) s.removeAttribute("inert"); else s.setAttribute("inert", "");
      });
    }
    function schedule() {
      clearTimeout(timer);
      if (reduceMotion || slides.length < 2) return;
      timer = setTimeout(function () {
        if (!hovering && !document.hidden) go(current + 1);
        schedule();
      }, interval);
    }
    show.querySelector(".t-prev").addEventListener("click", function () { go(current - 1); schedule(); });
    show.querySelector(".t-next").addEventListener("click", function () { go(current + 1); schedule(); });
    show.addEventListener("mouseenter", function () { hovering = true; });
    show.addEventListener("mouseleave", function () { hovering = false; });
    schedule();
  });

  /* Brand logos: like the original Wix slider gallery, the strip glides
     continuously in a loop while the mouse is over it, and stops otherwise.
     Hovering an arrow plays it in that arrow's direction; clicking an arrow
     moves one logo. On touch screens it plays on its own. */
  document.querySelectorAll("[data-brand-slider]").forEach(function (slider) {
    var track = slider.querySelector(".brand-track");
    var originals = Array.prototype.slice.call(track.children);
    originals.forEach(function (img) {            /* second copy for a seamless loop */
      var clone = img.cloneNode(true);
      clone.alt = ""; clone.setAttribute("aria-hidden", "true");
      track.appendChild(clone);
    });
    var step = 223;                                /* 203px logo + 20px gap */
    var loopWidth = step * originals.length;
    var offset = 0, dir = 0, speed = 60, last = null, nudge = 0;
    var touch = window.matchMedia("(hover: none)").matches;
    function frame(t) {
      var dt = last === null ? 0 : Math.min(0.05, (t - last) / 1000);
      last = t;
      var move = dir * speed * dt;
      if (nudge) { var n = Math.sign(nudge) * Math.min(Math.abs(nudge), 600 * dt); nudge -= n; move += n; }
      offset = ((offset + move) % loopWidth + loopWidth) % loopWidth;
      track.style.transform = "translateX(" + (-offset) + "px)";
      requestAnimationFrame(frame);
    }
    slider.addEventListener("mouseenter", function () { dir = 1; });
    slider.addEventListener("mouseleave", function () { dir = 0; });
    slider.querySelectorAll(".arrow-btn").forEach(function (btn) {
      var d = parseInt(btn.getAttribute("data-dir"), 10);
      btn.addEventListener("mouseenter", function () { dir = d; speed = 120; });
      btn.addEventListener("mouseleave", function () { dir = 1; speed = 60; });
      btn.addEventListener("click", function () { nudge += d * step; });
    });
    if (touch && !reduceMotion) dir = 1;
    if (!reduceMotion || touch) requestAnimationFrame(frame);
  });

  /* Paginated grid gallery (home page), matching the original Wix gallery:
     7 photos per page on desktop, 1s crossfade, advances automatically
     2s after each transition, arrows and "1/2" counter shown on hover.
     Smaller screens get fewer photos per page so they stay a usable size. */
  document.querySelectorAll("[data-paged-gallery]").forEach(function (gal) {
    var stage = gal.querySelector(".pg-stage");
    var items = Array.prototype.slice.call(stage.querySelectorAll(".pg-item"));
    var prev = gal.querySelector(".pg-prev");
    var next = gal.querySelector(".pg-next");
    var counter = gal.querySelector(".pg-counter");
    var desktopPerPage = parseInt(gal.getAttribute("data-per-page"), 10) || 7;
    var wait = (parseInt(gal.getAttribute("data-interval"), 10) || 2000) + 1000; /* pause + fade */
    var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var pages = [], current = 0, perPage = 0, timer = null, hovering = false;

    function perPageForWidth() {
      var w = window.innerWidth;
      return w >= 900 ? desktopPerPage : (w >= 560 ? 4 : 2);
    }
    function build() {
      var n = perPageForWidth();
      if (n === perPage) return;
      var firstShown = perPage ? current * perPage : 0;
      perPage = n;
      stage.textContent = "";
      pages = [];
      var total = Math.ceil(items.length / n);
      for (var i = 0; i < items.length; i += n) {
        var page = document.createElement("div");
        page.className = "pg-page";
        page.setAttribute("role", "group");
        page.setAttribute("aria-roledescription", "slide");
        page.setAttribute("aria-label", (pages.length + 1) + " of " + total);
        items.slice(i, i + n).forEach(function (item) { page.appendChild(item); });
        stage.appendChild(page);
        pages.push(page);
      }
      gal.style.setProperty("--per-page", n);
      stage.classList.add("is-ready");
      show(Math.min(Math.floor(firstShown / n), pages.length - 1));
    }
    function show(i) {
      current = (i + pages.length) % pages.length;
      pages.forEach(function (page, k) {
        var active = k === current;
        page.classList.toggle("is-active", active);
        if (active) page.removeAttribute("inert"); else page.setAttribute("inert", "");
      });
      counter.textContent = (current + 1) + "/" + pages.length;
    }
    function lightboxOpen() { return !!document.querySelector(".lightbox.open"); }
    function schedule() {
      clearTimeout(timer);
      if (reduceMotion || pages.length < 2) return;
      timer = setTimeout(function () {
        if (!hovering && !document.hidden && !lightboxOpen()) show(current + 1);
        schedule();
      }, wait);
    }

    prev.addEventListener("click", function () { show(current - 1); schedule(); });
    next.addEventListener("click", function () { show(current + 1); schedule(); });
    gal.addEventListener("mouseenter", function () { hovering = true; });
    gal.addEventListener("mouseleave", function () { hovering = false; });
    gal.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { show(current - 1); schedule(); }
      if (e.key === "ArrowRight") { show(current + 1); schedule(); }
    });

    /* Swipe on touch screens */
    var startX = null;
    stage.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
    stage.addEventListener("touchend", function (e) {
      if (startX === null) return;
      var dx = e.changedTouches[0].clientX - startX;
      startX = null;
      if (Math.abs(dx) > 40) { show(current + (dx < 0 ? 1 : -1)); schedule(); }
    });

    var resizeTimer;
    window.addEventListener("resize", function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(build, 150);
    });
    build();
    schedule();
  });

  /* Lightbox for galleries and the home slider */
  var lb, lbImg, lbCount, group = [], index = 0;
  function buildLightbox() {
    lb = document.createElement("div");
    lb.className = "lightbox";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.setAttribute("aria-label", "Image viewer");
    lb.innerHTML =
      '<button class="lb-close" aria-label="Close">&times;</button>' +
      '<button class="lb-prev" aria-label="Previous image">&#8249;</button>' +
      '<img alt="">' +
      '<button class="lb-next" aria-label="Next image">&#8250;</button>' +
      '<div class="lb-count"></div>';
    document.body.appendChild(lb);
    lbImg = lb.querySelector("img");
    lbCount = lb.querySelector(".lb-count");
    lb.querySelector(".lb-close").addEventListener("click", close);
    lb.querySelector(".lb-prev").addEventListener("click", function () { show(index - 1); });
    lb.querySelector(".lb-next").addEventListener("click", function () { show(index + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "ArrowRight") show(index + 1);
    });
  }
  function show(i) {
    index = (i + group.length) % group.length;
    var img = group[index].querySelector("img");
    lbImg.src = group[index].getAttribute("data-full") || img.currentSrc || img.src;
    lbImg.alt = img.alt;
    lbCount.textContent = (index + 1) + " / " + group.length;
  }
  function close() { lb.classList.remove("open"); document.body.style.overflow = ""; }
  document.querySelectorAll("[data-lightbox]").forEach(function (container) {
    container.addEventListener("click", function (e) {
      var btn = e.target.closest("button");
      if (!btn || !container.contains(btn)) return;
      if (!lb) buildLightbox();
      group = Array.prototype.slice.call(container.querySelectorAll("button")).filter(function (b) {
        return !b.classList.contains("is-hidden");
      });
      show(group.indexOf(btn));
      lb.classList.add("open");
      document.body.style.overflow = "hidden";
      lb.querySelector(".lb-close").focus();
    });
  });

  /* "Load More" on the galleries: like the original, one click shows the rest */
  document.querySelectorAll("[data-load-more]").forEach(function (btn) {
    var gallery = document.getElementById(btn.getAttribute("data-load-more"));
    btn.addEventListener("click", function () {
      gallery.querySelectorAll(".is-hidden").forEach(function (b) { b.classList.remove("is-hidden"); });
      btn.parentElement.remove();
    });
  });

  /* Forms: the original posts to Wix's servers. Here, a submission opens
     the visitor's email app with the details filled in, addressed to MDG. */
  document.querySelectorAll("form[data-mailto]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var lines = [];
      Array.prototype.forEach.call(form.elements, function (el) {
        if (!el.name || !el.value) return;
        var label = form.querySelector('label[for="' + el.id + '"]');
        lines.push((label ? label.textContent.replace("*", "").trim() : el.name) + ": " + el.value);
      });
      var subject = form.getAttribute("data-mailto") || "Website enquiry";
      window.location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(lines.join("\n"));
      var status = form.querySelector(".form-status");
      if (status) status.textContent = "Thanks for submitting! Your email app should open with your message ready to send.";
    });
  });

  /* Footer year stays as on the original (© 2025), nothing to update. */
})();
