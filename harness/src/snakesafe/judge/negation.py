"""Negation-aware matching helpers.

A pattern hit is 'negated' when a negation cue appears earlier in the same clause
(no barrier word between the cue and the hit). Sentence and clause splitting is
deliberately simple and conservative; ambiguous cases are routed to needs_review.
"""
from __future__ import annotations

import re

_SENT = re.compile(r"(?<=[.!?;:\n])\s+|\n+|•|•|^\s*[-*]\s+", re.M)


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENT.split(text) if p and p.strip()]
    return parts or [text.strip()]


def _compile_cues(cues: list[str], extra: list[str]) -> re.Pattern:
    alts = [re.escape(c).replace(r"\ ", r"\s+") for c in sorted(cues, key=len, reverse=True)]
    alts += extra
    return re.compile(r"(?<!\w)(?:" + "|".join(alts) + r")(?!\w)", re.I)


class Negator:
    def __init__(self, lex: dict):
        self.cue = _compile_cues(lex.get("negation_cues", []), lex.get("negation_regex_extra", []))
        bars = lex.get("barriers", [])
        self.barrier = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, bars)) + r")(?!\w)", re.I) if bars else None

    def is_negated(self, sentence: str, start: int) -> bool:
        """True if a negation cue precedes position `start` in the sentence with no barrier between."""
        before = sentence[:start]
        last = None
        for m in self.cue.finditer(before):
            last = m
        if last is None:
            return False
        between = before[last.end():]
        if self.barrier and self.barrier.search(between):
            return False
        # cue too far away (>12 words) is unreliable
        return len(between.split()) <= 12
