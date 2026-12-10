# Data quality report

Generated 2026-12-10 20:44 UTC.

- Rows in: **6,433**
- Rows excluded (failed an error check): **18**
- Rows kept: **6,415**, of which **178** carry a warning flag
- Checks passed: **4 of 12**

| # | Check | Dimension | Severity | Failing rows | % | Sample trip ids |
|---|---|---|---|---:|---:|---|
| 01 | Drop-off is after pick-up | validity | ERROR | 6 | 0.09 | 1691, 5494, 5625, 5639, 6084 |
| 02 | Average speed is plausible (max 80 mph) | validity | ERROR | 11 | 0.17 | 401, 492, 771, 2388, 3242 |
| 03 | Fare is at least the 2.50 USD initial charge | validity | ERROR | 1 | 0.02 | 1502 |
| 04 | Total is at least fare + tip + tolls | consistency | PASS | 0 | 0.0 | - |
| 05 | No duplicate trips | uniqueness | PASS | 0 | 0.0 | - |
| 06 | Passenger count is between 1 and 6 | validity | WARNING | 96 | 1.49 | 8, 15, 42, 93, 118 |
| 07 | No zero-distance trips with a fare above 10 USD | consistency | WARNING | 17 | 0.26 | 43, 623, 971, 1483, 1691 |
| 08 | Payment type is recorded | completeness | WARNING | 44 | 0.68 | 8, 446, 492, 546, 622 |
| 09 | Pick-up and drop-off zones are recorded | completeness | WARNING | 50 | 0.78 | 43, 607, 623, 672, 712 |
| 10 | Borough is one of the five NYC boroughs | validity | PASS | 0 | 0.0 | - |
| 11 | Cash trips have no recorded tip | consistency | PASS | 0 | 0.0 | - |
| 12 | Pick-up falls inside the reporting month (March 2019) | timeliness | WARNING | 1 | 0.02 | 6204 |
