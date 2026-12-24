// panels.js: the arched picture panel shared by the Stage and the Looks ring.
// A panel is a bevelled charcoal-lacquer slab in MDG's arch shape (a rectangle with a
// semicircular top), a thin champagne inlay that works as an edge light, and a picture
// face. The face has its own small shader: it cover-fits the photo or video to the arch
// around a focal point (so faces are never stretched), cross-dissolves poster to video,
// and writes sRGB straight out without tone mapping so skin tones stay natural.
import {
  Shape, Path, ExtrudeGeometry, ShapeGeometry, Mesh, Group, ShaderMaterial, MeshPhysicalMaterial, MeshStandardMaterial,
  Texture, DataTexture, VideoTexture, SRGBColorSpace, LinearFilter, LinearMipmapLinearFilter, Vector4, Vector3, Color,
  BufferGeometry, BufferAttribute, Points, CustomBlending, OneFactor, ZeroFactor, PlaneGeometry, DoubleSide, FrontSide
} from 'three';
import { BG, BLUSH, CHAMPAGNE, clamp, damp, rng } from './core.js';

export const PANEL_W = 1, PANEL_H = 1.7;
const DEPTH = 0.07, BEVEL = 0.014, INSET_TRIM = 0.027, INSET_FACE = 0.038;

// Arch outline: base on y = 0, straight sides, semicircular head. `inset` shrinks it evenly.
export function archShape(w = PANEL_W, h = PANEL_H, inset = 0, hole = false) {
  const r = w / 2 - inset, top = h - w / 2;
  const s = hole ? new Path() : new Shape();
  s.moveTo(-r, inset); s.lineTo(r, inset); s.lineTo(r, top);
  s.absarc(0, top, r, 0, Math.PI, false);
  s.lineTo(-r, inset);
  return s;
}

// Geometry shared by every panel of a scene.
export function panelGeometry() {
  const body = new ExtrudeGeometry(archShape(PANEL_W - BEVEL * 2, PANEL_H - BEVEL * 2, 0), {
    depth: DEPTH, bevelEnabled: true, bevelThickness: BEVEL, bevelSize: BEVEL, bevelSegments: 4, curveSegments: 40
  });
  body.translate(0, BEVEL, -DEPTH - BEVEL);          // front bevel ends at z = 0
  const ring = archShape(PANEL_W, PANEL_H, INSET_TRIM);
  ring.holes.push(archShape(PANEL_W, PANEL_H, INSET_FACE - 0.003, true));
  const trim = new ExtrudeGeometry(ring, { depth: 0.006, bevelEnabled: false, curveSegments: 40 });
  trim.translate(0, 0, -0.001);
  const face = new ShapeGeometry(archShape(PANEL_W, PANEL_H, INSET_FACE), 40);
  // uv 0..1 across the face's bounding box (v = 0 at the base, 1 at the crown)
  const p = face.attributes.position, uv = face.attributes.uv, fw = PANEL_W - INSET_FACE * 2, fh = PANEL_H - INSET_FACE * 2;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + fw / 2) / fw, (p.getY(i) - INSET_FACE) / fh);
  face.translate(0, 0, 0.003);
  return { body, trim, face, faceAspect: fw / fh };
}

export function panelMaterials() {
  const lacquer = new MeshPhysicalMaterial({ color: 0x0d0e11, roughness: 0.42, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.14, envMapIntensity: 1 });
  return { lacquer };
}
export const trimMaterial = () => new MeshStandardMaterial({ color: CHAMPAGNE, metalness: 1, roughness: 0.3, emissive: new Color(0xd8ae78), emissiveIntensity: 0.25 });

