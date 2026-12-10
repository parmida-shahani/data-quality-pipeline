import json
from pathlib import Path

import pandas as pd
import pytest

from dq.checks import CHECKS_DIR, load_checks, parse_check
from dq.pipeline import main
from tests.conftest import GOOD_TRIP


def test_every_check_has_valid_header():
    checks = load_checks()
    assert len(checks) == len(list(CHECKS_DIR.glob("*.sql")))
    assert {c.severity for c in checks} <= {"error", "warning"}


def test_bad_header_is_rejected(tmp_path):
    p = tmp_path / "99_bad.sql"
    p.write_text("-- name: x\n-- dimension: y\n-- severity: fatal\n-- why: z\nSELECT 1;\n")
    with pytest.raises(ValueError, match="severity"):
        parse_check(p)


@pytest.fixture
def small_csv(tmp_path):
    rows = [
        GOOD_TRIP,
        {**GOOD_TRIP, "fare": 1.0, "total": 2.3},          # error: fare below minimum
        {**GOOD_TRIP, "passengers": 0,                       # warning only
         "pickup": "2019-03-12 09:00:00", "dropoff": "2019-03-12 09:12:00"},
    ]
    path = tmp_path / "trips.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def test_pipeline_excludes_errors_and_flags_warnings(small_csv, tmp_path):
    out, clean = tmp_path / "reports", tmp_path / "clean.csv"
    assert main([str(small_csv), "--out", str(out), "--clean", str(clean)]) == 0

    df = pd.read_csv(clean, keep_default_na=False)
    assert list(df["trip_id"]) == [1, 3]
    assert list(df["dq_flags"]) == ["", "passenger_count"]

    report = json.loads((out / "quality_report.json").read_text())
    assert (report["rows_in"], report["rows_excluded"], report["rows_flagged"]) == (3, 1, 1)
    assert "Rows kept: **2**" in (out / "quality_report.md").read_text()


def test_fail_on_error_exit_code(small_csv, tmp_path):
    args = [str(small_csv), "--out", str(tmp_path), "--clean", str(tmp_path / "c.csv")]
    assert main(args + ["--fail-on-error"]) == 1


def test_missing_column_is_reported(tmp_path):
    p = tmp_path / "broken.csv"
    pd.DataFrame([{"pickup": "2019-03-01"}]).to_csv(p, index=False)
    with pytest.raises(ValueError, match="missing column"):
        main([str(p), "--out", str(tmp_path), "--clean", str(tmp_path / "c.csv")])


def test_real_dataset_counts_match_readme(tmp_path):
    """Guards the numbers quoted in the README."""
    raw = Path(__file__).resolve().parent.parent / "data/raw/nyc_taxi_trips_march_2019.csv"
    main([str(raw), "--out", str(tmp_path), "--clean", str(tmp_path / "c.csv")])
    r = json.loads((tmp_path / "quality_report.json").read_text())
    assert (r["rows_in"], r["rows_excluded"], r["rows_flagged"]) == (6433, 18, 178)
    assert r["checks_passed"] == 4
