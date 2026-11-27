import * as THREE from 'three';
import { makeScaleTextures } from './scaleTexture.js';

// Procedural coiled snake: a tapered tube along a flattened helix, plus a head.
export function buildSnake() {
  const pts = [];
  const turns = 3.1, steps = 90;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, a = t * turns * Math.PI * 2;
    const R = 1.25 - t * 0.55;
    pts.push(new THREE.Vector3(Math.cos(a) * R, 0.16 + t * 0.62 + Math.sin(a * 2) * 0.02, Math.sin(a) * R));
  }
  // neck rises into an S-curve
  const last = pts[pts.length - 1];
  pts.push(new THREE.Vector3(last.x * .6, last.y + .35, last.z * .6), new THREE.Vector3(last.x * .3, last.y + .85, last.z * .3 + .1),
    new THREE.Vector3(.1, last.y + 1.15, .45), new THREE.Vector3(.35, last.y + 1.2, .8));
  const curve = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', .4);
  const geo = new THREE.TubeGeometry(curve, 260, 0.2, 14, false);
  const pos = geo.attributes.position, ringN = 15, segs = 260;
  const center = new THREE.Vector3();
  for (let s = 0; s <= segs; s++) {
    const t = s / segs;
    const taper = t < .12 ? 0.25 + t / .12 * .75 : t > .93 ? 1 - (t - .93) / .07 * .05 : 1 - Math.max(0, t - .12) * .12;
    curve.getPointAt(t, center);
    for (let r = 0; r < ringN; r++) {
      const idx = s * ringN + r;
      const v = new THREE.Vector3(pos.getX(idx), pos.getY(idx), pos.getZ(idx)).sub(center).multiplyScalar(taper).add(center);
      pos.setXYZ(idx, v.x, v.y, v.z);
    }
  }
  geo.computeVertexNormals();
  const { map, normalMap } = makeScaleTextures();
  const mat = new THREE.MeshStandardMaterial({ map, normalMap, normalScale: new THREE.Vector2(.9, .9), roughness: .42, metalness: .08 });
  const group = new THREE.Group();
  const body = new THREE.Mesh(geo, mat);
  group.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.24, 20, 14), mat);
  head.scale.set(1.5, .7, 1);
  const end = curve.getPointAt(1), dir = curve.getTangentAt(1);
  head.position.copy(end).addScaledVector(dir, .12);
  head.lookAt(end.clone().add(dir));
  head.rotateY(Math.PI / 2);
  group.add(head);
  const eyeMat = new THREE.MeshStandardMaterial({ color: 0xD9A441, emissive: 0x6b4a10, roughness: .3 });
  for (const side of [-1, 1]) {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(.035, 10, 8), eyeMat);
    const off = new THREE.Vector3(dir.z, 0, -dir.x).normalize().multiplyScalar(side * .12);
    eye.position.copy(head.position).add(off).add(new THREE.Vector3(0, .1, 0)).addScaledVector(dir, .1);
    group.add(eye);
  }
  group.userData.mat = mat;
  return group;
}