// ---------------------------------------------------------------- picture shader
const VERT = /* glsl */`
varying vec2 vUv; varying vec3 vN; varying vec3 vV;
void main() {
  vUv = uv;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vN = normalize(mat3(modelMatrix) * normal);
  vV = cameraPosition - wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
const FRAG = /* glsl */`
uniform sampler2D uPoster; uniform sampler2D uVideo;
uniform vec4 uCoverP; uniform vec4 uCoverV;     // xy scale, zw offset: cover-fit crop
uniform float uMix;                              // 0 poster .. 1 video
uniform float uBright;                           // 1 = the photo exactly as shot
uniform float uFog;                              // 0..1 dissolve into the charcoal
uniform float uReflect;                          // 1 on the floor-reflection copy
uniform vec3 uBg; uniform vec3 uSheenCol;
varying vec2 vUv; varying vec3 vN; varying vec3 vV;
vec3 pic(vec2 uv) {
  vec3 c = texture2D(uPoster, uv * uCoverP.xy + uCoverP.zw).rgb;
  // three.js leaves video frames sRGB-encoded for the shader to decode (photos are decoded by the GPU)
  if (uMix > 0.003) c = mix(c, sRGBTransferEOTF(texture2D(uVideo, uv * uCoverV.xy + uCoverV.zw)).rgb, uMix);
  return c;
}
void main() {
  vec3 c; float a = 1.0;
  if (uReflect > 0.5) {
    // soft, short reflection: blur widens and light falls away with distance from the floor
    float d = vUv.y, b = 0.012 + d * 0.07;
    c = pic(vUv) * 0.28 + (pic(vUv + vec2(b, 0.0)) + pic(vUv - vec2(b, 0.0)) + pic(vUv + vec2(0.0, b * 0.6)) + pic(vUv - vec2(0.0, b * 0.6))) * 0.18;
    a = 0.34 * pow(1.0 - smoothstep(0.0, 0.42, d), 1.6) * uBright * (1.0 - uFog);
  } else {
    c = pic(vUv) * uBright;
    // a whisper of studio light gliding over the print as it turns (kept tiny for skin tones)
    vec3 n = normalize(vN), v = normalize(vV);
    float g = pow(clamp(dot(reflect(-v, n), normalize(vec3(-0.45, 0.55, 0.7))), 0.0, 1.0), 6.0);
    c += uSheenCol * g * 0.05 * uBright;
    c = mix(c, uBg, uFog);
  }
  gl_FragColor = vec4(c, a);
  #include <colorspace_fragment>
}`;

let blank;
function blankTexture() {
  if (!blank) { blank = new DataTexture(new Uint8Array([26, 28, 33, 255]), 1, 1); blank.colorSpace = SRGBColorSpace; blank.needsUpdate = true; }
  return blank;
}

// Crop rectangle that makes a texture of aspect `ta` cover a face of aspect `fa`, holding
// the focal point (fx from the left, fy from the top; default: upper third) in view.
export function coverRect(out, ta, fa, fx = 0.5, fy = 0.34) {
  if (ta > fa) { const s = fa / ta; out.set(s, 1, (1 - s) * fx, 0); }
  else { const s = ta / fa; out.set(1, s, 0, (1 - s) * (1 - fy)); }
  return out;
}

// One item's pictures: the poster texture, and a video texture while it is allowed one.
export class Media {
  constructor(item, faceAspect, maxAniso) {
    this.item = item; this.faceAspect = faceAspect; this.video = null; this.videoTex = null; this.want = false; this.mix = 0; this.live = false;
    this.uniforms = {
      uPoster: { value: blankTexture() }, uVideo: { value: blankTexture() },
      uCoverP: { value: new Vector4(1, 1, 0, 0) }, uCoverV: { value: new Vector4(1, 1, 0, 0) }, uMix: { value: 0 }
    };
    this.maxAniso = maxAniso; this.poster = null; this.dead = false;
  }
  get focus() { const f = this.item.focus; return Array.isArray(f) ? f : [0.5, 0.34]; }
  loadPoster() {
    return new Promise(resolve => {
      if (!this.item.poster) return resolve();
      const img = new Image();
      img.decoding = 'async';
      img.onload = () => {
        if (this.dead) return resolve();
        const t = new Texture(img);
        t.colorSpace = SRGBColorSpace; t.generateMipmaps = true; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter;
        t.anisotropy = Math.min(8, this.maxAniso); t.needsUpdate = true;
        this.poster = t; this.uniforms.uPoster.value = t;
        coverRect(this.uniforms.uCoverP.value, img.naturalWidth / img.naturalHeight, this.faceAspect, this.focus[0], this.focus[1]);
        resolve();
      };
      img.onerror = () => resolve();
      img.src = this.item.poster;
    });
  }
  // Allow or withdraw this item's video. Withdrawn videos stop decoding at once and the
  // element is released after the dissolve back to the poster.
  setWant(on, playing) {
    this.want = on && !!this.item.video;
    if (this.want && !this.video) {
      const v = this.video = document.createElement('video');
      v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true; v.preload = 'auto';
      v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.disablePictureInPicture = true;
      const ok = () => {
        if (this.video !== v || this.videoTex || !v.videoWidth) return;
        const t = this.videoTex = new VideoTexture(v);
        t.colorSpace = SRGBColorSpace; t.generateMipmaps = false; t.minFilter = LinearFilter; t.magFilter = LinearFilter;
        this.uniforms.uVideo.value = t;
        coverRect(this.uniforms.uCoverV.value, v.videoWidth / v.videoHeight, this.faceAspect, this.focus[0], this.focus[1]);
        this.live = true;
      };
      v.addEventListener('timeupdate', ok);   // a frame has really been shown
      v.addEventListener('error', () => { if (this.video === v) this.release(); });
      v.src = this.item.video;
    }
    if (this.video) { if (this.want && playing) { const p = this.video.play(); if (p && p.catch) p.catch(() => {}); } else this.video.pause(); }
  }
  release() {
    const v = this.video; this.video = null; this.live = false; this.mix = 0; this.uniforms.uMix.value = 0;
    if (this.videoTex) { this.videoTex.dispose(); this.videoTex = null; this.uniforms.uVideo.value = blankTexture(); }
    if (v) { v.pause(); v.removeAttribute('src'); try { v.load(); } catch (e) { /* fine */ } }
  }
  update(dt) {
    const target = this.want && this.live ? 1 : 0;
    if (this.mix !== target) {
      this.mix = clamp(this.mix + (target > this.mix ? dt / 0.9 : -dt / 0.4));
      this.uniforms.uMix.value = this.mix * this.mix * (3 - 2 * this.mix);
      if (this.mix === 0 && !this.want && this.video) this.release();
    } else if (!this.want && this.video && !this.live) this.release();
  }
  dispose() { this.dead = true; this.release(); if (this.poster) { this.poster.dispose(); this.poster = null; } }
}

// At most `max` videos decode at any time: the first `max` media in priority order.
export function assignVideos(mediaByPriority, playing, max = 3) {
  const seen = new Set(); let n = 0;
  for (const m of mediaByPriority) {
    if (seen.has(m)) continue; seen.add(m);
    const on = n < max && !!m.item.video; if (on) n++;
    m.setWant(on, playing);
  }
}

// Build one panel: { group, face, body, trim, mirror, u } where `u` holds its uniforms.
export function makePanel(geo, mats, media, { reflection = true } = {}) {
  const group = new Group();
  const u = {
    ...media.uniforms,
    uBright: { value: 1 }, uFog: { value: 0 }, uReflect: { value: 0 },
    uBg: { value: new Color(BG) }, uSheenCol: { value: new Color(0xfff1dc) }
  };
  const faceMat = new ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: FRAG, toneMapped: false, side: FrontSide });
  const face = new Mesh(geo.face, faceMat);
  const body = new Mesh(geo.body, mats.lacquer);
  const trimMat = trimMaterial();
  const trim = new Mesh(geo.trim, trimMat);
  group.add(body, trim, face);
  let mirror = null;
  if (reflection) {
    // The floor reflection is the face drawn again upside down, blurred and fading out.
    const ru = { ...u, uReflect: { value: 1 } };
    mirror = new Mesh(geo.face, new ShaderMaterial({ uniforms: ru, vertexShader: VERT, fragmentShader: FRAG, toneMapped: false, transparent: true, depthWrite: false, side: DoubleSide }));
    mirror.scale.y = -1; mirror.renderOrder = -1;
    group.add(mirror);
  }
  return { group, face, body, trim, trimMat, mirror, u, media };
}

// ---------------------------------------------------------------- atmosphere
// Powder motes: soft out-of-focus specks drifting through the blush light.
export function makeMotes(count, box, seed = 7) {
  const r = rng(seed), pos = new Float32Array(count * 3), aux = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    pos[i * 3] = (r() - 0.5) * box[0]; pos[i * 3 + 1] = r() * box[1]; pos[i * 3 + 2] = (r() - 0.5) * box[2] + (box[3] || 0);
    aux[i * 3] = r() * 6.283; aux[i * 3 + 1] = 0.35 + r() * 0.9; aux[i * 3 + 2] = r();
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(pos, 3));
  g.setAttribute('aux', new BufferAttribute(aux, 3));
  const m = new ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uScale: { value: 1 }, uColA: { value: new Color(BLUSH) }, uColB: { value: new Color(0xffe9cf) }, uBoxH: { value: box[1] } },
    vertexShader: /* glsl */`
      attribute vec3 aux; uniform float uTime, uScale, uBoxH; varying float vA; varying float vK;
      void main() {
        vec3 p = position; float t = uTime * 0.05 * aux.y + aux.x;
        p.x += sin(t * 1.7 + aux.x) * 0.22; p.z += cos(t * 1.3) * 0.18;
        p.y = mod(p.y + uTime * 0.018 * aux.y, uBoxH);
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        float d = -mv.z;
        float size = mix(0.008, 0.03, aux.z * aux.z);
        float blur = 1.0 + smoothstep(3.5, 0.6, d) * 3.0;          // near motes go soft and large
        gl_PointSize = max(1.5, size * blur * uScale / d);
        float edge = smoothstep(0.0, 0.5, p.y) * smoothstep(uBoxH, uBoxH - 0.8, p.y);
        vA = (0.5 + 0.5 * sin(t * 3.0 + aux.z * 9.0)) * edge * mix(0.5, 0.1, smoothstep(1.0, 4.0, blur)) * smoothstep(0.25, 0.9, d);
        vK = aux.z;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uColA, uColB; varying float vA; varying float vK;
      void main() {
        float r = length(gl_PointCoord - 0.5) * 2.0;
        float a = smoothstep(1.0, 0.25, r) * vA;
        gl_FragColor = vec4(mix(uColA, uColB, vK) * a * a, 0.0);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, blending: CustomBlending, blendSrc: OneFactor, blendDst: OneFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: OneFactor,   // pure added light: leaves a transparent canvas transparent
    toneMapped: false
  });
  const pts = new Points(g, m); pts.frustumCulled = false; pts.renderOrder = 5;
  return pts;
}

