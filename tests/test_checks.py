"""Each check gets one clean row and one or more rows it must catch."""
import pytest

from dq.checks import run_check

CASES = [
    ("01_dropoff_after_pickup", {"dropoff": "2019-03-10 09:59:00"}),
    ("01_dropoff_after_pickup", {"dropoff": "2019-03-10 10:00:00"}),
    ("02_plausible_speed", {"distance": 30.0, "dropoff": "2019-03-10 10:10:00"}),
    ("03_minimum_fare", {"fare": 2.0, "total": 5.0}),
    ("04_total_covers_components", {"total": 12.0}),
    ("06_passenger_count", {"passengers": 0}),
    ("06_passenger_count", {"passengers": 7}),
    ("07_zero_distance_paid_trip", {"distance": 0.0, "fare": 25.0}),
    ("08_payment_known", {"payment": None}),
    ("09_zones_known", {"pickup_zone": None}),
    ("09_zones_known", {"dropoff_zone": None}),
    ("10_borough_values", {"pickup_borough": "Manhatan"}),
    ("11_cash_tips", {"payment": "cash", "tip": 1.0}),
    ("12_in_reporting_month", {"pickup": "2019-02-28 23:50:00", "dropoff": "2019-03-01 00:05:00"}),
    ("12_in_reporting_month", {"pickup": "2019-04-01 00:10:00", "dropoff": "2019-04-01 00:20:00"}),
]


@pytest.mark.parametrize("check_id, bad", CASES, ids=[f"{c}-{i}" for i, (c, _) in enumerate(CASES)])
def test_check_flags_only_the_bad_row(checks, make_db, check_id, bad):
    conn = make_db({}, bad)
    assert run_check(conn, checks[check_id]).failing_ids == [2]


@pytest.mark.parametrize("check_id", sorted({c for c, _ in CASES} | {"05_no_duplicate_trips"}))
def test_clean_row_passes(checks, make_db, check_id):
    assert run_check(make_db({}), checks[check_id]).passed


def test_duplicates_flag_both_copies(checks, make_db):
    conn = make_db({}, {}, {"pickup": "2019-03-11 08:00:00", "dropoff": "2019-03-11 08:20:00"})
    assert run_check(conn, checks["05_no_duplicate_trips"]).failing_ids == [1, 2]


def test_zero_distance_cheap_trip_is_not_flagged(checks, make_db):
    conn = make_db({"distance": 0.0, "fare": 3.0, "total": 4.3})
    assert run_check(conn, checks["07_zero_distance_paid_trip"]).passed


def test_missing_borough_is_left_to_completeness_check(checks, make_db):
    conn = make_db({"dropoff_borough": None})
    assert run_check(conn, checks["10_borough_values"]).passed


def test_speed_just_under_limit_passes(checks, make_db):
    # 13 miles in 10 minutes = 78 mph
    conn = make_db({"distance": 13.0, "dropoff": "2019-03-10 10:10:00"})
    assert run_check(conn, checks["02_plausible_speed"]).passed
