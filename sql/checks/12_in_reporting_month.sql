-- name: Pick-up falls inside the reporting month (March 2019)
-- dimension: timeliness
-- severity: warning
-- why: Trips from another month belong to another file; counting them twice inflates monthly totals.
SELECT trip_id FROM trips WHERE pickup < '2019-03-01' OR pickup >= '2019-04-01';
