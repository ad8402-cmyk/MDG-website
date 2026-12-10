/* MDG Makeup & Hair — Editorial Luxe. Small, dependency-free progressive enhancement. */
(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---- mobile navigation ---- */
  var toggle = $('.nav-toggle'), nav = $('#site-nav');
  if (toggle && nav) {
    var setNav = function (open) {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      $('.nt-label', toggle).textContent = open ? 'Close' : 'Menu';
      document.body.style.overflow = open ? 'hidden' : '';
    };
    toggle.addEventListener('click', function () { setNav(toggle.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { setNav(false); toggle.focus(); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setNav(false); });
    window.matchMedia('(min-width: 941px)').addEventListener('change', function () { setNav(false); });
  }

  /* ---- scroll reveals, parallax, ticker, counters and flip cards come from the shared motion kit
          (../../assets/motion/motion.js). Here: only make sure the logo strip's lazy images are
          loaded before the strip starts moving past them. ---- */
  var strips = $$('.mq img[loading="lazy"]');
  if (strips.length && 'IntersectionObserver' in window) {
    var mqIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        $$('img', en.target).forEach(function (img) {
          // still deferred until the strip is near the viewport; the attribute goes back once the file is in
          var done = function () { img.loading = 'lazy'; };
          img.loading = 'eager';
          if (img.complete) done(); else img.addEventListener('load', done, { once: true });
        });
        mqIO.unobserve(en.target);
      });
    }, { rootMargin: '600px 0px' });
    $$('.mq').forEach(function (mq) { mqIO.observe(mq); });
  }

  /* ---- hero video: poster first, pause control, reduced motion ---- */
  var hero = $('.hero'), video = $('.hero-video'), vbtn = $('.hero-toggle');
  if (hero && video && vbtn) {
    var label = $('.ht-text', vbtn);
    var sync = function () {
      var paused = video.paused;
      vbtn.setAttribute('aria-pressed', String(paused));
      label.textContent = paused ? 'Play video' : 'Pause video';
    };
    vbtn.hidden = false;
    video.addEventListener('playing', function () { hero.classList.add('is-playing'); sync(); });
    video.addEventListener('pause', sync);
    if (reduce.matches) { video.removeAttribute('autoplay'); video.pause(); }
    sync();
    vbtn.addEventListener('click', function () {
      if (video.paused) { var p = video.play(); if (p && p.catch) p.catch(function () {}); } else { video.pause(); }
    });
    reduce.addEventListener('change', function () { if (reduce.matches) video.pause(); });
  }

  /* ---- selected-work strip ---- */
  $$('[data-strip]').forEach(function (strip) {
    var prev = $('[data-strip-prev]'), next = $('[data-strip-next]');
    var step = function (dir) {
      strip.scrollBy({ left: dir * Math.max(280, strip.clientWidth * 0.7), behavior: reduce.matches ? 'auto' : 'smooth' });
    };
    var update = function () {
      if (!prev || !next) return;
      prev.disabled = strip.scrollLeft < 4;
      next.disabled = strip.scrollLeft > strip.scrollWidth - strip.clientWidth - 4;
    };
    if (prev) prev.addEventListener('click', function () { step(-1); });
    if (next) next.addEventListener('click', function () { step(1); });
    strip.addEventListener('scroll', update, { passive: true });
    strip.addEventListener('keydown', function (e) {
      if (e.target !== strip) return;
      if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
    });
    window.addEventListener('resize', update);
    update();
  });

  /* ---- lightbox ---- */
  var lb = $('#lightbox');
  if (lb && lb.showModal) {
    var lbImg = $('.lb-img', lb), lbCap = $('.lb-cap', lb), lbCount = $('.lb-count', lb);
    var set = [], idx = 0, opener = null;
    var show = function (i) {
      idx = (i + set.length) % set.length;
      var a = set[idx], thumb = $('img', a);
      lbImg.classList.add('loading');
      lbImg.alt = thumb ? thumb.alt : '';
      lbImg.src = a.getAttribute('href');
      lbCap.textContent = thumb ? thumb.alt : '';
      lbCount.textContent = (idx + 1) + ' / ' + set.length;
      var n = set[(idx + 1) % set.length];
      if (n && set.length > 1) { new Image().src = n.getAttribute('href'); }
    };
    lbImg.addEventListener('load', function () {
      lbImg.width = lbImg.naturalWidth; lbImg.height = lbImg.naturalHeight; lbImg.classList.remove('loading');
    });
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[data-lb]');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      var group = a.closest('[data-lb-group]');
      if (!group) return;
      e.preventDefault();
      set = $$('a[data-lb]', group).filter(function (x) { return !x.closest('[hidden]'); });
      opener = a;
      lb.showModal();
      document.body.style.overflow = 'hidden';
      show(set.indexOf(a));
    });
    $('.lb-close', lb).addEventListener('click', function () { lb.close(); });
    $('.lb-prev', lb).addEventListener('click', function () { show(idx - 1); });
    $('.lb-next', lb).addEventListener('click', function () { show(idx + 1); });
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); show(idx - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); show(idx + 1); }
    });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.classList.contains('lb-fig')) lb.close(); });
    lb.addEventListener('close', function () {
      document.body.style.overflow = '';
      lbImg.removeAttribute('src');
      if (opener) opener.focus({ preventScroll: true });
    });
    var x0 = null, y0 = 0;
    lb.addEventListener('touchstart', function (e) { x0 = e.changedTouches[0].clientX; y0 = e.changedTouches[0].clientY; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
      x0 = null;
      if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.4) show(idx + (dx < 0 ? 1 : -1));
    }, { passive: true });
  }

  /* ---- filterable portfolio (URL hash = filter, so views are linkable) ---- */
  var grid = $('#pf-grid');
  if (grid) {
    var items = $$('.pf-item', grid), chips = $$('.chip[data-filter]'), moreBtn = $('#pf-more'), status = $('.pf-status.js-only');
    var batch = parseInt(grid.getAttribute('data-batch'), 10) || 24;
    var valid = chips.map(function (c) { return c.getAttribute('data-filter'); });
    var current = null, shown = batch;
    var names = {};
    chips.forEach(function (c) { names[c.getAttribute('data-filter')] = c.firstChild.textContent.trim(); });
    var render = function (animateFrom) {
      var match = items.filter(function (li) { return current === 'all' || li.getAttribute('data-cat') === current; });
      items.forEach(function (li) { li.hidden = true; li.classList.remove('enter'); });
      match.slice(0, shown).forEach(function (li, i) {
        li.hidden = false;
        if (i >= animateFrom && !reduce.matches) { li.style.animationDelay = Math.min(i - animateFrom, 12) * 40 + 'ms'; li.classList.add('enter'); }
      });
      var visible = Math.min(shown, match.length);
      moreBtn.parentNode.hidden = visible >= match.length;
      moreBtn.textContent = 'Load more (' + (match.length - visible) + ' remaining)';
      status.textContent = 'Showing ' + visible + ' of ' + match.length + (current === 'all' ? ' photographs' : ' ' + names[current].toLowerCase() + ' photographs');
      chips.forEach(function (c) {
        if (c.getAttribute('data-filter') === current) c.setAttribute('aria-current', 'true'); else c.removeAttribute('aria-current');
      });
      return match;
    };
    var apply = function () {
      var h = decodeURIComponent(location.hash.replace('#', ''));
      var f = valid.indexOf(h) > -1 ? h : 'all';
      if (f === current) return;
      current = f; shown = batch;
      render(0);
    };
    chips.forEach(function (c) {
      c.addEventListener('click', function (e) {
        e.preventDefault();
        var f = c.getAttribute('data-filter');
        if (history.replaceState) { history.replaceState(null, '', f === 'all' ? location.pathname + location.search : '#' + f); apply(); }
        else { location.hash = f; }
      });
    });
    moreBtn.addEventListener('click', function () {
      var from = shown; shown += batch;
      var match = render(from);
      var first = match[from] && $('a', match[from]);
      if (first) first.focus({ preventScroll: true });
    });
    window.addEventListener('hashchange', apply);
    apply();
  }

  /* ---- contact page: preselect the service from ?service= ---- */
  var svc = (location.search.match(/[?&]service=([\w-]+)/) || [])[1];
  if (svc) {
    $$('select[name="Service"]').forEach(function (s) {
      if ($('option[value="' + svc + '"]', s)) s.value = svc;
    });
  }

  /* ---- enquiry forms ----
     No backend yet: the form composes an email in the visitor's own email app (mailto).
     FORM SERVICE: to post to a service such as Formspree instead, give the <form> an
     action="https://formspree.io/f/XXXXXXXX" method="post" and remove data-mailto; this
     handler then only validates and lets the browser submit normally. */
  var TO = 'info@mdgmakeuphairbrisbane.com.au';
  $$('form.form').forEach(function (form) {
    var status = $('.form-status', form);
    var messages = function (el) {
      var name = $('label', el.closest('.field')).firstChild.textContent.trim().toLowerCase();
      if (el.validity.valueMissing) return 'Please add your ' + name + ' so we can reply.';
      if (el.validity.typeMismatch) return 'That email address doesn’t look quite right. Please check it.';
      return '';
    };
    var check = function (el) {
      var field = el.closest('.field'), old = $('.field-error', field), msg = el.checkValidity() ? '' : messages(el);
      if (old) old.remove();
      if (msg) {
        var p = document.createElement('p');
        p.className = 'field-error'; p.id = el.id + '-error'; p.textContent = msg;
        field.appendChild(p);
        el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', p.id);
      } else { el.removeAttribute('aria-invalid'); el.removeAttribute('aria-describedby'); }
      return !msg;
    };
    $$('input,select,textarea', form).forEach(function (el) {
      el.addEventListener('blur', function () { if (el.getAttribute('aria-invalid')) check(el); });
      el.addEventListener('input', function () { if (el.getAttribute('aria-invalid')) check(el); });
    });
    form.addEventListener('submit', function (e) {
      var fields = $$('input,select,textarea', form);
      var bad = fields.filter(function (el) { return !check(el); });
      if (bad.length) {
        e.preventDefault();
        status.textContent = 'Nearly there: please check the highlighted ' + (bad.length > 1 ? 'fields' : 'field') + '.';
        bad[0].focus();
        return;
      }
      if (!form.hasAttribute('data-mailto')) return; // a form service is configured: submit normally
      e.preventDefault();
      var lines = [];
      fields.forEach(function (el) {
        var v = el.tagName === 'SELECT' ? (el.value ? el.options[el.selectedIndex].text : '') : el.value.trim();
        if (v) lines.push(el.name + ': ' + v);
      });
      var href = 'mailto:' + TO + '?subject=' + encodeURIComponent(form.getAttribute('data-mailto')) + '&body=' + encodeURIComponent(lines.join('\n'));
      status.textContent = 'Thank you. Your email app is opening with your enquiry ready to send. If nothing happens, email ' + TO + ' or call 0410 616 408.';
      form.dispatchEvent(new CustomEvent('mdg:mailto', { detail: href }));
      if (!window.__mdgNoMailto) window.location.href = href;
    });
  });
})();
