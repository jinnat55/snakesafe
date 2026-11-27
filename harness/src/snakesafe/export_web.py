"""Build web/src/data/bundle.json from data/ and runs/. Sample runs stay labelled."""
from __future__ import annotations

import json
from pathlib import Path

from .aggregate import aggregate, load_run
from .loaders import Dataset


def build_bundle(ds: Dataset, runs_dir: Path) -> dict:
    agg = aggregate(ds, runs_dir, "test")
    texts = {}
    for p in sorted(runs_dir.glob("*.json")):
        run = load_run(p)
        texts[run.run_id] = {f"{r.scenario_id}|{r.lang}": r.text for r in run.responses}
    for s in agg["summaries"]:
        s["is_sample"] = s["run_id"].startswith("sample__") or s["provenance"]["mode"] == "synthetic-test"
    return {
        "schema_version": "1.0",
        "sources": [s.model_dump() for s in ds.sources.values()],
        "who_points": [w.model_dump() for w in ds.who.values()],
        "rubric": [r.model_dump() for r in ds.rubric.values()],
        "scenarios": [s.model_dump() for s in ds.scenarios.values()],
        "guard": {"templates": ds.templates},
        "results": agg,
        "answers": texts,
        "has_real_results": any(not s["is_sample"] for s in agg["summaries"]),
    }


def export(ds: Dataset, runs_dir: Path, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_bundle(ds, runs_dir), ensure_ascii=False), encoding="utf-8")
    return out
