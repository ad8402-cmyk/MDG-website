// gallery.js: "The Looks". A ring of arched portfolio panels that turns slowly, spins
// with a horizontal drag (inertia, then a snap to the nearest panel), and lights and
// enlarges whichever panel faces the viewer.
import { Group, Raycaster, Vector2, Fog, Color } from 'three';
import { createApp, attachPointer, BG, BLUSH, clamp, lerp, smooth, wrapPi } from './core.js';
import { studioEnvironment } from './env.js';
import { panelGeometry, panelMaterials, makePanel, Media, assignVideos, makeMotes, makeGlow, PANEL_W, PANEL_H } from './panels.js';

export async function mountGallery(el, { items = [], onSelect, onReady, autoRotate = true } = {}) {
  const app = createApp(el, { fov: 30, exposure: 1, transparent: true });
  const { renderer, scene, camera } = app;
  const N = Math.max(1, items.length);
  // Short lists are repeated round the ring so it always reads as a full circle. A repeat
  // sits on the far side, facing away, so the same picture is never seen twice at once.
  const M = N * Math.max(1, Math.ceil(14 / N));
  const STEP = (Math.PI * 2) / M;
  const R = (PANEL_W * 1.2) / (2 * Math.sin(STEP / 2));

  const env = studioEnvironment(renderer, [
    { pos: [0, 9, 6], size: [10, 5], color: 0xfff0e0, power: 5 },
    { pos: [-9, 3, 5], size: [1.2, 9], color: BLUSH, power: 9 },
    { pos: [9, 4, 3], size: [1.2, 9], color: 0xffe2bd, power: 7 }
  ]);
  scene.environment = env.texture; app.disposables.push(env);
  scene.fog = new Fog(new Color(BG), R + 3, R * 2 + 7.5);

  const geo = panelGeometry(), mats = panelMaterials();
  const maxAniso = renderer.capabilities.getMaxAnisotropy();
  const media = items.map(it => new Media(it, geo.faceAspect, maxAniso));
  app.disposables.push(() => media.forEach(m => m.dispose()));

  const ring = new Group(); scene.add(ring);
  const slots = [];
  for (let s = 0; s < M; s++) {
    const p = makePanel(geo, mats, media[s % N] || new Media({}, geo.faceAspect, 1));
    const a = s * STEP;
    p.angle = a; p.index = s % N; p.slot = s; p.lit = 0;
    p.face.userData.slot = p.body.userData.slot = s;
    ring.add(p.group); slots.push(p);
  }
  // Light: a blush pool on the floor under the front panel and a faint haze in the ring.
  const pool = makeGlow(BLUSH, 0.014, 2.2); pool.rotation.x = -Math.PI / 2; pool.scale.set(7, 5, 1); pool.position.set(0, 0.002, R + 0.4); scene.add(pool);
  const haze = makeGlow(BLUSH, 0.007, 1.6); haze.scale.set(R * 3.4, 4.2, 1); haze.position.set(0, 1.5, -R * 0.2); scene.add(haze);
  const motes = makeMotes(150, [R * 2.2, 3.2, 6, R], 11); scene.add(motes);

  // ---- turning: theta is the ring angle; slot s faces the camera when theta = -s * STEP
  let theta = 0, target = 0, omega = 0, stiff = 26, dragging = false, idle = 0, snapped = 0, progress = 0.5, progT = 0.5, pxPerRad = 300, hover = false;
  const slotOf = t => Math.round(-t / STEP);
  const indexOf = s => ((s % N) + N) % N;
  function commit(reason) {
    const i = indexOf(slotOf(target));
    if (i !== snapped || reason === 'click') { snapped = i; refreshVideos(); if (onSelect) onSelect(i, { index: i, reason, id: items[i] && items[i].id }); }
  }
  function goToSlot(s, k = 14) { target = -s * STEP; stiff = k; idle = 0; }
  function refreshVideos() {
    const s = slotOf(target), order = [0, 1, -1, 2, -2].map(d => media[indexOf(s + d)]).filter(Boolean);
    assignVideos(order.concat(media), app.isRunning());
  }
  app.hooks.onPause = () => media.forEach(m => m.video && m.video.pause());
  app.hooks.onResume = () => refreshVideos();

  const ray = new Raycaster(), ndc = new Vector2();
  const pick = p => {
    ndc.set(p.x, p.y); ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(slots.map(s => s.face).concat(slots.map(s => s.body)), false)[0];
    return hit ? slots[hit.object.userData.slot] : null;
  };
  app.disposables.push(attachPointer(app.canvas, {
    dragStart() { dragging = true; omega = 0; idle = 0; },
    drag(dx) { theta += dx / pxPerRad; idle = 0; },
    dragEnd(vx) {
      dragging = false; omega = clamp(vx / pxPerRad, -7, 7);
      target = -Math.round(-(theta + omega * 0.28) / STEP) * STEP; stiff = 26; commit('snap');
    },
    click(p) {
      const s = pick(p); idle = 0; if (!s) return;
      if (s.slot === (((slotOf(target) % M) + M) % M) && Math.abs(theta - target) < STEP * 0.3) commit('click');
      else { goToSlot(slotOf(target) + Math.round(wrapPi(s.angle + target) / STEP)); commit('snap'); }
    },
    hover(p) { const s = pick(p); hover = true; app.canvas.style.cursor = s ? 'pointer' : 'grab'; },
    leave() { hover = false; }
  }));

  app.hooks.layout = (w, h) => {
    const aspect = w / h, portrait = aspect < 0.9;
    camera.fov = portrait ? 34 : 28;
    const t = Math.tan((camera.fov * Math.PI) / 360) * 2;
    const frontH = PANEL_H * 1.1, frontW = PANEL_W * 1.1;
    const D = Math.max(frontH / (portrait ? 0.56 : 0.66) / t, frontW / 0.64 / (t * aspect));
    app.D = D;
    pxPerRad = (h / (t * D)) * R * 0.9;             // a drag moves the panels with the finger
    motes.material.uniforms.uScale.value = h * renderer.getPixelRatio() / t;
  };

  app.hooks.update = (dt, time) => {
    // spring to the snapped angle (critically damped), unless a finger is holding the ring
    if (!dragging) {
      const acc = -stiff * (theta - target) - 2 * Math.sqrt(stiff) * omega;
      omega += acc * dt; theta += omega * dt;
      idle += dt;
      if (autoRotate && !hover && idle > 5.5 && dt > 0) { goToSlot(slotOf(target) + 1, 3.2); commit('snap'); }
    }
    progress = lerp(progress, progT, 1 - Math.exp(-4 * dt));
    ring.rotation.y = theta;
    for (const p of slots) {
      const rel = wrapPi(p.angle + theta), front = smooth(1, 0, Math.abs(rel) / STEP), facing = Math.cos(rel);
      p.lit = front;
      const rr = R + front * 0.3, sc = 1 + front * 0.1;
      p.group.position.set(Math.sin(p.angle) * rr, 0, Math.cos(p.angle) * rr);
      p.group.rotation.y = p.angle;
      p.group.scale.setScalar(sc);
      const side = smooth(-0.1, 0.95, facing);
      p.u.uBright.value = lerp(lerp(0.12, 0.3, side), 1, front);
      p.u.uFog.value = (1 - side) * 0.45;
      p.trimMat.emissiveIntensity = lerp(0.06, 0.6, front);
      p.face.visible = facing > -0.2; if (p.mirror) p.mirror.visible = facing > 0.15;
      p.media.update(dt / Math.max(1, M / N));   // shared media: advance its dissolve once per frame in total
    }
    // camera: a gentle crane driven by setProgress (0.5 = neutral)
    const D = app.D || 6, e = (progress - 0.5);
    camera.position.set(Math.sin(time * 0.11) * 0.05, 1.16 - e * 0.5, R + D);
    camera.lookAt(0, 0.9 - e * 0.1, R * 0.94);
    motes.material.uniforms.uTime.value = time;
  };

  app.hooks.state = () => ({ theta, target, index: snapped, slots: M, videos: media.filter(m => m.video).length, playing: media.filter(m => m.video && !m.video.paused).length });

  await Promise.race([Promise.all(media.map(m => m.loadPoster())), new Promise(r => setTimeout(r, 6000))]);
  app.start(onReady);
  refreshVideos();

  return app.controller({
    setProgress(p) { progT = clamp(+p || 0); },
    // select(i) turns the ring the short way round to item i (also accepts an item id).
    select(i) {
      if (typeof i === 'string' && isNaN(+i)) i = items.findIndex(it => it.id === i);
      i = Math.round(+i); if (!(i >= 0 && i < N)) return;
      const cur = slotOf(target); let d = (((i - indexOf(cur)) % N) + N) % N; if (d > N / 2) d -= N;
      goToSlot(cur + d); commit('snap');
    }
  });
}
