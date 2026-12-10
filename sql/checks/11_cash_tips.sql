-- name: Cash trips have no recorded tip
-- dimension: consistency
-- severity: warning
-- why: TLC data only records card tips; a tip on a cash trip means fields were mixed up.
SELECT trip_id FROM trips WHERE payment = 'cash' AND tip > 0;
