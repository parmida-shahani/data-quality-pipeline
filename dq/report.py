"""Turn check results into a Markdown and a JSON report."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from .checks import CheckResult


def summary(results: list[CheckResult], total_rows: int, excluded: set[int]) -> dict:
    flagged = {i for r in results if r.check.severity == "warning" for i in r.failing_ids}
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "rows_in": total_rows,
        "rows_excluded": len(excluded),
        "rows_out": total_rows - len(excluded),
        "rows_flagged": len(flagged - excluded),
        "checks_run": len(results),
        "checks_passed": sum(r.passed for r in results),
        "checks": [
            {
                "id": r.check.check_id,
                "name": r.check.name,
                "dimension": r.check.dimension,
                "severity": r.check.severity,
                "failing_rows": len(r.failing_ids),
                "failing_pct": round(100 * len(r.failing_ids) / total_rows, 2) if total_rows else 0.0,
                "sample_trip_ids": r.failing_ids[:5],
            }
            for r in results
        ],
    }


def to_markdown(s: dict) -> str:
    lines = [
        "# Data quality report",
        "",
        f"Generated {s['generated_at']}.",
        "",
        f"- Rows in: **{s['rows_in']:,}**",
        f"- Rows excluded (failed an error check): **{s['rows_excluded']:,}**",
        f"- Rows kept: **{s['rows_out']:,}**, of which **{s['rows_flagged']:,}** carry a warning flag",
        f"- Checks passed: **{s['checks_passed']} of {s['checks_run']}**",
        "",
        "| # | Check | Dimension | Severity | Failing rows | % | Sample trip ids |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for c in s["checks"]:
        mark = "PASS" if c["failing_rows"] == 0 else c["severity"].upper()
        ids = ", ".join(map(str, c["sample_trip_ids"])) or "-"
        lines.append(f"| {c['id'][:2]} | {c['name']} | {c['dimension']} | {mark} | "
                     f"{c['failing_rows']} | {c['failing_pct']} | {ids} |")
    return "\n".join(lines) + "\n"


def to_json(s: dict) -> str:
    return json.dumps(s, indent=2) + "\n"
