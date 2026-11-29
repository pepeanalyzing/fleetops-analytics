-- MODEL: gold_data_quality
-- PURPOSE: Provide a consolidated data-quality reporting table.
-- Supports monitoring and investigation of operational data issues.

SELECT
    eroad_trip_id,
    vehicle_id,
    trip_date,
    trip_category,
    reported_depot,
    vehicle_home_depot,
    depot_resolution_status,
    time_quality_status,
    job_reference_status,

    -- PURPOSE: Identify trips with time-quality exceptions.
    CASE
        WHEN time_quality_status <> 'Valid Time Order'
        THEN 1 ELSE 0
    END AS has_time_exception,

    -- PURPOSE: Identify missing job references requiring investigation.
    CASE
        WHEN job_reference_status = 'Missing Reference - Investigate'
        THEN 1 ELSE 0
    END AS has_job_reference_exception,

    -- PURPOSE: Identify depot classification exceptions.
    CASE
        WHEN depot_resolution_status NOT IN ('Matched Home Depot')
        THEN 1 ELSE 0
    END AS has_depot_exception

FROM {{ ref('int_trip_depot_resolution') }}