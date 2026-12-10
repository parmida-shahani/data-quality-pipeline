-- name: Passenger count is between 1 and 6
-- dimension: validity
-- severity: warning
-- why: Zero passengers is usually a driver-entry mistake; the trip itself may still be real.
SELECT trip_id FROM trips WHERE passengers NOT BETWEEN 1 AND 6;
