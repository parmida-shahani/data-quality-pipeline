-- name: Borough is one of the five NYC boroughs
-- dimension: validity
-- severity: error
-- why: Any other value is a typo or a mapping error. Missing values are covered by the zone check.
SELECT trip_id FROM trips
WHERE (pickup_borough IS NOT NULL AND pickup_borough NOT IN ('Manhattan','Brooklyn','Queens','Bronx','Staten Island'))
   OR (dropoff_borough IS NOT NULL AND dropoff_borough NOT IN ('Manhattan','Brooklyn','Queens','Bronx','Staten Island'));
