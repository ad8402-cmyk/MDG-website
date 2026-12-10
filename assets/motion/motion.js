/* MDG motion kit: shared animation behaviour for every site version.
   Load with <script src=".../assets/motion/motion.js" defer></script> and the matching motion.css.
   No dependencies, no external requests. Honours prefers-reduced-motion. */
(function () {
  "use strict";
  var root = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hasIO = "IntersectionObserver" in window;
  if (!hasIO) return;                       // very old browsers: everything simply stays visible
  if (!reduce) root.classList.add("motion");

  /* ---------- Reveal on scroll ---------- */
  document.querySelectorAll("[data-reveal-stagger]").forEach(function (parent) {
    var step = parseFloat(parent.getAttribute("data-reveal-stagger")) || 0.12;
    parent.querySelectorAll("[data-reveal]").forEach(function (el, i) {
      if (!el.style.getPropertyValue("--reveal-delay")) el.style.setProperty("--reveal-delay", (i * step).toFixed(2) + "s");
    });
  });
  document.querySelectorAll("[data-reveal-delay]").forEach(function (el) {
    el.style.setProperty("--reveal-delay", (parseFloat(el.getAttribute("data-reveal-delay")) / 1000) + "s");
  });
  var revealIO = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("is-revealed"); revealIO.unobserve(e.target); }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
  document.querySelectorAll("[data-reveal]").forEach(function (el) {
    // anything already on screen at load appears straight away (no flash of empty hero)
    var r = el.getBoundingClientRect();
    if (reduce || (r.top < window.innerHeight * 0.92 && r.bottom > 0)) el.classList.add("is-revealed");
    else revealIO.observe(el);
  });

  /* ---------- Count-up numbers ---------- */
  // The HTML holds the real number (good for search engines and no-JS); we only animate up to it.
  var countIO = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      countIO.unobserve(e.target);
      var el = e.target, target = parseFloat(el.getAttribute("data-count-to"));
      var decimals = (el.getAttribute("data-count-to").split(".")[1] || "").length;
      var prefix = el.getAttribute("data-prefix") || "", suffix = el.getAttribute("data-suffix") || "";
      var dur = parseFloat(el.getAttribute("data-count-duration")) || 1600, t0 = null;
      function frame(t) {
        if (t0 === null) t0 = t;
        var p = Math.min(1, (t - t0) / dur), eased = 1 - Math.pow(1 - p, 3);
        el.textContent = prefix + (target * eased).toFixed(decimals) + suffix;
        if (p < 1) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    });
  }, { threshold: 0.6 });
  if (!reduce) document.querySelectorAll("[data-count-to]").forEach(function (el) { countIO.observe(el); });

  /* ---------- Marquee / ticker ---------- */
  // Markup: <div class="mq" data-marquee data-speed="40"><div class="mq__track"><div class="mq__group">…items…</div></div></div>
  document.querySelectorAll("[data-marquee]").forEach(function (mq) {
    var track = mq.querySelector(".mq__track"), group = track && track.querySelector(".mq__group");
    if (!group) return;
    var clone = group.cloneNode(true);
    clone.setAttribute("aria-hidden", "true");
    clone.querySelectorAll("a, button, input, [tabindex]").forEach(function (n) { n.setAttribute("tabindex", "-1"); });
    clone.querySelectorAll("img").forEach(function (n) { n.alt = ""; });
    track.appendChild(clone);
    function size() {
      var speed = parseFloat(mq.getAttribute("data-speed")) || 40;            // pixels per second
      mq.style.setProperty("--mq-duration", (group.getBoundingClientRect().width / speed).toFixed(2) + "s");
    }
    size(); window.addEventListener("resize", size);
    if (!reduce) mq.classList.add("is-running");
    // only animate while visible (saves battery)
    new IntersectionObserver(function (es) { es.forEach(function (e) { mq.classList.toggle("is-paused", !e.isIntersecting); }); }).observe(mq);
  });

  /* ---------- Parallax ---------- */
  var plx = Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  if (plx.length && !reduce) {
    var visible = new Set(), ticking = false;
    var plxIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) visible.add(e.target); else visible.delete(e.target); });
      request();
    }, { rootMargin: "20% 0px 20% 0px" });
    plx.forEach(function (el) { plxIO.observe(el); });
    function update() {
      ticking = false;
      var vh = window.innerHeight, small = window.innerWidth < 700;
      visible.forEach(function (el) {
        var speed = parseFloat(el.getAttribute("data-parallax")) || 0.12;
        if (small) speed *= 0.5;                                          // calmer on phones
        var r = el.getBoundingClientRect(), offset = (r.top + r.height / 2 - vh / 2);
        var y = -offset * speed;
        var style = "translate3d(0," + y.toFixed(1) + "px,0)";
        el.style.transform = style;
        if (el.hasAttribute("data-parallax-fade")) {
          var d = Math.min(1, Math.abs(offset) / (vh * 0.75));
          el.style.opacity = (1 - d * 0.6).toFixed(3);
        }
      });
    }
    function request() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    request();
  }

  /* ---------- Flip cards ---------- */
  // Hover (mouse) and keyboard focus flip via CSS. On touch screens a tap toggles the card;
  // tapping a link or button on the back still follows it.
  document.querySelectorAll(".flip").forEach(function (card) {
    card.addEventListener("click", function (e) {
      if (e.target.closest("a, button:not(.flip__toggle), input, select, textarea")) return;
      var flipped = card.classList.toggle("is-flipped");
      var t = card.querySelector(".flip__toggle"); if (t) t.setAttribute("aria-expanded", String(flipped));
    });
    card.addEventListener("keydown", function (e) {
      if ((e.key === "Enter" || e.key === " ") && e.target === card) { e.preventDefault(); card.click(); }
    });
  });

  /* ---------- Sticky header ---------- */
  var header = document.querySelector("[data-sticky-header]");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 40); };
    window.addEventListener("scroll", onScroll, { passive: true }); onScroll();
  }
})();
