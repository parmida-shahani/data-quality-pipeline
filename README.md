# Data Quality Pipeline

A small, readable data quality pipeline for NYC taxi trips, written in SQL and Python.

Each rule lives in its own `.sql` file with a short header that says what it checks, which quality dimension it belongs to, how serious a failure is, and why the rule exists. The Python runner loads the raw CSV into SQLite, runs every rule, writes a report, and produces a clean file:

- rows that fail an **error** check are removed,
- rows that fail a **warning** check are kept, but tagged in a `dq_flags` column so analysts can decide for themselves.

I built this because in analysis work the boring part, checking whether the data can be trusted, is usually where the real problems are. I wanted the rules to be easy to read and review, even for someone who doesn't write Python.

## What it found

Dataset: 6,433 yellow and green taxi trips from March 2019 (NYC TLC data, via the seaborn sample datasets, see `data/raw/SOURCE.md`).

| # | Check | Dimension | Severity | Failing rows |
|---|---|---|---|---:|
| 01 | Drop-off is after pick-up | validity | error | 6 |
| 02 | Average speed is plausible (max 80 mph) | validity | error | 11 |
| 03 | Fare is at least the 2.50 USD initial charge | validity | error | 1 |
| 04 | Total is at least fare + tip + tolls | consistency | error | 0 |
| 05 | No duplicate trips | uniqueness | error | 0 |
| 06 | Passenger count is between 1 and 6 | validity | warning | 96 |
| 07 | No zero-distance trips with a fare above 10 USD | consistency | warning | 17 |
| 08 | Payment type is recorded | completeness | warning | 44 |
| 09 | Pick-up and drop-off zones are recorded | completeness | warning | 50 |
| 10 | Borough is one of the five NYC boroughs | validity | error | 0 |
| 11 | Cash trips have no recorded tip | consistency | warning | 0 |
| 12 | Pick-up falls inside the reporting month | timeliness | warning | 1 |

Result: **18 trips removed** (0.28%), **178 trips kept with a warning flag**, 6,415 rows in the clean file. 4 of the 12 checks pass with no failures.

A few things worth noting:

- **Zero passengers (96 trips)** is the most common issue. The trips themselves look real (normal fares and distances), so this is almost certainly a driver-entry mistake. Dropping them would bias any revenue analysis, which is why it's a warning and not an error.
- **Impossible speeds (11 trips)** come from durations of a few seconds, for example 9.4 miles in 7 seconds (trip 771). Several of them also have fares that don't match the distance, so the meter data is broken, not just the clock. One trip (id 1691) fails two checks at once: it ends at the exact second it starts, with zero distance and a 72 USD fare.
- **One trip starts on 28 February.** It belongs to the previous month's file. Counting it here would double count it in a monthly report.
- **Missing zones (50 trips)** always come together with a missing borough, so the borough check deliberately ignores empty values and leaves them to the completeness check. That keeps one problem reported in one place.

The full report with sample trip ids is in [`reports/quality_report.md`](reports/quality_report.md) and as JSON in `reports/quality_report.json`.

## How it works

```
data/raw/*.csv ──► dq.loader ──► SQLite table `trips`
                                     │
                     sql/checks/*.sql (one rule per file)
                                     │
                                 dq.checks
                                     │
              ┌──────────────────────┼───────────────────────┐
     reports/quality_report.md   reports/quality_report.json   data/clean/trips_clean.csv
```

A check file looks like this:

```sql
-- name: Passenger count is between 1 and 6
-- dimension: validity
-- severity: warning
-- why: Zero passengers is usually a driver-entry mistake; the trip itself may still be real.
SELECT trip_id FROM trips WHERE passengers NOT BETWEEN 1 AND 6;
```

Every query returns the `trip_id`s that break the rule. Adding a new rule means adding one file; no Python changes are needed.

## Run it

```bash
pip install -r requirements.txt
python -m dq.pipeline data/raw/nyc_taxi_trips_march_2019.csv
python -m pytest -v
```

Add `--fail-on-error` to make the command exit with code 1 when any error check fails, which is useful as a gate in a scheduled job.

## Tests

37 tests with pytest:

- for every rule, a clean row that must pass and one or more crafted rows that must be caught (including edge cases such as a drop-off at exactly the pick-up time, or 78 mph, just under the limit),
- the header parser rejects unknown severities,
- the end-to-end pipeline removes error rows, tags warning rows, and returns the right exit code,
- a regression test that keeps the numbers in this README in sync with the real data.

GitHub Actions runs the tests and the pipeline on every push and uploads the report and the clean file as an artifact. The report also appears on the run's summary page.

## Tools

Python, pandas, SQLite, SQL, pytest, GitHub Actions

## License

MIT
