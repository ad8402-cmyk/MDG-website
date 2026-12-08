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

  /* Horizontal scrollers (home slider + brand logos) */
  document.querySelectorAll("[data-scroller]").forEach(function (wrap) {
    var track = wrap.querySelector("[data-track]");
    var prev = wrap.querySelector("[data-prev]");
    var next = wrap.querySelector("[data-next]");
    var counter = wrap.querySelector("[data-counter]");
    function pageCount() { return Math.max(1, Math.ceil((track.scrollWidth - 4) / track.clientWidth)); }
    function update() {
      var max = track.scrollWidth - track.clientWidth - 2;
      if (prev) prev.disabled = track.scrollLeft <= 2 && !wrap.hasAttribute("data-loop");
      if (next) next.disabled = track.scrollLeft >= max && !wrap.hasAttribute("data-loop");
      if (counter) {
        var page = Math.min(pageCount(), Math.round(track.scrollLeft / track.clientWidth) + 1);
        if (track.scrollLeft >= max) page = pageCount();
        counter.textContent = page + "/" + pageCount();
      }
    }
    function go(dir) {
      var max = track.scrollWidth - track.clientWidth - 2;
      if (wrap.hasAttribute("data-loop")) {
        if (dir > 0 && track.scrollLeft >= max) { track.scrollTo({ left: 0 }); return; }
        if (dir < 0 && track.scrollLeft <= 2) { track.scrollTo({ left: track.scrollWidth }); return; }
      }
      track.scrollBy({ left: dir * track.clientWidth * 0.9 });
    }
    if (prev) prev.addEventListener("click", function () { go(-1); });
    if (next) next.addEventListener("click", function () { go(1); });
    track.addEventListener("scroll", function () { window.requestAnimationFrame(update); }, { passive: true });
    window.addEventListener("resize", update);
    update();

    /* Brand logos auto-advance like the original */
    if (wrap.hasAttribute("data-autoplay") && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var timer = setInterval(function () { go(1); }, 3500);
      wrap.addEventListener("mouseenter", function () { clearInterval(timer); });
    }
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
    lbImg.src = img.currentSrc || img.src;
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

  /* "Load More" on the photography gallery */
  document.querySelectorAll("[data-load-more]").forEach(function (btn) {
    var gallery = document.getElementById(btn.getAttribute("data-load-more"));
    btn.addEventListener("click", function () {
      var hidden = gallery.querySelectorAll(".is-hidden");
      for (var i = 0; i < Math.min(10, hidden.length); i++) hidden[i].classList.remove("is-hidden");
      if (!gallery.querySelector(".is-hidden")) btn.parentElement.remove();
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
