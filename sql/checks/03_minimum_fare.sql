-- name: Fare is at least the 2.50 USD initial charge
-- dimension: validity
-- severity: error
-- why: In 2019 every metered NYC taxi trip started at 2.50 USD.
SELECT trip_id FROM trips WHERE fare < 2.5;
