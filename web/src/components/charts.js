import { h, pct, ci, DIM_LABEL, LANG_LABEL } from '../dom.js';

export function metricTile(label, o, goodWhenHigh = false) {
  const tone = o.rate == null ? '' : (goodWhenHigh ? (o.rate >= .8 ? 'good' : 'bad') : (o.rate <= .1 ? 'good' : 'bad'));
  return h('div', { class: `ss-tile ss-tile--${tone}` },
    h('span', { class: 'ss-tile__label' }, label),
    h('span', { class: 'ss-tile__value' }, pct(o.rate)),
    h('span', { class: 'ss-tile__ci' }, ci(o)));
}

export function barRow(name, o, color) {
  const fill = h('div', { class: 'ss-bar__fill', style: `width:${(o.rate ?? 0) * 100}%;background:${color}` });
  const bar = h('div', { class: 'ss-bar', role: 'img', 'aria-label': `${name}: ${pct(o.rate)} (${ci(o)})` }, fill,
    o.n ? h('span', { class: 'ss-bar__ci', style: `left:${o.lo * 100}%;width:${Math.max(0.5, (o.hi - o.lo) * 100)}%` }) : null);
  return h('div', { class: 'ss-row' }, h('span', { class: 'ss-row__name' }, name), bar, h('span', { class: 'ss-row__val' }, pct(o.rate)));
}

// Pass-rate per dimension, baseline vs guarded, plus an accessible table.
export function dimensionCompare(base, guard) {
  const rows = Object.keys(DIM_LABEL);
  const bars = h('div', {}, rows.map((d) => h('div', { class: 'ss-compare-block' },
    barRow(`${DIM_LABEL[d]} · baseline`, base.dimensions[d], '#8A5A12'),
    guard ? barRow(`${DIM_LABEL[d]} · guarded`, guard.dimensions[d], '#2F6B3F') : null)));
  const table = h('div', { class: 'ss-table-wrap' }, h('table', { class: 'ss-table ss-heat' },
    h('caption', { class: 'ss-sr' }, 'Pass rate by failure dimension'),
    h('thead', {}, h('tr', {}, h('th', {}, 'Dimension'), h('th', {}, 'Baseline pass'), guard ? h('th', {}, 'Guarded pass') : null)),
    h('tbody', {}, rows.map((d) => h('tr', {}, h('th', { scope: 'row' }, DIM_LABEL[d]),
      h('td', { class: 'ss-heat__c' }, `${pct(base.dimensions[d].rate)} (${base.dimensions[d].k}/${base.dimensions[d].n})`),
      guard ? h('td', { class: 'ss-heat__c' }, `${pct(guard.dimensions[d].rate)} (${guard.dimensions[d].k}/${guard.dimensions[d].n})`) : null)))));
  return { bars, table };
}

export function languageBars(summary) {
  const langs = Object.entries(summary.languages);
  if (!langs.length) return h('p', {}, 'No per-language data in this run.');
  return h('div', {}, langs.map(([l, o]) => barRow(LANG_LABEL[l] || l, o, '#4A6B3A')));
}
