-- MODEL: gold_vehicle_performance
-- PURPOSE: Provide vehicle-level operational performance metrics.
-- Designed for fleet utilisation and vehicle performance reporting.

SELECT
    t.vehicle_id,
    v.registration,
    v.vehicle_type,
    v.make,
    v.model_year,
    v.home_depot,
    v.status AS vehicle_status,

    -- PURPOSE: Count trips completed by each vehicle.
    COUNT(*) AS total_trips,

    -- PURPOSE: Calculate total distance travelled.
    ROUND(SUM(t.distance_km), 2) AS total_distance_km,

    -- PURPOSE: Calculate total engine operating hours.
    ROUND(SUM(t.engine_hours), 2) AS total_engine_hours,

    -- PURPOSE: Calculate total idle time.
    SUM(t.idle_minutes) AS total_idle_minutes,

    -- PURPOSE: Calculate average distance per trip.
    ROUND(AVG(t.distance_km), 2) AS average_distance_km,

    -- PURPOSE: Count trips with time-quality exceptions.
    SUM(
        CASE
            WHEN t.time_quality_status <> 'Valid Time Order'
            THEN 1 ELSE 0
        END
    ) AS time_quality_exceptions

FROM {{ ref('stg_vehicle_trip_activity') }} AS t

LEFT JOIN {{ ref('stg_vehicles') }} AS v
    ON t.vehicle_id = v.vehicle_id

GROUP BY
    t.vehicle_id,
    v.registration,
    v.vehicle_type,
    v.make,
    v.model_year,
    v.home_depot,
    v.status