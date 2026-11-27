export function canRun3D() {
  try {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return { ok: false, why: 'reduced-motion' };
    if (navigator.connection && navigator.connection.saveData) return { ok: false, why: 'save-data' };
    if ((navigator.hardwareConcurrency || 4) < 4) return { ok: false, why: 'low-power' };
    const c = document.createElement('canvas');
    if (!c.getContext('webgl2')) return { ok: false, why: 'no-webgl2' };
    return { ok: true };
  } catch { return { ok: false, why: 'error' }; }
}
