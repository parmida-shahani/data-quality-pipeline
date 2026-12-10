-- name: Average speed is plausible (max 80 mph)
-- dimension: validity
-- severity: error
-- why: Faster than 80 mph through New York means the distance or the times are wrong.
SELECT trip_id FROM trips
WHERE julianday(dropoff) > julianday(pickup)
  AND distance / ((julianday(dropoff) - julianday(pickup)) * 24) > 80;
