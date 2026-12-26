// One small player for every film in the set. A film is its poster until a real frame has arrived; the poster is the film's own first frame, so nothing jumps.
import { texture, crisp } from './gl.js';

export class Films {
  constructor(gl, base, list, small, aniso) { Object.assign(this, { gl, base, small, aniso }); this.all = new Map(); this.box = null; this.off = false; for (const [name, d] of Object.entries(list)) this.all.set(name, { name, d, state: 'none', live: false, fresh: false, shown: 0, sent: 0, tex: null, v: null, last: -1 }); }
  poster(name) { const d = this.all.get(name).d; return this.base.films + (this.small ? d.posterSmall : d.poster) + this.base.tag; }
  /** The hidden corner of the page the players live in: some browsers only decode films that belong to a page. */
  home() { if (!this.box) { const b = this.box = document.createElement('div'); b.setAttribute('aria-hidden', 'true'); b.style.cssText = 'position:fixed;left:0;top:0;width:2px;height:2px;overflow:hidden;opacity:.01;pointer-events:none;z-index:-1'; document.body.appendChild(b); } return this.box; }
  load(f) {
    if (f.state !== 'none' || this.off) return; f.state = 'loading'; const v = f.v = document.createElement('video');
    v.muted = v.defaultMuted = true; v.playsInline = true; v.loop = true; v.preload = 'auto'; v.tabIndex = -1; v.disablePictureInPicture = true;
    for (const a of ['muted', 'playsinline', 'loop', 'disableremoteplayback']) v.setAttribute(a, ''); v.style.cssText = 'position:absolute;left:0;top:0;width:2px;height:2px';
    v.onerror = () => { if (f.v === v) { this.drop(f); f.state = 'failed'; } };
    const tick = () => { if (f.v !== v) return; f.fresh = true; f.call = v.requestVideoFrameCallback(tick); };
    if (v.requestVideoFrameCallback) f.call = v.requestVideoFrameCallback(tick); else f.plain = true;
    v.src = this.base.films + (this.small ? f.d.small : f.d.file) + this.base.tag; this.home().appendChild(v); v.load();
  }
  /** play: names to run now (two at the most); near: names to have at hand; everything else rests, and is let go when `keep` does not hold it. */
  want(play, near, keep) {
    for (const f of this.all.values()) {
      const on = play.includes(f.name) && !this.off;
      if (on || near.includes(f.name)) this.load(f);
      if (f.v) {
        if (on && f.v.paused && !f.asked && f.state !== 'blocked') { const v = f.v; f.asked = true; v.play().then(() => { if (f.v === v) { f.asked = false; f.state = 'playing'; } }, e => { if (f.v === v) { f.asked = false; if (e?.name === 'NotAllowedError') f.state = 'blocked'; } }); }
        else if (!on && !f.v.paused) { f.v.pause(); if (f.state === 'playing') f.state = 'resting'; }
        if (!on && !near.includes(f.name) && !keep.includes(f.name)) this.drop(f);
      }
    }
  }
  /** Films with a new frame that is not on the card yet, the one that has waited longest first. */
  due() {
    const a = []; for (const f of this.all.values()) {
      const v = f.v; if (!v || v.paused || v.readyState < 2 || !v.videoWidth) continue;
      if (f.plain && v.currentTime !== f.last) { f.fresh = true; f.last = v.currentTime; } if (f.fresh) a.push(f);
    }
    return a.sort((x, y) => x.sent - y.sent);
  }
  /** Sends new frames to the card. Returns true when a picture changed. */
  send(list, now) {
    const gl = this.gl; for (const f of list) {
      if (!f.v) continue; f.fresh = false; f.sent = now;
      try {
        if (!f.tex) { f.tex = texture(gl, { mips: true }); crisp(gl, this.aniso, 4); f.shown = now; } else gl.bindTexture(gl.TEXTURE_2D, f.tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, f.v); gl.generateMipmap(gl.TEXTURE_2D); f.live = true;
      } catch { this.drop(f); f.state = 'failed'; }
    }
    return list.length > 0;
  }
  /** A touch may lift the browser's ban on playing. */
  nudge() { for (const f of this.all.values()) if (f.state === 'blocked') f.state = 'resting'; }
  /** Lets a film go with everything that could still hold on to it: its next frame, its file, its place in the page. */
  drop(f) { const v = f.v; f.v = null; f.live = f.asked = false; if (f.state !== 'failed') f.state = 'none'; if (v) { v.onerror = null; try { v.cancelVideoFrameCallback?.(f.call); v.pause(); v.removeAttribute('src'); v.load(); } catch { /* gone already */ } v.remove(); } if (f.tex) { this.gl.deleteTexture(f.tex); f.tex = null; } }
  stop() { for (const f of this.all.values()) if (f.v && !f.v.paused) { f.v.pause(); if (f.state === 'playing') f.state = 'resting'; } }
  free() { for (const f of this.all.values()) this.drop(f); this.box?.remove(); this.box = null; }
}
