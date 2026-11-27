import * as THREE from 'three';

export function buildLeaves(count = 220, seed = 11) {
  let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const shape = new THREE.Shape();
  shape.moveTo(0, -.5); shape.bezierCurveTo(.38, -.2, .38, .3, 0, .62); shape.bezierCurveTo(-.38, .3, -.38, -.2, 0, -.5);
  const geo = new THREE.ShapeGeometry(shape, 4); geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide });
  const mesh = new THREE.InstancedMesh(geo, mat, count);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), p = new THREE.Vector3();
  const palette = ['#8a5a12', '#a8782a', '#5d7f48', '#6b5a2a', '#3d5a30', '#b3892f'].map((c) => new THREE.Color(c));
  for (let i = 0; i < count; i++) {
    const a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * 2.15;
    p.set(Math.cos(a) * r, 0.01 + rnd() * .08, Math.sin(a) * r);
    e.set((rnd() - .5) * .25, rnd() * Math.PI * 2, (rnd() - .5) * .25); q.setFromEuler(e);
    const k = .35 + rnd() * .5; sc.set(k, k, k * (1 + rnd() * .3));
    m.compose(p, q, sc); mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, palette[Math.floor(rnd() * palette.length)].clone().multiplyScalar(.7 + rnd() * .5));
  }
  mesh.instanceColor.needsUpdate = true;
  const gc = document.createElement('canvas'); gc.width = gc.height = 256;
  const gx = gc.getContext('2d'); const gr = gx.createRadialGradient(128, 128, 20, 128, 128, 128);
  gr.addColorStop(0, 'rgba(24,38,29,1)'); gr.addColorStop(.7, 'rgba(24,38,29,.7)'); gr.addColorStop(1, 'rgba(24,38,29,0)');
  gx.fillStyle = gr; gx.fillRect(0, 0, 256, 256);
  const gtex = new THREE.CanvasTexture(gc); gtex.colorSpace = THREE.SRGBColorSpace;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 5.4), new THREE.MeshBasicMaterial({ map: gtex, transparent: true, depthWrite: false, fog: false, toneMapped: false }));
  ground.rotation.x = -Math.PI / 2;
  const g = new THREE.Group(); g.add(ground, mesh);
  return g;
}
