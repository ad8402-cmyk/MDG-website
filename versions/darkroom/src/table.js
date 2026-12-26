/* The lightbox: strips of film you can push around like a table, and a loupe that really magnifies.
   Desktop drags the whole table; phones swipe each strip and hold a frame for the loupe. */
const d = document, w = window, root = d.documentElement, DR = w.DR;
const $ = (s, c = d) => c.querySelector(s), $$ = (s, c = d) => [...c.querySelectorAll(s)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const LV = "attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.,1.);}";
const LF = `precision highp float;varying vec2 v;uniform sampler2D t;
vec3 s(vec2 p,float k){return texture2D(t,p*k*.5+.5).rgb;}
void main(){float r=length(v);float r2=r*r;float k=.80+.20*r2*r2;      /* gentle barrel at the rim */
float ca=.010*r2*r2;vec3 c=vec3(s(v,k-ca).r,s(v,k).g,s(v,k+ca).b);
if(r>.7){vec2 n=v/r;vec3 b=vec3(0.);for(int i=-2;i<=2;i++){b+=s(v+n*float(i)*.012*(r-.7)*3.3,k);}c=mix(c,b/5.,.7);}
c*=1.-.42*smoothstep(.80,1.,r);
float hi=smoothstep(.055,0.,abs(length(v-vec2(-.05,-.06))-.90))*smoothstep(.25,1.,dot(normalize(v),normalize(vec2(-.6,.8))));
c+=hi*.28;c+=.035*smoothstep(.9,-.6,dot(v,vec2(.6,-.8)));
gl_FragColor=vec4(c,1.);}`;

class Loupe {
  constructor() {
    this.el = d.createElement("div"); this.el.className = "loupe"; this.el.setAttribute("aria-hidden", "true");
    this.dpr = Math.min(w.devicePixelRatio || 1, 2); this.out = d.createElement("canvas"); this.src = d.createElement("canvas"); this.cx = this.src.getContext("2d");
    this.el.append(this.out); this.big = new Map(); this.zoom = 2.5;
    const gl = this.gl = this.out.getContext("webgl", { antialias: false, alpha: false, preserveDrawingBuffer: false });
    if (gl) {
      const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, LV], [gl.FRAGMENT_SHADER, LF]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); }
      gl.linkProgram(p); gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindAttribLocation(p, 0, "p");
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    } else { this.src = this.out; this.cx = this.out.getContext("2d"); }
  }
  sharp(f) { /* the large file is fetched only for frames you actually look at */
    let b = this.big.get(f); if (!b) { b = new Image(); b.decoding = "async"; b.src = f.a.dataset.l; b.onload = () => this.again && this.again(); this.big.set(f, b); if (this.big.size > 24) this.big.delete(this.big.keys().next().value); }
    return b.complete && b.naturalWidth ? b : f.img.complete && f.img.naturalWidth ? f.img : null;
  }
  /* strips: [{x, y, rot, u, frames}] in the same pixels as the point (px, py) */
  draw(px, py, strips, size) {
    const S = Math.round(size * this.dpr), c = this.cx, Z = this.zoom; if (this.src.width !== S) this.src.width = this.src.height = S; if (this.out.width !== S) this.out.width = this.out.height = S;
    c.setTransform(1, 0, 0, 1, 0, 0); const dark = root.classList.contains("safe"), bg = dark ? "#171212" : "#fff"; c.fillStyle = bg; c.fillRect(0, 0, S, S); const R = size / 2 / Z + 4, k = Z * this.dpr;
    for (const s of strips) {
      if (py < s.y - R - 90 || py > s.y + 35 * s.u + R + 30) continue; const u = s.u;
      c.setTransform(k, 0, 0, k, S / 2 - px * k, S / 2 - py * k); c.translate(s.x, s.y); c.rotate(s.rot);
      const lx = px - s.x;
      for (const f of s.frames) { const fw = f.n * 19 * u; if (lx < f.x - R - 8 || lx > f.x + fw + R + 8) continue;
        c.fillStyle = "#0c0a0a"; c.fillRect(f.x - .3, 0, fw + .6, 35 * u); c.fillStyle = dark ? "#2a2020" : "#fff";
        for (let i = 0; i < f.n * 4; i++) for (const y of [2, 30.2]) { c.beginPath(); c.roundRect(f.x + (i * 4.75 + 1.385) * u, y * u, 1.98 * u, 2.8 * u, .5 * u); c.fill(); }
        c.fillStyle = "#ea8a41"; c.textBaseline = "middle"; c.font = `700 ${1.72 * u}px "Sofia SC"`; c.fillText(f.no, f.x + 1.6 * u, 1.05 * u); const tw = c.measureText(f.no).width; const ax = f.x + 1.6 * u + tw + .6 * u; c.beginPath(); c.moveTo(ax, .55 * u); c.lineTo(ax + .85 * u, 1.05 * u); c.lineTo(ax, 1.55 * u); c.fill(); c.fillText(f.no + "A", f.x + 9 * u, 34.02 * u);
        const im = this.sharp(f), W = fw - .9 * u, H = 24 * u;
        if (im) { const iw = im.naturalWidth, ih = im.naturalHeight, z = Math.max(W / iw, H / ih), sw = W / z, sh = H / z; c.drawImage(im, (iw - sw) * f.px, (ih - sh) * f.py, sw, sh, f.x + .45 * u, 5.5 * u, W, H); }
      }
      for (const f of s.frames) for (const m of f.marks) { c.save(); c.translate(f.x + m.x, m.y); c.scale(m.k, m.k); c.translate(-m.vx, -m.vy); c.fillStyle = dark ? "#fff" : "#df1734"; c.globalAlpha = .94; m.paths.forEach(p => c.fill(p)); c.restore(); }
    }
    const gl = this.gl; if (gl) { gl.viewport(0, 0, S, S); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.src); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  }
}

