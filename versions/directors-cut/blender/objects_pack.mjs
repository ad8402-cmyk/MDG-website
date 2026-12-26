// Compresses the six objects for the page:  GT=<folder with @gltf-transform and meshoptimizer> node objects_pack.mjs <in.glb> <out.glb>
// Places in whole steps of .25 mm (the part's node carries the scale), light-map places in half dots of a 2048 sheet, directions as 8-bit octahedra.
// Whole steps leave the low bits empty, which is what makes the file small.
import { createRequire } from 'node:module';
const req = createRequire(process.env.GT + '/');
const { NodeIO } = req('@gltf-transform/core'), { ALL_EXTENSIONS } = req('@gltf-transform/extensions'), F = req('@gltf-transform/functions'), { MeshoptEncoder } = req('meshoptimizer');
await MeshoptEncoder.ready;
const STEP = +(process.env.STEP || .00025), GRID = +(process.env.GRID || 4096);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(process.argv[2]), root = doc.getRoot();
for (const n of root.listNodes()) {
  const m = n.getMesh(); if (!m) continue; const p = m.listPrimitives()[0], pos = p.getAttribute('POSITION'), uv = p.getAttribute('TEXCOORD_1'), col = p.getAttribute('COLOR_0'), lo = pos.getMin([]), t = n.getTranslation();
  const P = pos.getArray(), I = new Uint16Array(P.length); for (let i = 0; i < P.length; i++) I[i] = Math.round((P[i] - lo[i % 3]) / STEP);
  pos.setArray(I).setNormalized(false); n.setTranslation([t[0] + lo[0], t[1] + lo[1], t[2] + lo[2]]).setScale([STEP, STEP, STEP]);
  const U = uv.getArray(), V = new Uint16Array(U.length); for (let i = 0; i < U.length; i++) V[i] = Math.min(65535, Math.round(Math.min(Math.max(U[i], 0), 1) * GRID) * (65536 / GRID)); uv.setArray(V).setNormalized(true);
  const C = col.getArray(), D = new Uint16Array(C.length); for (let i = 0; i < C.length; i++) D[i] = Math.round(Math.min(Math.max(C[i], 0), 1) * 65535); col.setArray(D).setNormalized(true);
}
doc.createExtension(ALL_EXTENSIONS.find(e => e.EXTENSION_NAME === 'KHR_mesh_quantization')).setRequired(true);
await doc.transform(F.reorder({ encoder: MeshoptEncoder, target: 'size' }), F.prune({ keepAttributes: true, keepLeaves: true, keepExtras: true }));
doc.createExtension(ALL_EXTENSIONS.find(e => e.EXTENSION_NAME === 'EXT_meshopt_compression')).setRequired(true).setEncoderOptions({ method: process.env.WAY || 'filter' });
await io.write(process.argv[3], doc);
