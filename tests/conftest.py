import pandas as pd
import pytest

from dq.checks import load_checks
from dq.loader import COLUMNS, to_sqlite

GOOD_TRIP = {
    "pickup": "2019-03-10 10:00:00", "dropoff": "2019-03-10 10:15:00",
    "passengers": 1, "distance": 2.5, "fare": 11.0, "tip": 2.0, "tolls": 0.0,
    "total": 16.3, "color": "yellow", "payment": "credit card",
    "pickup_zone": "Midtown Center", "dropoff_zone": "Upper East Side South",
    "pickup_borough": "Manhattan", "dropoff_borough": "Manhattan",
}


@pytest.fixture(scope="session")
def checks():
    return {c.check_id: c for c in load_checks()}


@pytest.fixture
def make_db():
    """Build an in-memory `trips` table from a list of overrides on GOOD_TRIP."""
    def _make(*overrides):
        rows = [{**GOOD_TRIP, **o} for o in overrides]
        df = pd.DataFrame(rows, columns=COLUMNS)
        df.insert(0, "trip_id", range(1, len(df) + 1))
        return to_sqlite(df)
    return _make
