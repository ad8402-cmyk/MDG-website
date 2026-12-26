// kit.js: "The Kit". A studio-lit still life of four physically based makeup objects, modelled
// in Blender: a lipstick whose bullet twists up and down, a round powder compact
// with a mirror and a pressed pan, a soft tapered brush, and a small arched palette.
// Drag to orbit; click an object (or call select) to bring it forward and play its action.
import {
  Group, Mesh, Color, Vector2, Vector3, Quaternion, Raycaster, MeshBasicMaterial, ShadowMaterial, ShaderMaterial, CustomBlending, ZeroFactor, SrcAlphaFactor, MeshPhysicalMaterial, MeshStandardMaterial, DirectionalLight,
  CanvasTexture, TextureLoader, EqualStencilFunc, AlwaysStencilFunc, ReplaceStencilOp, AlwaysDepth, ClampToEdgeWrapping, RepeatWrapping, SRGBColorSpace, EquirectangularReflectionMapping, PlaneGeometry, PCFShadowMap, DoubleSide
} from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { createApp, attachPointer, Anim, BLUSH, smooth, clamp, damp } from './core.js';
import { studioEnvironment } from './env.js';
import { contactShadows } from './contact.js';

const NAMES = ['lipstick', 'compact', 'brush', 'palette'];
const DEFAULT_SHADE = 0xc4677a;

