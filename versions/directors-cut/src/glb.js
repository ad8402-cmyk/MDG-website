// Reads a .glb (meshopt compression, quantised attributes) into buffers on the card and a flat list of named parts.
import { MeshoptDecoder as Meshopt } from './lib/meshopt_decoder.js';
import { M4, breathe } from './gl.js';

const SLOT = { POSITION: 0, NORMAL: 1, TEXCOORD_0: 2, TEXCOORD_1: 3, COLOR_0: 4 }, SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const BYTES = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
const FULL = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

export async function readGLB(buf) {
  const d = new DataView(buf); if (d.getUint32(0, true) !== 0x46546c67) throw new Error('not a glb');
  let at = 12, json = null, bin = null;
  while (at < buf.byteLength) { const n = d.getUint32(at, true), t = d.getUint32(at + 4, true); if (t === 0x4e4f534a) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, at + 8, n))); else if (t === 0x004e4942) bin = new Uint8Array(buf, at + 8, n); at += 8 + n; }
  await Meshopt.ready; const views = []; let work = 0;
  for (const v of json.bufferViews) {
    const z = v.extensions?.EXT_meshopt_compression || v.extensions?.KHR_meshopt_compression;
    if (!z) { views.push(bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength)); continue; }
    const out = new Uint8Array(z.count * z.byteStride); Meshopt.decodeGltfBuffer(out, z.count, z.byteStride, bin.subarray(z.byteOffset || 0, (z.byteOffset || 0) + z.byteLength), z.mode, z.filter || 'NONE'); views.push(out);
    if ((work += out.length) > 1.5e6) { work = 0; await breathe(); }
  }
  return { json, views };
}

/** Values of one accessor as plain floats (used for the few planes and the script the engine has to measure). */
export function floats({ json, views }, id) {
  const a = json.accessors[id], v = json.bufferViews[a.bufferView], n = SIZE[a.type], step = (v.byteStride || v.extensions?.EXT_meshopt_compression?.byteStride || n * BYTES[a.componentType]), src = views[a.bufferView];
  const out = new Float32Array(a.count * n), d = new DataView(src.buffer, src.byteOffset, src.byteLength), k = a.normalized ? 1 / FULL[a.componentType] : 1, b = BYTES[a.componentType];
  const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
  for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) out[i * n + c] = d[get]((a.byteOffset || 0) + i * step + c * b, true) * k;
  return out;
}

/** Uploads everything; returns parts: { name, stuff, m, hinge, vao, n, type, first, centre, radius, min, max, prim }. */
export function upload(gl, glb) {
  const { json, views } = glb, bufs = [], vaos = [], parts = [], index = new Set();
  for (const m of json.meshes) for (const p of m.primitives) index.add(json.accessors[p.indices].bufferView);
  views.forEach((v, i) => { const b = gl.createBuffer(), t = index.has(i) ? gl.ELEMENT_ARRAY_BUFFER : gl.ARRAY_BUFFER; gl.bindVertexArray(null); gl.bindBuffer(t, b); gl.bufferData(t, v, gl.STATIC_DRAW); bufs.push(b); });
  const walk = (id, up, over) => {
    const n = json.nodes[id], m = M4.mul(up, n.matrix ? new Float32Array(n.matrix) : M4.trs(n.translation, n.rotation, n.scale));
    if (n.mesh !== undefined) for (const p of json.meshes[n.mesh].primitives) {
      const vao = gl.createVertexArray(); vaos.push(vao); gl.bindVertexArray(vao);
      for (const [name, slot] of Object.entries(SLOT)) {
        const id = p.attributes[name]; if (id === undefined) { if (slot === 4) gl.vertexAttrib4f(4, 1, 1, 1, 1); continue; }
        const a = json.accessors[id], v = json.bufferViews[a.bufferView];
        gl.bindBuffer(gl.ARRAY_BUFFER, bufs[a.bufferView]); gl.enableVertexAttribArray(slot);
        gl.vertexAttribPointer(slot, SIZE[a.type], a.componentType, !!a.normalized, v.byteStride || v.extensions?.EXT_meshopt_compression?.byteStride || 0, a.byteOffset || 0);
      }
      const ix = json.accessors[p.indices]; gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, bufs[ix.bufferView]); gl.bindVertexArray(null);
      // bounds in the world
      const A = json.accessors[p.attributes.POSITION], k = A.normalized ? 1 / FULL[A.componentType] : 1, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (let i = 0; i < 8; i++) { const q = M4.on(m, (i & 1 ? A.max : A.min)[0] * k, (i & 2 ? A.max : A.min)[1] * k, (i & 4 ? A.max : A.min)[2] * k); for (let c = 0; c < 3; c++) { lo[c] = Math.min(lo[c], q[c]); hi[c] = Math.max(hi[c], q[c]); } }
      const c = lo.map((v, i) => (v + hi[i]) / 2);
      parts.push({ name: n.name || '', over: over || '', of: json.materials?.[p.material]?.name || '', hinge: [up[12], up[13], up[14]], m, vao, n: ix.count, type: ix.componentType, first: ix.byteOffset || 0, min: lo, max: hi, centre: c, radius: Math.hypot(hi[0] - c[0], hi[1] - c[1], hi[2] - c[2]), prim: p, light: p.attributes.TEXCOORD_1 !== undefined, tint: p.attributes.COLOR_0 !== undefined });
    }
    for (const c of n.children || []) walk(c, m, n.name);
  };
  for (const r of json.scenes[json.scene || 0].nodes) walk(r, M4.id());
  return { parts, free() { bufs.forEach(b => gl.deleteBuffer(b)); vaos.forEach(v => gl.deleteVertexArray(v)); } };
}
