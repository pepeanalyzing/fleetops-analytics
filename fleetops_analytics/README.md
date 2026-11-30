# FleetOps Analytics Engineering

This directory contains the DuckDB and dbt analytics engineering workflow for the FleetOps Analytics portfolio project.

The workflow reads standardised Silver-layer CSV datasets, builds analytical models in DuckDB using dbt, and exports three Gold reporting datasets for the Power BI report.

The DuckDB/dbt workflow is a separate downstream consumer of the Silver layer. It does not load data from the MySQL warehouse.

## Architecture

```text
Silver CSV datasets
       |
       v
DuckDB + dbt
       |
       +--> Staging views
       |
       +--> Intermediate views
       |
       +--> Gold mart tables
                  |
                  v
          Gold CSV exports
                  |
                  v
              Power BI
```

## Project structure

```text
fleetops_analytics/
|-- models/
|   |-- staging/
|   |   |-- stg_vehicle_trip_activity.sql
|   |   |-- stg_vehicles.sql
|   |   |-- schema.yml
|   |-- intermediate/
|   |   |-- int_trip_depot_resolution.sql
|   |   |-- int_trip_operational_metrics.sql
|   |-- marts/
|       |-- gold_data_quality.sql
|       |-- gold_trip_performance.sql
|       |-- gold_vehicle_performance.sql
|-- dbt_project.yml
|-- export_gold_tables.py
```

## Models and materialisations

The project contains seven dbt models:

| Layer | Model | Materialisation |
|---|---|---|
| Staging | `stg_vehicle_trip_activity` | View |
| Staging | `stg_vehicles` | View |
| Intermediate | `int_trip_depot_resolution` | View |
| Intermediate | `int_trip_operational_metrics` | View |
| Gold mart | `gold_data_quality` | Table |
| Gold mart | `gold_trip_performance` | Table |
| Gold mart | `gold_vehicle_performance` | Table |

Materialisation is configured in `dbt_project.yml`: staging and intermediate models are views; mart models are tables.

## Data quality tests

The staging schema defines six column-level tests on `stg_vehicle_trip_activity`:

| Column | Tests |
|---|---|
| `eroad_trip_id` | `unique`, `not_null` |
| `vehicle_id` | `not_null` |
| `trip_date` | `not_null` |
| `time_quality_status` | `not_null` |
| `job_reference_status` | `not_null` |

The completed project validation recorded **6 of 6 dbt tests passed**. These tests cover the configured staging columns; they are not a complete test of every business rule or every model.

## Prerequisites

- The project's Python environment, with `dbt-core` and `dbt-duckdb` installed.
- A DuckDB profile configured for the `fleetops_analytics` profile.
- Silver CSV inputs available in the sibling `FleetOps_MultiSource_Portfolio/data/silver/` directory.

The dbt profile is configured outside this repository in the local dbt profile location. Do not commit local profile files, credentials or local DuckDB database files.

## Running the workflow

Run these commands from the `fleetops_analytics` directory.

```powershell
# Check the connection to the configured DuckDB target.
dbt debug

# Build the staging, intermediate and Gold models.
dbt run

# Execute the configured data-quality tests.
dbt test

# Export the Gold mart tables to the repository's reports/gold directory.
python .\export_gold_tables.py
```

Run the Gold export script after dbt has successfully built the mart tables.

## Gold reporting outputs

The export script produces these CSV datasets under the repository's `reports/gold/` directory:

| Output | Purpose |
|---|---|
| `gold_trip_performance.csv` | Trip performance reporting |
| `gold_vehicle_performance.csv` | Vehicle-level recorded activity reporting |
| `gold_data_quality.csv` | Trip-level data-quality classifications |

These exported CSV files are consumed by the Power BI report.

## Validated project results

The completed project run recorded:

- Seven dbt models built successfully.
- Six configured dbt tests passed.
- Three Gold reporting datasets exported.
- 1,690 trip records represented in the Gold data-quality output.
- 42 vehicles represented in the Gold vehicle-performance output.

These are results from the completed project validation. A fresh run still requires the appropriate input files and local profile configuration.

## Analytical considerations

- The models preserve and classify data-quality conditions rather than silently treating every source record as valid.
- Scheduled job timestamps are not actual journey timestamps; actual journey duration cannot be established from those fields.
- Recorded distance and engine hours describe vehicle activity. They do not establish capacity-based fleet utilisation.
- Missing job references and unassigned movements are distinct classifications in the data-quality output.
- Gold outputs are reporting datasets; interpret their measures within the limitations documented in the main project README and `docs/kpi_definitions.md`.

## Related documentation

- Main project overview: `../README.md`
- Data architecture: `../docs/architecture.md`
- KPI definitions and caveats: `../docs/kpi_definitions.md`
- Detailed findings: `../docs/key_findings.md`
