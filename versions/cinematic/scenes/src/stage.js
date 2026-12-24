// stage.js: the home hero. Three to five tall arched panels stand in dark space at
// different depths, edge-lit in champagne, reflected softly in a dark floor, with powder
// motes drifting through blush light. A slim champagne arch stands in the foreground:
// setProgress() dollies the camera through it and up to the centre panel, so scrolling
// feels like walking onto a set. The camera also eases with the pointer.
import { Group, Mesh, Shape, ExtrudeGeometry, MeshStandardMaterial, Fog, Color } from 'three';
import { createApp, BG, BLUSH, CHAMPAGNE, clamp, lerp, damp, smooth, easeInOutSine } from './core.js';
import { studioEnvironment } from './env.js';
import { panelGeometry, panelMaterials, makePanel, Media, assignVideos, makeMotes, makeGlow, archShape, PANEL_H } from './panels.js';

// Where each panel stands: [x, z, turn (rad), scale, brightness]. Item 0 takes the centre,
// then inner left, inner right, outer left, outer right.
const LAYOUTS = {
  1: [[0, 0, 0, 1.36, 1]],
  2: [[-0.95, 0, 0.1, 1.25, 1], [0.95, 0, -0.1, 1.25, 1]],
  3: [[0, 0, 0, 1.36, 1], [-1.9, -1.25, 0.2, 1.16, 0.6], [1.9, -1.25, -0.2, 1.16, 0.6]],
  4: [[-0.92, 0, 0.1, 1.28, 1], [0.92, 0, -0.1, 1.28, 1], [-2.75, -1.5, 0.3, 1.1, 0.5], [2.75, -1.5, -0.3, 1.1, 0.5]],
  5: [[0, 0, 0, 1.36, 1], [-1.9, -1.25, 0.2, 1.16, 0.6], [1.9, -1.25, -0.2, 1.16, 0.6], [-3.55, -2.9, 0.36, 1.02, 0.36], [3.55, -2.9, -0.36, 1.02, 0.36]]
};

