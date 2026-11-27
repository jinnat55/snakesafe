import * as THREE from 'three';

function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; }
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

export function barkTexture() {
  const [c, x] = canvas(256, 512); const r = rng(5);
  x.fillStyle = '#2a2018'; x.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 260; i++) {
    const px = r() * 256, w = 1 + r() * 5, l = 60 + r() * 380, py = r() * 512;
    const v = 30 + r() * 40;
    x.fillStyle = `rgba(${v + 18},${v + 8},${v - 6},${.25 + r() * .4})`; x.fillRect(px, py, w, l);
  }
  for (let i = 0; i < 700; i++) { x.fillStyle = `rgba(10,8,6,${r() * .25})`; x.fillRect(r() * 256, r() * 512, 1 + r() * 3, 2 + r() * 14); }
  // moss patches
  for (let i = 0; i < 40; i++) { const g = x.createRadialGradient(r() * 256, r() * 512, 2, r() * 256, r() * 512, 40); const px = r() * 256, py = r() * 512;
    const gg = x.createRadialGradient(px, py, 1, px, py, 18 + r() * 30); gg.addColorStop(0, 'rgba(74,107,58,.55)'); gg.addColorStop(1, 'rgba(74,107,58,0)'); x.fillStyle = gg; x.fillRect(px - 50, py - 50, 100, 100); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 3); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

export function groundTexture() {
  const [c, x] = canvas(512, 512); const r = rng(9);
  x.fillStyle = '#1c2a1d'; x.fillRect(0, 0, 512, 512);
  const cols = ['#2f4a2c', '#3b5a30', '#243a22', '#4a3a22', '#5a4526', '#17241a'];
  for (let i = 0; i < 1800; i++) {
    const px = r() * 512, py = r() * 512, rad = 3 + r() * 22; const g = x.createRadialGradient(px, py, 0, px, py, rad);
    const col = cols[Math.floor(r() * cols.length)]; g.addColorStop(0, col + 'dd'); g.addColorStop(1, col + '00'); x.fillStyle = g; x.fillRect(px - rad, py - rad, rad * 2, rad * 2);
  }
  for (let i = 0; i < 600; i++) { x.strokeStyle = `rgba(${150 + r() * 60},${100 + r() * 50},${30},${.25 + r() * .3})`; x.lineWidth = 1 + r() * 2;
    const px = r() * 512, py = r() * 512, a = r() * 6.28; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * 8, py + Math.sin(a) * 4); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 10); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

export function shaftTexture() {
  const [c, x] = canvas(128, 512);
  const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, 'rgba(255,224,160,.9)'); g.addColorStop(.6, 'rgba(255,214,140,.35)'); g.addColorStop(1, 'rgba(255,214,140,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 512);
  x.globalCompositeOperation = 'destination-in';
  const h = x.createLinearGradient(0, 0, 128, 0); h.addColorStop(0, 'rgba(0,0,0,0)'); h.addColorStop(.5, 'rgba(0,0,0,1)'); h.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = h; x.fillRect(0, 0, 128, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function softSprite(color = '255,236,190') {
  const [c, x] = canvas(64, 64); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, `rgba(${color},1)`); g.addColorStop(.4, `rgba(${color},.35)`); g.addColorStop(1, `rgba(${color},0)`);
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function mistTexture() {
  const [c, x] = canvas(256, 256); const g = x.createRadialGradient(128, 128, 10, 128, 128, 128);
  g.addColorStop(0, 'rgba(190,215,190,.75)'); g.addColorStop(.6, 'rgba(160,190,165,.25)'); g.addColorStop(1, 'rgba(160,190,165,0)');
  x.fillStyle = g; x.fillRect(0, 0, 256, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function skyTexture() {
  const [c, x] = canvas(8, 256);
  const g = x.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0, '#d9c27a'); g.addColorStop(.18, '#7e9b6a'); g.addColorStop(.5, '#2c4a38'); g.addColorStop(1, '#0f1a14');
  x.fillStyle = g; x.fillRect(0, 0, 8, 256); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