// ---------------------------------------------------------------- textures and models
function canvasTexture(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; return t;
}
// The objects are modelled in Blender (see ../blender/): kit.glb holds one mesh per part, named
// <group>__<material>, each centred on its pivot. ao.webp is their baked ambient occlusion,
// relief.webp the embossing of the pressed powders and the compact's engraved lid, and
// mirror.webp the softly lit dressing room the two mirrors look out on.
const asset = f => new URL('kit/' + f, import.meta.url).href;
async function loadKit(renderer) {
  const tl = new TextureLoader(), max = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const [gltf, ao, relief, room] = await Promise.all([
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(asset('kit.glb')),
    ...['ao.webp', 'relief.webp', 'mirror.webp'].map(f => tl.loadAsync(asset(f)))
  ]);
  ao.flipY = relief.flipY = false; ao.channel = 1; relief.anisotropy = max; ao.anisotropy = 4;
  room.mapping = EquirectangularReflectionMapping; room.colorSpace = SRGBColorSpace;
  const parts = {};
  gltf.scene.traverse(o => { if (o.isMesh) parts[o.name || o.parent.name] = o; });
  return { parts, ao, relief, room };
}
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
  const app = createApp(el, { fov: 26, exposure: 1.05, transparent: true, stencil: true });
  const { renderer, scene, camera } = app;
  let kit;
  try { kit = await loadKit(renderer); } catch (e) { app.controller({}).destroy(); throw e; }
  app.disposables.push(kit.ao, kit.relief, kit.room);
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
  const keep = keepTexture(), { ao, relief, room } = kit;
  const emboss = s => ({ normalMap: relief, normalScale: new Vector2(s, -s) });       // -y: the texture is stored glTF way up
  const lacquer = { color: 0x0c0d11, roughness: 0.42, metalness: 0, specularIntensity: 0.4, clearcoat: 1, clearcoatRoughness: 0.07, aoMap: ao };
  const M = {
    lacquer: new MeshPhysicalMaterial(lacquer),
    engraved: new MeshPhysicalMaterial({ ...lacquer, ...emboss(0.7), clearcoatNormalMap: relief, clearcoatNormalScale: new Vector2(0.4, -0.4) }),
    metal: new MeshPhysicalMaterial({ color: 0xe2c398, metalness: 1, roughness: 0.3, anisotropy: 0.6, aoMap: ao }),
    polished: new MeshStandardMaterial({ color: 0xe8cba0, metalness: 1, roughness: 0.17, aoMap: ao }),
    mirror: new MeshBasicMaterial({ color: new Color(2.1, 2.7, 3.1), envMap: room }),        // lifted and cooled, so silvered glass doesn't read as brown
    tube: new MeshPhysicalMaterial({ color: 0xecd0a4, metalness: 1, roughness: 0.32, envMapIntensity: 1.9, aoMap: ao }),   // upright, so it faces less light than the ferrule
    bullet: new MeshPhysicalMaterial({ color: shade, roughness: 0.44, metalness: 0, clearcoat: 0.3, clearcoatRoughness: 0.3, envMapIntensity: 0.65, aoMap: ao }),
    powder: new MeshStandardMaterial({ color: 0xe6bf9f, roughness: 0.94, metalness: 0, aoMap: ao, ...emboss(1) }),
    pans: new MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.82, metalness: 0, aoMap: ao, ...emboss(0.9) }),
    blush: new MeshStandardMaterial({ color: shade, roughness: 0.9, metalness: 0, aoMap: ao, ...emboss(1) }),
    fibre: new MeshStandardMaterial({ color: 0xffffff, vertexColors: true, roughness: 0.72, metalness: 0, side: DoubleSide })
  };
  // Fibres are lit as one soft volume: the shading normal leans outwards, so a back-facing
  // ribbon must not flip it.
  M.fibre.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\n normal *= faceDirection;\n#endif'); };
  const pickables = [];
  // hang a Blender part on a scene group; its own small offset and scale (from the packed
  // vertex format) stay on the mesh
  const part = (key, name, parent, shadow = true) => {
    const m = kit.parts[key]; m.material.dispose(); m.material = M[key.split('__')[1]];
    m.castShadow = shadow; m.receiveShadow = true; m.userData.kit = name; pickables.push(m); parent.add(m); return m;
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

  // ---- the objects
  const group = parent => { const g = new Group(); parent.add(g); return g; };
  const lipstick = group(scene), lipBase = group(lipstick), bullet = group(lipstick), cap = group(scene);
  part('lipBase__lacquer', 'lipstick', lipBase); part('lipBase__polished', 'lipstick', lipBase);
  part('lip__metal', 'lipstick', lipstick).material = M.tube; part('lipBullet__bullet', 'lipstick', bullet);
  part('cap__lacquer', 'lipstick', cap); part('cap__polished', 'lipstick', cap);
  const BULLET_DOWN = 0.355, BULLET_TRAVEL = 0.235;

  const compact = group(scene), lid = group(compact);
  lid.position.set(0, 0.07, -0.398);                                                        // on its hinge
  for (const m of ['lacquer', 'polished', 'powder']) part('compact__' + m, 'compact', compact);
  for (const m of ['lacquer', 'engraved', 'polished', 'mirror']) part('compactLid__' + m, 'compact', lid, m === 'lacquer');

  const palette = group(scene), pLid = group(palette);
  pLid.position.set(0, 0.074, -0.004);
  for (const m of ['lacquer', 'polished', 'pans', 'blush']) part('palette__' + m, 'palette', palette);
  for (const m of ['lacquer', 'metal', 'mirror']) part('paletteLid__' + m, 'palette', pLid, m === 'lacquer');

  const brush = group(scene), spin = group(brush);
  for (const m of ['lacquer', 'metal', 'fibre']) part('brush__' + m, 'brush', spin);
  const fibres = part('brushHair__fibre', 'brush', spin, false); fibres.raycast = () => {};

  // ---- reflections: every object again, upside down beneath the floor, kept in step each frame
  const mirrorRoot = new Group(); mirrorRoot.scale.y = -1; scene.add(mirrorRoot);
  const pairs = [], UNSEEN = [M.powder, M.pans, M.blush, M.engraved, M.mirror];        // upward faces the floor never sees
  for (const g of [lipstick, cap, compact, palette, brush]) {
    const c = g.clone(true), a = [], b = [];
    g.traverse(o => a.push(o)); c.traverse(o => b.push(o));
    a.forEach((o, i) => { b[i].castShadow = b[i].receiveShadow = false; if (o === fibres || UNSEEN.includes(o.material)) b[i].visible = false; else pairs.push([o, b[i]]); });
    mirrorRoot.add(c);
  }

  // ---- looking-glasses: each mirror shows the makeup in front of it. The glass marks its own
  // pixels in the stencil buffer, clears the depth there, and copies of the objects, reflected
  // through the plane of the glass, are drawn inside the mark; then the depth is put back.
  const glasses = [];
  function lookingGlass(glass, ref, groups) {
    const mark = { stencilWrite: true, stencilRef: ref, stencilFunc: EqualStencilFunc };
    glass.material = M.mirror.clone(); Object.assign(glass.material, mark, { stencilFunc: AlwaysStencilFunc, stencilZPass: ReplaceStencilOp }); glass.renderOrder = 10 * ref;
    const depth = far => new ShaderMaterial({
      vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'void main(){ gl_FragColor = vec4(0.0); gl_FragDepth = ' + (far ? '1.0' : 'gl_FragCoord.z') + '; }',
      colorWrite: false, depthFunc: AlwaysDepth, ...mark });
    for (const far of [true, false]) {
      const m = new Mesh(glass.geometry, depth(far)); m.position.copy(glass.position); m.quaternion.copy(glass.quaternion); m.scale.copy(glass.scale);
      m.renderOrder = 10 * ref + (far ? 1 : 3); m.raycast = () => {}; glass.parent.add(m);
    }
    const root = new Group(), mats = new Map(), links = []; root.matrixAutoUpdate = false; scene.add(root);
    for (const g of groups) g.traverse(o => {
      if (!o.isMesh || o.material.isShaderMaterial || o.parent === glass.parent || o.material.envMap === room) return;
      if (!mats.has(o.material)) { const m = o.material.clone(); m.onBeforeCompile = o.material.onBeforeCompile; Object.assign(m, mark); mats.set(o.material, m); }
      const c = new Mesh(o.geometry, mats.get(o.material)); c.matrixAutoUpdate = false; c.renderOrder = 10 * ref + 2; c.raycast = () => {}; c.receiveShadow = true; root.add(c); links.push([o, c]);
    });
    glasses.push({ glass, root, links, mats });
  }
  lookingGlass(kit.parts.paletteLid__mirror, 1, [palette, lipstick, cap, brush]);
  lookingGlass(kit.parts.compactLid__mirror, 2, [compact, brush]);
  const gp = new Vector3(), gn = new Vector3(), toEye = new Vector3();
  function updateGlasses() {
    for (const { glass, root, links, mats } of glasses) {
      const e = glass.parent.matrixWorld.elements;                      // the glass faces down its lid's -y
      gn.set(-e[4], -e[5], -e[6]).normalize(); gp.setFromMatrixPosition(glass.matrixWorld);
      root.visible = toEye.copy(camera.position).sub(gp).dot(gn) > 0; if (!root.visible) continue;
      const { x, y, z } = gn, d = -2 * gp.dot(gn);
      root.matrix.set(1 - 2 * x * x, -2 * x * y, -2 * x * z, -d * x, -2 * x * y, 1 - 2 * y * y, -2 * y * z, -d * y, -2 * x * z, -2 * y * z, 1 - 2 * z * z, -d * z, 0, 0, 0, 1);
      for (const [o, c] of links) c.matrix.copy(o.matrixWorld);
      for (const [from, to] of mats) if (from.color) to.color.copy(from.color);
    }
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
  const hidden = [floor, veil, edge, contact.plane, fibres, mirrorRoot, ...glasses.map(g => g.root)];
  app.hooks.render = () => {
    if (dirty > 0) { dirty--; contact.update(hidden); renderer.shadowMap.needsUpdate = true; }
    camera.updateMatrixWorld(); updateGlasses();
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
    // everything Blender needs to render the same picture (see ../blender/render_stills.py)
    o.pose = { fov: camera.fov, aspect: camera.aspect, camera: camera.matrixWorld.toArray(), groups: {} };
    for (const [n, g] of Object.entries({ lip: lipstick, lipBase, lipBullet: bullet, cap, compact, compactLid: lid, palette, paletteLid: pLid, brush: spin, brushHair: spin })) o.pose.groups[n] = g.matrixWorld.toArray();
    return o;
  };

  M.blush.color.copy(shadeNow).lerp(blushMix, 0.38);
  app.start(onReady);
  return app.controller({
    setProgress(p) { progT = clamp(+p || 0); },
    select
  });
}
