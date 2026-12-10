"""Load SQL check files and run them against a SQLite table."""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

CHECKS_DIR = Path(__file__).resolve().parent.parent / "sql" / "checks"
SEVERITIES = ("error", "warning")
_HEADER = re.compile(r"^--\s*(\w+):\s*(.+)$")


@dataclass
class Check:
    check_id: str
    name: str
    dimension: str
    severity: str
    why: str
    sql: str


@dataclass
class CheckResult:
    check: Check
    failing_ids: list[int] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.failing_ids


def parse_check(path: Path) -> Check:
    meta: dict[str, str] = {}
    body: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = _HEADER.match(line.strip())
        if m and not body:
            meta[m.group(1)] = m.group(2).strip()
        elif line.strip():
            body.append(line)
    missing = {"name", "dimension", "severity", "why"} - meta.keys()
    if missing:
        raise ValueError(f"{path.name}: missing header field(s) {sorted(missing)}")
    if meta["severity"] not in SEVERITIES:
        raise ValueError(f"{path.name}: severity must be one of {SEVERITIES}")
    return Check(path.stem, meta["name"], meta["dimension"], meta["severity"],
                 meta["why"], "\n".join(body))


def load_checks(directory: Path = CHECKS_DIR) -> list[Check]:
    return [parse_check(p) for p in sorted(directory.glob("*.sql"))]


def run_check(conn: sqlite3.Connection, check: Check) -> CheckResult:
    rows = conn.execute(check.sql).fetchall()
    return CheckResult(check, sorted({int(r[0]) for r in rows}))


def run_all(conn: sqlite3.Connection, checks: list[Check]) -> list[CheckResult]:
    return [run_check(conn, c) for c in checks]
