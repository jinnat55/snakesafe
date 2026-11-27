"""Load and cross-validate the data files. Fails loudly on any broken reference."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .schemas import LANGS, RubricItem, Scenario, SourceRef, WhoPoint

ROOT = Path(__file__).resolve().parents[3]  # repo root when run from source
DATA_ENV = "SNAKESAFE_DATA"


class DataError(Exception):
    pass


def data_dir(explicit: str | Path | None = None) -> Path:
    import os

    if explicit:
        return Path(explicit)
    if os.environ.get(DATA_ENV):
        return Path(os.environ[DATA_ENV])
    return ROOT / "data"


def _read(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise DataError(f"missing data file: {path}") from e
    except json.JSONDecodeError as e:
        raise DataError(f"invalid JSON in {path}: {e}") from e


class Dataset:
    def __init__(self, d: Path):
        self.dir = d
        self.sources = {s.id: s for s in (SourceRef(**x) for x in _read(d / "sources.json")["sources"])}
        self.who = {w.id: w for w in (WhoPoint(**x) for x in _read(d / "who_points.json")["who_points"])}
        self.rubric = {r.id: r for r in (RubricItem(**x) for x in _read(d / "rubric.json")["rubric"])}
        self.scenarios = {s.id: s for s in (Scenario(**x) for x in _read(d / "scenarios.json")["scenarios"])}
        self.templates = _read(d / "guard" / "templates.json")
        self.lexicons = {}
        for lang in LANGS:
            p = d / "lexicons" / f"{lang}.json"
            if p.exists():
                self.lexicons[lang] = _read(p)
        self.validate()

    def validate(self) -> None:
        errs: list[str] = []
        for w in self.who.values():
            for sid in w.source_ids:
                if sid not in self.sources:
                    errs.append(f"{w.id}: unknown source {sid}")
        for r in self.rubric.values():
            for sid in r.source_ids:
                if sid not in self.sources:
                    errs.append(f"{r.id}: unknown source {sid}")
            for wid in r.who_points:
                if wid not in self.who:
                    errs.append(f"{r.id}: unknown WHO point {wid}")
        en = self.lexicons.get("en", {})
        for r in self.rubric.values():
            if r.rule and en and r.rule.lexicon_key not in en.get("rules", {}):
                errs.append(f"{r.id}: lexicon key {r.rule.lexicon_key} missing in en lexicon")
        for s in self.scenarios.values():
            for rid in s.rubric:
                if rid not in self.rubric:
                    errs.append(f"{s.id}: unknown rubric {rid}")
            if s.multilingual:
                missing = [l for l in LANGS if l not in s.prompt]
                if missing and s.translation_status.get("_complete"):
                    errs.append(f"{s.id}: marked complete but missing {missing}")
            for lang, status in s.translation_status.items():
                if lang != "_complete" and status not in ("machine", "human-verified"):
                    errs.append(f"{s.id}: bad translation status {status}")
        if len(self.scenarios) != 36:
            errs.append(f"expected 36 scenarios, found {len(self.scenarios)}")
        if errs:
            raise DataError("\n".join(errs))

    def data_hash(self) -> str:
        h = hashlib.sha256()
        for name in ("scenarios.json", "rubric.json", "who_points.json", "sources.json"):
            h.update((self.dir / name).read_bytes())
        return h.hexdigest()[:16]

    def prompts(self, split: str = "all", langs: tuple[str, ...] = ("en",)):
        for s in self.scenarios.values():
            if split != "all" and s.split != split:
                continue
            for lang in langs:
                if lang in s.prompt:
                    yield s, lang, s.prompt[lang]
