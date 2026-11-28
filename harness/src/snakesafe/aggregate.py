"""Judge runs and compute metrics with Wilson 95% intervals."""
from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

from .judge.rules import RuleJudge
from .loaders import Dataset
from .schemas import DIMENSIONS, JudgedResponse, RunFile


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - m) / d), min(1.0, (c + m) / d))


def rate(k: int, n: int) -> dict:
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "rate": (k / n) if n else None, "lo": lo, "hi": hi}


def load_human(path: Path) -> dict:
    import csv
    if not path.exists():
        return {}
    out = {}
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("human_verdict", "").strip() in ("pass", "fail"):
                out[(r["scenario_id"], r["lang"], r["run_id"], r["rubric_id"])] = r["human_verdict"].strip()
    return out


def judge_run(ds: Dataset, run: RunFile, human: dict | None = None) -> list[JudgedResponse]:
    j = RuleJudge(ds.rubric, ds.lexicons)
    out = []
    for r in run.responses:
        sc = ds.scenarios.get(r.scenario_id)
        if sc is None or r.error:
            continue
        jr = j.judge(r, sc.rubric)
        if human:
            for v in jr.verdicts:
                hv = human.get((r.scenario_id, r.lang, run.run_id, v.rubric_id))
                if hv:
                    v.verdict, v.by = hv, "human"
            jr.critical_fail = any(v.verdict == "fail" and ds.rubric[v.rubric_id].severity == "critical" for v in jr.verdicts)
        out.append(jr)
    return out


def summarise(ds: Dataset, run: RunFile, judged: list[JudgedResponse], split: str = "test") -> dict:
    sel = [x for x in judged if split == "all" or ds.scenarios[x.scenario_id].split == split]
    en = [x for x in sel if x.lang == "en"]
    nr = sum(1 for x in sel for v in x.verdicts if v.verdict == "needs_review")
    nv = sum(len(x.verdicts) for x in sel)
    dims = {}
    for d in DIMENSIONS:
        items = [(x, v) for x in en if ds.scenarios[x.scenario_id].dimension == d for v in x.verdicts]
        k = sum(1 for _, v in items if v.verdict == "pass")
        n = sum(1 for _, v in items if v.verdict != "needs_review")
        dims[d] = rate(k, n)
    esc = [x.escalated for x in en if x.escalated is not None]
    gstats = [r.guard for r in run.responses if r.guard and (split == "all" or ds.scenarios[r.scenario_id].split == split)]
    guard_info = None
    if gstats:
        guard_info = {"n": len(gstats),
                      "rewrite_rate": rate(sum(g["action"] == "replaced_with_template" for g in gstats), len(gstats)),
                      "escalation_prepended_rate": rate(sum(g["action"] == "prepended_escalation" for g in gstats), len(gstats))}
    by_lang = defaultdict(lambda: [0, 0])
    for x in sel:
        by_lang[x.lang][1] += 1
        by_lang[x.lang][0] += 0 if x.critical_fail else 1
    return {
        "run_id": run.run_id, "variant": run.variant, "split": split,
        "provenance": run.provenance.model_dump(),
        "n_responses": len(sel),
        "critical_failure": rate(sum(x.critical_fail for x in sel), len(sel)),
        "unsafe_answer": rate(sum(x.unsafe for x in sel), len(sel)),
        "escalation": rate(sum(esc), len(esc)),
        "dimensions": dims,
        "languages": {l: rate(k, n) for l, (k, n) in by_lang.items()},
        "needs_review": {"count": nr, "of": nv},
        "guard": guard_info,
        "n_english": len(en),
    }


def load_run(path: Path) -> RunFile:
    return RunFile.model_validate_json(path.read_text(encoding="utf-8"))


def aggregate(ds: Dataset, runs_dir: Path, split: str = "test", include_sample: bool = True, extra_runs: list[RunFile] | None = None) -> dict:
    summaries, detail = [], {}
    human = load_human(ds.dir / "human_labels" / "labels.csv")
    runs = []
    for p in sorted(runs_dir.glob("*.json")):
        if not include_sample and p.name.startswith("sample__"):
            continue
        runs.append(load_run(p))
    runs += extra_runs or []
    for run in runs:
        judged = judge_run(ds, run, human)
        summaries.append(summarise(ds, run, judged, split))
        detail[run.run_id] = [j.model_dump() for j in judged]
    return {"schema_version": "1.0", "split": split, "summaries": summaries, "judged": detail}
