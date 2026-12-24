// kit.js: "The Kit". A studio-lit still life of four procedurally modelled, physically
// based makeup objects: a lipstick whose bullet twists up and down, a round powder compact
// with a mirror and a pressed pan, a soft tapered brush, and a small arched palette.
// Drag to orbit; click an object (or call select) to bring it forward and play its action.
import {
  Group, Mesh, Color, Vector2, Vector3, Quaternion, Raycaster, MeshBasicMaterial, ShadowMaterial, ShaderMaterial, CustomBlending, ZeroFactor, SrcAlphaFactor, MeshPhysicalMaterial, MeshStandardMaterial, DirectionalLight,
  CanvasTexture, RepeatWrapping, ClampToEdgeWrapping, SRGBColorSpace, PlaneGeometry, CircleGeometry, CylinderGeometry, ExtrudeGeometry, ShapeGeometry,
  Path, PCFShadowMap, DoubleSide
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { createApp, attachPointer, Anim, BLUSH, smooth, clamp, lerp, damp, rng, easeInOutCubic, easeInOutSine } from './core.js';
import { studioEnvironment } from './env.js';
import { lathe, bulletGeometry, fibreGeometry, fibreCoreGeometry, tint } from './geometry.js';
import { archShape } from './panels.js';
import { contactShadows } from './contact.js';

const NAMES = ['lipstick', 'compact', 'brush', 'palette'];
const DEFAULT_SHADE = 0xc4677a;

// ---------------------------------------------------------------- procedural textures
function canvasTexture(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; return t;
}
// fine pressed-powder grain
const grainTexture = () => canvasTexture(128, 128, (g, w, h) => {
  const r = rng(21), d = g.createImageData(w, h);
  for (let i = 0; i < w * h; i++) { const v = 118 + r() * 40 + (r() < 0.04 ? 40 : 0); d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; }
  g.putImageData(d, 0, 0);
});
// The canvas is transparent: there is no backdrop and no floor, only what the objects leave
// on the surface they stand on. This map is how much of the mirrored copies beneath them is
// kept (the look of polished black acrylic), strongest under the objects and gone well
// before the edge of the frame.
const KEEP = 0.2;
const keepTexture = () => {
  const t = canvasTexture(128, 128, (g, w) => {
    const d = g.createImageData(w, w);
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const r = Math.hypot(x - w / 2 + 0.5, y - w / 2 + 0.5) / (w / 2), f = 1 - smooth(0.25, 0.8, r), i = (y * w + x) * 4;
      d.data[i] = d.data[i + 1] = d.data[i + 2] = Math.round(255 * KEEP * f); d.data[i + 3] = 255;
    }
    g.putImageData(d, 0, 0);
  });
  t.wrapS = t.wrapT = ClampToEdgeWrapping; return t;
};

