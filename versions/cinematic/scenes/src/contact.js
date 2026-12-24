// contact.js: soft contact shadows. The objects are drawn from beneath the floor into a
// small texture as "how close is this to the ground", the result is blurred twice, and it
// is laid on the floor. This is what seats each object on the surface like a studio shot.
import {
  WebGLRenderTarget, OrthographicCamera, ShaderMaterial, Mesh, PlaneGeometry, MeshBasicMaterial, Scene, DoubleSide, Color
} from 'three';

const BLUR = /* glsl */`
uniform sampler2D tMap; uniform vec2 uDir; varying vec2 vUv;
void main(){
  vec4 s = texture2D(tMap, vUv) * 0.227;
  s += (texture2D(tMap, vUv + uDir * 1.385) + texture2D(tMap, vUv - uDir * 1.385)) * 0.316;
  s += (texture2D(tMap, vUv + uDir * 3.231) + texture2D(tMap, vUv - uDir * 3.231)) * 0.0703;
  gl_FragColor = s;
}`;

export function contactShadows(renderer, scene, { size = 5, height = 0.75, res = 512, center = [0, 0], darkness = 2.2, opacity = 0.9 } = {}) {
  const a = new WebGLRenderTarget(res, res), b = new WebGLRenderTarget(res, res, { depthBuffer: false });
  a.texture.generateMipmaps = b.texture.generateMipmaps = false;
  const cam = new OrthographicCamera(-size / 2, size / 2, size / 2, -size / 2, 0, height);
  cam.position.set(center[0], 0, center[1]); cam.rotation.x = Math.PI / 2; cam.updateMatrixWorld();
  // darker the nearer a surface is to the floor
  const depthMat = new ShaderMaterial({
    uniforms: { uDark: { value: darkness } },
    vertexShader: 'varying float vD; void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); vD = gl_Position.z * 0.5 + 0.5; }',
    fragmentShader: 'uniform float uDark; varying float vD; void main(){ float k = clamp(1.0 - vD, 0.0, 1.0); gl_FragColor = vec4(0.0, 0.0, 0.0, clamp(k * k * uDark, 0.0, 1.0)); }',
    side: DoubleSide
  });
  const quad = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({
    uniforms: { tMap: { value: null }, uDir: { value: { x: 0, y: 0 } } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: BLUR, depthTest: false, depthWrite: false
  }));
  quad.frustumCulled = false;
  const quadScene = new Scene(); quadScene.add(quad);
  const plane = new Mesh(new PlaneGeometry(size, size), new MeshBasicMaterial({ map: a.texture, transparent: true, depthWrite: false, opacity, toneMapped: false, side: DoubleSide, color: 0x000000 }));
  plane.rotation.x = Math.PI / 2; plane.position.set(center[0], 0.004, center[1]); plane.renderOrder = 1;
  scene.add(plane);
  const clear = new Color();
  const pass = (src, dst, x, y) => { quad.material.uniforms.tMap.value = src.texture; quad.material.uniforms.uDir.value = { x, y }; renderer.setRenderTarget(dst); renderer.render(quadScene, cam); };
  return {
    plane,
    // hide: objects that must not appear in the shadow (floor, glows, the shadow itself)
    update(hide) {
      const vis = hide.map(o => o.visible); hide.forEach(o => { o.visible = false; });
      const bg = scene.background, om = scene.overrideMaterial, alpha = renderer.getClearAlpha(), sm = renderer.shadowMap.enabled;
      renderer.getClearColor(clear);
      scene.background = null; scene.overrideMaterial = depthMat; renderer.setClearColor(0x000000, 0); renderer.shadowMap.enabled = false;
      renderer.setRenderTarget(a); renderer.clear(); renderer.render(scene, cam);
      scene.overrideMaterial = om;
      const px = 1 / res;
      pass(a, b, px * 2.2, 0); pass(b, a, 0, px * 2.2);     // wide blur
      pass(a, b, px * 0.9, 0); pass(b, a, 0, px * 0.9);     // then a tighter one to smooth it
      renderer.setRenderTarget(null); renderer.setClearColor(clear, alpha); scene.background = bg; renderer.shadowMap.enabled = sm;
      hide.forEach((o, i) => { o.visible = vis[i]; });
    },
    dispose() { a.dispose(); b.dispose(); depthMat.dispose(); quad.geometry.dispose(); quad.material.dispose(); }
  };
}
