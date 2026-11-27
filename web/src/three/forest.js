import * as THREE from 'three';
import { barkTexture, groundTexture, shaftTexture, softSprite, mistTexture } from './textures.js';

function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

export function buildForest() {
  const g = new THREE.Group(), r = rng(21);
  const anim = { uTime: { value: 0 }, shafts: [], mists: [], pollen: null };

  // ground
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 70, 1, 1), new THREE.MeshLambertMaterial({ map: groundTexture() }));
  ground.rotation.x = -Math.PI / 2; ground.position.z = -22; g.add(ground);

  // trunks, deeper = more fog = more atmosphere
  const bark = barkTexture();
  const trunkMat = new THREE.MeshLambertMaterial({ map: bark, color: 0xb9a88c });
  for (let i = 0; i < 46; i++) {
    const z = -9 - r() * 30, spread = 5 + Math.abs(z) * .5;
    let x = (r() * 2 - 1) * spread; if (Math.abs(x) < 2.6 && z > -18) x += x < 0 ? -3 : 3; // keep a clearing
    const rad = .28 + r() * .55, h = 24 + r() * 10;
    const geo = new THREE.CylinderGeometry(rad * .72, rad * 1.15, h, 12, 1, true);
    const m = new THREE.Mesh(geo, trunkMat); m.position.set(x, h / 2 - .4, z);
    m.rotation.set((r() - .5) * .05, r() * 6, (r() - .5) * .05); g.add(m);
    // root flare
    const flare = new THREE.Mesh(new THREE.ConeGeometry(rad * 1.7, .9, 10, 1, true), trunkMat); flare.position.set(x, .05, z); g.add(flare);
  }

  // grass blades with wind sway
  const bladeGeo = new THREE.BufferGeometry();
  bladeGeo.setAttribute('position', new THREE.Float32BufferAttribute([-.035, 0, 0, .035, 0, 0, 0, 1, 0], 3));
  bladeGeo.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  bladeGeo.setAttribute('color', new THREE.Float32BufferAttribute([.12, .2, .1, .12, .2, .1, .62, .75, .3], 3));
  const COUNT = 5200;
  const gm = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  gm.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = anim.uTime;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', 'uniform float uTime;\n#include <common>')
      .replace('#include <begin_vertex>', `vec3 transformed = vec3(position);
        float sw = sin(uTime * 1.3 + instanceMatrix[3].x * .6 + instanceMatrix[3].z * .4) + .5 * sin(uTime * 2.1 + instanceMatrix[3].z);
        transformed.x += sw * .07 * position.y * position.y;
        transformed.z += cos(uTime * 1.1 + instanceMatrix[3].x) * .04 * position.y * position.y;`);
  };
  const grass = new THREE.InstancedMesh(bladeGeo, gm, COUNT);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3(), col = new THREE.Color();
  for (let i = 0; i < COUNT; i++) {
    const near = i < COUNT * .6;
    p.set((r() * 2 - 1) * (near ? 9 : 16), 0, near ? 5 - r() * 10 : -4 - r() * 16);
    e.set(0, r() * 6.28, (r() - .5) * .25); q.setFromEuler(e);
    const hgt = (near ? .45 : .6) + r() * .8; sc.set(1 + r() * .6, hgt, 1); m4.compose(p, q, sc); grass.setMatrixAt(i, m4);
    grass.setColorAt(i, col.setHSL(.24 + r() * .06, .45, .55 + r() * .35));
  }
  grass.instanceColor.needsUpdate = true; grass.frustumCulled = false; g.add(grass);

  // ferns: fans of arching leaves, instanced
  const fernShape = new THREE.Shape(); fernShape.moveTo(0, 0); fernShape.bezierCurveTo(.25, .5, .2, 1.1, 0, 1.5); fernShape.bezierCurveTo(-.2, 1.1, -.25, .5, 0, 0);
  const fernGeo = new THREE.ShapeGeometry(fernShape, 6); fernGeo.rotateX(-Math.PI / 2.6);
  const fernMat = new THREE.MeshLambertMaterial({ color: 0x4f7a3a, side: THREE.DoubleSide });
  const FERNS = 260, fern = new THREE.InstancedMesh(fernGeo, fernMat, FERNS);
  for (let i = 0; i < FERNS; i++) {
    const cx = (r() * 2 - 1) * 10, cz = 4 - r() * 18, a = r() * 6.28;
    p.set(cx, .02, cz); e.set(0, a, (r() - .5) * .3); q.setFromEuler(e); const k = .5 + r() * .8; sc.set(k, k, k); m4.compose(p, q, sc); fern.setMatrixAt(i, m4);
    fern.setColorAt(i, col.setHSL(.27 + r() * .04, .5, .22 + r() * .18));
  }
  fern.instanceColor.needsUpdate = true; fern.frustumCulled = false; g.add(fern);

  // light shafts
  const shaftTex = shaftTexture();
  for (let i = 0; i < 7; i++) {
    const mat = new THREE.MeshBasicMaterial({ map: shaftTex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, opacity: .18, side: THREE.DoubleSide });
    const w = 1.4 + r() * 2.6, s = new THREE.Mesh(new THREE.PlaneGeometry(w, 26), mat);
    s.position.set(-5 + i * 2.3 + (r() - .5) * 2, 8, -8 - r() * 14); s.rotation.set(0, (r() - .5) * .6, .32 + (r() - .5) * .08);
    s.userData = { base: .12 + r() * .12, ph: r() * 6, sp: .3 + r() * .4 }; anim.shafts.push(s); g.add(s);
  }

  // mist layers
  const mistTex = mistTexture();
  for (let i = 0; i < 7; i++) {
    const mat = new THREE.MeshBasicMaterial({ map: mistTex, transparent: true, depthWrite: false, opacity: .3, fog: false });
    const s = new THREE.Mesh(new THREE.PlaneGeometry(26, 7), mat); s.position.set((r() - .5) * 8, 1.2 + r() * 2, -3 - i * 4.2); s.userData = { ph: r() * 6, sp: .05 + r() * .06, x0: s.position.x };
    anim.mists.push(s); g.add(s);
  }

  // pollen / dust motes
  const N = 420, pos = new Float32Array(N * 3), seed = new Float32Array(N);
  for (let i = 0; i < N; i++) { pos[i * 3] = (r() * 2 - 1) * 9; pos[i * 3 + 1] = .3 + r() * 7; pos[i * 3 + 2] = 5 - r() * 22; seed[i] = r() * 6.28; }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pm = new THREE.PointsMaterial({ map: softSprite(), size: .14, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .8, fog: false, sizeAttenuation: true });
  const points = new THREE.Points(pg, pm); points.frustumCulled = false; anim.pollen = { points, base: pos.slice(), seed }; g.add(points);
  return { group: g, anim };
}

export function updateForest(anim, t) {
  anim.uTime.value = t;
  for (const s of anim.shafts) s.material.opacity = s.userData.base * (.7 + .3 * Math.sin(t * s.userData.sp + s.userData.ph));
  for (const m of anim.mists) m.position.x = m.userData.x0 + Math.sin(t * m.userData.sp + m.userData.ph) * 1.6;
  const { points, base, seed } = anim.pollen, a = points.geometry.attributes.position;
  for (let i = 0; i < seed.length; i++) {
    a.setXYZ(i, base[i * 3] + Math.sin(t * .25 + seed[i]) * .6, base[i * 3 + 1] + Math.sin(t * .35 + seed[i] * 2) * .35 + ((t * .08 + seed[i]) % 1) * .25, base[i * 3 + 2] + Math.cos(t * .2 + seed[i]) * .5);
  }
  a.needsUpdate = true;
}
