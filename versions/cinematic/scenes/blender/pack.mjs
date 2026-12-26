// Drops what each part doesn't need and compresses:  node pack.mjs <in.glb> <out.glb>
// (needs @gltf-transform/core, /extensions, /functions and meshoptimizer: set NODE_PATH's folder with GT=)
import { createRequire } from 'node:module';
const req = createRequire(process.env.GT + '/');
const { NodeIO } = req('@gltf-transform/core'), { ALL_EXTENSIONS } = req('@gltf-transform/extensions'), F = req('@gltf-transform/functions'), { MeshoptEncoder } = req('meshoptimizer');
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(process.argv[2]), usesUv0 = /engraved|powder|pans|blush|metal/;
for (const n of doc.getRoot().listNodes()) for (const p of n.getMesh() ? n.getMesh().listPrimitives() : []) {
  const [part, mat] = n.getName().split('__'); p.setMaterial(null);
  if (!usesUv0.test(mat)) p.setAttribute('TEXCOORD_0', null);
  if (mat === 'fibre' || mat === 'mirror') p.setAttribute('TEXCOORD_1', null);
  if (mat !== 'fibre' && mat !== 'pans') p.setAttribute('COLOR_0', null);
}
await doc.transform(F.weld(), F.prune({ keepAttributes: true }));
await doc.transform(F.prune({ keepAttributes: true }), F.reorder({ encoder: MeshoptEncoder }), F.quantize({ quantizePosition: 13, quantizeNormal: 9, quantizeTexcoord: 11, quantizeColor: 8 }));
doc.createExtension(ALL_EXTENSIONS.find(e => e.EXTENSION_NAME === 'EXT_meshopt_compression')).setRequired(true).setEncoderOptions({ method: 'filter' });
let tri = 0, rows = [];
for (const n of doc.getRoot().listNodes()) for (const p of n.getMesh().listPrimitives()) { const t = p.getIndices().getCount() / 3; tri += t; rows.push([n.getName(), t, p.getAttribute('POSITION').getCount()].join(' ')); }
await io.write(process.argv[3], doc); console.log(rows.join('\n')); console.log('triangles', tri);
