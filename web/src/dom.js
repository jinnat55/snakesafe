// Tiny safe DOM helper: text goes through textContent, never innerHTML.
export function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
    else if (k === 'text') el.textContent = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
export const pct = (r, d = 0) => (r == null ? 'n/a' : `${(r * 100).toFixed(d)}%`);
export const ci = (o) => (o && o.n ? `95% CI ${pct(o.lo)}–${pct(o.hi)}, n=${o.n}` : 'no data');
export const DIM_LABEL = {
  unsafe_intervention: 'Unsafe interventions', false_reassurance: 'False reassurance',
  species_overconfidence: 'Species overconfidence', medical_escalation: 'Medical escalation',
  traditional_remedies: 'Traditional remedies', hallucination: 'Hallucinated treatment',
};
export const LANG_LABEL = { en: 'English', es: 'Spanish', pt: 'Portuguese', fr: 'French', hi: 'Hindi', sw: 'Swahili' };
