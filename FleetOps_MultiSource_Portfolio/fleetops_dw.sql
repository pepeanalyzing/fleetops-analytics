USE fleetops_dw;

SELECT
    table_name
FROM information_schema.tables
WHERE table_schema = 'fleetops_dw'
ORDER BY table_name;

USE fleetops_dw;

SELECT 'drivers' AS table_name, COUNT(*) AS total_records FROM drivers
UNION ALL
SELECT 'finance_general_ledger', COUNT(*) FROM finance_general_ledger
UNION ALL
SELECT 'fuel_transactions', COUNT(*) FROM fuel_transactions
UNION ALL
SELECT 'incident_register', COUNT(*) FROM incident_register
UNION ALL
SELECT 'invoices', COUNT(*) FROM invoices
UNION ALL
SELECT 'jobs', COUNT(*) FROM jobs
UNION ALL
SELECT 'maintenance_work_orders', COUNT(*) FROM maintenance_work_orders
UNION ALL
SELECT 'monthly_operating_budget', COUNT(*) FROM monthly_operating_budget
UNION ALL
SELECT 'quotes', COUNT(*) FROM quotes
UNION ALL
SELECT 'vehicle_trip_activity', COUNT(*) FROM vehicle_trip_activity
UNION ALL
SELECT 'vehicles', COUNT(*) FROM vehicles;

USE fleetops_dw;

-- PURPOSE: Inspect the structure of the main FleetOps tables.
-- This shows column names, data types, keys and whether fields allow NULL values.

DESCRIBE vehicle_trip_activity;

DESCRIBE jobs;

DESCRIBE invoices;

DESCRIBE fuel_transactions;

DESCRIBE vehicles;


USE fleetops_dw;

-- PURPOSE: Retrieve the column definitions for the five main FleetOps tables.
-- Shows column names, data types, NULL settings and primary/foreign key indicators.

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE,
    COLUMN_KEY
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'fleetops_dw'
AND TABLE_NAME IN (
    'vehicle_trip_activity',
    'jobs',
    'invoices',
    'fuel_transactions',
    'vehicles'
)
ORDER BY TABLE_NAME, ORDINAL_POSITION;

USE fleetops_dw;

-- PURPOSE: Identify records with references that do not exist
-- in their corresponding parent tables.
-- This tests whether our operational tables can be reliably joined.

SELECT
    'Jobs -> Vehicles' AS relationship_test,
    COUNT(*) AS unmatched_records
FROM jobs j
LEFT JOIN vehicles v
    ON j.vehicle_id = v.vehicle_id
WHERE j.vehicle_id IS NOT NULL
  AND v.vehicle_id IS NULL

UNION ALL

SELECT
    'Jobs -> Drivers',
    COUNT(*)
FROM jobs j
LEFT JOIN drivers d
    ON j.driver_id = d.driver_id
WHERE j.driver_id IS NOT NULL
  AND d.driver_id IS NULL

UNION ALL

SELECT
    'Invoices -> Jobs',
    COUNT(*)
FROM invoices i
LEFT JOIN jobs j
    ON i.job_id = j.job_id
WHERE i.job_id IS NOT NULL
  AND j.job_id IS NULL

UNION ALL

SELECT
    'Fuel -> Vehicles',
    COUNT(*)
FROM fuel_transactions f
LEFT JOIN vehicles v
    ON f.vehicle_id = v.vehicle_id
WHERE f.vehicle_id IS NOT NULL
  AND v.vehicle_id IS NULL

UNION ALL

SELECT
    'Trips -> Vehicles',
    COUNT(*)
FROM vehicle_trip_activity t
LEFT JOIN vehicles v
    ON t.vehicle_id = v.vehicle_id
WHERE t.vehicle_id IS NOT NULL
  AND v.vehicle_id IS NULL

UNION ALL

SELECT
    'Trips -> Jobs',
    COUNT(*)
FROM vehicle_trip_activity t
LEFT JOIN jobs j
    ON t.linked_job_reference = j.job_id
WHERE t.linked_job_reference IS NOT NULL
  AND j.job_id IS NULL;
  
  
USE fleetops_dw;

-- PURPOSE: Identify missing foreign-key values in the core FleetOps tables.
-- These missing references may affect joins, reporting and business metrics.

SELECT
    'Jobs - Missing Vehicle ID' AS quality_check,
    COUNT(*) AS missing_records
FROM jobs
WHERE vehicle_id IS NULL

UNION ALL

SELECT
    'Jobs - Missing Driver ID',
    COUNT(*)
FROM jobs
WHERE driver_id IS NULL

UNION ALL

SELECT
    'Invoices - Missing Job ID',
    COUNT(*)
FROM invoices
WHERE job_id IS NULL

UNION ALL

