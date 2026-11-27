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
        print("wrote", export(ds, Path(a.runs), Path(a.out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
