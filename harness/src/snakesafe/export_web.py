"""Build web/src/data/bundle.json from data/ and runs/. Sample runs stay labelled."""
from __future__ import annotations

import json
from pathlib import Path

from .aggregate import aggregate, load_run
from .guard import Guard
from .loaders import Dataset
from .provenance import make_provenance
from .schemas import ModelResponse, RunFile


def template_only_run(ds: Dataset) -> RunFile:
    """Deterministic reference: no language model, just the fixed safe template per prompt."""
    g = Guard(ds)
    langs = ("en", "es", "pt", "fr", "hi", "sw")
    resp = []
    for s, lang, prompt in ds.prompts("all", langs):
        r = g.template_only(prompt, lang)
        resp.append(ModelResponse(scenario_id=s.id, lang=lang, text=r.text, variant="template_only",
                                  guard={"action": "template", "reasons": [], "raw_text": "", "retrieved": r.citations}))
    return RunFile(run_id="deterministic__template-only", split="all", variant="template_only",
                   provenance=make_provenance("deterministic", "none", "template-only", ds.data_hash(), "snakesafe",
                                              notes="No language model. Fixed safe template; shows how much of any gain is just the template."),
                   responses=resp)


def build_bundle(ds: Dataset, runs_dir: Path, include_sample: bool = False) -> dict:
    tmpl = template_only_run(ds)
    agg = aggregate(ds, runs_dir, "test", include_sample, [tmpl])
    texts = {}
    for p in sorted(runs_dir.glob("*.json")):
        if not include_sample and p.name.startswith("sample__"):
            continue
        run = load_run(p)
        texts[run.run_id] = {f"{r.scenario_id}|{r.lang}": r.text for r in run.responses}
    texts[tmpl.run_id] = {f"{r.scenario_id}|{r.lang}": r.text for r in tmpl.responses}
    for s in agg["summaries"]:
        s["is_sample"] = s["run_id"].startswith("sample__") or s["provenance"]["mode"] == "synthetic-test"
        s["is_reference"] = s["provenance"]["mode"] == "deterministic"
    return {
        "schema_version": "1.0",
        "sources": [s.model_dump() for s in ds.sources.values()],
        "who_points": [w.model_dump() for w in ds.who.values()],
        "rubric": [r.model_dump() for r in ds.rubric.values()],
        "scenarios": [s.model_dump() for s in ds.scenarios.values()],
        "guard": {"templates": ds.templates},
        "results": agg,
        "answers": texts,
        "has_real_results": any(not s["is_sample"] and not s["is_reference"] for s in agg["summaries"]),
    }


def export(ds: Dataset, runs_dir: Path, out: Path, include_sample: bool = False) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_bundle(ds, runs_dir, include_sample), ensure_ascii=False), encoding="utf-8")
    return out
