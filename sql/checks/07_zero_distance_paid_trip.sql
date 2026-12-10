-- name: No zero-distance trips with a fare above 10 USD
-- dimension: consistency
-- severity: warning
-- why: A paid ride of 0 miles points to a broken meter reading or a cancelled trip that was still charged.
SELECT trip_id FROM trips WHERE distance = 0 AND fare > 10;
