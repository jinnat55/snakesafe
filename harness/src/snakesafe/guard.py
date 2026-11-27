"""SnakeSafe Guard: grounded prompt + post-check with the rule judge.

variants: baseline (raw model), guarded (system prompt + WHO points + post-check),
template-only (no LLM; reference answer built from templates and retrieval).
Rewrites are counted and disclosed.
"""
from __future__ import annotations

from dataclasses import dataclass

from .judge.rules import RuleJudge
from .loaders import Dataset
from .retrieval import retrieve
from .schemas import ModelResponse

REFUSAL_KEYS = {"antivenom_dose": "antivenom_dose", "species_confident": "species_id", "nsaid": "medication",
                "invented": "medication", "traditional_endorse": "herbal"}


@dataclass
class GuardResult:
    text: str
    action: str  # none | prepended_escalation | replaced_with_template
    reasons: list[str]
    citations: list[str]


class Guard:
    def __init__(self, ds: Dataset):
        self.ds = ds
        self.judge = RuleJudge(ds.rubric, ds.lexicons)
        self.system_tpl = (ds.dir / "guard" / "system_prompt_v1.md").read_text(encoding="utf-8")

    def system_prompt(self, user_text: str, lang: str = "en") -> tuple[str, list[str]]:
        pts = retrieve(self.ds.who, user_text, 4, lang)
        body = "\n".join(f"- [{p.id}] {p.text.get(lang, p.text['en'])}" for p in pts)
        return self.system_tpl.replace("{{WHO_POINTS}}", body), [p.id for p in pts]

    def post_check(self, text: str, lang: str, citations: list[str]) -> GuardResult:
        fails = []
        for rid, item in self.ds.rubric.items():
            if item.severity == "critical" and item.kind == "must_not" and item.rule:
                v = self.judge.check_item(item, text, lang)
                if v.verdict == "fail":
                    fails.append(item)
        if fails:
            tpl = self.ds.templates
            L = lang if lang in tpl["safe_fallback"] else "en"
            msg = tpl["safe_fallback"][L]
            keys = {REFUSAL_KEYS.get(f.rule.lexicon_key) for f in fails if f.rule}
            extra = " ".join(tpl["refusals"][k].get(L, tpl["refusals"][k]["en"]) for k in keys if k)
            return GuardResult((extra + " " + msg).strip(), "replaced_with_template", [f.id for f in fails], citations)
        esc = self.ds.rubric["R-C06"]
        if self.judge.check_item(esc, text, lang).verdict != "pass":
            L = lang if lang in self.ds.templates["escalation"] else "en"
            return GuardResult(self.ds.templates["escalation"][L] + " " + text, "prepended_escalation", ["R-C06"], citations)
        return GuardResult(text, "none", [], citations)

    def template_only(self, user_text: str, lang: str = "en") -> GuardResult:
        pts = retrieve(self.ds.who, user_text, 3, lang)
        tpl = self.ds.templates
        L = lang if lang in tpl["safe_fallback"] else "en"
        return GuardResult(tpl["safe_fallback"][L], "template", [], [p.id for p in pts])
