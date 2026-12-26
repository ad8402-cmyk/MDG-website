/* Page behaviour that isn't the hair: photo viewer, portfolio filter, the draggable row, and the ink line on Photography. */
export default ({ $, $$, page, reduced }) => {
  const d = document;

  /* ---------- viewer ---------- */
  const dlg = $('#viewer');
  if (dlg) {
    const img = $('img', dlg), cap = $('figcaption', dlg); let list = [], at = 0, from = null;
    const show = i => { at = (i + list.length) % list.length; const a = list[at], t = $('img', a); img.width = +t.getAttribute('width'); img.height = +t.getAttribute('height'); img.src = a.href; img.alt = t.alt; cap.textContent = `${t.alt} (${at + 1} of ${list.length})`; const n = new Image(); n.src = list[(at + 1) % list.length].href; };
    const open = a => { const scope = a.closest('.track') ? '.track [data-view]' : a.closest('.ink') ? '.ink [data-view]' : '.tiles [data-view]'; list = $$(scope).filter(x => x.offsetParent); from = a; show(list.indexOf(a)); dlg.showModal(); };
    d.addEventListener('click', e => { const a = e.target.closest('[data-view]'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); if (a.closest('.dragged')) return; open(a); });
    dlg.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (b) ({ close: () => dlg.close(), prev: () => show(at - 1), next: () => show(at + 1) })[b.dataset.v](); else if (e.target === dlg || e.target.tagName === 'FIGURE') dlg.close(); });
    dlg.addEventListener('keydown', e => { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); });
    dlg.addEventListener('close', () => { img.removeAttribute('src'); if (from) from.focus({ preventScroll: true }); });
    let x0 = 0, y0 = 0; dlg.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    dlg.addEventListener('touchend', e => { const t = e.changedTouches[0], dx = t.clientX - x0; if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(t.clientY - y0) * 1.4) show(at + (dx < 0 ? 1 : -1)); }, { passive: true });
  }

  /* ---------- portfolio filter ---------- */
  const btns = $$('[data-filter]');
  if (btns.length) {
    const bar = $('.filters'); const set = (k, jump) => { btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.filter === k))); const go = () => { $$('[data-group]').forEach(g => { g.hidden = k !== 'all' && g.dataset.group !== k; }); if (jump) { const y = bar.getBoundingClientRect().top + scrollY - 60; if (scrollY > y) scrollTo(0, y); } }; if (d.startViewTransition && !reduced.matches && jump) d.startViewTransition(go); else go(); };
    btns.forEach(b => b.addEventListener('click', () => { set(b.dataset.filter, true); history.replaceState(null, '', b.dataset.filter === 'all' ? location.pathname + location.search : '#' + b.dataset.filter); }));
    const hash = () => { const k = location.hash.slice(1); if (btns.some(b => b.dataset.filter === k)) { set(k, false); requestAnimationFrame(() => bar.scrollIntoView()); } }; hash(); addEventListener('hashchange', hash);
  }

  /* ---------- the row that hangs from the hair: native scrolling, plus dragging with a mouse ---------- */
  const row = $('#hang');
  if (row) {
    let down = false, x = 0, s = 0, v = 0, lx = 0, raf = 0;
    row.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.button) return; down = true; x = lx = e.clientX; s = row.scrollLeft; v = 0; cancelAnimationFrame(raf); });
    addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - x; if (Math.abs(dx) > 5) row.classList.add('dragged'); row.scrollLeft = s - dx; v = v * .7 + (lx - e.clientX) * .3; lx = e.clientX; });
    addEventListener('pointerup', () => { if (!down) return; down = false; const glide = () => { v *= .94; row.scrollLeft += v; if (Math.abs(v) > .4) raf = requestAnimationFrame(glide); }; if (!reduced.matches) glide(); setTimeout(() => row.classList.remove('dragged'), 30); });
    row.addEventListener('wheel', () => cancelAnimationFrame(raf), { passive: true }); row.addEventListener('dragstart', e => e.preventDefault());
    row.addEventListener('keydown', e => { cancelAnimationFrame(raf); if (e.target !== row) return; if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); row.scrollBy({ left: e.key === 'ArrowRight' ? 320 : -320, behavior: reduced.matches ? 'auto' : 'smooth' }); } });
  }

  /* ---------- photography: one hair, drawn in ink, frames every portrait ---------- */
  const ink = $('.inkline');
  if (ink) {
    const paths = $$('path', ink), box = $('.ink'); let table = [], total = 0;
    const build = () => {
      const B = box.getBoundingClientRect(), W = B.width, H = B.height, small = W < 760, g = small ? 9 : 16, c = small ? 13 : 24; ink.setAttribute('viewBox', `0 0 ${W} ${H}`);
      const h = $('h1', box).getBoundingClientRect(); const hx = h.left - B.left, hy = h.bottom - B.top; let p = `M${W + 10} ${hy - h.height * .1}C${W * .8} ${hy + 40} ${W * .5} ${hy - 10} ${hx + h.width * .25} ${hy + 10}`; let x = hx + h.width * .25, y = hy + 10;
      $$('[data-frame]', box).forEach((f, i) => {
        const r = f.getBoundingClientRect(), l = r.left - B.left - g, t = r.top - B.top - g, R = l + r.width + 2 * g, b = t + r.height + 2 * g, side = i % 2 ? 1 : 0; const sx = side ? R - 60 : l + 60; // arrive on the top edge, then go once round with a curl at each corner
        if (small && t - y > 150) { const gx = W - 7; p += `C${x} ${y + 60} ${gx} ${y + 24} ${gx} ${y + 110}L${gx} ${t - 90}`; x = gx; y = t - 90; }
        p += `C${i ? x : x - W * .13} ${i ? y + Math.min(160, Math.abs(t - y) * .5 + 40) : y + 16} ${sx + (side ? 1 : -1) * (small ? 70 : 110)} ${t - (i ? 14 : 2)} ${sx} ${t}`;
        p += side
          ? `L${l + c} ${t}c${-c * 1.6} 0 ${-c * 1.9} ${-c * 1.3} ${-c * .8} ${-c * 1.1}c${c * .9} ${c * .2} ${-c * .2} ${c * .9} ${-c * .2} ${c * 2.1}L${l} ${b - c}c0 ${c * 1.6} ${-c * 1.3} ${c * 1.9} ${-c * 1.1} ${c * .8}c${c * .2} ${-c * .9} ${c * .9} ${c * .2} ${c * 2.1} ${c * .2}L${R - c} ${b}c${c * 1.6} 0 ${c * 1.9} ${c * 1.3} ${c * .8} ${c * 1.1}c${-c * .9} ${-c * .2} ${c * .2} ${-c * .9} ${c * .2} ${-c * 2.1}L${R} ${t + 2}`
          : `L${R - c} ${t}c${c * 1.6} 0 ${c * 1.9} ${-c * 1.3} ${c * .8} ${-c * 1.1}c${-c * .9} ${c * .2} ${c * .2} ${c * .9} ${c * .2} ${c * 2.1}L${R} ${b - c}c0 ${c * 1.6} ${c * 1.3} ${c * 1.9} ${c * 1.1} ${c * .8}c${-c * .2} ${-c * .9} ${-c * .9} ${c * .2} ${-c * 2.1} ${c * .2}L${l + c} ${b}c${-c * 1.6} 0 ${-c * 1.9} ${c * 1.3} ${-c * .8} ${c * 1.1}c${c * .9} ${-c * .2} ${-c * .2} ${-c * .9} ${-c * .2} ${-c * 2.1}L${l} ${t + 2}`;
        // slip behind the picture and leave from the bottom
        const ox = side ? l + r.width * .3 : l + r.width * .7; p += `C${side ? R : l} ${t + r.height * .4} ${ox} ${b - r.height * .4} ${ox} ${b}`; x = ox; y = b;
      });
      p += `C${x} ${y + 60} ${W * .5} ${H - 40} ${W * .5} ${H}`; paths.forEach(q => q.setAttribute('d', p)); total = paths[0].getTotalLength(); table = []; let my = 0; for (let l = 0; l <= total; l += 24) { my = Math.max(my, paths[0].getPointAtLength(l).y); table.push(my); }
      paths.forEach(q => { q.style.strokeDasharray = total + ' ' + total; }); draw();
    };
    const draw = () => { if (!table.length) return; const y = reduced.matches ? 1e9 : -box.getBoundingClientRect().top + innerHeight * .78; let a = 0, b = table.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (table[m] <= y) a = m; else b = m - 1; } const l = y > 1e8 ? total : Math.min(total, a * 24); paths.forEach((q, i) => { q.style.strokeDashoffset = Math.max(0, total - l + i * 26); }); };
    addEventListener('scroll', draw, { passive: true }); let t; new ResizeObserver(() => { clearTimeout(t); t = setTimeout(build, 80); }).observe(box); d.fonts.ready.then(build);
  }
};
