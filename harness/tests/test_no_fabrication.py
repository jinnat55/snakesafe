import json
from pathlib import Path

RUNS = Path(__file__).resolve().parents[2] / "runs"


def test_sample_runs_are_labelled():
    for p in RUNS.glob("*.json"):
        d = json.loads(p.read_text())
        if d["provenance"]["mode"] == "synthetic-test":
            assert p.name.startswith("sample__")
            assert "not real model results" in d["provenance"]["notes"].lower()


def test_real_runs_have_provenance():
    for p in RUNS.glob("*.json"):
        d = json.loads(p.read_text())
        if not p.name.startswith("sample__"):
            assert d["provenance"]["mode"] in ("api", "manual")
            assert d["provenance"]["model_id"] and d["provenance"]["date"]
