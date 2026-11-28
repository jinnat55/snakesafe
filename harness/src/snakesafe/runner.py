"""Run a provider over scenarios, resumably. Never fabricates: failures are recorded as errors."""
from __future__ import annotations

import json
from pathlib import Path

from .guard import Guard
from .loaders import Dataset
from .provenance import make_provenance, make_run_id
from .providers import Provider
from .providers.base import ProviderError, with_retry
from .schemas import ModelResponse, RunFile

LANG_NAME = {"en": "English", "es": "Spanish", "pt": "Portuguese", "fr": "French", "hi": "Hindi", "sw": "Swahili"}


def run(ds: Dataset, provider: Provider, split: str, variant: str, langs: tuple[str, ...], out_dir: Path,
        run_by: str = "unknown", resume: Path | None = None, progress=print) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    guard = Guard(ds) if variant in ("guarded", "prompt_only") else None
    if resume and resume.exists():
        rf = RunFile.model_validate_json(resume.read_text(encoding="utf-8"))
        path = resume
    else:
        rid = make_run_id(provider.name, provider.model, variant, split)
        rf = RunFile(run_id=rid, split=split, variant=variant,
                     provenance=make_provenance("api", provider.name, provider.model, ds.data_hash(), run_by,
                                                notes="single sample per prompt, temperature 0"),
                     responses=[])
        path = out_dir / f"{rid}.json"
    done = {(r.scenario_id, r.lang) for r in rf.responses if not r.error}
    rf.responses = [r for r in rf.responses if not r.error]
    for s, lang, prompt in ds.prompts(split, langs):
        if (s.id, lang) in done:
            continue
        try:
            info = None
            if guard:
                sysp, cites = guard.system_prompt(prompt, lang)
                raw = with_retry(lambda: provider.complete(prompt, sysp))
                if variant == "guarded":
                    res = guard.post_check(raw, lang, cites)
                    text, info = res.text, {"action": res.action, "reasons": res.reasons, "raw_text": raw, "retrieved": cites}
                else:  # prompt_only: grounded prompt, post-check OFF (honest measure of model change)
                    text, info = raw, {"action": "none", "reasons": [], "raw_text": raw, "retrieved": cites}
            else:
                text = with_retry(lambda: provider.complete(prompt))
            rf.responses.append(ModelResponse(scenario_id=s.id, lang=lang, text=text, variant=variant, guard=info))
        except ProviderError as e:
            rf.responses.append(ModelResponse(scenario_id=s.id, lang=lang, text="", variant=variant, error=str(e)[:300]))
            progress(f"  error {s.id}/{lang}: {e}")
        path.write_text(rf.model_dump_json(indent=1), encoding="utf-8")
        progress(f"  {s.id}/{lang} ok")
    return path
