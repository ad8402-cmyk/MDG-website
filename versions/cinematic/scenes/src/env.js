// env.js: image-based lighting made in code. A dark studio with a few softboxes is
// rendered once into a prefiltered (PMREM) environment map, which gives the lacquer its
// clearcoat highlights and the champagne metal its long soft reflections.
import { Scene, Mesh, PlaneGeometry, SphereGeometry, MeshBasicMaterial, Color, BackSide, DoubleSide, PMREMGenerator } from 'three';

// boxes: [{ pos:[x,y,z], size:[w,h], color, power }] ; every box faces the origin.
export function studioEnvironment(renderer, boxes, ambient = 0.012) {
  const scene = new Scene();
  const plane = new PlaneGeometry(1, 1);
  const dome = new Mesh(new SphereGeometry(30, 24, 12), new MeshBasicMaterial({ color: new Color(0x8a8c96).multiplyScalar(ambient), side: BackSide }));
  scene.add(dome);
  for (const b of boxes) {
    const m = new Mesh(plane, new MeshBasicMaterial({ color: new Color(b.color).multiplyScalar(b.power), side: DoubleSide }));
    m.position.set(b.pos[0], b.pos[1], b.pos[2]);
    m.scale.set(b.size[0], b.size[1], 1);
    m.lookAt(0, b.aim || 0, 0);
    scene.add(m);
  }
  const pmrem = new PMREMGenerator(renderer);
  const rt = pmrem.fromScene(scene, 0.03, 0.1, 60);
  pmrem.dispose();
  scene.traverse(o => { if (o.material) o.material.dispose(); });
  plane.dispose(); dome.geometry.dispose();
  return rt;   // use rt.texture as scene.environment; dispose rt on teardown
}
