-- MODEL: int_trip_depot_resolution
-- PURPOSE: Classify reported trip depots against the vehicle master.
-- Preserve original values and avoid unsupported depot corrections.

SELECT
    t.eroad_trip_id,
    t.vehicle_id,
    t.trip_date,
    t.trip_category,

    -- PURPOSE: Preserve the depot reported by the trip source.
    t.depot AS reported_depot,

    -- PURPOSE: Retrieve the vehicle's registered home depot.
    v.home_depot AS vehicle_home_depot,

    -- PURPOSE: Identify whether the reported depot is recognised.
    CASE
        WHEN t.depot IS NULL THEN 'Missing Reported Depot'
        WHEN t.depot IN (
            'Napier',
            'Hastings',
            'Palmerston North',
            'Wellington'
        ) THEN 'Canonical Depot'
        ELSE 'Noncanonical Depot - Review'
    END AS depot_classification,

    -- PURPOSE: Compare reported depot with the vehicle home depot.
    CASE
        WHEN v.vehicle_id IS NULL THEN 'Vehicle Not Found'
        WHEN t.depot IS NULL THEN 'Missing Reported Depot'
        WHEN t.depot NOT IN (
            'Napier',
            'Hastings',
            'Palmerston North',
            'Wellington'
        ) THEN 'Noncanonical Depot - Review'
        WHEN t.depot = v.home_depot THEN 'Matched Home Depot'
        ELSE 'Different From Home Depot'
    END AS depot_resolution_status,

    -- PURPOSE: Preserve the operational measures and quality flags.
    t.distance_km,
    t.engine_hours,
    t.idle_minutes,
    t.time_quality_status,
    t.job_reference_status

FROM {{ ref('stg_vehicle_trip_activity') }} AS t

LEFT JOIN {{ ref('stg_vehicles') }} AS v
    ON t.vehicle_id = v.vehicle_id