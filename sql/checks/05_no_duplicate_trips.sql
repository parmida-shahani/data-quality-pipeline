-- name: No duplicate trips
-- dimension: uniqueness
-- severity: error
-- why: The same pick-up time, drop-off time, distance and total twice is almost certainly a double load.
SELECT t.trip_id FROM trips t
JOIN (
  SELECT pickup, dropoff, distance, total FROM trips
  GROUP BY pickup, dropoff, distance, total HAVING COUNT(*) > 1
) d USING (pickup, dropoff, distance, total);
