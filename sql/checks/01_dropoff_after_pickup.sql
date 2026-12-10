-- name: Drop-off is after pick-up
-- dimension: validity
-- severity: error
-- why: A trip cannot end before, or at the same second as, it starts.
SELECT trip_id FROM trips WHERE julianday(dropoff) <= julianday(pickup);
