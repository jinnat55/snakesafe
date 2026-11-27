import * as THREE from 'three';

// Abstract diamond-scale pattern (green/ochre bands). Deliberately not a real species' markings.
export function makeScaleTextures(size = 512) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const x = c.getContext('2d');
  const n = document.createElement('canvas'); n.width = n.height = size;
  const y = n.getContext('2d');
  x.fillStyle = '#4A6B3A'; x.fillRect(0, 0, size, size);
  y.fillStyle = '#8080ff'; y.fillRect(0, 0, size, size);
  const cell = size / 24;
  for (let r = 0; r < 26; r++) for (let q = 0; q < 26; q++) {
    const cx = q * cell + (r % 2 ? cell / 2 : 0), cy = r * cell * .8;
    const band = Math.floor((q / 26) * 8) % 2;
    const g = x.createRadialGradient(cx, cy, 1, cx, cy, cell * .75);
    g.addColorStop(0, band ? '#8c7a3a' : '#6f9456'); g.addColorStop(1, band ? '#3e3418' : '#27402b');
    x.fillStyle = g; x.beginPath(); x.ellipse(cx, cy, cell * .55, cell * .62, 0, 0, Math.PI * 2); x.fill();
    const ng = y.createRadialGradient(cx, cy, 1, cx, cy, cell * .6);
    ng.addColorStop(0, '#8080ff'); ng.addColorStop(.7, '#9a9aff'); ng.addColorStop(1, '#5a5ae0');
    y.fillStyle = ng; y.beginPath(); y.ellipse(cx, cy, cell * .55, cell * .62, 0, 0, Math.PI * 2); y.fill();
  }
  const map = new THREE.CanvasTexture(c), normalMap = new THREE.CanvasTexture(n);
  for (const t of [map, normalMap]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(24, 2); t.anisotropy = 4; }
  map.colorSpace = THREE.SRGBColorSpace;
  return { map, normalMap };
}
