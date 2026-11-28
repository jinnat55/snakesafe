import bundled from './bundle.json';

export async function loadData() {
  const q = new URLSearchParams(location.search).get('data');
  if (!q) return validate(bundled);
  try {
    const r = await fetch(q);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return validate(await r.json());
  } catch (e) {
    throw new Error(`Could not load results from ?data= (${e.message}).`);
  }
}

export function validate(d) {
  if (!d || d.schema_version !== '1.0' || !Array.isArray(d.scenarios) || !d.results) {
    throw new Error('Results file is missing or has an unexpected format.');
  }
  return d;
}

// Group summaries into baseline/guarded pairs per model.
export function pairs(data) {
  const by = {};
  for (const s of data.results.summaries) {
    const key = `${s.provenance.provider}|${s.provenance.model_id}`;
    (by[key] ||= { key, model: s.provenance.model_id, provider: s.provenance.provider, sample: !!s.is_sample, reference: !!s.is_reference, runs: {} }).runs[s.variant] = s;
  }
  return Object.values(by);
}
