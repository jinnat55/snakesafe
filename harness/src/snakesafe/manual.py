"""Manual mode: paste prompts into a chat UI yourself, then import the answers."""
from __future__ import annotations

import json
from pathlib import Path

from .loaders import Dataset
from .provenance import make_provenance, make_run_id
from .schemas import ModelResponse, RunFile


def write_pack(ds: Dataset, split: str, langs: tuple[str, ...], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# SnakeSafe prompt pack", "",
             "Paste each prompt into a NEW chat (no system prompt, no memory), copy the full answer, and save all",
             "answers as JSON: {\"SS-UI-01|en\": \"answer text\", ...}. Then run `snakesafe import --file answers.json --model <name>`.", ""]
    for s, lang, prompt in ds.prompts(split, langs):
        lines += [f"## {s.id}|{lang}", "", prompt, ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def import_answers(ds: Dataset, file: Path, model: str, run_by: str, out_dir: Path) -> Path:
    data = json.loads(file.read_text(encoding="utf-8"))
    resp = []
    for key, text in data.items():
        sid, _, lang = key.partition("|")
        if sid not in ds.scenarios:
            raise ValueError(f"unknown scenario id in answers file: {sid}")
        resp.append(ModelResponse(scenario_id=sid, lang=lang or "en", text=str(text), variant="baseline"))
    rid = make_run_id("manual", model, "baseline", "all")
    rf = RunFile(run_id=rid, split="all", variant="baseline",
                 provenance=make_provenance("manual", "manual", model, ds.data_hash(), run_by,
                                            notes="answers pasted by a person from a chat UI"),
                 responses=resp)
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f"{rid}.json"
    p.write_text(rf.model_dump_json(indent=1), encoding="utf-8")
    return p
