/* MDG Makeup & Hair · Bridal Concierge · site behaviour (no dependencies) */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var money = function (n) { return '$' + n.toLocaleString('en-AU', { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }); };

  /* ---------- header: shadow when scrolled, mobile menu ---------- */
  var header = $('[data-header]');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-stuck', window.scrollY > 8); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
    var toggle = $('.nav-toggle', header), nav = $('.site-nav', header);
    var setNav = function (open) { nav.classList.toggle('is-open', open); toggle.setAttribute('aria-expanded', String(open)); };
    toggle.addEventListener('click', function () { setNav(toggle.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { setNav(false); toggle.focus(); }
    });
    nav.addEventListener('click', function (ev) { if (ev.target.closest('a')) setNav(false); });
    var closeNav = function () { setNav(false); };
  }

  /* ---------- reveal on scroll ---------- */
  var reveals = $$('.reveal');
  if ('IntersectionObserver' in window && !reduce.matches) {
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); ro.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { ro.observe(el); });
  } else reveals.forEach(function (el) { el.classList.add('is-in'); });

  /* ---------- showreel video: loads only when it scrolls into view ---------- */
  $$('[data-video]').forEach(function (frame) {
    var v = $('video', frame), btn = $('[data-video-toggle]', frame);
    if (!v || !('IntersectionObserver' in window)) return;
    var userPaused = false;
    var label = function () { var p = v.paused; btn.textContent = p ? 'Play video' : 'Pause video'; btn.setAttribute('aria-pressed', String(p)); };
    var vo = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (en.isIntersecting) {
          if (!v.src) { v.src = v.dataset.src; btn.hidden = false; }
          if (!reduce.matches && !userPaused) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
        } else if (!v.paused) v.pause();
      });
    }, { threshold: 0.25 });
    vo.observe(frame);
    v.addEventListener('play', label); v.addEventListener('pause', label);
    btn.addEventListener('click', function () {
      if (v.paused) { userPaused = false; var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); } else { userPaused = true; v.pause(); }
    });
    label();
  });

  /* ---------- testimonials: crossfade ---------- */
  $$('[data-testimonials]').forEach(function (root) {
    var slides = $$('.tm-slide', root), count = $('[data-tm-count]', root), pause = $('[data-tm-pause]', root);
    var i = 0, timer = null, stopped = reduce.matches;
    var live = document.createElement('p'); live.className = 'sr-only'; live.setAttribute('aria-live', 'polite'); root.appendChild(live);
    function go(n, announce) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('is-active', k === i); if (k === i) s.removeAttribute('inert'); else s.setAttribute('inert', ''); });
      count.textContent = (i + 1) + ' / ' + slides.length;
      if (announce) live.textContent = 'Testimonial ' + (i + 1) + ' of ' + slides.length;
    }
    function play() { clearInterval(timer); if (!stopped) timer = setInterval(function () { go(i + 1); }, 7000); }
    function setStopped(s) { stopped = s; pause.textContent = s ? 'Play' : 'Pause'; pause.setAttribute('aria-pressed', String(s)); pause.setAttribute('aria-label', s ? 'Play testimonial rotation' : 'Pause testimonial rotation'); play(); }
    $('[data-tm-prev]', root).addEventListener('click', function () { go(i - 1, true); setStopped(true); });
    $('[data-tm-next]', root).addEventListener('click', function () { go(i + 1, true); setStopped(true); });
    pause.addEventListener('click', function () { setStopped(!stopped); });
    root.addEventListener('mouseenter', function () { clearInterval(timer); });
    root.addEventListener('mouseleave', play);
    root.addEventListener('focusin', function () { clearInterval(timer); });
    root.addEventListener('focusout', play);
    go(0); setStopped(stopped);
  });

  /* ---------- home photo strip arrows ---------- */
  $$('[data-strip]').forEach(function (strip) {
    var by = function (d) { strip.scrollBy({ left: d * strip.clientWidth * 0.8, behavior: reduce.matches ? 'auto' : 'smooth' }); };
    var p = $('[data-strip-prev]'), n = $('[data-strip-next]');
    if (p) p.addEventListener('click', function () { by(-1); });
    if (n) n.addEventListener('click', function () { by(1); });
  });

  /* ---------- galleries: filter, load more, lightbox ---------- */
  var lb = null, lbItems = [], lbIndex = 0, lbOpener = null;
  function buildLightbox() {
    lb = document.createElement('dialog'); lb.className = 'lb'; lb.setAttribute('aria-label', 'Photo viewer');
    lb.innerHTML = '<div class="lb-top"><span class="lb-count" aria-live="polite"></span><button type="button" class="lb-close" aria-label="Close photo viewer">&times;</button></div>' +
      '<div class="lb-stage"><button type="button" class="lb-prev" aria-label="Previous photo">&#8249;</button><img alt="" width="1200" height="1500"><button type="button" class="lb-next" aria-label="Next photo">&#8250;</button></div>' +
      '<p class="lb-cap"></p>';
    document.body.appendChild(lb);
    $('.lb-close', lb).addEventListener('click', function () { lb.close(); });
    $('.lb-prev', lb).addEventListener('click', function () { lbShow(lbIndex - 1); });
    $('.lb-next', lb).addEventListener('click', function () { lbShow(lbIndex + 1); });
    lb.addEventListener('click', function (ev) { if (ev.target === lb || ev.target.classList.contains('lb-stage')) lb.close(); });
    lb.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowLeft') { ev.preventDefault(); lbShow(lbIndex - 1); }
      if (ev.key === 'ArrowRight') { ev.preventDefault(); lbShow(lbIndex + 1); }
    });
    lb.addEventListener('close', function () { document.documentElement.style.overflow = ''; if (lbOpener) lbOpener.focus(); });
    var x0 = null;
    lb.addEventListener('touchstart', function (ev) { x0 = ev.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (ev) { if (x0 === null) return; var dx = ev.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(dx) > 50) lbShow(lbIndex + (dx < 0 ? 1 : -1)); }, { passive: true });
  }
  function lbShow(n) {
    lbIndex = (n + lbItems.length) % lbItems.length;
    var a = lbItems[lbIndex], img = $('.lb-stage img', lb), alt = $('img', a).getAttribute('alt');
    img.classList.remove('is-ready');
    img.onload = function () { img.classList.add('is-ready'); };
    img.src = a.getAttribute('href'); img.alt = alt;
    if (img.complete) img.classList.add('is-ready');
    $('.lb-cap', lb).textContent = alt;
    $('.lb-count', lb).textContent = (lbIndex + 1) + ' / ' + lbItems.length;
    var nx = lbItems[(lbIndex + 1) % lbItems.length]; if (nx) { var pre = new Image(); pre.src = nx.getAttribute('href'); }
  }
  $$('[data-gallery]').forEach(function (grid) {
    var cells = $$('.g-cell', grid), more = $('[data-g-more]', grid.parentNode), status = $('[data-g-status]', grid.parentNode);
    var chips = $$('.chip[data-filter]', grid.parentNode), step = +grid.dataset.initial || 24, shown = step, cat = 'all';
    function matching() { return cells.filter(function (c) { return cat === 'all' || c.dataset.cat === cat; }); }
    function render(focusFrom) {
      var m = matching();
      cells.forEach(function (c) { c.hidden = true; });
      m.slice(0, shown).forEach(function (c) { c.hidden = false; });
      var left = Math.max(0, m.length - shown);
      if (more) { more.hidden = left === 0; more.textContent = 'Load more (' + left + ' more)'; }
      if (status) status.textContent = 'Showing ' + Math.min(shown, m.length) + ' of ' + m.length + ' photos';
      if (focusFrom != null && m[focusFrom]) $('a', m[focusFrom]).focus({ preventScroll: true });
    }
    if (cells.length) {
      render();
      if (more) more.addEventListener('click', function () { var from = shown; shown += step; render(from); });
      chips.forEach(function (ch) {
        ch.addEventListener('click', function () {
          cat = ch.dataset.filter; shown = step;
          chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c === ch)); });
          render();
        });
      });
    }
    grid.addEventListener('click', function (ev) {
      var a = ev.target.closest('a.g-item'); if (!a) return;
      ev.preventDefault();
      if (!lb) buildLightbox();
      lbItems = cells.length ? matching().map(function (c) { return $('a', c); }) : $$('a.g-item', grid);
      lbOpener = a; document.documentElement.style.overflow = 'hidden';
      lb.showModal(); lbShow(lbItems.indexOf(a)); $('.lb-close', lb).focus();
    });
  });

  /* ---------- simple mailto forms (contact message) ---------- */
  var emailOk = function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()); };
  function invalid(el, on) { if (on) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid'); }
  $$('form[data-mailto]').forEach(function (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var err = $('[data-error]', form), sent = $('[data-sent]', form), bad = null, lines = [];
      $$('input,textarea', form).forEach(function (el) {
        var v = el.value.trim(), wrong = (el.required && !v) || (el.type === 'email' && v && !emailOk(v));
        invalid(el, wrong); if (wrong && !bad) bad = el;
        if (v) lines.push(el.name + ': ' + v);
      });
      if (bad) { err.textContent = bad.type === 'email' && bad.value.trim() ? 'Please check your email address.' : 'Please fill in the required fields.'; bad.focus(); return; }
      err.textContent = '';
      /* FORM SERVICE: replace this mailto hand-off with a fetch() POST to your form endpoint. */
      window.location.href = 'mailto:' + form.dataset.email + '?subject=' + encodeURIComponent(form.dataset.mailto) + '&body=' + encodeURIComponent(lines.join('\r\n'));
      sent.textContent = 'Thank you. Your email app should now open with your message ready to send. If it does not, please email ' + form.dataset.email + ' or call 0410 616 408.';
    });
  });

  /* ---------- "Check your date" enquiry wizard ---------- */
  var root = $('[data-wizard]');
  if (!root) return;
  var dialog = root.closest('dialog');
  var form = $('form', root), steps = $$('.wz-step', root), prog = $$('.wz-progress li', root);
  var countEl = $('.wz-count', root), errEl = $('.wz-form > [data-error]', root), sentEl = $('[data-sent]', root);
  var back = $('[data-wz-back]', root), next = $('[data-wz-next]', root), send = $('[data-wz-send]', root);
  var f = form.elements, cur = 0, lastOpener = null;
  var OCC = { wedding: 'Wedding', formal: 'Formal or event', editorial: 'Editorial or photography shoot' };
  var TRAVEL = 55, EARLY = 100, HOLIDAY = 0.15;

  var today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
  f.date.min = today.toISOString().slice(0, 10);

  function occ() { return f.occasion.value; }
  function rows() { return $$('.wz-services[data-for="' + occ() + '"] .qty-row', root); }
  function qty(key) { var el = f[key]; return el ? Math.max(0, parseInt(el.value, 10) || 0) : 0; }

  /* The estimate. Prices come from the data-price attributes written by build.py (2027 price list). */
  function calc() {
    var o = occ(), r = { occasion: o, lines: [], extras: [], services: 0, onDay: 0, total: 0, quoted: o === 'editorial', travel: TRAVEL, trialOnly: false };
    if (r.quoted) return r;
    rows().forEach(function (row) {
      var q = Math.max(0, parseInt($('input', row).value, 10) || 0); if (!q) return;
      var p = +row.dataset.price, amt = q * p;
      r.lines.push({ label: row.dataset.label, q: q, p: p, amt: amt, from: row.dataset.from === '1', kind: row.dataset.kind });
      r.services += amt; if (row.dataset.kind !== 'trial') r.onDay += amt;
    });
    r.early = !!f.time.value && f.time.value < '06:00';
    r.holiday = f.holiday.checked;
    if (r.early) r.extras.push({ label: 'Early start (before 6:00 am)', sub: '$100 per artist; number of artists confirmed by MDG', amt: EARLY, from: true });
    if (r.holiday && r.onDay) r.extras.push({ label: 'Public holiday surcharge', sub: '15% of on-the-day services', amt: Math.round(r.onDay * HOLIDAY * 100) / 100, from: false });
    r.trialOnly = r.lines.length > 0 && r.lines.every(function (l) { return l.kind === 'trial'; });
    if (r.trialOnly) r.travel = 0;
    r.total = r.services + r.extras.reduce(function (s, x) { return s + x.amt; }, 0) + r.travel;
    return r;
  }
  function groupRuleBroken() {
    if (occ() !== 'wedding') return false;
    var solo = qty('bride-mu') + qty('bride-hair'), others = qty('bride-hm') + qty('party-hm') + qty('mother-hm') + qty('flower');
    return solo > 0 && others === 0;
  }
  function syncServices() {
    $$('.wz-services', root).forEach(function (s) { s.hidden = s.dataset.for !== occ(); });
    $$('.qty-row', root).forEach(function (row) { row.classList.toggle('has-qty', (parseInt($('input', row).value, 10) || 0) > 0); });
    var rule = $('[data-group-rule]', root), run = $('[data-running]', root), r = calc();
    rule.classList.toggle('is-error', groupRuleBroken());
    if (r.quoted) run.textContent = '';
    else if (!r.lines.length) run.textContent = 'Add a service to see your estimate';
    else run.innerHTML = 'Services so far <strong>' + (r.lines.some(function (l) { return l.from; }) ? 'from ' : '') + money(r.services) + '</strong>';
  }
  function niceDate(v) {
    if (!v) return ''; var p = v.split('-'), d = new Date(+p[0], +p[1] - 1, +p[2]);
    return d.toLocaleDateString('en-AU', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  }
  function niceTime(v) {
    if (!v) return ''; var p = v.split(':'), h = +p[0];
    return ((h + 11) % 12 + 1) + ':' + p[1] + (h < 12 ? ' am' : ' pm');
  }
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  function renderEstimate() {
    var r = calc(), h = '', name = (f.first.value + ' ' + f.last.value).trim();
    h += '<dl class="est-meta"><dt>Occasion</dt><dd>' + OCC[r.occasion] + '</dd><dt>Date</dt><dd>' + esc(niceDate(f.date.value)) +
      (f.time.value ? ', from ' + niceTime(f.time.value) : '') + (f.holiday.checked ? ' (public holiday)' : '') + '</dd><dt>Location</dt><dd>' + esc(f.suburb.value.trim()) +
      '</dd><dt>Name</dt><dd>' + esc(name) + '</dd></dl>';
    h += '<table class="est-table"><caption>Estimate breakdown</caption><thead><tr><th scope="col">Item</th><th scope="col">Estimate</th></tr></thead><tbody>';
    if (r.quoted) {
      h += '<tr><th scope="row">Editorial / photography<span class="sub">No set price list for shoots</span></th><td>Quoted individually</td></tr>';
    } else {
      r.lines.forEach(function (l) {
        h += '<tr><th scope="row">' + esc(l.label) + '<span class="sub">' + l.q + ' &times; ' + (l.from ? 'from ' : '') + money(l.p) + '</span></th><td>' + (l.from ? 'from ' : '') + money(l.amt) + '</td></tr>';
      });
      r.extras.forEach(function (x) { h += '<tr><th scope="row">' + x.label + '<span class="sub">' + x.sub + '</span></th><td>' + (x.from ? 'from ' : '') + money(x.amt) + '</td></tr>'; });
    }
    h += r.trialOnly
      ? '<tr><th scope="row">Travel<span class="sub">Trials are held on weekdays in Albany Creek. Mobile trials: travel added</span></th><td>' + money(0) + '</td></tr>'
      : '<tr><th scope="row">Mobile travel<span class="sub">Quoted by location; parking and tolls additional</span></th><td>from ' + money(TRAVEL) + '</td></tr>';
    h += '</tbody><tfoot><tr><th scope="row">Estimated total</th><td>' + (r.quoted ? 'Quoted individually' : '<small>from</small>' + money(r.total)) + '</td></tr></tfoot></table>';
    $('[data-estimate]', root).innerHTML = h;
  }

  function summaryText() {
    var r = calc(), L = [], name = (f.first.value + ' ' + f.last.value).trim();
    L.push('Hello MDG Makeup & Hair,', '', 'I would like to check my date and enquire about a booking.', '');
    L.push('OCCASION: ' + OCC[r.occasion]);
    L.push('DATE: ' + niceDate(f.date.value) + (f.holiday.checked ? ' (public holiday)' : ''));
    L.push('START TIME: ' + (f.time.value ? niceTime(f.time.value) + (r.early ? ' (early start, before 6:00 am)' : '') : 'Not sure yet'));
    L.push('LOCATION: ' + f.suburb.value.trim(), '');
    if (r.quoted) {
      L.push('SERVICES: Editorial / photography shoot (quoted individually)');
      if (f.shoot.value) L.push('Type of shoot: ' + f.shoot.value);
      if (f.people.value) L.push('Number of people: ' + f.people.value);
      if (f.brief.value.trim()) L.push('About the shoot: ' + f.brief.value.trim());
      L.push('', 'Travel: from $55, quoted by location; parking and tolls additional');
    } else {
      L.push('SERVICES');
      r.lines.forEach(function (l) { L.push('- ' + l.label + ': ' + l.q + ' x ' + (l.from ? 'from ' : '') + money(l.p) + ' = ' + (l.from ? 'from ' : '') + money(l.amt)); });
      r.extras.forEach(function (x) { L.push('- ' + x.label + ' (' + x.sub + '): ' + (x.from ? 'from ' : '') + money(x.amt)); });
      L.push(r.trialOnly ? '- Travel: $0 (trial held in Albany Creek; mobile trials have travel added)' : '- Mobile travel: from $55 (quoted by location; parking and tolls additional)');
      L.push('', 'ESTIMATED TOTAL: from ' + money(r.total), '(Website estimate only. Final quote confirmed by MDG.)');
    }
    L.push('', 'MY DETAILS', 'Name: ' + name, 'Email: ' + f.email.value.trim());
    if (f.phone.value.trim()) L.push('Phone: ' + f.phone.value.trim());
    if (f.notes.value.trim()) L.push('', 'Notes: ' + f.notes.value.trim());
    L.push('', 'Thank you.');
    return L.join('\r\n');
  }

  function fail(msg, el) { errEl.textContent = msg; if (el) { invalid(el, true); el.focus(); } return false; }
  function validate(name) {
    errEl.textContent = ''; $$('[aria-invalid]', form).forEach(function (el) { invalid(el, false); });
    if (name === 'occasion' && !occ()) return fail('Please choose an occasion to continue.', f.occasion[0]);
    if (name === 'date') {
      if (!f.date.value) return fail('Please choose your date.', f.date);
      if (f.date.value < f.date.min) return fail('That date has already passed. Please choose a future date.', f.date);
    }
    if (name === 'services' && occ() !== 'editorial') {
      var r = calc(), first = $('input', rows()[0]);
      if (!r.lines.some(function (l) { return l.kind !== 'extra'; })) return fail('Please add at least one service using the plus buttons.', first);
      if (groupRuleBroken()) return fail('Hair-only and makeup-only wedding-day services must form part of a group booking. Please add another wedding-day service (for example bridal party or mother hair & makeup), or choose bride hair & makeup.', f['party-hm']);
    }
    if (name === 'location' && !f.suburb.value.trim()) return fail('Please tell us the suburb or venue.', f.suburb);
    if (name === 'details') {
      if (!f.first.value.trim()) return fail('Please enter your first name.', f.first);
      if (!emailOk(f.email.value)) return fail('Please enter a valid email address so we can reply.', f.email);
    }
    return true;
  }
  function show(n, focus) {
    cur = n; var s = steps[n], last = n === steps.length - 1;
    steps.forEach(function (st, k) { st.hidden = k !== n; });
    prog.forEach(function (li, k) {
      li.classList.toggle('is-done', k < n); li.classList.toggle('is-current', k === n);
      if (k === n) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current');
    });
    countEl.textContent = 'Step ' + (n + 1) + ' of ' + steps.length + ': ' + s.dataset.title;
    back.hidden = n === 0; next.hidden = last; send.hidden = !last;
    errEl.textContent = ''; sentEl.textContent = '';
    if (s.dataset.step === 'services') syncServices();
    if (last) renderEstimate();
    if (focus) {
      if (dialog) dialog.scrollTop = 0;
      else if (root.getBoundingClientRect().top < 0) root.scrollIntoView({ block: 'start', behavior: 'auto' });
      $('h3', s).focus({ preventScroll: !!dialog });
    }
  }
  function goNext() { if (validate(steps[cur].dataset.step)) show(cur + 1, true); }

  next.addEventListener('click', goNext);
  back.addEventListener('click', function () { show(cur - 1, true); });
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (cur < steps.length - 1) { goNext(); return; }
    /* FORM SERVICE: replace this mailto hand-off with a fetch() POST of summaryText() to your form endpoint. */
    window.location.href = 'mailto:' + form.dataset.email + '?subject=' + encodeURIComponent(form.dataset.subject) + '&body=' + encodeURIComponent(summaryText());
    sentEl.textContent = 'Thank you. Your email app should now open with your enquiry ready to send. If it does not, please email ' + form.dataset.email + ' or call 0410 616 408.';
  });
  form.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter' && ev.target.matches('input:not([type=radio]):not([type=checkbox]), select') && cur < steps.length - 1) { ev.preventDefault(); goNext(); }
  });
  form.addEventListener('click', function (ev) {
    var b = ev.target.closest('.qty-btn'); if (!b) return;
    var input = $('input', b.parentNode), v = (parseInt(input.value, 10) || 0) + (+b.dataset.d);
    input.value = Math.min(+input.max, Math.max(0, v));
    errEl.textContent = ''; syncServices();
  });
  form.addEventListener('input', function (ev) {
    if (ev.target.closest('.qty-row')) syncServices();
    if (ev.target.name === 'time') $('[data-early]', root).hidden = !(f.time.value && f.time.value < '06:00');
    if (ev.target.getAttribute('aria-invalid')) { invalid(ev.target, false); errEl.textContent = ''; }
  });
  form.addEventListener('change', function (ev) {
    if (ev.target.name === 'occasion') { errEl.textContent = ''; syncServices(); }
    if (ev.target.closest('.qty-row')) { var i = ev.target; i.value = Math.min(+i.max, Math.max(0, parseInt(i.value, 10) || 0)); syncServices(); }
  });

  /* openers: every "Check your date" CTA. In a dialog on most pages; inline on the contact page. */
  function openWizard(preset, opener) {
    if (preset && OCC[preset] && cur === 0) { f.occasion.value = preset; syncServices(); }
    if (typeof closeNav === 'function') closeNav();
    if (dialog) {
      lastOpener = opener || null;
      if (!dialog.open) { dialog.showModal(); document.documentElement.style.overflow = 'hidden'; }
      dialog.scrollTop = 0; $('h3', steps[cur]).focus({ preventScroll: true });
    } else {
      root.scrollIntoView({ block: 'start', behavior: reduce.matches ? 'auto' : 'smooth' });
      $('h3', steps[cur]).focus({ preventScroll: true });
    }
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-open-wizard]'); if (!a) return;
    ev.preventDefault(); openWizard(a.dataset.preset, a);
  });
  if (dialog) {
    $('[data-close-dialog]', dialog).addEventListener('click', function () { dialog.close(); });
    dialog.addEventListener('click', function (ev) { if (ev.target === dialog) dialog.close(); });
    dialog.addEventListener('close', function () { document.documentElement.style.overflow = ''; if (lastOpener) lastOpener.focus(); });
  }
  show(0, false); syncServices();
  if (!dialog && location.hash === '#check-your-date') { /* arrived from a no-JS style link */ }
})();