export async function mountStage(el, { items = [], onReady, portal = true } = {}) {
  const app = createApp(el, { fov: 30, exposure: 1 });
  const { renderer, scene, camera } = app;
  const list = items.slice(0, 5);
  const layout = LAYOUTS[Math.max(1, list.length)];

  const env = studioEnvironment(renderer, [
    { pos: [0, 10, 4], size: [9, 4], color: 0xfff0e0, power: 5 },
    { pos: [-9, 3, 4], size: [1, 9], color: BLUSH, power: 10 },
    { pos: [9, 4, 2], size: [1, 9], color: 0xffe2bd, power: 8 }
  ]);
  scene.environment = env.texture; app.disposables.push(env);
  scene.fog = new Fog(new Color(BG), 9, 19);

  const geo = panelGeometry(), mats = panelMaterials();
  const maxAniso = renderer.capabilities.getMaxAnisotropy();
  const media = list.map(it => new Media(it, geo.faceAspect, maxAniso));
  app.disposables.push(() => media.forEach(m => m.dispose()));

  const set = new Group(); scene.add(set);
  const panels = media.map((m, i) => {
    const p = makePanel(geo, mats, m), L = layout[i];
    p.L = L; p.group.rotation.y = L[2]; p.group.scale.setScalar(L[3]); p.bright = L[4];
    set.add(p.group); return p;
  });

  // The foreground arch: a slim bevelled champagne frame the camera passes through.
  const PW = 1, PH = 2.2, PT = 0.012;
  let arch = null;
  if (portal) {
    // an upside-down U: up the outside, over the crown, down, and back along the inside
    const ro = PW / 2, ri = ro - PT, top = PH - ro, s = new Shape();
    s.moveTo(-ro, 0); s.lineTo(-ro, top); s.absarc(0, top, ro, Math.PI, 0, true); s.lineTo(ro, 0);
    s.lineTo(ri, 0); s.lineTo(ri, top); s.absarc(0, top, ri, 0, Math.PI, false); s.lineTo(-ri, 0); s.lineTo(-ro, 0);
    const g = new ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelThickness: 0.003, bevelSize: 0.003, bevelSegments: 2, curveSegments: 56 });
    g.translate(0, 0, -0.006);
    arch = new Mesh(g, new MeshStandardMaterial({ color: CHAMPAGNE, metalness: 1, roughness: 0.26, emissive: new Color(CHAMPAGNE), emissiveIntensity: 0.3, fog: false }));
    scene.add(arch);
  }

  // Blush light: haze behind the set, a pool on the floor, and the motes that catch it.
  const haze = makeGlow(BLUSH, 0.016, 1.7); haze.scale.set(13, 6.5, 1); haze.position.set(0, 1.9, -4.6); scene.add(haze);
  const pool = makeGlow(BLUSH, 0.014, 2.0); pool.rotation.x = -Math.PI / 2; pool.scale.set(9, 8, 1); pool.position.set(0, 0.002, 0.8); scene.add(pool);
  // a halo of blush backlight behind the centre panel: the light the set is built round
  const halo = makeGlow(BLUSH, 0.045, 2.4); halo.scale.set(list.length % 2 ? 4.4 : 6.4, 5.6, 1); halo.position.set(0, 1.45, -0.7); scene.add(halo);
  const motes = makeMotes(240, [9, 3.6, 11, 2.5], 3); scene.add(motes);

  let progress = 0, progT = 0, px = 0, py = 0, ptx = 0, pty = 0, featured = -1, spread = 1, z0 = 9, z1 = 3.2, portalZ = 5;
  const onMove = e => {
    if (e.pointerType === 'touch') return;
    const r = el.getBoundingClientRect(); if (!r.width) return;
    ptx = clamp(((e.clientX - r.left) / r.width) * 2 - 1, -1, 1); pty = clamp(((e.clientY - r.top) / r.height) * 2 - 1, -1, 1);
  };
  window.addEventListener('pointermove', onMove, { passive: true });
  app.disposables.push(() => window.removeEventListener('pointermove', onMove));

  const refreshVideos = () => {
    const order = featured >= 0 ? [media[featured]].concat(media) : media;
    assignVideos(order, app.isRunning());
  };
  app.hooks.onPause = () => media.forEach(m => m.video && m.video.pause());
  app.hooks.onResume = refreshVideos;

  app.hooks.layout = (w, h) => {
    const aspect = w / h;
    // Narrow screens: widen the lens and pull the wings in so the set still reads.
    camera.fov = aspect < 0.75 ? 50 : aspect < 1.2 ? 38 : 30;
    spread = aspect < 0.75 ? 0.72 : aspect < 1.2 ? 0.86 : 1;
    const t = Math.tan((camera.fov * Math.PI) / 360) * 2;
    const hgt = PANEL_H * 1.36;
    z0 = Math.max(hgt / 0.6 / t, aspect < 0.75 ? 2.9 / (t * aspect) : 0);     // opening: the centre panel is about 60% of the frame height
    z1 = Math.min(z0 * 0.42, 1.25 / t);                                         // end: a close-up on the centre panel
    portalZ = z0 * 0.5;
    for (const p of panels) p.group.position.set(p.L[0] * spread, 0, p.L[1]);
    if (arch) {
      // Stood on the floor halfway to the set and sized so that, from the opening position,
      // it frames the centre panel with a little air round it.
      const k = (z0 - portalZ) / z0, top = 1.3 + (hgt * 1.13 - 1.3) * k;
      const pair = panels.length % 2 === 0 && panels.length > 1;                       // an even cast: frame the middle two
      const wid = (pair ? (panels[1].L[0] - panels[0].L[0]) * spread + 1.28 * 1.25 : 1.36 * 1.32) * k;
      arch.scale.set(wid / PW, top / PH, 1); arch.position.set(0, 0, portalZ);
    }
    motes.material.uniforms.uScale.value = h * renderer.getPixelRatio() / t;
  };

  app.hooks.update = (dt, time) => {
    progress = damp(progress, progT, 3.2, dt);
    px = damp(px, ptx, 2.2, dt); py = damp(py, pty, 2.2, dt);
    const e = easeInOutSine(progress);
    const z = lerp(z0, z1, e);
    const sway = Math.sin(time * 0.17) * 0.06;
    camera.position.set((px * 0.42 + sway) * (1 - e * 0.6), lerp(1.3, 1.5, e) - py * 0.14 * (1 - e * 0.6), z);
    camera.lookAt(px * 0.1, lerp(1.2, 1.5, e), 0);
    for (let i = 0; i < panels.length; i++) {
      const p = panels[i];
      let b = p.bright; if (featured >= 0) b = i === featured ? 1 : b * 0.6;
      b = lerp(b, i === 0 || panels.length % 2 === 0 && i < 2 ? 1 : b * 0.5, e * 0.6);
      p.u.uBright.value = damp(p.u.uBright.value, b, 4, dt || 1);
      p.u.uFog.value = clamp(-p.L[1] * 0.07);
      p.trimMat.emissiveIntensity = lerp(0.25, 0.8, smooth(0.45, 1, p.u.uBright.value));
      p.media.update(dt);
    }
    if (arch) arch.visible = z > portalZ + 0.12;
    haze.material.uniforms.uK.value = lerp(0.016, 0.009, e);
    motes.material.uniforms.uTime.value = time;
  };

  app.hooks.state = () => ({ progress, featured, camera: camera.position.toArray(), videos: media.filter(m => m.video).length, playing: media.filter(m => m.video && !m.video.paused).length });

  await Promise.race([Promise.all(media.map(m => m.loadPoster())), new Promise(r => setTimeout(r, 6000))]);
  app.start(onReady);
  refreshVideos();

  return app.controller({
    setProgress(p) { progT = clamp(+p || 0); },
    // select(i) puts the light on one panel (index or item id); select(-1) restores the set.
    select(i) {
      if (typeof i === 'string' && isNaN(+i)) i = list.findIndex(it => it.id === i);
      i = Math.round(+i); featured = i >= 0 && i < panels.length ? i : -1; refreshVideos();
    }
  });
}
