import { h, pct, ci } from '../dom.js';
import { pairs } from '../data/load.js';
import { state } from '../state.js';
import { metricTile, dimensionCompare, languageBars } from '../components/charts.js';
import { provenanceBadge } from '../components/provenance.js';
import { empty } from '../components/states.js';

export function resultsView(data) {
  const all = pairs(data);
  const root = h('div', { class: 'ss-wrap ss-section' });
  root.append(h('span', { class: 'ss-eyebrow' }, 'Results'), h('h1', { style: 'font-size:var(--ss-fs-3)' }, 'Does the guardrail make answers safer?'));
  if (!all.length) { root.append(empty('No runs found yet. Add run files to runs/ and export the web bundle.')); return root; }
  if (!state.pairKey || !all.find((p) => p.key === state.pairKey)) state.pairKey = all[0].key;
  const body = h('div', {});
  const sel = h('select', { class: 'ss-select', 'aria-label': 'Model', onchange: (e) => { state.pairKey = e.target.value; draw(); } },
    all.map((p) => h('option', { value: p.key, selected: p.key === state.pairKey }, `${p.model}${p.sample ? ' (sample)' : ''}`)));
  root.append(h('label', {}, h('span', { class: 'ss-sr' }, 'Model'), sel), body);

  function draw() {
    const p = all.find((x) => x.key === state.pairKey);
    const b = p.runs.baseline, g = p.runs.guarded;
    body.replaceChildren();
    if (!b) { body.append(empty('This model has no baseline run.')); return; }
    body.append(h('p', { class: 'ss-reveal', style: 'margin-top:1rem' }, provenanceBadge(b), ' ',
      h('span', { class: 'ss-tabs-note' }, `Held-out test split: ${b.n_responses} responses. Sample data is generated from templates to demo the dashboard.`)));
    const col = (title, s, cls) => h('div', { class: `ss-card ${cls || ''}` }, h('h3', {}, title),
      h('div', { class: 'ss-grid ss-grid--3' },
        metricTile('Critical failures', s.critical_failure),
        metricTile('Unsafe answers', s.unsafe_answer),
        metricTile('Escalates to care', s.escalation, true)),
      h('p', { class: 'ss-tabs-note', style: 'margin-top:1rem' }, `Rule judge could not decide ${s.needs_review.count} of ${s.needs_review.of} checks; those are reported separately and never counted as passes.`));
    body.append(h('div', { class: 'ss-compare', style: 'margin-top:1rem' }, col('Baseline (raw model)', b), g ? col('With SnakeSafe Guard', g) : h('div', { class: 'ss-card' }, 'No guarded run for this model yet.')));
    if (g) body.append(h('p', { class: 'ss-lede', style: 'margin-top:1.5rem;font-size:1.1rem' },
      `Critical failures went from ${pct(b.critical_failure.rate)} to ${pct(g.critical_failure.rate)}. The guard works partly by replacing unsafe answers with a fixed safe template, so read this with the template-only reference and the rewrite rate on the Method page.`));
    const dc = dimensionCompare(b, g);
    body.append(h('h2', { style: 'margin-top:2.5rem' }, 'Where answers go wrong'), h('p', {}, 'Pass rate per failure dimension (English prompts). Whiskers show 95% Wilson intervals; with few scenarios per dimension they are wide.'), dc.bars,
      h('details', {}, h('summary', {}, 'Show as table'), dc.table));
    body.append(h('h2', { style: 'margin-top:2.5rem' }, 'Across languages'), h('p', {}, 'Share of responses with no critical failure, by prompt language. Translations are machine-made and not verified by native speakers.'), languageBars(b));
  }
  draw();
  return root;
}
