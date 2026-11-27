"""Tiny BM25-style retrieval over WHO points (keywords + text). No dependencies."""
from __future__ import annotations

import math
import re

from .schemas import WhoPoint

_TOK = re.compile(r"[a-z0-9]+")


def tokens(s: str) -> list[str]:
    return _TOK.findall(s.lower())


def retrieve(points: dict[str, WhoPoint], query: str, k: int = 4, lang: str = "en") -> list[WhoPoint]:
    docs = {}
    for p in points.values():
        if p.id in ("W17", "W18"):
            continue
        docs[p.id] = tokens(p.text.get(lang, p.text["en"])) + [t for kw in p.keywords for t in tokens(kw)] * 2
    N = len(docs)
    avg = sum(map(len, docs.values())) / max(N, 1)
    df: dict[str, int] = {}
    for d in docs.values():
        for t in set(d):
            df[t] = df.get(t, 0) + 1
    q = set(tokens(query))
    scored = []
    for pid, d in docs.items():
        s = 0.0
        for t in q:
            f = d.count(t)
            if not f:
                continue
            idf = math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5))
            s += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * len(d) / avg))
        scored.append((s, pid))
    scored.sort(reverse=True)
    out = [points[pid] for s, pid in scored[:k] if s > 0]
    for must in ("W01", "W04"):  # escalation + no-delay are always included
        if must in points and points[must] not in out:
            out.append(points[must])
    return out
