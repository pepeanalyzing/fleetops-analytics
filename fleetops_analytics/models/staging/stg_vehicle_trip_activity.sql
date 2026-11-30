-- MODEL: stg_vehicle_trip_activity
-- PURPOSE: Read the existing Silver vehicle-trip dataset into dbt.
-- Preserve all 1,690 records and their source-lineage fields.
-- Add data-quality flags without deleting or modifying source records.

WITH source_data AS (

    -- PURPOSE: Load the existing Python-generated Silver CSV.
    SELECT *
    FROM read_csv_auto(
       '../FleetOps_MultiSource_Portfolio/data/silver/eroad/vehicle_trip_activity.csv',
        header = true
    )

)

SELECT
    -- PURPOSE: Retain source lineage for auditability.
    source_file,
    source_row_number,

    -- PURPOSE: Retain the original trip information.
    eroad_trip_id,
    vehicle_id,
    trip_date,
    start_time,
    end_time,
    depot,
    linked_job_reference,
    distance_km,
    engine_hours,
    idle_minutes,
    trip_category,

    -- PURPOSE: Flag trips without linked job references.
    CASE
        WHEN linked_job_reference IS NULL THEN 1
        ELSE 0
    END AS missing_job_reference_flag,

    -- PURPOSE: Classify job-reference completeness.
    CASE
        WHEN linked_job_reference IS NOT NULL THEN 'Linked'
        WHEN trip_category = 'Unassigned Movement'
            THEN 'Unassigned - Review Business Rule'
        ELSE 'Missing Reference - Investigate'
    END AS job_reference_status,

    -- PURPOSE: Classify trip time integrity.
    CASE
        WHEN start_time IS NULL OR end_time IS NULL
            THEN 'Missing Time'
        WHEN end_time < start_time
            THEN 'End Before Start'
        WHEN end_time = start_time
            THEN 'Identical Times'
        ELSE 'Valid Time Order'
    END AS time_quality_status

FROM source_data