// A soft additive pool of light (used for the blush haze behind panels and on the floor).
export function makeGlow(color, strength = 0.5, falloff = 2.0) {
  const m = new ShaderMaterial({
    uniforms: { uCol: { value: new Color(color) }, uK: { value: strength }, uF: { value: falloff } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: /* glsl */`
      uniform vec3 uCol; uniform float uK, uF; varying vec2 vUv;
      float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        float r = length(vUv - 0.5) * 2.0;
        float a = pow(clamp(1.0 - r, 0.0, 1.0), uF) * uK;
        a += (hash(gl_FragCoord.xy) - 0.5) / 255.0 * 1.5;      // dither: no banding in the dark
        gl_FragColor = vec4(uCol * max(a, 0.0), 1.0);
        #include <colorspace_fragment>
      }`,
    transparent: true, depthWrite: false, blending: CustomBlending, blendSrc: OneFactor, blendDst: OneFactor, blendSrcAlpha: ZeroFactor, blendDstAlpha: OneFactor,   // pure added light: leaves a transparent canvas transparent
    toneMapped: false, side: DoubleSide
  });
  const mesh = new Mesh(new PlaneGeometry(1, 1), m); mesh.renderOrder = -2;
  return mesh;
}

export const _v = new Vector3();
export { damp };
