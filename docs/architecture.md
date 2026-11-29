# FleetOps Analytics — Data Architecture

## 1. Project Overview

FleetOps Analytics is an end-to-end portfolio project demonstrating how operational data from multiple business systems can be transformed into reliable reporting outputs.

The project uses a fictional New Zealand transport operator and synthetic 2025 datasets. No real customer or company data is represented.

## 2. Architecture

The solution follows a layered data engineering and analytics architecture.

```mermaid
flowchart TD
    A["Bronze Sources<br/>eCoachManager CSVs<br/>eRoad CSVs<br/>Excel workbooks"]
    B["Python ETL<br/>Pandas transformations<br/>Standardisation and validation"]
    C["Silver Layer<br/>Cleaned CSV datasets<br/>Exception and lineage records"]

    D["MySQL Data Warehouse<br/>fleetops_dw<br/>11 relational tables"]
    E["DuckDB and dbt<br/>Staging models<br/>Intermediate models<br/>Gold marts"]

    F["Gold Reporting Tables<br/>Trip Performance<br/>Vehicle Performance<br/>Data Quality"]
    G["Power BI Dashboard<br/>Operational Performance<br/>Fleet Utilisation<br/>Data Quality"]

    A --> B
    B --> C
    C --> D
    C --> E
    E --> F
    F --> G
'```

## 3. Architecture Components

### Bronze — Source Data

The Bronze layer contains synthetic source datasets representing operational systems and business workbooks.

Source categories include:
- eCoachManager operational records.
- eRoad vehicle trip and fuel records.
- Excel-based finance, budget and incident records.

### Python ETL — Transformation

Python and Pandas are used to:
- Inspect and profile source datasets.
- Standardise identifiers and depot aliases.
- Transform Bronze records into Silver datasets.
- Identify missing and inconsistent values.
- Record transformation activity and exceptions.
- Validate primary keys and referential integrity.
- Reconcile Bronze and Silver record counts.

### Silver — Standardised Data

The Silver layer contains transformed CSV datasets prepared for downstream analytical processing.

Data quality outputs include exception reports, transformation logs, source lineage checks and validation summaries.

### MySQL — Relational Data Warehouse

The Silver datasets are loaded into the MySQL database `fleetops_dw`.

The warehouse contains 11 tables and 12,871 loaded rows. Referential integrity validation was performed across six checks, with zero unmatched references reported.

### DuckDB and dbt — Analytics Engineering

A separate DuckDB and dbt workflow reads the Silver CSV datasets.

The dbt project contains seven FleetOps models:
- Two staging models.
- Two intermediate models.
- Three Gold mart models.

The models produce reporting-ready outputs for trip performance, vehicle performance and data quality.

### Gold — Reporting Outputs

The Gold layer contains three reporting datasets:

- `gold_trip_performance`
- `gold_vehicle_performance`
- `gold_data_quality`

These datasets are exported as CSV files for reporting.

### Power BI — Business Intelligence

The Power BI dashboard contains three report pages:

1. **Operational Performance** — trip volumes, distance, engine hours, trip categories and depot activity.
2. **Fleet Utilisation** — vehicle-level distance, engine hours and recorded trip activity.
3. **Data Quality** — time-related exceptions, missing job references and depot exceptions.

## 4. Technology Stack

| Area | Technology |
|---|---|
| Data transformation | Python, Pandas |
| Data validation | Python |
| Relational warehouse | MySQL |
| Analytical database | DuckDB |
| Analytics engineering | dbt |
| Data visualisation | Power BI |
| Data formats | CSV |
| Version control | Git, GitHub |

## 5. Data Governance and Quality

The project includes:
- Source-to-output record reconciliation.
- Primary key validation.
- Referential integrity checks.
- Duplicate record review.
- Missing-value and exception analysis.
- Source lineage checks.
- Exception disposition records.

The project distinguishes between source data, standardised data and reporting outputs so that data quality issues remain visible rather than being silently overwritten.

## 6. Scope and Limitations

This is a portfolio demonstration built using synthetic data. It does not represent a live transport business or production deployment.

The dashboard focuses on operational performance, fleet utilisation and data quality. It does not currently provide validated revenue, cost or profitability reporting.
