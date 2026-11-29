-- MODEL: gold_trip_performance
-- PURPOSE: Provide business-ready vehicle trip performance metrics.
-- Designed for Power BI reporting and operational analysis.

SELECT
    trip_category,
    reported_depot AS depot,
    depot_resolution_status,

    -- PURPOSE: Count recorded trips.
    COUNT(*) AS total_trips,

    -- PURPOSE: Calculate total kilometres travelled.
    ROUND(SUM(distance_km), 2) AS total_distance_km,

    -- PURPOSE: Calculate total engine operating hours.
    ROUND(SUM(engine_hours), 2) AS total_engine_hours,

    -- PURPOSE: Calculate total vehicle idle time.
    SUM(idle_minutes) AS total_idle_minutes,

    -- PURPOSE: Calculate average distance per trip.
    ROUND(AVG(distance_km), 2) AS average_distance_km,

    -- PURPOSE: Calculate average idle minutes per trip.
    ROUND(AVG(idle_minutes), 2) AS average_idle_minutes,

    -- PURPOSE: Count trips with time-quality exceptions.
    SUM(
        CASE
            WHEN time_quality_status <> 'Valid Time Order'
            THEN 1 ELSE 0
        END
    ) AS time_quality_exceptions,

    -- PURPOSE: Count trips requiring job-reference investigation.
    SUM(
        CASE
            WHEN job_reference_status = 'Missing Reference - Investigate'
            THEN 1 ELSE 0
        END
    ) AS missing_job_references

FROM {{ ref('int_trip_depot_resolution') }}

GROUP BY
    trip_category,
    reported_depot,
    depot_resolution_status