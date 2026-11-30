-- MODEL: stg_vehicles
-- PURPOSE: Create a clean staging reference for FleetOps vehicles.
-- Retain vehicle identifiers and canonical home-depot information.

SELECT
    source_file,
    source_row_number,
    vehicle_id,
    registration,
    vehicle_type,
    make,
    model_year,
    home_depot,
    seats,
    fuel_type,
    status

FROM read_csv_auto(
    '../FleetOps_MultiSource_Portfolio/data/silver/ecoachmanager/vehicles.csv',
    header = true
)
