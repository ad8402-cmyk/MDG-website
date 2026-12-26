// One length of tulle, one solver, one canvas for the whole page. The canvas floats between the photographs and the
// words, so text is always read on top of the fabric. Elements with data-veil are the places where the veil can hang.
import { Cloth, BODY, comb, pose, lengthAt } from "./cloth.js";
import { Tulle } from "./render.js";
import { TRAIN, lift, swag, curtain, gather } from "./stations.js";
const D = document, R = D.documentElement, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = x => (x = clamp(x), x * x * (3 - 2 * x));
const BW = 84, BH = 56;

export async function startVeil(base) {
  const canvas = D.createElement("canvas"); canvas.id = "veil"; canvas.setAttribute("aria-hidden", "true"); 
  const small = Math.min(innerWidth, innerHeight) < 600 || (navigator.hardwareConcurrency || 8) < 4;
  const cloth = small ? new Cloth(56, 42) : new Cloth(84, 56); if (small) cloth.substeps = 3;
  const tulle = new Tulle(canvas, cloth, small ? { tu: 5, tv: 2 } : {});
  const img = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = base + u; });
  const hero = D.querySelector("[data-veil=worn]"), kindOf = () => innerWidth <= innerHeight ? "tall" : "wide";
  let kind = kindOf(); const poses = {}, getPose = async k => poses[k] || (poses[k] = new Int16Array(await (await fetch(base + "js/pose-" + k + ".bin")).arrayBuffer()));
  const [lace, mask] = await Promise.all([img("img/lace.webp"), hero ? img("img/scene-mask.png") : 0, hero ? getPose(kind) : 0]);
  tulle.image("lace", lace, true); if (mask) { tulle.image("mask", mask); tulle.maskBox = [-.06, -.26, 1.159, 2.06]; }
  D.body.append(canvas);

  const { cols, rows, n, p } = cloth, N3 = cols * 3; let S = 600, VW = 0, VH = 0, dpr = 1, quality = 1;
  const stations = [...D.querySelectorAll("[data-veil]")].map(el => ({ el, type: el.dataset.veil, night: el.closest(".night") ? 1 : 0 }));
  const menu = { type: "menu", el: null, night: R.classList.contains("night-page") ? 1 : 0 };
  let cur = null, since = 9, override = null, hung = false, home = null, off = [0, 0], lastOff = null, prog = 0, still = false, asleep = false, energy = 1, awake = 3, freeze = false;
  const pins = new Float32Array(N3);
  try { still = localStorage.getItem("veil-still") === "1"; } catch (e) { }

  function measure() {
    VW = canvas.clientWidth; VH = canvas.clientHeight; const cap = small ? 1.5 : 1.75; dpr = Math.min(devicePixelRatio || 1, cap) * quality; tulle.size(Math.round(VW * dpr), Math.round(VH * dpr));
    kind = kindOf(); const im = hero && hero.querySelector(".scene-img");
    S = kind === "wide" ? VH / 1.46 : Math.min(VW, VH / 1.9); if (im) { const w = im.getBoundingClientRect().width; if (w) S = w / (kind === "wide" ? 2.8 : 1.6); }
  }
  const sy = () => scrollY;
  // where a station wants the top edge, plus who else is holding the cloth
  function plan(st) {
    const Y = sy(), k = 1 / S; if (st.type === "menu") { const y = (Y - 6) * k; return { pins: curtain(cols, -.04, VW * k + .04, y), pull: [], pearls: [], prog: 0 }; }
    const r = st.el.getBoundingClientRect(), x0 = r.left * k, x1 = r.right * k, y0 = (r.top + Y) * k, W = x1 - x0, wide = VW > VH;
    if (st.type === "worn") {
      const im = st.el.querySelector(".scene-img").getBoundingClientRect(); off = [im.right * k - 1.099, (im.top + Y) * k + (kind === "wide" ? .26 : .76)];
      const sec = st.el.closest(".hero").getBoundingClientRect(), pr = clamp(-sec.top / Math.max(1, sec.height - VH)); prog += (pr - prog) * .12; const e = clamp((prog - .03) / .90);
      const pp = comb(cloth).map(q => [q[0] + off[0], q[1] + off[1], q[2]]), tr = TRAIN[kind].pull(cloth).filter(q => !q.f || e < .02).map(q => ({ ...q, x: q.x + off[0], y: q.y + off[1] }));
      if (home) for (const q of lift(cloth, e, home, off[0], off[1])) { q.x += home.dx(off) * 0; tr.push(q); }
      const pe = []; for (let i = 0; i < 11; i++) { const a = (i / 10 - .5) * 2; pe.push([off[0] + .748 + a * .098, off[1] + .012 + a * a * .046, 0, i % 2 ? .0085 : .0125]); }
      return { pins: pp, pull: tr, pearls: pe, worn: 1 };
    }
    const d = st.el.dataset;
    if (st.type === "swag") {
      const y = y0 + .02, L = -.06, Rr = VW * k + .06; const kn = d.knots ? JSON.parse(d.knots)[wide ? 0 : 1].map(([u, x, dy]) => [u, x * VW * k, y + dy]) : wide ? [[0, L, y - .04], [.40, VW * k * .36, y + .02], [.76, VW * k * .72, y - .02], [1, VW * k * .80, y + .10]] : [[0, L, y], [.5, VW * k * .46, y + .03], [1, Rr, y - .03]];
      return { pins: swag(cols, kn, wide ? .17 : .13), pull: [], pearls: kn.filter(q => q[1] > 0 && q[1] < VW * k).map(q => [q[1], q[2] + .004, 0, .013]) };
    }
    if (st.type === "cover") {       // laid over a photograph, drawn aside as it rises through the window
      const o = ss(d.from === "scroll" ? (Y - VH * .04) / (VH * .5) : (VH * .62 - r.top) / (VH * .55)), side = d.side === "right" ? 1 : -1, y = y0 - .025; const c = curtain(cols, x0 - .03, x1 + .03, y, o, side);
      return { pins: c, pull: [], pearls: [[c[2][0], y + .004, 0, .013], [c[cols - 3][0], y + .004, 0, .013]] };
    }
    // gathered at one point of a card: data-at="x,y" in fractions of the element
    const [ax, ay] = (d.at || "1,0").split(",").map(Number), gx = x0 + W * ax, gy = y0 + (r.height * k) * ay, sp = Number(d.spread || .11), lean = Number(d.lean || 0), g = gather(cols, gx, gy, sp, lean), pe = [];
    for (let i = 0; i < 7; i++) { const a = (i / 6 - .5) * 2; pe.push([gx + a * sp, gy + a * a * .04 + a * lean, 0, i % 2 ? .0085 : .0125]); }
    const pl = []; if (d.train) { const [tx, ty] = d.train.split(",").map(Number), r2 = (rows - 1) * cols, m = Math.round(cols * .34); for (let i = 0; i < m; i += 3) pl.push({ c: r2 + i, x: gx + tx + i / m * .5, y: gy + ty + i / m * .22, z: .06 * Math.sin(i), k: .03 }); }
    return { pins: g, pull: pl, pearls: pe };
  }
  function lay(P, dx = 0, dy = 0) {   // hang the fabric from a set of pins, roughly, ready to fall
    cloth.set((i, j, u, v) => { const a = P[i], L = lengthAt(u) * v; return [a[0] + dx + (u - .5) * v * .5, a[1] + dy + L * .86, a[2] + .05 * Math.sin(u * 37 + v * 6)]; }); for (let i = 0; i < cols; i++) { pins[i * 3] = P[i][0] + dx; pins[i * 3 + 1] = P[i][1] + dy; pins[i * 3 + 2] = P[i][2]; }
  }
  const visible = () => { const Y = sy() / S, b = Y + VH / S; for (let c = 0, k = 0; c < n; c += 7, k += 21) if (p[k + 1] > Y - .05 && p[k + 1] < b + .05 && p[k] > -.1 && p[k] < VW / S + .1) return true; return false; };
  function pick() {
    if (override) return override; let best = null, score = -1e9; const mid = VH * .5;
    for (const s of stations) { if (s.off) continue; const box = s.type === "worn" ? s.el.closest(".hero") : s.el, r = box.getBoundingClientRect(); if (!r.width) continue; const top = r.top, bot = s.type === "swag" ? r.top + VH * .5 : r.bottom; if (top < VH * .92 && bot > VH * .06) { const v = -Math.abs((clamp(top, 0, VH) + clamp(bot, 0, VH)) / 2 - mid) + (s.type === "worn" ? VH * .1 : 0); if (v > score) { score = v; best = s; } } }
    return best || cur;
  }
  async function setHome() { const data = await getPose(kind), k = kind; const c = new Cloth(cols, rows); pose(c, data, BW, BH); const h = c.p.slice(); h.kind = k; h.dx = () => 0; home = h; }
  if (hero) await setHome();

  function advance(dt) {
    let st = pick(); if (!st) return; const pl = plan(st); let fresh = false;
    if (st !== cur) {
      if (!hung) {
        if (st.type === "worn") { for (let c = 0, k = 0; c < n; c++, k += 3) { p[k] = cloth.q[k] = home[k] + off[0]; p[k + 1] = cloth.q[k + 1] = home[k + 1] + off[1]; p[k + 2] = cloth.q[k + 2] = home[k + 2]; } for (let k = 0; k < N3; k++) pins[k] = p[k]; since = 9; const sec = hero.closest(".hero").getBoundingClientRect(); prog = clamp(-sec.top / Math.max(1, sec.height - VH)); }
        else { lay(pl.pins, 0, 0); since = 9; fresh = true; }
        hung = true;
      } else {
        since = 0; if (st.type === "menu") { menu.from = cur === menu ? menu.from : cur; }
        if (!visible()) { const dir = st.el && st.el.dataset.side === "right" ? 1 : -1; lay(pl.pins, st.type === "menu" ? 0 : dir * -.9, st.type === "menu" ? -1.2 : -.55); }
      }
      cur = st; lastOff = null;
    }
    since += dt; const key = st.type === "worn" ? off : [pl.pins[0][0], pl.pins[0][1]];
    if (lastOff && (st.type === "worn" || st.type === "menu")) { const dx = key[0] - lastOff[0], dy = key[1] - lastOff[1]; if (dx || dy) { const lag = Math.abs(dy) < .5 ? .93 : 1; cloth.shift(dx * lag, dy * lag); for (let k = 0; k < N3; k += 3) { pins[k] += dx; pins[k + 1] += dy; } awake = 1.5; } } lastOff = key;
    const T = pl.pins; let moving = 0;
    for (let i = 0, k = 0; i < cols; i++, k += 3) {
      const u = i / (cols - 1), g = since > 4 ? 1 : 1 - Math.exp(-dt * (1.2 + 16 * Math.pow(clamp((since - u * .35) / 2.6), 2) + 5 * ss((since - u * .35) / .7)));
      for (let a = 0; a < 3; a++) { const d = T[i][a] - pins[k + a]; moving += Math.abs(d); let s = d * g; const m = dt * 4.2; s = s > m ? m : s < -m ? -m : s; if (since > 4) s = clamp(d, -dt * 9, dt * 9); pins[k + a] += s; }
    }
    for (let k = 0; k < N3; k++) p[k] = pins[k]; for (let i = 0; i < cols; i++) cloth.w[i] = 0;
    const seated = since > 1.6 || pl.worn && since > 1.1; cloth.pull = seated || since > .6 ? pl.pull.map(q => ({ ...q, k: q.k * ss((since - .6) / 1.2) })) : []; cloth.bodies = pl.worn && since > .5 ? BODY : []; cloth.off = pl.worn ? off : [0, 0]; cloth.leash = 1.02;
    tulle.maskOn = pl.worn ? ss(since / .8) : 0; if (pl.worn) tulle.maskBox = [-.06 + off[0], -.26 + off[1], 1.159, 2.06]; const nt = st.night; tulle.night += (nt - tulle.night) * (fresh ? 1 : .08); if (hung === true && since === 9 + dt) tulle.night = nt;
    tulle.pearls = pl.pearls.map(q => { const f = since > 1.8 ? 1 : ss((since - 1) / .8); return [q[0], q[1], q[2], q[3] * f]; }).filter(q => q[3] > .001); tulle.cast += ((nt ? .5 : pl.worn ? .36 : .20) - tulle.cast) * .06;
    const calm = still ? 0 : 1; cloth.wind = pl.worn ? TRAIN[kind].wind.map(x => x) : [-.10 * calm, .05, .18 * calm]; cloth.gust = calm * (pl.worn ? .34 : .42) + (since < 2 ? .5 * calm : 0); cloth.damp = still ? .97 : .992;
    if (fresh) { for (let i = 0; i < 150; i++) cloth.step(1 / 60); }
    if (breath.a > .01) { cloth.breath = { x: breath.x, y: breath.y + sy() / S, vx: breath.vx * breath.a, vy: breath.vy * breath.a, vz: breath.vz * breath.a, r: breath.r }; breath.a *= Math.exp(-dt * 3.2); awake = Math.max(awake, 1); } else cloth.breath = null;
    cloth.step(dt);
    if (still) { let e = 0; for (let k = 0; k < p.length; k += 9) e += Math.abs(p[k] - cloth.q[k]); energy = e / (p.length / 9) + moving * .001; } else energy = 1;
  }
  // a fingertip, or a breath: wherever the pointer passes it pushes air
  const breath = { x: 0, y: 0, vx: 0, vy: 0, vz: 0, a: 0, r: .17 }; let lx = 0, ly = 0, lt = 0;
  const blow = e => { const t = performance.now(), dt = Math.max(8, t - lt) / 1000, x = e.clientX / S, y = e.clientY / S; if (t - lt < 120) { const cap = v => clamp(v, -5, 5), vx = cap((x - lx) / dt), vy = cap((y - ly) / dt), sp = Math.hypot(vx, vy); breath.vx += (vx * .85 - breath.vx) * .35; breath.vy += (vy * .75 - .25 * sp - breath.vy) * .35; breath.vz += (sp * 1.15 - breath.vz) * .35; breath.x = x; breath.y = y; breath.a = Math.min(1, breath.a + sp * .22); wake(); } lx = x; ly = y; lt = t; };
  addEventListener("pointermove", blow, { passive: true });

  let last = 0, acc = 0, raf = 0, slow = 0, cnt = 0, spent = 0;
  const view = () => [0, sy() / S, VW / S, VH / S];
  function frame(t) {
    raf = 0; if (D.hidden || freeze) return; const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; acc += dt; let k = 0; const t0 = performance.now();
    while (acc >= 1 / 61 && k < 2) { advance(1 / 60); acc -= 1 / 60; k++; } if (k === 2) acc = 0;
    const v = visible(); if (v !== shown) dispatchEvent(new CustomEvent("veilshown", { detail: v })); if (v) { tulle.draw(view()); shown = true; } else if (shown) { tulle.clear(); shown = false; }
    // step down gracefully on machines that cannot keep up
    if (dt > .026 && k) slow++; spent += performance.now() - t0; if (++cnt === 90) { if (slow > 55 && quality > .5) { quality *= .72; measure(); } else if (slow > 70 && cloth.substeps > 2) cloth.substeps = 2; slow = cnt = spent = 0; }
    awake -= dt; const inView = shown || cur && cur !== menu && since < 3; if (still && energy < .00004 && awake < 0 && since > 3) { asleep = true; return; } if (!inView && awake < 0) { asleep = true; return; } raf = requestAnimationFrame(frame);
  }
  let shown = false;
  function wake() { awake = Math.max(awake, 1); if (!raf && !freeze) { if (asleep) { last = performance.now(); acc = 1 / 60; } asleep = false; raf = requestAnimationFrame(frame); } }
  addEventListener("scroll", wake, { passive: true }); D.addEventListener("visibilitychange", () => { last = performance.now(); wake(); });
  let rz; const onSize = () => { const w = VW, h = VH; if (canvas.clientWidth === w && canvas.clientHeight === h) return; clearTimeout(rz); rz = setTimeout(async () => { const k = kind, old = S; measure(); if (hero && k !== kind) await setHome(); const q = S / old; hung = false; cur = null; if (Math.abs(q - 1) > .001 || k !== kind) hung = false; wake(); }, 80); };
  addEventListener("resize", onSize);
  measure(); advance(1 / 60); tulle.draw(view()); shown = true; R.classList.add("veil-live"); wake();

  const api = {
    menu(open) { override = open ? menu : null; if (!open) since = 0; wake(); }, get still() { return still; },
    setStill(v) { still = v; try { localStorage.setItem("veil-still", v ? "1" : "0"); } catch (e) { } wake(); },
    refresh() { wake(); }, cloth, tulle, 
    // test hook: advance n steps without the clock, then draw
    step(k = 1) { freeze = true; for (let i = 0; i < k; i++) advance(1 / 60); if (visible()) tulle.draw(view()); else tulle.clear(); return { type: cur && cur.type, since, prog, S }; }, run() { freeze = false; wake(); },
  };
  return api;
}