export async function mountKit(el, { onChange, onReady, shade = DEFAULT_SHADE } = {}) {
  const app = createApp(el, { fov: 26, exposure: 1.05, transparent: true });
  const { renderer, scene, camera } = app;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap; renderer.shadowMap.autoUpdate = false;

  // ---- light: softboxes for reflections, one warm key for the cast shadow
  const env = studioEnvironment(renderer, [
    { pos: [0, 8, -3.5], size: [7, 3.2], color: 0xfff8f0, power: 5 },        // overhead bank, set back: catches shoulders, not flat tops
    { pos: [-8, 1.5, 3], size: [3.6, 12], color: 0xfff1e4, power: 8 },         // key softbox, camera left (runs below the horizon so upright sides catch it)
    { pos: [8, 1, -2], size: [1.3, 12], color: BLUSH, power: 10 },            // blush rim strip, right
    { pos: [0, 4.4, -10], size: [13, 1.5], color: 0xfff0e2, power: 0.9 },    // long low kicker behind: the sweep across the lids
    { pos: [2, 1.2, 9], size: [5, 1.6], color: 0xfff0e0, power: 1.0 }        // faint front fill
  ], 0.02);
  scene.environment = env.texture; scene.environmentIntensity = 1; app.disposables.push(env);
  const key = new DirectionalLight(0xfff2e6, 1.7);
  key.position.set(-3.2, 5.2, 2.6); key.target.position.set(0.1, 0, 0.1);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.radius = 5; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.012;
  Object.assign(key.shadow.camera, { left: -2.6, right: 2.6, top: 2.4, bottom: -2.4, near: 1, far: 12 });
  scene.add(key, key.target);

  // ---- materials
  const grain = grainTexture(), keep = keepTexture();
  grain.repeat.set(3, 3);
  const M = {
    lacquer: new MeshPhysicalMaterial({ color: 0x0d0e12, roughness: 0.45, metalness: 0, specularIntensity: 0.35, clearcoat: 1, clearcoatRoughness: 0.1 }),
    metal: new MeshPhysicalMaterial({ color: 0xe0c59a, metalness: 1, roughness: 0.34, anisotropy: 0.7 }),
    polished: new MeshStandardMaterial({ color: 0xe6cda6, metalness: 1, roughness: 0.16 }),
    mirror: new MeshStandardMaterial({ color: 0xf3f1ee, metalness: 1, roughness: 0.025, envMapIntensity: 0.8 }),
    bullet: new MeshPhysicalMaterial({ color: shade, roughness: 0.46, metalness: 0, clearcoat: 0.25, clearcoatRoughness: 0.35, envMapIntensity: 0.75 }),
    powder: new MeshStandardMaterial({ color: 0xe8c4a8, roughness: 0.96, metalness: 0, bumpMap: grain, bumpScale: 0.6 }),
    pans: new MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.9, metalness: 0, bumpMap: grain, bumpScale: 0.6 }),
    blush: new MeshStandardMaterial({ color: shade, roughness: 0.94, metalness: 0, bumpMap: grain, bumpScale: 0.6 }),
    fibre: new MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.78, metalness: 0 })
  };
  const pickables = [];
  const mesh = (geo, mat, name, parent, shadow = true) => {
    const m = new Mesh(geo, mat); m.castShadow = shadow; m.receiveShadow = true; m.userData.kit = name; pickables.push(m); parent.add(m); return m;
  };

  // ---- the surface: nothing is drawn for it except shadows and reflections
  const plane = new PlaneGeometry(9, 9);
  // 1. mirrored copies of the objects are drawn beneath y = 0 (see below), then this sheet
  //    multiplies what is under it, colour and alpha alike, down to KEEP: a faint reflection
  //    over whatever the page shows through the canvas
  const veil = new Mesh(plane, new MeshBasicMaterial({
    alphaMap: keep, transparent: true, depthWrite: false, toneMapped: false, premultipliedAlpha: false,
    blending: CustomBlending, blendSrc: ZeroFactor, blendDst: SrcAlphaFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: SrcAlphaFactor
  }));
  veil.rotation.x = -Math.PI / 2; veil.position.set(0.3, -0.001, 0.2); veil.renderOrder = -1; scene.add(veil);
  // 2. the key light's cast shadow, and nothing else
  const floor = new Mesh(plane, new ShadowMaterial({ opacity: 0.42, depthWrite: false }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0.3, 0, 0.2); floor.receiveShadow = true; floor.renderOrder = 0; scene.add(floor);
  // 3. soft contact shadows where things touch down
  const contact = contactShadows(renderer, scene, { size: 5.2, height: 0.6, res: 256, center: [0.3, 0.1], opacity: 0.8 });
  app.disposables.push(contact, keep);
  // 4. a last full-frame pass that dissolves the outer few percent of the picture to nothing,
  //    so a long shadow or reflection can never end in a hard line at the canvas edge (the
  //    objects themselves are always framed inside this band)
  const edge = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: 'varying vec2 vUv; void main(){ vec2 d = min(vUv, 1.0 - vUv); gl_FragColor = vec4(0.0, 0.0, 0.0, smoothstep(0.004, 0.06, d.x) * smoothstep(0.004, 0.06, d.y)); }',
    transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
    blending: CustomBlending, blendSrc: ZeroFactor, blendDst: SrcAlphaFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: SrcAlphaFactor
  }));
  edge.frustumCulled = false; edge.renderOrder = 100; edge.raycast = () => {}; scene.add(edge);

  // ================================================================ LIPSTICK
  const lipstick = new Group(); scene.add(lipstick);
  const lipBase = new Group(); lipstick.add(lipBase);
  mesh(lathe([[0, 0], [0.1, 0, 0.014], [0.1, 0.36, 0.003], [0.09, 0.36]]), M.lacquer, 'lipstick', lipBase);
  mesh(lathe([[0.09, 0.357], [0.1035, 0.357, 0.004], [0.1035, 0.402, 0.004], [0.084, 0.402]], 48, 4), M.polished, 'lipstick', lipBase);
  mesh(lathe([[0.0855, 0.4], [0.0855, 0.66, 0.003], [0.0755, 0.66, 0.002], [0.0755, 0.42]], 48, 4), M.metal, 'lipstick', lipstick);
  const bullet = mesh(bulletGeometry(0.069, 0.36, 1.0), M.bullet, 'lipstick', lipstick);
  const BULLET_DOWN = 0.355, BULLET_TRAVEL = 0.235;
  // the cap, taken off and laid on its side
  const cap = new Group(); scene.add(cap);
  mesh(lathe([[0, 0.39], [0.092, 0.39, 0.004], [0.092, 0.03], [0.1028, 0.03], [0.1028, 0.42, 0.014], [0, 0.42]]), M.lacquer, 'lipstick', cap);
  mesh(lathe([[0.092, 0.03], [0.092, 0, 0.002], [0.1045, 0, 0.003], [0.1045, 0.03, 0.003], [0.1028, 0.03]], 48, 4), M.polished, 'lipstick', cap);

  // ================================================================ COMPACT
  const compact = new Group(); scene.add(compact);
  const CR = 0.39, CH = 0.07;
  mesh(lathe([[0, 0], [CR, 0, 0.042], [CR, CH, 0.003], [0.352, CH, 0.003], [0.352, 0.044], [0, 0.044]], 72, 6), M.lacquer, 'compact', compact);
  const hingeGeo = new CylinderGeometry(0.017, 0.017, 0.2, 20); hingeGeo.rotateZ(Math.PI / 2); hingeGeo.translate(0, CH, -CR - 0.008);
  mesh(mergeGeometries([
    lathe([[0.389, 0.057], [0.3935, 0.057, 0.002], [0.3935, CH, 0.002], [0.389, CH]], 72, 3),                                     // seam band
    lathe([[0, 0.0445], [0.343, 0.0445], [0.343, 0.068, 0.003], [0.324, 0.068, 0.003], [0.324, 0.052], [0, 0.052]], 72, 3),       // pan tin
    hingeGeo
  ]), M.polished, 'compact', compact);
  mesh(lathe([[0, 0.052], [0.322, 0.052], [0.322, 0.0605, 0.004], [0, 0.0645]], 72, 3), M.powder, 'compact', compact);
  const lid = new Group(); lid.position.set(0, CH, -CR - 0.008); compact.add(lid);
  const inLid = g => g.translate(0, -CH, CR + 0.008);
  const dome = r => 0.139 - 0.02 * (r / CR) * (r / CR);                    // the lid is very slightly domed so light rolls across it
  const lidPts = [[0, 0.083], [0.34, 0.083], [0.34, 0.0706], [CR, 0.0706, 0.003], [CR, 0.112, 0.03]];
  for (let i = 10; i >= 0; i--) { const r = 0.35 * (i / 10); lidPts.push([r, dome(r)]); }
  mesh(inLid(lathe(lidPts, 72, 6)), M.lacquer, 'compact', lid);
  const mirrorGeo = new CircleGeometry(0.337, 48); mirrorGeo.rotateX(Math.PI / 2); mirrorGeo.translate(0, 0.0822, 0);
  mesh(inLid(mirrorGeo), M.mirror, 'compact', lid, false);
  const ring = (r0, r1) => { const f = (r1 - r0) / 2; return lathe([[r0, dome(r0) - 0.001], [r0, dome(r0) + f * 0.8, f], [r1, dome(r1) + f * 0.8, f], [r1, dome(r1) - 0.001]], 72, 4); };   // half-round bead
  mesh(inLid(mergeGeometries([
    ring(0.252, 0.272),                                                               // champagne inlays on the lid
    lathe([[0.337, 0.083], [0.337, 0.0812], [0.343, 0.0812], [0.343, 0.083]], 72, 2)                     // mirror bezel
  ])), M.polished, 'compact', lid, false);

  // ================================================================ PALETTE (arched)
  const palette = new Group(); scene.add(palette);
  const PW = 0.8, PL = 1.35, PT = 0.07, PB = 0.008;
  const flat = (g, top) => { g.rotateX(Math.PI / 2); g.translate(0, top, 0); return g; };   // shape y -> +z, extrusion downwards from `top`
  const wells = [[0, 0.95, 0.262], [-0.19, 0.2, 0.14], [0.19, 0.2, 0.14], [-0.19, 0.5, 0.14], [0.19, 0.5, 0.14]];
  const plate = archShape(PW - PB * 2, PL - PB * 2, 0);
  for (const [x, y, r] of wells) { const h = new Path(); h.absarc(x, y - PB, r, 0, Math.PI * 2, true); plate.holes.push(h); }
  const ext = (shape, depth) => new ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelThickness: PB * 0.75, bevelSize: PB, bevelSegments: 3, curveSegments: 28 });
  const slabG = flat(ext(archShape(PW - PB * 2, PL - PB * 2, 0), 0.026), 0.038); slabG.translate(0, 0, PB);
  const plateG = flat(ext(plate, 0.018), PT - PB * 0.75); plateG.translate(0, 0, PB);
  mesh(mergeGeometries([slabG, plateG]), M.lacquer, 'palette', palette);
  const tins = [], eye = [], eyeCols = [0xe9cfb6, 0xc98f86, 0x94605a, 0x4a2e2c];
  let blushPan;
  wells.forEach(([x, z, r], i) => {
    const ro = r - 0.004, y0 = 0.04, t = lathe([[0, y0], [ro, y0], [ro, PT - 0.003, 0.002], [ro - 0.012, PT - 0.003, 0.002], [ro - 0.012, y0 + 0.008], [0, y0 + 0.008]], 40, 3);
    t.translate(x, 0, z); tins.push(t);
    const p = lathe([[0, y0 + 0.008], [ro - 0.013, y0 + 0.008], [ro - 0.013, PT - 0.012, 0.003], [0, PT - 0.009]], 40, 3); p.translate(x, 0, z);
    if (i === 0) blushPan = p; else eye.push(tint(p, eyeCols[i - 1]));
  });
  for (const sx of [-0.22, 0.22]) { const h = new CylinderGeometry(0.014, 0.014, 0.12, 16); h.rotateZ(Math.PI / 2); h.translate(sx, PT + 0.002, -0.004); tins.push(h); }
  mesh(mergeGeometries(tins), M.polished, 'palette', palette);
  mesh(mergeGeometries(eye), M.pans, 'palette', palette);
  mesh(blushPan, M.blush, 'palette', palette);
  const pLid = new Group(); pLid.position.set(0, PT + 0.002, -0.004); palette.add(pLid);
  const lidG = flat(ext(archShape(PW - PB * 2, PL - PB * 2, 0), 0.02), 0.02 + PB * 1.5 + 0.002); lidG.translate(0, 0, PB + 0.004);
  mesh(lidG, M.lacquer, 'palette', pLid);
  // a fine champagne line set into the lid, echoing the arch
  const line = archShape(PW, PL, 0.07); line.holes.push(archShape(PW, PL, 0.082, true));
  const lineG = new ExtrudeGeometry(line, { depth: 0.002, bevelEnabled: false, curveSegments: 28 });
  lineG.rotateX(Math.PI / 2); lineG.translate(0, 0.02 + PB * 1.5 + 0.002 + PB * 0.75 + 0.0022, PB + 0.004);
  mesh(lineG, M.metal, 'palette', pLid, false);
  const pMirror = new ShapeGeometry(archShape(PW, PL, 0.05), 36); pMirror.rotateX(Math.PI / 2); pMirror.translate(0, 0.0012, 0.004);
  mesh(pMirror, M.mirror, 'palette', pLid, false);

  // ================================================================ BRUSH
  const brush = new Group(); scene.add(brush);
  const spin = new Group(); brush.add(spin);
  const hp = [[0, 0], [0.012, 0.0015], [0.019, 0.007]];
  for (let i = 1; i <= 24; i++) { const t = i / 24; hp.push([lerp(0.022, 0.047, easeInOutSine(clamp(t / 0.78))) - 0.006 * clamp((t - 0.8) / 0.2), 0.012 + t * 1.0]); }
  mesh(lathe(hp, 40), M.lacquer, 'brush', spin);
  mesh(lathe([[0.039, 1.0], [0.0445, 1.0, 0.002], [0.0465, 1.022, 0.004], [0.0448, 1.036, 0.004], [0.0472, 1.05, 0.004], [0.0455, 1.064, 0.004], [0.0485, 1.08, 0.004],
    [0.059, 1.27, 0.003], [0.0545, 1.27], [0.0545, 1.22]], 48, 4), M.metal, 'brush', spin);
  const head = { r0: 0.054, rMax: 0.14, len: 0.56 };
  const core = mesh(fibreCoreGeometry(head), M.fibre, 'brush', spin); core.position.y = 1.255;
  const fibres = new Mesh(fibreGeometry({ count: 1500, ...head }), M.fibre); fibres.position.y = 1.26; fibres.receiveShadow = true; fibres.raycast = () => {}; spin.add(fibres);

  // ---- reflections: every object again, upside down beneath the floor, kept in step each frame
  const mirrorRoot = new Group(); mirrorRoot.scale.y = -1; scene.add(mirrorRoot);
  const pairs = [];
  for (const g of [lipstick, cap, compact, palette, brush]) {
    const c = g.clone(true), a = [], b = [];
    g.traverse(o => a.push(o)); c.traverse(o => b.push(o));
    a.forEach((o, i) => { b[i].castShadow = b[i].receiveShadow = false; if (o === fibres) b[i].visible = false; else pairs.push([o, b[i]]); });
    mirrorRoot.add(c);
  }

  // ---------------------------------------------------------------- staging
  const yAxis = new Vector3(0, 1, 0), tmpV = new Vector3();
  const qY = a => new Quaternion().setFromAxisAngle(yAxis, a);
  const aim = (x, y, z) => new Quaternion().setFromUnitVectors(yAxis, new Vector3(x, y, z).normalize());   // brush axis direction
  const tilt = Math.asin((0.135 - 0.02) / 1.47);
  const bdir = [0.75, -0.66];
  const objs = {
    lipstick: { group: lipstick, rest: [new Vector3(-1.12, 0, 0.12), qY(0.5)], fore: [new Vector3(0.1, 0, 1.0), qY(-0.9)], dur: 1.1 },
    compact: { group: compact, rest: [new Vector3(0.66, 0, -0.22), qY(-0.3)], fore: [new Vector3(0.1, 0, 1.0), qY(0.12)], dur: 1.0 },
    palette: { group: palette, rest: [new Vector3(-0.32, 0, -0.85), qY(0.14)], fore: [new Vector3(0.1, 0, 0.0), qY(0)], dur: 1.0 },
    brush: {
      group: brush, dur: 1.2,
      rest: [new Vector3(0.58, 0.021, 1.02), aim(bdir[0] * Math.cos(tilt), Math.sin(tilt), bdir[1] * Math.cos(tilt))],
      fore: [new Vector3(-0.4, 0.2, 1.3), aim(0.62, 0.74, -0.26)]
    }
  };
  for (const n of NAMES) { const o = objs[n]; o.name = n; o.f = new Anim(0); o.s = new Anim(0); o.open = false; }
  objs.palette.open = true; objs.palette.s.jump(1);
  cap.position.set(-0.98, 0.1045, 0.7); cap.rotation.set(0, 0.5, Math.PI / 2);

  let focused = null, dirty = 3, az = 0, azT = 0, elv = 0.36, elvT = 0.36, progress = 0.5, progT = 0.5, hoverName = null;
  const focusAmt = new Anim(0);
  const shadeNow = new Color(shade), shadeTo = new Color(shade), blushMix = new Color(0xf6c3b4);
  const emit = (object, open) => { if (onChange) onChange({ object, open: !!open }); };
  function setOpen(o, open) {
    o.open = open; o.s.set(open ? 1 : 0, o.dur);
    if (o.name === 'brush') return;
  }
  function focus(name) {
    if (focused === name) return;
    const prev = focused && objs[focused];
    if (prev) { prev.f.set(0, 1.1); if (prev.name === 'brush') setOpen(prev, false); }
    focused = name;
    if (name) objs[name].f.set(1, 1.1);
    focusAmt.set(name ? 1 : 0, 1.2);
  }
  function select(name) {
    if (name == null || name === 'none' || name === '') { focus(null); emit(null, false); return; }
    if (typeof name === 'string' && name.slice(0, 6) === 'shade:') {
      try { shadeTo.set(name.slice(6).trim()); } catch (e) { return; }
      if (!objs.lipstick.open) { setOpen(objs.lipstick, true); emit('lipstick', true); }
      return;
    }
    const o = objs[name]; if (!o) return;
    if (focused === name) setOpen(o, !o.open); else { focus(name); if (!o.open) setOpen(o, true); }
    emit(name, o.open);
  }

  const ray = new Raycaster(), ndc = new Vector2();
  const pick = p => { ndc.set(p.x, p.y); ray.setFromCamera(ndc, camera); const h = ray.intersectObjects(pickables, false)[0]; return h ? h.object.userData.kit : null; };
  app.disposables.push(attachPointer(app.canvas, {
    drag(dx, dy, e) { azT = clamp(azT - dx * 0.006, -1.15, 1.15); if (e.pointerType === 'mouse') elvT = clamp(elvT + dy * 0.003, 0.2, 0.7); },
    click(p) { const n = pick(p); if (n) select(n); else if (focused) select(null); },
    hover(p) { hoverName = pick(p); app.canvas.style.cursor = hoverName ? 'pointer' : 'grab'; }
  }));

  app.hooks.layout = (w, h) => { camera.fov = w / h < 0.8 ? 34 : 26; };

  // ---- framing: every frame the camera is fitted to the objects as they stand (lids open,
  // brush lifted, something brought forward), for the current canvas shape, with a margin.
  const MARGIN = 0.07;
  const boxes = [];
  for (const g of [lipstick, cap, compact, palette, brush]) g.traverse(o => {
    if (!o.isMesh) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, pts = [];
    for (let i = 0; i < 8; i++) pts.push(new Vector3(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z));
    boxes.push([o, pts]);
  });
  const dir = new Vector3(), right = new Vector3(), upv = new Vector3(), fit = new Vector3(), fitNow = new Vector3();
  let fitted = false;
  function frameCamera(a, el, dt) {
    dir.set(Math.sin(a) * Math.cos(el), Math.sin(el), Math.cos(a) * Math.cos(el));      // from the scene towards the camera
    right.crossVectors(yAxis, dir).normalize(); upv.crossVectors(dir, right);
    const tb = Math.tan((camera.fov * Math.PI) / 360) * (1 - MARGIN * 2), ta = tb * camera.aspect;
    let R = -1e9, L = -1e9, T = -1e9, B = -1e9;
    scene.updateMatrixWorld();
    for (const [o, pts] of boxes) for (const p of pts) {
      tmpV.copy(p).applyMatrix4(o.matrixWorld);
      const x = tmpV.dot(right), y = tmpV.dot(upv), z = tmpV.dot(dir);
      R = Math.max(R, x + z * ta); L = Math.max(L, -x + z * ta); T = Math.max(T, y + z * tb); B = Math.max(B, -y + z * tb);
    }
    fit.set((R - L) / 2, (T - B) / 2, Math.max((R + L) / (2 * ta), (T + B) / (2 * tb)));
    if (!fitted || !dt) { fitNow.copy(fit); fitted = true; } else fitNow.lerp(fit, 1 - Math.exp(-6 * dt));
    camera.position.set(0, 0, 0).addScaledVector(right, fitNow.x).addScaledVector(upv, fitNow.y).addScaledVector(dir, fitNow.z);
    tmpV.copy(camera.position).sub(dir); camera.up.copy(upv); camera.lookAt(tmpV);
  }

  app.hooks.update = (dt, time) => {
    let moving = false;
    for (const n of NAMES) {
      const o = objs[n]; if (o.f.busy || o.s.busy) moving = true;
      const f = o.f.update(dt), s = o.s.update(dt);
      o.group.position.lerpVectors(o.rest[0], o.fore[0], f);
      o.group.quaternion.slerpQuaternions(o.rest[1], o.fore[1], f);
      if (n === 'brush') { o.group.position.y += Math.sin(Math.PI * f) * 0.25 + f * 0.02 * Math.sin(time * 1.1); }
    }
    // actions
    const ls = objs.lipstick.s.value;
    bullet.position.y = BULLET_DOWN + BULLET_TRAVEL * ls; bullet.rotation.y = 0.6; lipBase.rotation.y = -ls * Math.PI * 1.5;
    lid.rotation.x = -objs.compact.s.value * 1.86;
    pLid.rotation.x = -objs.palette.s.value * 1.8;
    const bs = objs.brush.s.value;
    if (bs > 0.001) { spin.rotation.y += dt * 0.9 * bs; moving = true; }
    // shade
    if (!shadeNow.equals(shadeTo)) {
      shadeNow.lerp(shadeTo, 1 - Math.exp(-5 * dt));
      if (Math.abs(shadeNow.r - shadeTo.r) + Math.abs(shadeNow.g - shadeTo.g) + Math.abs(shadeNow.b - shadeTo.b) < 0.002) shadeNow.copy(shadeTo);
      M.bullet.color.copy(shadeNow); M.blush.color.copy(shadeNow).lerp(blushMix, 0.38);
    }
    for (const [o, c] of pairs) { c.position.copy(o.position); c.quaternion.copy(o.quaternion); }
    if (moving) dirty = 2;
    // camera: orbit eased towards the drag target, a slow breathing sway, a touch more height
    // when something is forward, then fitted to the objects
    progress = damp(progress, progT, 4, dt); az = damp(az, azT, 7, dt); elv = damp(elv, elvT, 7, dt);
    const fa = focusAmt.update(dt), e = progress - 0.5;
    frameCamera(az + Math.sin(time * 0.21) * 0.035 + e * 0.5, elv + (focused === 'palette' ? 0.14 : 0.05) * fa - e * 0.1, dt);
  };
  const hidden = [floor, veil, edge, contact.plane, fibres, mirrorRoot];
  app.hooks.render = () => {
    if (dirty > 0) { dirty--; contact.update(hidden); renderer.shadowMap.needsUpdate = true; }
    renderer.render(scene, camera);
  };

  app.hooks.state = () => {
    const o = { az, focused, shade: '#' + shadeNow.getHexString(), open: {}, screen: {} };
    for (const n of NAMES) {   // where each object is on screen (client px), for tests
      o.open[n] = objs[n].open;
      tmpV.copy(objs[n].group.position); if (n !== 'brush') tmpV.y += 0.15; else tmpV.add(new Vector3(0, 0.6, 0).applyQuaternion(objs[n].group.quaternion));
      tmpV.project(camera); const r = app.canvas.getBoundingClientRect();
      o.screen[n] = [r.left + (tmpV.x * 0.5 + 0.5) * r.width, r.top + (-tmpV.y * 0.5 + 0.5) * r.height];
    }
    return o;
  };

  M.blush.color.copy(shadeNow).lerp(blushMix, 0.38);
  app.start(onReady);
  return app.controller({
    setProgress(p) { progT = clamp(+p || 0); },
    select
  });
}
