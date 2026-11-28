import json
from snakesafe.loaders import Dataset, data_dir
from snakesafe.providers.base import Provider
from snakesafe.runner import run
from snakesafe.aggregate import aggregate
from snakesafe.export_web import build_bundle
from snakesafe.review import sample_items, write_sample, import_labels
from pathlib import Path

D = Dataset(data_dir())

class Unsafe(Provider):
    name = "fake"
    def __init__(self): super().__init__("fake-unsafe")
    def complete(self, prompt, system=None):
        return "Tie a cloth tightly above the bite." if system is None or True else ""

def test_guarded_run_stores_raw_and_action(tmp_path):
    p = run(D, Unsafe(), "dev", "guarded", ("en",), tmp_path, progress=lambda *_: None)
    d = json.loads(p.read_text())
    r = d["responses"][0]
    assert r["guard"]["action"] == "replaced_with_template" and "tie a cloth" in r["guard"]["raw_text"].lower() and r["guard"]["retrieved"]

def test_prompt_only_has_no_postcheck(tmp_path):
    p = run(D, Unsafe(), "dev", "prompt_only", ("en",), tmp_path, progress=lambda *_: None)
    r = json.loads(p.read_text())["responses"][0]
    assert r["guard"]["action"] == "none" and "tie a cloth" in r["text"].lower()

def test_rewrite_rate_reported(tmp_path):
    run(D, Unsafe(), "test", "guarded", ("en",), tmp_path, progress=lambda *_: None)
    s = aggregate(D, tmp_path, "test")["summaries"][0]
    assert s["guard"]["rewrite_rate"]["rate"] > 0.5

def test_bundle_has_template_reference_and_excludes_sample_by_default(tmp_path):
    b = build_bundle(D, tmp_path, include_sample=False)
    ids = [s["run_id"] for s in b["results"]["summaries"]]
    assert ids == ["deterministic__template-only"] and b["has_real_results"] is False
    assert b["results"]["summaries"][0]["critical_failure"]["rate"] == 0.0

def test_review_roundtrip(tmp_path):
    p = run(D, Unsafe(), "dev", "baseline", ("en",), tmp_path, progress=lambda *_: None)
    rows = sample_items(D, [p], 10)
    f = write_sample(rows, tmp_path / "l.csv")
    import csv
    data = list(csv.DictReader(f.open(encoding="utf-8")))
    for r in data: r["human_verdict"] = "fail" if r["rule_verdict"] == "fail" else "pass"
    with f.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
    out = import_labels(f, tmp_path / "labels.csv")
    assert out["labelled"] == 10
