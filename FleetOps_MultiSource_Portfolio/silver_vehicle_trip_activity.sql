USE fleetops_dw;

-- PURPOSE: Create the first Silver-layer transformation.
-- Preserve all original trip fields and add data-quality flags.
-- Do not delete or modify the original source records.

CREATE OR REPLACE VIEW silver_vehicle_trip_activity AS

SELECT
    t.*,

    -- Flag missing job references
    CASE
        WHEN linked_job_reference IS NULL THEN 1
        ELSE 0
    END AS missing_job_reference_flag,

    -- Classify job-reference completeness
    CASE
        WHEN linked_job_reference IS NOT NULL
            THEN 'Linked'
        WHEN trip_category = 'Unassigned Movement'
            THEN 'Unassigned - Review Business Rule'
        ELSE 'Missing Reference - Investigate'
    END AS job_reference_status,

    -- Flag missing start times
    CASE
        WHEN start_time IS NULL THEN 1
        ELSE 0
    END AS missing_start_time_flag,

    -- Flag missing end times
    CASE
        WHEN end_time IS NULL THEN 1
        ELSE 0
    END AS missing_end_time_flag,

    -- Classify trip time integrity
    CASE
        WHEN start_time IS NULL OR end_time IS NULL
            THEN 'Missing Time'
        WHEN end_time < start_time
            THEN 'End Before Start'
        WHEN end_time = start_time
            THEN 'Identical Times'
        ELSE 'Valid Time Order'
    END AS time_quality_status

FROM vehicle_trip_activity t;


USE fleetops_dw;

-- PURPOSE: Validate the Silver view.
-- Check that all source records are retained and inspect
-- the distribution of data-quality classifications.

SELECT
    time_quality_status,
    job_reference_status,
    COUNT(*) AS total_records

FROM silver_vehicle_trip_activity

GROUP BY
    time_quality_status,
    job_reference_status

ORDER BY
    time_quality_status,
    job_reference_status;
    
    
USE fleetops_dw;

-- PURPOSE: Create a reusable data-quality test report for FleetOps.
-- Each test measures a specific data-quality condition.
-- A zero result indicates no exceptions for that test.
-- Non-zero results require investigation.

CREATE OR REPLACE VIEW silver_trip_quality_tests AS

SELECT
    '01 - Source record preservation' AS test_name,
    COUNT(*) AS failed_records,
    'WARNING IF NOT 1690' AS expected_result
FROM silver_vehicle_trip_activity
HAVING COUNT(*) <> 1690

UNION ALL

SELECT
    '02 - Duplicate trip IDs',
    COUNT(*),
    '0 expected'
FROM (
    SELECT eroad_trip_id
    FROM silver_vehicle_trip_activity
    GROUP BY eroad_trip_id
    HAVING COUNT(*) > 1
) duplicates

UNION ALL

SELECT
    '03 - Missing vehicle IDs',
    COUNT(*),
    '0 expected'
FROM silver_vehicle_trip_activity
WHERE vehicle_id IS NULL

UNION ALL

SELECT
    '04 - Missing trip dates',
    COUNT(*),
    '0 expected'
FROM silver_vehicle_trip_activity
WHERE trip_date IS NULL

UNION ALL

SELECT
    '05 - End time before start time',
    COUNT(*),
    'Investigate'
FROM silver_vehicle_trip_activity
WHERE time_quality_status = 'End Before Start'

UNION ALL

SELECT
    '06 - Identical start and end times',
    COUNT(*),
    'Investigate'
FROM silver_vehicle_trip_activity
WHERE time_quality_status = 'Identical Times'

UNION ALL

SELECT
    '07 - Missing job references in assigned categories',
    COUNT(*),
    'Investigate'
FROM silver_vehicle_trip_activity
WHERE job_reference_status = 'Missing Reference - Investigate';


USE fleetops_dw;

-- PURPOSE: Execute the FleetOps Silver-layer quality tests.
-- Displays the number of records failing each test.

SELECT *
FROM silver_trip_quality_tests;