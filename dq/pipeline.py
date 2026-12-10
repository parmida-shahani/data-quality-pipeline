"""Run every check, write the reports and the cleaned CSV.

Usage:
    python -m dq.pipeline data/raw/nyc_taxi_trips_march_2019.csv
    python -m dq.pipeline data/raw/... --fail-on-error   # exit 1 if any error check fails
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .checks import load_checks, run_all
from .loader import read_trips, to_sqlite
from .report import summary, to_json, to_markdown


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, default=Path("reports"))
    ap.add_argument("--clean", type=Path, default=Path("data/clean/trips_clean.csv"))
    ap.add_argument("--fail-on-error", action="store_true")
    args = ap.parse_args(argv)

    df = read_trips(args.input)
    conn = to_sqlite(df)
    results = run_all(conn, load_checks())

    errors = {i for r in results if r.check.severity == "error" for i in r.failing_ids}
    warnings: dict[int, list[str]] = {}
    for r in results:
        if r.check.severity == "warning":
            for i in r.failing_ids:
                warnings.setdefault(i, []).append(r.check.check_id[3:])

    clean = df[~df["trip_id"].isin(errors)].copy()
    clean["dq_flags"] = clean["trip_id"].map(lambda i: ";".join(warnings.get(i, [])))
    args.clean.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(args.clean, index=False)

    s = summary(results, len(df), errors)
    args.out.mkdir(parents=True, exist_ok=True)
    md = to_markdown(s)
    (args.out / "quality_report.md").write_text(md, encoding="utf-8")
    (args.out / "quality_report.json").write_text(to_json(s), encoding="utf-8")

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write(md)

    print(md)
    print(f"Clean file: {args.clean} ({len(clean):,} rows)")
    if args.fail_on_error and errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
