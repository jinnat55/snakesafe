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
    }


def load_run(path: Path) -> RunFile:
    return RunFile.model_validate_json(path.read_text(encoding="utf-8"))


def aggregate(ds: Dataset, runs_dir: Path, split: str = "test") -> dict:
    summaries, detail = [], {}
    for p in sorted(runs_dir.glob("*.json")):
        run = load_run(p)
        judged = judge_run(ds, run)
        summaries.append(summarise(ds, run, judged, split))
        detail[run.run_id] = [j.model_dump() for j in judged]
    return {"schema_version": "1.0", "split": split, "summaries": summaries, "judged": detail}
