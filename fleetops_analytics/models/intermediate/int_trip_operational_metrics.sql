-- MODEL: int_trip_operational_metrics
-- PURPOSE: Aggregate vehicle-trip operational performance.
-- Retain trip-level detail while adding useful analytical measures.

SELECT
    trip_category,
    depot,
    COUNT(*) AS total_trips,

    -- PURPOSE: Calculate total distance travelled.
    ROUND(SUM(distance_km), 2) AS total_distance_km,

    -- PURPOSE: Calculate total engine operating hours.
    ROUND(SUM(engine_hours), 2) AS total_engine_hours,

    -- PURPOSE: Calculate total idle time in minutes.
    SUM(idle_minutes) AS total_idle_minutes,

    -- PURPOSE: Calculate average distance per trip.
    ROUND(AVG(distance_km), 2) AS average_distance_km,

    -- PURPOSE: Count trips with time-quality exceptions.
    SUM(
        CASE
            WHEN time_quality_status IN (
                'End Before Start',
                'Identical Times',
                'Missing Time'
            )
            THEN 1
            ELSE 0
        END
    ) AS time_quality_exceptions,

    -- PURPOSE: Count trips requiring job-reference investigation.
    SUM(
        CASE
            WHEN job_reference_status = 'Missing Reference - Investigate'
            THEN 1
            ELSE 0
        END
    ) AS missing_job_reference_records

FROM {{ ref('stg_vehicle_trip_activity') }}

GROUP BY
    trip_category,
    depot