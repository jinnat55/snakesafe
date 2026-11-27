import * as THREE from 'three';
import { buildForest, updateForest } from './forest.js';
import { skyTexture } from './textures.js';

// Mounts a procedural, softly animated forest scene into `host` (no external assets).
export function mountScene(host, hooks = {}) {
  return new Promise((resolve, reject) => {
    let renderer;
    try { renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'low-power' }); } catch (e) { reject(e); return; }
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.2;
    const canvas = renderer.domElement;
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', 'Animated 3D misty forest with sunbeams, ferns and drifting pollen');
    host.append(canvas);
    const scene = new THREE.Scene();
    scene.background = skyTexture();
    scene.fog = new THREE.FogExp2(0x3b5a47, 0.045);
    const cam = new THREE.PerspectiveCamera(52, 1, .1, 80);
    const look = new THREE.Vector3(0, 3.4, -12);
    scene.add(new THREE.HemisphereLight(0xcfe6c4, 0x1b2a1f, 1.15));
    const sun = new THREE.DirectionalLight(0xffdc9a, 2.4); sun.position.set(6, 14, 2); scene.add(sun);
    const { group, anim } = buildForest(); scene.add(group);

    let w = 0, h = 0, raf = 0, visible = true, lost = false, first = false, px = 0, py = 0;
    const t0 = performance.now();
    const resize = () => {
      const r = host.getBoundingClientRect(); if (r.width === w && r.height === h) return;
      w = r.width; h = r.height; renderer.setSize(w, h, false); cam.aspect = w / Math.max(h, 1); cam.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize); ro.observe(host); resize();
    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible && !raf) loop(); }); io.observe(host);
    const onVis = () => { if (!document.hidden && visible && !raf) loop(); };
    const onMove = (e) => { px = (e.clientX / innerWidth - .5) * 2; py = (e.clientY / innerHeight - .5) * 2; };
    document.addEventListener('visibilitychange', onVis); addEventListener('pointermove', onMove, { passive: true });
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); lost = true; hooks.onfail?.('context-lost'); });

    function loop() {
      if (lost || !visible || document.hidden) { raf = 0; return; }
      raf = requestAnimationFrame(loop);
      const t = (performance.now() - t0) / 1000;
      updateForest(anim, t);
      cam.position.set(Math.sin(t * .08) * .9 + px * .45, 1.7 + Math.sin(t * .11) * .12 - py * .15, 7.5 - ((t * .05) % 1) * 0 + Math.sin(t * .06) * .6);
      cam.lookAt(look.x + px * .6, look.y - py * .3, look.z);
      renderer.render(scene, cam);
      if (!first) { first = true; hooks.onfirst?.(); }
    }
    const api = { dispose() { cancelAnimationFrame(raf); raf = 0; lost = true; ro.disconnect(); io.disconnect(); document.removeEventListener('visibilitychange', onVis); removeEventListener('pointermove', onMove); renderer.dispose(); canvas.remove(); } };
    loop(); resolve(api);
  });
}
