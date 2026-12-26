// The satin strip: the page's own words, drawn once onto a length of cloth. Places and styles are read from the page, so the change from page to picture is quiet.
import { texture, crisp } from './gl.js';

export class Strip {
  constructor(gl, aniso, el) { Object.assign(this, { gl, aniso, el }); this.tex = null; this.period = 1; this.key = ''; }
  /** Every run of text with its place inside the strip (clones made for a loop are skipped). */
  runs() {
    const el = this.el, box = el.getBoundingClientRect(), out = [], walk = document.createTreeWalker(el, 4), range = document.createRange();
    while (walk.nextNode()) {
      const n = walk.currentNode, p = n.parentElement; if (!n.data.trim() || p.closest('[data-copy]') || (p.closest('[aria-hidden="true"]') && el.contains(p.closest('[aria-hidden="true"]')))) continue;
      range.selectNodeContents(n); const r = range.getClientRects()[0], c = getComputedStyle(p); if (!r?.width) continue; let o = 1, dx = 0, dy = 0;
      for (let e = p; e && e !== el; e = e.parentElement) { const q = getComputedStyle(e); o *= +q.opacity || 0; if (q.transform !== 'none') { const m = new DOMMatrix(q.transform); dx += m.e; dy += m.f; } }      // where the word rests, not where an animation has it right now
      const up = c.textTransform, t = n.data.replace(/\s+/g, ' ').trim(); out.push({ t: up === 'uppercase' ? t.toUpperCase() : up === 'lowercase' ? t.toLowerCase() : t, x: r.left - box.left - dx, y: r.top - box.top - dy, w: r.width, h: r.height, font: `${c.fontStyle} ${c.fontWeight} ${c.fontSize} ${c.fontFamily}`, gap: parseFloat(c.letterSpacing) || 0, colour: c.color, o });
    }
    return out;
  }
  /** How far the page's own row has moved from its place of rest at this moment. */
  moved() { for (const e of this.el.querySelectorAll('*')) { const t = getComputedStyle(e).transform; if (t !== 'none') return new DOMMatrix(t).e; } return 0; }
  /** A narrow window breaks the words into several lines; the cloth carries them as one. */
  row(runs) {
    const head = runs.map(r => ({ ...r })), gap = runs[1] ? Math.max(4, runs[1].x - runs[0].x - runs[0].w) : 12; let dx = 0, dy = 0, n = 0, end = runs[0]?.x + runs[0]?.w;
    for (let i = 1; i < runs.length; i++) { if (head[i].x < head[i - 1].x - 1) { n ||= i; const twin = head.slice(0, n).find(o => o.font === head[i].font) || head[0]; dx = end + gap - head[i].x; dy = head[i].y - twin.y; } runs[i].x += dx; runs[i].y -= dy; end = runs[i].x + runs[i].w; }
    if (dy) for (const r of runs) r.y += dy / 2; return runs;
  }
  /** Draws the words. `drop` = how much further the cloth hangs below the element, in CSS pixels. */
  draw(drop, ratio) {
    const { gl, el } = this, H = el.offsetHeight, runs = this.row(this.runs()); if (!runs.length || !H) return false;
    const x0 = Math.min(...runs.map(r => r.x)), x1 = Math.max(...runs.map(r => r.x + r.w)), sorted = [...runs].sort((a, b) => a.x - b.x); let gap = 0; for (let i = 1; i < sorted.length; i++) gap += Math.max(0, sorted[i].x - sorted[i - 1].x - sorted[i - 1].w); gap = sorted.length > 1 ? gap / (sorted.length - 1) : H * .5;
    // the row on the page can hold a loop of its own; one round of words is enough here
    const period = x1 - x0 + gap, k = Math.min(ratio, 4096 / period, 1024 / (H + drop)), key = [period, H, drop, k, runs.map(r => r.t + r.font).join()].join(); this.x0 = x0; this.period = period; if (key === this.key) return true; this.key = key;
    const c = document.createElement('canvas'); c.width = Math.round(period * k); c.height = Math.round((H + drop) * k); const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.setTransform(c.width / period, 0, 0, k, 0, 0); g.textBaseline = 'alphabetic'; g.fillStyle = '#fff';
    for (const r of runs) {
      g.font = r.font; g.globalAlpha = r.o; const m = g.measureText(r.t), up = m.fontBoundingBoxAscent || r.h * .75, lo = m.fontBoundingBoxDescent || r.h * .25, y = r.y + (r.h - up - lo) / 2 + up; let x = r.x - x0;
      if (!r.gap) g.fillText(r.t, x, y); else if ('letterSpacing' in g) { g.letterSpacing = r.gap + 'px'; g.fillText(r.t, x, y); g.letterSpacing = '0px'; } else for (const ch of r.t) { g.fillText(ch, x, y); x += g.measureText(ch).width + r.gap; }
    }
    const colour = (runs[0].colour.match(/[\d.]+/g) || [49, 53, 61]).slice(0, 3).map(v => { v = v / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); this.ink = colour;
    if (this.tex) gl.deleteTexture(this.tex); this.tex = texture(gl, { mips: true, wrap: gl.REPEAT }); crisp(gl, this.aniso, 8); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.generateMipmap(gl.TEXTURE_2D); return true;
  }
  free() { if (this.tex) this.gl.deleteTexture(this.tex); this.tex = null; this.key = ''; }
}
