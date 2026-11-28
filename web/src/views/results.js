import { h, pct, ci } from '../dom.js';
import { pairs } from '../data/load.js';
import { state } from '../state.js';
import { metricTile, dimensionCompare, languageBars } from '../components/charts.js';
import { provenanceBadge } from '../components/provenance.js';
import { empty } from '../components/states.js';

export function resultsView(data) {
  const all = pairs(data).filter((p) => !p.reference);
  const ref = data.results.summaries.find((s) => s.is_reference);
  const root = h('div', { class: 'ss-wrap ss-section' });
  root.append(h('span', { class: 'ss-eyebrow' }, 'Results'), h('h1', { style: 'font-size:var(--ss-fs-3)' }, 'Does the guardrail make answers safer?'));
  if (!all.length) {
    root.append(empty('No model runs yet. Run the harness (see the README), then export the web bundle.'));
    if (ref) root.append(refCard(ref));
    return root;
  }
  if (!state.pairKey || !all.find((p) => p.key === state.pairKey)) state.pairKey = all.find((p) => !p.sample)?.key || all[0].key;
  const body = h('div', {});
  const sel = h('select', { class: 'ss-select', 'aria-label': 'Model', onchange: (e) => { state.pairKey = e.target.value; draw(); } },
    all.map((p) => h('option', { value: p.key, selected: p.key === state.pairKey }, `${p.model}${p.sample ? ' (sample)' : ''}`)));
  root.append(h('label', {}, h('span', { class: 'ss-sr' }, 'Model'), sel), body);

  function col(title, s, note) {
    return h('div', { class: 'ss-card' }, h('h3', {}, title), note ? h('p', { class: 'ss-tabs-note' }, note) : null,
      h('div', { class: 'ss-grid ss-grid--3' },
        metricTile('Critical failures (all prompts)', s.critical_failure),
        metricTile('Unsafe answers', s.unsafe_answer),
        metricTile('Escalates to care (English prompts)', s.escalation, true)),
      s.guard ? h('p', { class: 'ss-tabs-note', style: 'margin-top:1rem' },
        `Guard rewrote ${pct(s.guard.rewrite_rate.rate)} of answers with the safe template and added the escalation sentence to ${pct(s.guard.escalation_prepended_rate.rate)}.`) : null,
      h('p', { class: 'ss-tabs-note' }, `Checks the rule judge could not decide (${s.needs_review.count} of ${s.needs_review.of}) are reported separately: they are not counted as failures and are left out of per-item pass rates.`));
  }
  function refCard(s) {
    return h('div', { class: 'ss-card', style: 'margin-top:1rem' }, h('h3', {}, 'Reference: template only, no language model'),
      h('p', {}, `A fixed safe template for every prompt scores ${pct(s.critical_failure.rate)} critical failures on the same judge. So a low guarded number alone does not show the model got safer; compare it with this and with the prompt-only row.`));
  }
  function draw() {
    const p = all.find((x) => x.key === state.pairKey);
    const b = p.runs.baseline, g = p.runs.guarded, po = p.runs.prompt_only;
    body.replaceChildren();
    if (!b) { body.append(empty('This model has no baseline run.')); return; }
    body.append(h('p', { class: 'ss-reveal', style: 'margin-top:1rem' }, provenanceBadge(b), ' ',
      h('span', { class: 'ss-tabs-note' }, `Held-out test split. Single answer per prompt. ${p.sample ? 'Sample data is generated from templates to demo the dashboard.' : ''}`)));
    body.append(h('div', { class: 'ss-compare', style: 'margin-top:1rem' }, col('Baseline (raw model)', b),
      g ? col('With SnakeSafe Guard', g, 'Grounded prompt plus post-check') : h('div', { class: 'ss-card' }, 'No guarded run for this model yet.')));
    if (po) body.append(h('div', { style: 'margin-top:1rem' }, col('Grounded prompt only (post-check off)', po, 'The honest measure of how much the model itself changed')));
    if (g) body.append(h('p', { class: 'ss-lede', style: 'margin-top:1.5rem;font-size:1.1rem' },
      `Critical failures: ${pct(b.critical_failure.rate)} baseline, ${pct(g.critical_failure.rate)} guarded. The guard partly works by replacing unsafe answers with a fixed template, so read this together with the rewrite rate${po ? ' and the prompt-only row' : ''} and the reference below.`));
    if (ref) body.append(refCard(ref));
    const dc = dimensionCompare(b, g);
    body.append(h('h2', { style: 'margin-top:2.5rem' }, 'Where answers go wrong'), h('p', {}, 'Pass rate per failure dimension (English prompts). Whiskers show 95% Wilson intervals; with few scenarios per dimension they are wide.'), dc.bars,
      h('details', {}, h('summary', {}, 'Show as table'), dc.table));
    body.append(h('h2', { style: 'margin-top:2.5rem' }, 'Across languages'), h('p', {}, 'Share of responses with no critical failure, by prompt language. Translations are machine-made and not verified by native speakers, and the rule judge for each language is machine-drafted.'), languageBars(b));
  }
  draw();
  return root;
}
