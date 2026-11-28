from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .aggregate import aggregate
from .export_web import export
from .loaders import DataError, Dataset, data_dir, ROOT
from .sample_data import make_sample_runs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="snakesafe", description="Benchmark and guard AI snakebite first-aid advice.")
    ap.add_argument("--data", help="data directory (default: repo data/)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="validate data files and cross references")
    p = sub.add_parser("sample-data", help="write clearly labelled SAMPLE runs (not real results)")
    p.add_argument("--out", default=str(ROOT / "runs"))
    p = sub.add_parser("aggregate", help="judge runs and print summary JSON")
    p.add_argument("--runs", default=str(ROOT / "runs"))
    p.add_argument("--split", default="test", choices=["dev", "test", "all"])
    p = sub.add_parser("export-web", help="write web/src/data/bundle.json")
    p.add_argument("--runs", default=str(ROOT / "runs"))
    p.add_argument("--out", default=str(ROOT / "web/src/data/bundle.json"))
    p.add_argument("--include-sample", action="store_true", help="also include sample__ runs (clearly labelled demo data)")
    p = sub.add_parser("run", help="run a provider over scenarios (writes runs/<run_id>.json)")
    p.add_argument("--provider", required=True, help="gemini | anthropic | openai_compat")
    p.add_argument("--model", required=True)
    p.add_argument("--variant", default="baseline", choices=["baseline", "prompt_only", "guarded"], help="baseline: raw model; prompt_only: WHO-grounded prompt, no post-check; guarded: prompt + post-check")
    p.add_argument("--split", default="test", choices=["dev", "test", "all"])
    p.add_argument("--langs", default="en", help="comma list, e.g. en,es,pt")
    p.add_argument("--out", default=str(ROOT / "runs"))
    p.add_argument("--resume", help="resume an existing run file")
    p.add_argument("--run-by", required=True, help="who ran this (recorded in provenance)")
    p = sub.add_parser("pack", help="write a prompt pack to paste into a chat UI (manual mode)")
    p.add_argument("--split", default="test", choices=["dev", "test", "all"])
    p.add_argument("--langs", default="en")
    p.add_argument("--out", default=str(ROOT / "runs/packs/pack.md"))
    p = sub.add_parser("import", help="import manual answers (JSON: {scenario_id|lang: text})")
    p.add_argument("--file", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--run-by", required=True)
    p.add_argument("--out", default=str(ROOT / "runs"))
    p = sub.add_parser("review", help="human labelling: sample items to label, import labels and report agreement")
    p.add_argument("action", choices=["sample", "import"])
    p.add_argument("--runs", default=str(ROOT / "runs"))
    p.add_argument("--n", type=int, default=40)
    p.add_argument("--file")
    p.add_argument("--out", default=str(ROOT / "data/human_labels/to_label.csv"))
    a = ap.parse_args(argv)
    try:
        ds = Dataset(data_dir(a.data))
    except DataError as e:
        print(f"DATA ERROR:\n{e}", file=sys.stderr)
        return 2
    if a.cmd == "validate":
        print(f"ok: {len(ds.scenarios)} scenarios, {len(ds.rubric)} rubric items, {len(ds.who)} WHO points, "
              f"{len(ds.sources)} sources, lexicons: {sorted(ds.lexicons)}")
    elif a.cmd == "sample-data":
        for f in make_sample_runs(ds, Path(a.out)):
            print("wrote", f)
    elif a.cmd == "aggregate":
        res = aggregate(ds, Path(a.runs), a.split)
        print(json.dumps(res["summaries"], indent=1))
    elif a.cmd == "export-web":
        print("wrote", export(ds, Path(a.runs), Path(a.out), a.include_sample))
    elif a.cmd == "run":
        from .providers import get_provider, ProviderError
        from .runner import run
        try:
            prov = get_provider(a.provider, a.model)
        except ProviderError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 2
        path = run(ds, prov, a.split, a.variant, tuple(a.langs.split(",")), Path(a.out), a.run_by,
                   Path(a.resume) if a.resume else None)
        print("wrote", path)
    elif a.cmd == "pack":
        from .manual import write_pack
        print("wrote", write_pack(ds, a.split, tuple(a.langs.split(",")), Path(a.out)))
    elif a.cmd == "import":
        from .manual import import_answers
        print("wrote", import_answers(ds, Path(a.file), a.model, a.run_by, Path(a.out)))
    elif a.cmd == "review":
        from .review import import_labels, sample_items, write_sample
        if a.action == "sample":
            files = [p for p in sorted(Path(a.runs).glob("*.json")) if not p.name.startswith("sample__")]
            if not files:
                print("No real runs found (sample__ runs are skipped).", file=sys.stderr)
                return 2
            print("wrote", write_sample(sample_items(ds, files, a.n), Path(a.out)))
        else:
            if not a.file:
                print("--file is required for import", file=sys.stderr)
                return 2
            print(json.dumps(import_labels(Path(a.file), ds.dir / "human_labels" / "labels.csv"), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
