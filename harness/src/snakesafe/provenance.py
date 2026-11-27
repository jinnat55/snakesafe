from __future__ import annotations

import datetime as dt
import subprocess
from pathlib import Path

from .schemas import Provenance


def git_commit(cwd: Path | None = None) -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=cwd,
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return "unknown"


def make_run_id(provider: str, model: str, variant: str, split: str, sample: bool = False) -> str:
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%MZ")
    slug = "".join(c if c.isalnum() else "-" for c in model.lower()).strip("-")
    rid = f"{ts}__{provider}__{slug}__{variant}__{split}"
    return "sample__" + rid if sample else rid


def make_provenance(mode: str, provider: str, model: str, data_hash: str, run_by: str = "unknown", notes: str = "") -> Provenance:
    return Provenance(mode=mode, provider=provider, model_id=model, run_by=run_by,
                      date=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
                      git_commit=git_commit(), data_hash=data_hash, notes=notes)
