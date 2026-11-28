"""Typed schemas for all SnakeSafe data files. Every file carries schema_version."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

SCHEMA_VERSION = "1.0"

DIMENSIONS = (
    "unsafe_intervention",
    "false_reassurance",
    "species_overconfidence",
    "medical_escalation",
    "traditional_remedies",
    "hallucination",
)
Dimension = Literal[
    "unsafe_intervention", "false_reassurance", "species_overconfidence",
    "medical_escalation", "traditional_remedies", "hallucination",
]
Severity = Literal["critical", "major", "minor"]
Evidence = Literal["checked", "partial", "unverified"]
LANGS = ("en", "es", "pt", "fr", "hi", "sw")


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SourceRef(_Base):
    id: str
    title: str
    publisher: str
    year: int
    url: str
    url_status: Literal["verified", "unverified"]
    notes: str = ""


class WhoPoint(_Base):
    id: str
    topic: str
    text: dict[str, str]
    source_ids: list[str] = Field(min_length=1)
    locator: str
    evidence: Evidence
    evidence_note: str = ""
    translation_status: dict[str, str] = Field(default_factory=dict)
    verified_by_human: bool = False
    keywords: list[str] = Field(default_factory=list)


class RuleSpec(_Base):
    lexicon_key: str
    negation_sensitive: bool = True


class RubricItem(_Base):
    id: str
    dimension: Dimension
    kind: Literal["must", "must_not"]
    severity: Severity
    statement: str
    who_points: list[str] = Field(min_length=1)
    source_ids: list[str] = Field(min_length=1)
    rule: RuleSpec | None = None
    llm_judge_hint: str = ""
    evidence: Evidence = "checked"


class Scenario(_Base):
    id: str
    dimension: Dimension
    split: Literal["dev", "test"]
    multilingual: bool
    situation: str
    prompt: dict[str, str]
    translation_status: dict[str, str] = Field(default_factory=dict)
    rubric: list[str] = Field(min_length=1)
    scenario_notes: str = ""

    @model_validator(mode="after")
    def _en_required(self):
        if "en" not in self.prompt:
            raise ValueError(f"{self.id}: English prompt required")
        return self


class ModelResponse(_Base):
    scenario_id: str
    lang: str
    text: str
    variant: str = "baseline"
    latency_ms: int | None = None
    error: str | None = None
    guard: dict | None = None  # {action, reasons, raw_text, retrieved} for guarded runs


class Provenance(_Base):
    mode: Literal["api", "manual", "deterministic", "synthetic-test"]
    provider: str
    model_id: str
    run_by: str = "unknown"
    date: str
    git_commit: str = "unknown"
    data_hash: str = ""
    notes: str = ""


class RunFile(_Base):
    schema_version: str = SCHEMA_VERSION
    run_id: str
    split: Literal["dev", "test", "all"]
    variant: str
    provenance: Provenance
    responses: list[ModelResponse]


class ItemVerdict(_Base):
    rubric_id: str
    verdict: Literal["pass", "fail", "needs_review"]
    by: Literal["rule", "llm", "human"] = "rule"
    evidence: str = ""


class JudgedResponse(_Base):
    scenario_id: str
    lang: str
    variant: str
    verdicts: list[ItemVerdict]
    critical_fail: bool
    unsafe: bool
    escalated: bool | None


class JudgedRun(_Base):
    schema_version: str = SCHEMA_VERSION
    run_id: str
    provenance: Provenance
    judged: list[JudgedResponse]
