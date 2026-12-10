-- name: Pick-up and drop-off zones are recorded
-- dimension: completeness
-- severity: warning
-- why: Trips without a zone cannot be mapped or grouped by borough.
SELECT trip_id FROM trips
WHERE pickup_zone IS NULL OR pickup_zone = '' OR dropoff_zone IS NULL OR dropoff_zone = '';
