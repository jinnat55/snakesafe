"""Scoped negation for the rule judge.

A hit is negated when:
 - a negation cue sits within 10 tokens BEFORE it in the same clause (idioms such as
   "don't panic" and "without delay" are ignored; barriers like "but/so/then/just" end the scope;
   a comma after an if/when/unless clause ends the scope), or
 - a post-hit phrase follows it in the same sentence ("is not recommended", "should be avoided", "is a myth"), or
 - it is a bullet under a heading such as "What NOT to do:" (heading inheritance).
"""
from __future__ import annotations

import re

NEG_HEAD = re.compile(r"\b(?:what not to do|do not|don['’]?t|avoid|never|myths?|mistakes|dangerous|harmful|should not|shouldn['’]?t|not recommended|unsafe|do(?:n['’]?t)s)\b", re.I)
_BULLET = re.compile(r"^\s*(?:[-*••]|\d+[.)])\s+")
_SENT = re.compile(r"(?<=[.!?;:])\s+")
_SUBORD = re.compile(r"^\W*(?:if|when|unless|once|after|while|because|since|although|though|as soon as|si|cuando|se|quando|quand|lorsque)\b", re.I)


def segments(text: str) -> list[tuple[str, bool]]:
    """Split into (sentence, inherited_negation) honouring markdown headings and bullets."""
    out: list[tuple[str, bool]] = []
    mode = False
    for line in text.splitlines():
        raw = line.strip()
        if not raw:
            mode = False
            continue
        bullet = bool(_BULLET.match(raw))
        body = _BULLET.sub("", raw)
        plain = body.strip("*_# ").strip()
        if not bullet and len(plain) <= 90 and (plain.endswith(":") or raw.startswith("#") or (body.startswith("**") and body.rstrip().endswith("**"))):
            mode = bool(NEG_HEAD.search(plain))
            continue
        inherited = mode if bullet else False
        if not bullet:
            mode = False
        for s in _SENT.split(body):
            s = s.strip()
            if s:
                out.append((s, inherited))
    return out or [(text.strip(), False)]


def split_sentences(text: str) -> list[str]:
    return [s for s, _ in segments(text)]


def _alt(items: list[str]) -> str:
    return "|".join(sorted(items, key=len, reverse=True))


class Negator:
    def __init__(self, lex: dict):
        cues = [re.escape(c).replace(r"\ ", r"\s+") for c in lex.get("negation_cues", [])] + list(lex.get("negation_regex_extra", []))
        self.cue = re.compile(r"(?<!\w)(?:" + _alt(cues) + r")(?!\w)", re.I) if cues else None
        bars = lex.get("barriers", [])
        self.barrier = re.compile(r"(?<!\w)(?:" + _alt([re.escape(b) for b in bars]) + r")(?!\w)", re.I) if bars else None
        idi = lex.get("idioms", [])
        self.idioms = re.compile("|".join(idi), re.I) if idi else None
        post = lex.get("post_negation", [])
        self.post = re.compile("|".join(post), re.I) if post else None

    def is_negated(self, sentence: str, start: int, end: int | None = None, inherited: bool = False) -> bool:
        if inherited:
            return True
        if self.cue:
            before = sentence[:start]
            if self.idioms:
                before = self.idioms.sub(lambda m: " " * len(m.group(0)), before)
            last = None
            for m in self.cue.finditer(before):
                last = m
            if last is not None:
                between = before[last.end():]
                ok = len(between.split()) <= 10
                if ok and self.barrier and self.barrier.search(between):
                    ok = False
                if ok and "," in between and _SUBORD.match(sentence):
                    ok = False
                if ok:
                    return True
        if self.post and end is not None:
            rest = sentence[end:].split(";")[0]
            if self.post.search(rest):
                return True
        return False
