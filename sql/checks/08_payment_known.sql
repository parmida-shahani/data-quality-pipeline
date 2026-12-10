-- name: Payment type is recorded
-- dimension: completeness
-- severity: warning
-- why: Revenue by payment type is a standard report; a missing value drops the trip from it.
SELECT trip_id FROM trips WHERE payment IS NULL OR payment = '';
