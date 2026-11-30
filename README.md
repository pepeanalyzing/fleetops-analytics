# FleetOps Analytics

### End-to-End Data Engineering, Analytics Engineering and Business Intelligence Project

## Project Overview

FleetOps Analytics is an end-to-end data analytics portfolio project based on a fictional New Zealand transport operator.

The project demonstrates how operational and business data from multiple simulated source systems can be integrated, transformed, validated, modelled and presented through interactive business intelligence reporting.

The technology stack includes Python, Pandas, MySQL, DuckDB, dbt and Power BI.

**Data disclaimer:** All datasets are synthetic and independently created for portfolio demonstration purposes. They do not represent a real transport company or its customers.

## Business Objectives

- Consolidate information from multiple operational and business sources.
- Standardise identifiers, reference data and inconsistent records.
- Establish a traceable and validated data transformation process.
- Build a relational data warehouse.
- Develop analytical models for operational reporting.
- Monitor recorded fleet activity and trip performance.
- Identify data quality issues affecting reporting reliability.

## Solution Architecture

The solution follows a layered data architecture.

| Layer | Technology | Purpose |
|---|---|---|
| Bronze | CSV files and Excel workbooks | Preserve original source datasets |
| ETL | Python and Pandas | Profile, standardise, transform and validate data |
| Silver | Standardised CSV datasets | Provide traceable datasets with documented exceptions |
| Relational warehouse | MySQL | Store Silver datasets in a relational structure |
| Analytics engineering | DuckDB and dbt | Build staging, intermediate and Gold analytical models |
| Gold | Reporting-ready CSV datasets | Provide curated outputs for business intelligence |
| Visualisation | Power BI | Present operational performance and data quality insights |

**Architecture distinction:** MySQL and DuckDB/dbt are separate downstream workflows from the Silver layer. Power BI consumes the exported Gold CSV datasets produced by the DuckDB/dbt workflow.

See [Data Architecture](docs/architecture.md).

## Technology Stack

| Area | Technology |
|---|---|
| Programming | Python |
| Data transformation | Pandas |
| Relational database | MySQL |
| Analytical database | DuckDB |
| Analytics engineering | dbt |
| Business intelligence | Power BI |
| Data formats | CSV, Excel |
| Version control | Git and GitHub |

## Project Results

### Data Engineering and Warehouse

| Measure | Result |
|---|---:|
| Bronze records processed | 12,875 |
| Silver records produced | 12,871 |
| Exact duplicate records excluded | 4 |
| Source datasets processed | 11 |
| MySQL warehouse tables | 11 |
| MySQL records loaded | 12,871 |
| Referential integrity checks passed | 6 of 6 |
| Bronze-to-Silver record-count reconciliation | Passed |

### Analytics Engineering

| Measure | Result |
|---|---:|
| dbt staging models | 2 |
| dbt intermediate models | 2 |
| dbt Gold mart models | 3 |
| Total dbt models | 7 |
| Configured dbt tests passed | 6 of 6 |
| Gold reporting datasets | 3 |

### Operational Dataset

| Measure | Result |
|---|---:|
| Trip records analysed | 1,690 |
| Total recorded distance | 322,065 km |
| Total recorded engine hours | 7,107 |
| Vehicles represented | 42 |

## Power BI Dashboard

The Power BI report contains four pages.

### 1. Fleet Operations

Provides an overview of trip activity, recorded distance, engine hours and reported depot activity.

![Fleet Operations](reports/01_fleet_operations.png)

### 2. Trip Analysis

Examines trip volumes, service categories, recorded distance and engine hours.

![Trip Analysis](reports/02_trip_analysis.png)

### 3. Fleet Utilisation

Examines vehicle-level recorded distance, engine hours and trip activity.

These measures represent recorded vehicle activity. They should not be interpreted as a capacity-based utilisation percentage because available vehicle hours are not established in the dataset.

![Fleet Utilisation](reports/03_fleet_utilisation.png)

### 4. Data Quality

Highlights operational data quality issues, including time-related exceptions, missing job references and depot exceptions.

![Data Quality](reports/04_data_quality.png)

**Power BI report:** `reports/FleetOps_Analytics_Dashboard.pbix`

## Key Findings

The analysis identified the following patterns in the synthetic dataset:

