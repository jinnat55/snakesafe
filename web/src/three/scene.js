import * as THREE from 'three';
import { buildSnake } from './snake.js';
import { buildLeaves } from './leaves.js';

// Mounts the 3D scene into `host`. Resolves {dispose} or rejects so the caller can fall back.
export function mountScene(host, hooks = {}) {
  return new Promise((resolve, reject) => {
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
    } catch (e) { reject(e); return; }
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
    const canvas = renderer.domElement;
    canvas.setAttribute('role', 'img');
    canvas.setAttribute('aria-label', 'Animated 3D coiled snake resting on forest leaves');
    host.append(canvas);
    const scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0x0f1a14, 9, 17);
    const cam = new THREE.PerspectiveCamera(46, 1, .1, 50);
    cam.position.set(0, 3.0, 6.3); cam.lookAt(0, 1.05, 0);
    scene.add(new THREE.HemisphereLight(0xb9c4ae, 0x1e3326, 1.1));
    const sun = new THREE.DirectionalLight(0xffd9a0, 2.6); sun.position.set(-3, 5, 3); scene.add(sun);
    const rim = new THREE.DirectionalLight(0x7fb08a, 1.2); rim.position.set(4, 2, -4); scene.add(rim);
    const stage = new THREE.Group(); scene.add(stage);
    const snake = buildSnake(), leaves = buildLeaves();
    stage.add(leaves, snake);

    let w = 0, h = 0, raf = 0, visible = true, lost = false, first = false, t0 = performance.now();
    const resize = () => {
      const r = host.getBoundingClientRect(); if (r.width === w && r.height === h) return;
      w = r.width; h = r.height; renderer.setSize(w, h, false); cam.aspect = w / Math.max(h, 1); cam.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize); ro.observe(host); resize();
    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible && !raf) loop(); }); io.observe(host);
    const onVis = () => { if (!document.hidden && visible && !raf) loop(); };
    document.addEventListener('visibilitychange', onVis);
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); lost = true; hooks.onfail?.('context-lost'); });

    function loop() {
      if (lost || !visible || document.hidden) { raf = 0; return; }
      raf = requestAnimationFrame(loop);
      const t = (performance.now() - t0) / 1000;
      stage.rotation.y = t * 0.12;
      const b = 1 + Math.sin(t * 1.6) * 0.012; snake.scale.set(b, 1 + Math.sin(t * 1.6) * .02, b);
      snake.position.y = Math.sin(t * .8) * .01;
      renderer.render(scene, cam);
      if (!first) { first = true; hooks.onfirst?.(); }
    }
    const api = {
      dispose() { cancelAnimationFrame(raf); raf = 0; lost = true; ro.disconnect(); io.disconnect(); document.removeEventListener('visibilitychange', onVis); renderer.dispose(); canvas.remove(); },
    };
    loop();
    resolve(api);
  });
}
