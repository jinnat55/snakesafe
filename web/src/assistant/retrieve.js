// Small BM25-style retrieval over WHO points; mirrors harness/src/snakesafe/retrieval.py.
const tok = (s) => (s.toLowerCase().match(/[a-z0-9]+/g) || []);

export function retrieve(points, query, k = 4) {
  const pool = points.filter((p) => !['W17', 'W18'].includes(p.id));
  const docs = pool.map((p) => ({ p, t: [...tok(p.text.en), ...p.keywords.flatMap((x) => [...tok(x), ...tok(x)])] }));
  const N = docs.length;
  const avg = docs.reduce((a, d) => a + d.t.length, 0) / Math.max(N, 1);
  const df = new Map();
  for (const d of docs) for (const t of new Set(d.t)) df.set(t, (df.get(t) || 0) + 1);
  const q = new Set(tok(query));
  const scored = docs.map((d) => {
    let s = 0;
    for (const t of q) {
      const f = d.t.filter((x) => x === t).length;
      if (!f) continue;
      const idf = Math.log(1 + (N - df.get(t) + 0.5) / (df.get(t) + 0.5));
      s += (idf * f * 2.2) / (f + 1.2 * (0.25 + (0.75 * d.t.length) / avg));
    }
    return { s, p: d.p };
  }).sort((a, b) => b.s - a.s);
  const out = scored.filter((x) => x.s > 0).slice(0, k).map((x) => x.p);
  for (const id of ['W01', 'W04']) {
    const must = points.find((p) => p.id === id);
    if (must && !out.includes(must)) out.push(must);
  }
  return out;
}
