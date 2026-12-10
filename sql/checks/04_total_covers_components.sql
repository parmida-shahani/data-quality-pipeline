-- name: Total is at least fare + tip + tolls
-- dimension: consistency
-- severity: error
-- why: The total adds surcharges and taxes on top, so it can never be smaller than its parts.
SELECT trip_id FROM trips WHERE total + 0.005 < fare + tip + tolls;
