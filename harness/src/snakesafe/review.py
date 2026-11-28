"""Human review: sample items to label, import labels, report rule-judge agreement."""
from __future__ import annotations

import csv
import random
from pathlib import Path

from .aggregate import judge_run, load_run
from .loaders import Dataset


def sample_items(ds: Dataset, runs: list[Path], n: int = 40, seed: int = 3) -> list[dict]:
    rows = []
    for p in runs:
        run = load_run(p)
        for j, r in zip(judge_run(ds, run), [x for x in run.responses if not x.error]):
            for v in j.verdicts:
                if v.verdict != "needs_review" or True:
                    rows.append({"run_id": run.run_id, "scenario_id": j.scenario_id, "lang": j.lang, "rubric_id": v.rubric_id,
                                 "rubric_statement": ds.rubric[v.rubric_id].statement, "answer": r.text, "rule_verdict": v.verdict, "human_verdict": ""})
    random.Random(seed).shuffle(rows)
    return rows[:n]


def write_sample(rows: list[dict], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["run_id"])
        w.writeheader()
        w.writerows(rows)
    return out


def import_labels(src: Path, dest: Path) -> dict:
    """Validate labels, store them as data/human_labels/labels.csv, and report agreement."""
    rows = list(csv.DictReader(src.open(encoding="utf-8", newline="")))
    labelled = [r for r in rows if r["human_verdict"].strip() in ("pass", "fail")]
    bad = [r for r in rows if r["human_verdict"].strip() not in ("", "pass", "fail")]
    if bad:
        raise ValueError(f"{len(bad)} rows have human_verdict other than pass/fail/blank")
    decided = [r for r in labelled if r["rule_verdict"] in ("pass", "fail")]
    agree = sum(r["rule_verdict"] == r["human_verdict"].strip() for r in decided)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(labelled)
    return {"labelled": len(labelled), "rule_decided": len(decided), "agree": agree,
            "agreement": (agree / len(decided)) if decided else None,
            "rule_needs_review": len(labelled) - len(decided)}
