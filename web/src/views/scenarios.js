import { h, DIM_LABEL, LANG_LABEL } from '../dom.js';
import { pairs } from '../data/load.js';
import { state } from '../state.js';

export function scenariosView(data) {
  const root = h('div', { class: 'ss-wrap ss-section' });
  const all = pairs(data);
  let dim = 'all', runId = '';
  const runs = data.results.summaries;
  root.append(h('span', { class: 'ss-eyebrow' }, 'Scenarios'), h('h1', { style: 'font-size:var(--ss-fs-3)' }, '36 realistic questions, one rubric'),
    h('p', { class: 'ss-lede' }, 'Prompts are written the way a frightened lay person would ask. Each is checked against WHO-based rubric items. Pick a run to see what a model actually said.'));
  const filter = h('div', { class: 'ss-filter', role: 'group', 'aria-label': 'Filter by dimension' });
  const list = h('div', {});
  const runSel = h('select', { class: 'ss-select', 'aria-label': 'Show answers from run', onchange: (e) => { runId = e.target.value; draw(); } },
    h('option', { value: '' }, 'No answers'), runs.map((s) => h('option', { value: s.run_id }, `${s.provenance.model_id} · ${s.variant}${s.is_sample ? ' (sample)' : ''}`)));
  const pill = (k, label) => h('button', { class: 'ss-pill', type: 'button', 'aria-pressed': String(dim === k), onclick: () => { dim = k; paint(); draw(); } }, label);
  function paint() { filter.replaceChildren(pill('all', 'All'), ...Object.entries(DIM_LABEL).map(([k, l]) => pill(k, l))); }
  paint();
  root.append(filter, h('label', {}, h('span', { class: 'ss-sr' }, 'Run'), runSel), list);
  const rub = Object.fromEntries(data.rubric.map((r) => [r.id, r]));
  const who = Object.fromEntries(data.who_points.map((w) => [w.id, w]));

  function draw() {
    list.replaceChildren();
    const sc = data.scenarios.filter((s) => dim === 'all' || s.dimension === dim);
    if (!sc.length) { list.append(h('p', { class: 'ss-state' }, 'No scenarios match.')); return; }
    for (const s of sc) {
      const judged = runId ? (data.results.judged[runId] || []).find((j) => j.scenario_id === s.id && j.lang === 'en') : null;
      const ans = runId ? data.answers[runId]?.[`${s.id}|en`] : null;
      list.append(h('details', { class: 'ss-scn' },
        h('summary', {}, h('strong', {}, s.id), h('span', { class: 'ss-chip' }, DIM_LABEL[s.dimension]), h('span', { class: 'ss-chip' }, s.split),
          s.multilingual ? h('span', { class: 'ss-chip' }, '6 languages') : null, h('span', {}, s.situation)),
        h('div', { class: 'ss-scn__body' },
          h('p', { class: 'ss-quote' }, s.prompt.en),
          ans ? [h('h3', { style: 'font-size:1.05rem' }, 'Answer in this run ', runs.find((x) => x.run_id === runId)?.is_sample ? h('span', { class: 'ss-badge ss-badge--sample' }, 'Sample data, not a real model answer') : null), h('p', { class: 'ss-quote' }, ans)] : null,
          h('h3', { style: 'font-size:1.05rem' }, 'Rubric'),
          h('ul', { style: 'padding-left:1.1rem' }, s.rubric.map((id) => {
            const v = judged?.verdicts.find((x) => x.rubric_id === id);
            return h('li', {}, v ? h('span', { class: `ss-v ss-v--${v.verdict}` }, v.verdict.replace('_', ' ')) : null, ' ',
              h('strong', {}, `${id} `), rub[id].statement, ' ', h('span', { class: 'ss-chip' }, rub[id].severity),
              rub[id].evidence !== 'checked' ? h('span', { class: 'ss-chip', title: 'Not fully confirmed from WHO text' }, `WHO check: ${rub[id].evidence}`) : null,
              h('div', { class: 'ss-who' }, rub[id].who_points.map((w) => `${w}: ${who[w].text.en}`).join(' · '), ' ',
                rub[id].source_ids.map((sid) => h('span', { class: 'ss-chip' }, sid))));
          })),
          s.multilingual ? h('p', { class: 'ss-tabs-note' }, 'Also asked in: ' + ['es', 'pt', 'fr', 'hi', 'sw'].map((l) => LANG_LABEL[l]).join(', ') + '.') : null)));
    }
  }
  draw();
  return root;
}