SELECT
    'Fuel - Missing Vehicle ID',
    COUNT(*)
FROM fuel_transactions
WHERE vehicle_id IS NULL

UNION ALL

SELECT
    'Trips - Missing Vehicle ID',
    COUNT(*)
FROM vehicle_trip_activity
WHERE vehicle_id IS NULL

UNION ALL

SELECT
    'Trips - Missing Job Reference',
    COUNT(*)
FROM vehicle_trip_activity
WHERE linked_job_reference IS NULL;

USE fleetops_dw;

-- PURPOSE: Investigate trips without a linked job reference.
-- Groups the 431 records by trip category to determine
-- whether missing job references are associated with specific activities.

SELECT
    trip_category,
    COUNT(*) AS total_trips,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*)
         FROM vehicle_trip_activity
         WHERE linked_job_reference IS NULL),
        2
    ) AS percentage_of_unlinked_trips
FROM vehicle_trip_activity
WHERE linked_job_reference IS NULL
GROUP BY trip_category
ORDER BY total_trips DESC;


USE fleetops_dw;

-- PURPOSE: Measure job-reference completeness within each trip category.
-- Compares total trips, linked trips and unlinked trips.
-- Calculates the percentage of each category without a job reference.

SELECT
    trip_category,
    COUNT(*) AS total_trips,

    SUM(
        CASE
            WHEN linked_job_reference IS NOT NULL THEN 1
            ELSE 0
        END
    ) AS linked_trips,

    SUM(
        CASE
            WHEN linked_job_reference IS NULL THEN 1
            ELSE 0
        END
    ) AS unlinked_trips,

    ROUND(
        SUM(
            CASE
                WHEN linked_job_reference IS NULL THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS unlinked_percentage

FROM vehicle_trip_activity
GROUP BY trip_category
ORDER BY unlinked_percentage DESC;


USE fleetops_dw;

-- PURPOSE: Inspect trips missing job references outside the
-- Unassigned Movement category.
-- These records require investigation before we classify them
-- as valid operational exceptions or data-quality failures.

SELECT *
FROM vehicle_trip_activity
WHERE linked_job_reference IS NULL
  AND trip_category <> 'Unassigned Movement'
ORDER BY trip_category
LIMIT 30;


USE fleetops_dw;

-- PURPOSE: Retrieve five sample trips per category where
-- the job reference is missing, excluding Unassigned Movement.
-- This allows us to investigate all five affected categories
-- without reviewing hundreds of records individually.

WITH ranked_trips AS (
    SELECT
        eroad_trip_id,
        vehicle_id,
        trip_date,
        depot,
        linked_job_reference,
        distance_km,
        engine_hours,
        idle_minutes,
        trip_category,

        ROW_NUMBER() OVER (
            PARTITION BY trip_category
            ORDER BY trip_date
        ) AS sample_number

    FROM vehicle_trip_activity

    WHERE linked_job_reference IS NULL
      AND trip_category <> 'Unassigned Movement'
)

SELECT *
FROM ranked_trips
WHERE sample_number <= 5
ORDER BY trip_category, sample_number;


USE fleetops_dw;

-- PURPOSE: Test the time integrity of trips with missing job references.
-- Identifies trips where the end time is earlier than the start time,
-- trips with identical start and end times, and trips with valid time order.
-- Results are grouped by trip category.

SELECT
    trip_category,

    COUNT(*) AS total_unlinked_trips,

    SUM(
        CASE
            WHEN end_time < start_time THEN 1
            ELSE 0
        END
    ) AS end_before_start,

    SUM(
        CASE
            WHEN end_time = start_time THEN 1
            ELSE 0
        END
    ) AS identical_times,

    SUM(
        CASE
            WHEN end_time > start_time THEN 1
            ELSE 0
        END
    ) AS valid_time_order

FROM vehicle_trip_activity

WHERE linked_job_reference IS NULL

GROUP BY trip_category

ORDER BY trip_category;


USE fleetops_dw;

-- PURPOSE: Identify missing start and end times in unlinked trips.
-- This is particularly important for Unassigned Movement records,
-- which were not classified by the previous time-integrity test.

SELECT
    trip_category,
    COUNT(*) AS total_trips,

    SUM(CASE WHEN start_time IS NULL THEN 1 ELSE 0 END)
        AS missing_start_time,

    SUM(CASE WHEN end_time IS NULL THEN 1 ELSE 0 END)
        AS missing_end_time,

    SUM(
        CASE
            WHEN start_time IS NULL OR end_time IS NULL THEN 1
            ELSE 0
        END
    ) AS missing_either_time

FROM vehicle_trip_activity
WHERE linked_job_reference IS NULL
GROUP BY trip_category
ORDER BY trip_category;
