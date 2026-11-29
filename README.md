# FleetOps Analytics

### End-to-End Data Analytics and Business Intelligence Project

## Project Overview

FleetOps Analytics is an end-to-end data analytics portfolio project based on a fictional New Zealand transport operator.

The project demonstrates how data from multiple operational and business systems can be transformed into validated datasets, structured for analysis and presented through an interactive Power BI dashboard.

The technology stack includes Python, Pandas, MySQL, DuckDB, dbt and Power BI.

**Data disclaimer:** All datasets are synthetic and created for portfolio demonstration purposes. They do not represent a real transport company or its customers.

## Business Objectives

- Consolidate data from multiple operational sources.
- Standardise and validate operational records.
- Build a relational data warehouse.
- Develop analytical models for reporting.
- Monitor fleet utilisation and operational activity.
- Identify data quality issues affecting reporting reliability.

## Solution Architecture

The project follows a layered data pipeline:

1. **Bronze:** Original CSV files and Excel workbooks.
2. **Python ETL:** Data profiling, transformation, standardisation and validation.
3. **Silver:** Standardised datasets with exception and lineage records.
4. **MySQL:** Relational data warehouse.
5. **DuckDB and dbt:** Analytical modelling and Gold reporting datasets.
6. **Power BI:** Interactive operational and data quality reporting.

MySQL and DuckDB/dbt are separate downstream workflows from the Silver layer.

See [Architecture Documentation](docs/architecture.md).

## Technology Stack

| Area | Technology |
|---|---|
| Programming and transformation | Python, Pandas |
| Relational database | MySQL |
| Analytical database | DuckDB |
| Analytics engineering | dbt |
| Business intelligence | Power BI |
| Data formats | CSV, Excel |
| Version control | Git, GitHub |

## Project Results

| Measure | Result |
|---|---:|
| Silver trip records analysed | 1,690 |
| Total recorded distance | 322,065 km |
| Total engine hours | 7,107 |
| Vehicles represented | 42 |
| MySQL warehouse tables | 11 |
| MySQL loaded rows | 12,871 |
| dbt FleetOps models | 7 |
| dbt tests passed | 6 of 6 |

## Power BI Dashboard

The Power BI report contains three pages.

### 1. Operational Performance

Examines trip volumes, distance, engine hours, trip categories and reported depot activity.

![Operational Performance](reports/operational_performance.png)

### 2. Fleet Utilisation

Examines vehicle-level distance, engine hours and recorded trip activity.

![Fleet Utilisation](reports/fleet_utilisation.png)

### 3. Data Quality

Highlights time-related exceptions, missing job references and depot exceptions.

![Data Quality](reports/data_quality.png)

## Key Findings

- Charter recorded the highest trip volume among the six trip categories.
- Napier recorded the highest total distance by reported depot.
- BUS-013 ranked highest in recorded distance and engine hours in the reviewed vehicle results.
- 820 trip records were classified with time-related exceptions.
- 271 trip records had missing job references.
- Two depot exceptions were flagged for review in the dashboard.

These findings describe the synthetic dataset only. They do not establish vehicle efficiency, profitability or real-world operational performance.

See [Detailed Key Findings](docs/key_findings.md).

## Data Quality and Validation

The project includes:

- Bronze-to-Silver record count reconciliation.
- Primary key validation.
- Referential integrity checks.
- Duplicate record review.
- Missing-value and exception analysis.
- Source lineage validation.
- Exception disposition tracking.
- MySQL load reconciliation.

Six referential integrity checks reported zero unmatched references.

## Repository Structure

    FleetOps Analytics/
    â”œâ”€â”€ docs/
    â”‚   â”œâ”€â”€ architecture.md
    â”‚   â””â”€â”€ key_findings.md
    â”œâ”€â”€ fleetops_analytics/
    â”‚   â”œâ”€â”€ models/
    â”‚   â”‚   â”œâ”€â”€ staging/
    â”‚   â”‚   â”œâ”€â”€ intermediate/
    â”‚   â”‚   â””â”€â”€ marts/
    â”‚   â”œâ”€â”€ dbt_project.yml
    â”‚   â””â”€â”€ export_gold_tables.py
    â”œâ”€â”€ python/
    â”œâ”€â”€ reports/
    â”‚   â”œâ”€â”€ gold/
    â”‚   â”œâ”€â”€ mysql/
    â”‚   â”œâ”€â”€ profiling/
    â”‚   â”œâ”€â”€ silver/
    â”‚   â”œâ”€â”€ operational_performance.png
    â”‚   â”œâ”€â”€ fleet_utilisation.png
    â”‚   â”œâ”€â”€ data_quality.png
    â”‚   â””â”€â”€ FleetOps_Analytics_Dashboard.pbix
    â”œâ”€â”€ sql/
    â””â”€â”€ README.md

## Limitations

This is a portfolio demonstration using synthetic data. It is not a production deployment.

The dashboard focuses on operational performance, fleet utilisation and data quality. Revenue, cost and profitability analysis are outside the current project scope.

## Author

**Pepe Milne-Rodrigues**

Aspiring Data Analyst | Business Intelligence | Analytics Engineering

Portfolio: https://pepeportfolio.netlify.app/

GitHub: https://github.com/pepeanalyzing