class Table {
  constructor(el) {
    this.el = el; this.sheet = $(".sheet", el); this.filterBy = ""; this.x = this.y = this.vx = this.vy = 0; this.mouse = null; this.raf = 0;
    this.strips = $$(".strip", el).map((ul, i) => ({ ul, i, cat: ul.dataset.cat, frames: $$(".fr", ul).map(li => { const a = $("a", li), p = getComputedStyle(li).getPropertyValue("--p").trim().split(/\s+/).map(v => parseFloat(v) / 100); return { li, a, img: $("img", a), n: li.classList.contains("wide") ? 2 : 1, no: $(".edge b", li).textContent, px: p[0], py: p[1], marks: [] }; }) }));
    this.loupe = new Loupe(); el.append(this.loupe.el); this.loupe.again = () => this.wake();
    this.bindDrag(); this.bindHold(); this.mode();
    w.addEventListener("resize", () => { clearTimeout(this.rt); this.rt = setTimeout(() => this.mode(), 120); });
    if (d.fonts) d.fonts.ready.then(() => this.readMarks());
  }
  mode() {
    const fine = w.matchMedia("(hover: hover) and (pointer: fine)").matches, m = this.plain ? "" : fine && w.innerWidth >= 900 && w.innerHeight >= 480 ? "drag" : "swipe";
    root.classList.toggle("drag", m === "drag"); root.classList.toggle("swipe", m === "swipe"); this.m = m;
    if (m === "drag") this.layout(!this.placed); else { this.sheet.style.transform = ""; this.strips.forEach(s => { s.ul.style.transform = s.ul.style.transition = ""; s.ul.hidden = !!this.filterBy && s.cat !== this.filterBy; }); this.placed = false; this.loupe.el.classList.remove("on"); }
    this.readMarks();
  }
  layout(first) {
    const vw = this.vw = this.el.clientWidth, vh = this.vh = this.el.clientHeight, u = this.u = clamp(w.innerWidth * .0068, 8.8, 11), H = 35 * u, gap = 66;
    const on = this.strips.filter(s => !this.filterBy || s.cat === this.filterBy); let W = 0, y = 86;
    this.strips.forEach(s => { let x = 0; s.frames.forEach(f => { f.x = x; x += f.n * 19 * u; }); s.w = x; });
    const widest = Math.max(...on.map(s => s.w)); let k = 0;
    this.strips.forEach(s => {
      s.u = u; const show = on.includes(s); s.ul.inert = !show; s.show = show;
      if (show) { s.rot = (rnd(s.i + 2) - .5) * .021; s.x = 70 + (widest - s.w) * rnd(s.i + 9) + (rnd(s.i + 5) - .5) * 60; s.y = y + Math.max(0, -Math.sin(s.rot) * s.w); y = s.y + H + Math.max(0, Math.sin(s.rot) * s.w) + gap; k++; }
      else { s.x = s.i % 2 ? widest + vw : -s.w - vw; s.y = s.y || 86; }
      s.ul.style.transformOrigin = "0 0"; s.ul.style.transition = first || DR.reduce ? "none" : `transform .75s cubic-bezier(.3,.9,.25,1) ${(show ? k * .05 : 0)}s`;
      s.ul.style.transform = `translate(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px) rotate(${s.rot || 0}rad)`; W = Math.max(W, show ? s.x + s.w : 0);
    });
    this.W = W + 70; this.H = y + 10; this.min = [Math.min(vw - this.W, (vw - this.W) / 2), Math.min(vh - this.H, (vh - this.H) / 2)]; this.max = [Math.max(0, (vw - this.W) / 2), Math.max(0, (vh - this.H) / 2)];
    if (first || this.reset) { this.x = clamp(-Math.min(210, vw * .13), this.min[0], this.max[0]); this.y = clamp(0, this.min[1], this.max[1]); this.reset = false; } this.placed = true; this.clampNow(); this.paint();
  }
  clampNow() { this.x = clamp(this.x, this.min[0], this.max[0]); this.y = clamp(this.y, this.min[1], this.max[1]); }
  readMarks() { /* where the pencil strokes sit on each frame, so the loupe can magnify them too */
    this.strips.forEach(s => s.frames.forEach(f => { const g = $$(".gp", f.li); if (!g.length) return; const r = f.li.getBoundingClientRect();
      f.marks = g.map(sv => { const b = sv.getBoundingClientRect(), v = sv.viewBox.baseVal, k = Math.min(b.width / v.width, b.height / v.height); return { x: b.left - r.left + (b.width - v.width * k) / 2, y: b.top - r.top + (b.height - v.height * k) / 2, k, vx: v.x, vy: v.y, paths: $$(":scope > path", sv).map(p => new Path2D(p.getAttribute("d"))) }; }); })); }
  paint() { this.sheet.style.transform = `translate3d(${this.x.toFixed(1)}px,${this.y.toFixed(1)}px,0)`; }
  wake() { if (!this.raf) this.raf = requestAnimationFrame(t => this.loop(t)); }
  loop(t) {
    this.raf = 0; let busy = false;
    if (!this.down && this.placed) {
      const pull = (v, a, b) => v < a ? (a - v) * .14 : v > b ? (b - v) * .14 : 0; const ax = pull(this.x, this.min[0], this.max[0]), ay = pull(this.y, this.min[1], this.max[1]);
      this.vx = this.vx * .945 + ax * .35; this.vy = this.vy * .945 + ay * .35; if (ax) this.vx *= .8; if (ay) this.vy *= .8;
      if (this.go) { const g = this.go; this.x += (g[0] - this.x) * .16; this.y += (g[1] - this.y) * .16; busy = Math.abs(g[0] - this.x) + Math.abs(g[1] - this.y) > .6; if (!busy) this.go = null; }
      else if (Math.abs(this.vx) + Math.abs(this.vy) + Math.abs(ax) + Math.abs(ay) > .08) { this.x += this.vx; this.y += this.vy; busy = true; }
      this.paint();
    }
    const m = this.mouse; if (m) { this.lx = this.lx === undefined ? m[0] : this.lx + (m[0] - this.lx) * .38; this.ly = this.ly === undefined ? m[1] : this.ly + (m[1] - this.ly) * .38; if (Math.abs(m[0] - this.lx) + Math.abs(m[1] - this.ly) > .2) busy = true;
      if (this.m === "drag") { this.loupe.el.style.transform = `translate3d(${this.lx.toFixed(1)}px,${this.ly.toFixed(1)}px,0)`; this.loupe.draw(this.lx - this.x, this.ly - this.y, this.strips.filter(s => s.show), 300); }
      else { this.loupe.el.style.transform = `translate3d(${this.lx.toFixed(1)}px,${this.ly.toFixed(1)}px,0)`; this.loupe.draw(this.lx, this.ly, this.held, 230); } }
    if (busy) this.wake();
  }
  bindDrag() {
    const el = this.el; let sx, sy, moved = false, lt;
    const at = e => { const r = el.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top - el.clientTop]; };
    el.addEventListener("dragstart", e => e.preventDefault());
    el.addEventListener("pointerdown", e => { if (this.m !== "drag" || e.button) return; this.down = true; this.go = null; moved = false; [sx, sy] = [e.clientX - this.x, e.clientY - this.y]; this.vx = this.vy = 0; lt = [e.clientX, e.clientY]; });
    el.addEventListener("pointermove", e => { if (this.m !== "drag" || e.pointerType === "touch") return; const p = at(e); if (!this.mouse) { this.lx = p[0]; this.ly = p[1]; this.loupe.el.classList.add("on"); } this.mouse = p;
      if (this.down) { const nx = e.clientX - sx, ny = e.clientY - sy; if (!moved && Math.hypot(nx - this.x, ny - this.y) > 6) { moved = true; el.setPointerCapture(e.pointerId); el.classList.add("pressed"); }
        if (moved) { const soft = (v, a, b) => v < a ? a - (a - v) * .35 : v > b ? b + (v - b) * .35 : v; this.vx = this.vx * .5 + (e.clientX - lt[0]) * .5; this.vy = this.vy * .5 + (e.clientY - lt[1]) * .5; lt = [e.clientX, e.clientY]; this.x = soft(nx, this.min[0], this.max[0]); this.y = soft(ny, this.min[1], this.max[1]); this.paint(); } }
      this.wake(); });
    const up = () => { if (!this.down) return; this.down = false; el.classList.remove("pressed"); this.wake(); }; w.addEventListener("pointerup", up); w.addEventListener("pointercancel", up);
    el.addEventListener("pointerleave", () => { if (this.m !== "drag") return; this.mouse = null; this.loupe.el.classList.remove("on"); });
    el.addEventListener("click", e => { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
    el.addEventListener("focusin", e => { if (this.m !== "drag" || !e.target.matches(":focus-visible")) return; el.scrollLeft = el.scrollTop = 0; for (const s of this.strips) { const f = s.frames.find(f => f.a === e.target); if (f) { this.vx = this.vy = 0; this.go = [clamp(this.vw / 2 - s.x - f.x - f.n * 9.5 * this.u, this.min[0], this.max[0]), clamp(this.vh / 2 - s.y - 17.5 * this.u, this.min[1], this.max[1])]; if (DR.reduce) { [this.x, this.y] = this.go; this.go = null; this.paint(); } else this.wake(); } } });
    el.addEventListener("scroll", () => { if (this.m === "drag") el.scrollLeft = el.scrollTop = 0; });
  }
  bindHold() {
    let timer, p0, on = false, block = false; const el = this.el;
    el.addEventListener("touchstart", e => { if (this.m !== "swipe" || e.touches.length > 1) return; const t = e.touches[0]; p0 = [t.clientX, t.clientY]; block = false; clearTimeout(timer);
      if (!e.target.closest(".fr")) return; timer = setTimeout(() => { on = block = true; const u = $(".fr", el).offsetWidth / 19 || 8;
        this.held = this.strips.filter(s => !s.ul.hidden).map(s => { const f0 = s.frames[0].li.getBoundingClientRect(), un = f0.height / 35; let x = 0; s.frames.forEach(f => { f.x = x; x += f.n * 19 * un; }); return { x: f0.left, y: f0.top, rot: 0, u: un, frames: s.frames }; }).filter(s => s.y > -400 && s.y < w.innerHeight + 200);
        this.loupe.el.classList.add("finger", "on"); this.mouse = p0.slice(); this.lx = p0[0]; this.ly = p0[1]; this.wake(); }, 340); }, { passive: true });
    el.addEventListener("touchmove", e => { const t = e.touches[0]; if (on) { e.preventDefault(); this.mouse = [t.clientX, t.clientY]; this.wake(); } else if (p0 && Math.hypot(t.clientX - p0[0], t.clientY - p0[1]) > 9) clearTimeout(timer); }, { passive: false });
    const end = e => { clearTimeout(timer); if (on) { on = false; this.mouse = null; this.loupe.el.classList.remove("on"); if (e.cancelable) e.preventDefault(); } }; el.addEventListener("touchend", end); el.addEventListener("touchcancel", end);
    el.addEventListener("contextmenu", e => { if (on || (this.m === "swipe" && p0)) e.preventDefault(); });
    el.addEventListener("click", e => { if (block && this.m === "swipe") { e.preventDefault(); e.stopPropagation(); block = false; } }, true);
  }
  filter(cat) { this.filterBy = cat; if (this.m === "drag") { this.reset = true; const ox = this.x, oy = this.y; this.layout(false); const tx = this.x, ty = this.y; if (!DR.reduce) { this.x = ox; this.y = oy; this.go = [tx, ty]; this.paint(); this.wake(); } } else { this.strips.forEach(s => { s.ul.hidden = !!cat && s.cat !== cat; s.ul.inert = false; }); } }
  toggle(plain) { this.plain = plain; this.placed = false; this.strips.forEach(s => { s.ul.inert = false; }); this.mode(); }
}
DR.tables = $$("[data-table]").map(el => new Table(el));

/* a switch back to the plain sheet, for anyone who would rather just scroll */
DR.tables.forEach(t => { const how = $(".how"); if (!how) return; const b = d.createElement("button"); b.type = "button"; b.className = "plain-btn"; b.textContent = "Lay it out flat"; b.setAttribute("aria-pressed", "false"); how.append(" ", b); b.addEventListener("click", () => { const p = b.getAttribute("aria-pressed") !== "true"; b.setAttribute("aria-pressed", String(p)); b.textContent = p ? "Back to the lightbox" : "Lay it out flat"; t.toggle(p); }); });
