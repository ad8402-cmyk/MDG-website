// Compresses one place for the page:  GT=<folder with @gltf-transform and meshoptimizer> node bake_pack.mjs <in.glb> <out.glb>
// Names, hinges and the split into nodes stay as they are.
import { createRequire } from 'node:module';
const req = createRequire(process.env.GT + '/');
const { NodeIO } = req('@gltf-transform/core'), { ALL_EXTENSIONS } = req('@gltf-transform/extensions'), F = req('@gltf-transform/functions'), { MeshoptEncoder } = req('meshoptimizer');
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(process.argv[2]);
await doc.transform(F.reorder({ encoder: MeshoptEncoder }), F.quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 16, quantizeColor: 12, cleanup: false }), F.prune({ propertyTypes: ['Accessor'], keepAttributes: true, keepIndices: true }));
doc.createExtension(ALL_EXTENSIONS.find(e => e.EXTENSION_NAME === 'EXT_meshopt_compression')).setRequired(true).setEncoderOptions({ method: 'quantize' });
doc.getRoot().getAsset().generator = 'bake.py';
await io.write(process.argv[3], doc);