- **Trip categories:** Charter recorded the highest trip volume, with 315 trips.
- **Depot activity:** Napier recorded the highest reported depot distance, at 84,395 km.
- **Vehicle activity:** BUS-013 ranked highest in the reviewed vehicle results, with 10,337.90 km and 219.55 engine hours.
- **Time-related exceptions:** 820 of the 1,690 trip records were classified with time-related exceptions.
- **Missing job references:** 271 trip records were identified with missing job references.
- **Depot exceptions:** Two depot exceptions were flagged for review in the dashboard.

These findings describe the synthetic dataset only. They do not independently establish vehicle efficiency, profitability, reliability or real-world operational performance.

See [Detailed Key Findings](docs/key_findings.md).

## Data Quality and Validation

Data quality is incorporated throughout the transformation process.

The validation framework includes:

- Bronze-to-Silver record-count reconciliation.
- Candidate-key completeness and uniqueness checks.
- Referential integrity validation.
- Duplicate record identification and exclusion verification.
- Source lineage validation.
- Missing-value and exception analysis.
- Exception disposition tracking.
- MySQL load reconciliation.

### Silver-Layer Technical Validation

| Control | Result |
|---|---|
| Candidate-key validation | 11 of 11 passed |
| Referential integrity | 6 of 6 passed |
| Source-lineage validation | 11 of 11 passed |
| Duplicate exclusion verification | 4 of 4 passed |
| Consolidated technical review | 9 PASS, 0 REVIEW |

The Silver ETL process recorded 684 source-data exceptions across six categories. These remain documented for investigation.

The dashboard separately identifies 820 time-related trip exceptions. These are different validation measures and should not be combined.

**Validation qualification:** Technical validation passed. Formal Silver-layer approval remains pending according to the validation report. Documenting an exception does not mean the underlying source-data issue has been resolved.

See [Silver Layer Technical Validation Report](docs/silver_layout_signoff_report.md).

## Repository Structure

```text
FleetOps_MultiSource_Portfolio_Starter/
|
|-- docs/
|   |-- architecture.md
|   |-- build_checklist.md
|   |-- key_findings.md
|   |-- kpi_definitions.md
|   |-- milestone_1_instructions.md
|   |-- milestone_2_instructions.md
|   |-- silver_layout_signoff_report.md
|
|-- FleetOps_MultiSource_Portfolio/
|   |-- data/
|   |   |-- bronze/
|   |   |-- silver/
|   |-- docs/
|   |-- fleetops_dw.sql
|
|-- fleetops_analytics/
|   |-- models/
|   |   |-- staging/
|   |   |-- intermediate/
|   |   |-- marts/
|   |-- dbt_project.yml
|   |-- export_gold_tables.py
|   |-- README.md
|
|-- python/
|   |-- ETL, loading and validation scripts
|
|-- reports/
|   |-- gold/
|   |-- mysql/
|   |-- profiling/
|   |-- silver/
|   |-- 01_fleet_operations.png
|   |-- 02_trip_analysis.png
|   |-- 03_fleet_utilisation.png
|   |-- 04_data_quality.png
|   |-- FleetOps_Analytics_Dashboard.pbix
|
|-- sql/
|-- README.md
```

## Limitations

This is a portfolio demonstration using synthetic data. It is not a production deployment.

Important analytical limitations include:

- Scheduled job timestamps are not actual journey timestamps.
- Vehicle capacity and available operating hours are not available to calculate time-based utilisation.
- Missing job references require investigation and should not automatically be treated as invalid trips.
- Reported depot values may require reference-data review.
- Revenue, cost and profitability reporting have not been fully developed or validated.

These limitations demonstrate the importance of responsible data interpretation.

## Synthetic Data Disclosure

FleetOps is a portfolio project built using simulated transport and fleet-management data. All operational records, vehicles, drivers, transactions and business scenarios are synthetic and do not represent actual customer, employee or company records.

Data-quality exceptions are intentionally retained where appropriate to demonstrate data profiling, exception identification, transformation controls, data lineage and validation processes. Identified exceptions should not be interpreted as verified real-world operational incidents.

## Author

**Pepe Milne-Rodrigues**

Aspiring Data Analyst | Business Intelligence | Analytics Engineering

Portfolio: https://pepeportfolio.netlify.app/

GitHub: https://github.com/pepeanalyzing
