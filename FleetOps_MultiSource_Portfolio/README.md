# FleetOps Intelligence — Multi-Source Coach Transport Analytics

## Purpose

FleetOps Intelligence is a synthetic portfolio case study demonstrating how operational and financial information from multiple simulated business applications can be integrated, standardised, validated and prepared for reporting.

The project represents a fictional New Zealand coach transport operator using synthetic 2025 data. It demonstrates source-data profiling, Bronze-to-Silver ETL, data quality controls, source lineage and downstream analytical use.

## Important disclosure

This is an independently created simulation. It is not affiliated with Tranzit, does not contain Tranzit data and does not reproduce any organisation's internal systems. EROAD, eCoachManager, Microsoft Dynamics and other application names are used only to frame the types of source-system exports an analyst may encounter. All datasets are synthetic.

## Scope and source assumptions

- Reporting period: calendar year 2025.
- Fictional operator with four depots and 42 vehicles.
- Source data is represented as manual CSV and Excel exports.
- Simulated eCoachManager extracts cover jobs, bookings, quotes, invoices, drivers, vehicles and maintenance.
- Simulated EROAD extracts cover vehicle activity and fuel transactions.
- Simulated Excel extracts cover finance ledger, budgets and incident records.
- Microsoft Dynamics is not included in this release because its module and role were not confirmed.

## Source data and folder structure

```text
FleetOps_MultiSource_Portfolio/
|-- data/
|   |-- bronze/
|   |   |-- eroad/
|   |   |-- ecoachmanager/
|   |   |-- excel/
|   |-- silver/
|       |-- eroad/
|       |-- ecoachmanager/
|       |-- excel/
|-- docs/
|-- fleetops_dw.sql
```

- `data/bronze/eroad/` — original synthetic EROAD-style exports.
- `data/bronze/ecoachmanager/` — original synthetic eCoachManager-style exports.
- `data/bronze/excel/` — synthetic finance, budget and incident workbooks and extracts.
- `data/silver/` — standardised outputs produced by the Python ETL process.
- `docs/` — source, business and KPI documentation.

The separate repository-level `python/` directory contains the ETL and validation scripts. The separate `fleetops_analytics/` project consumes Silver CSV datasets for DuckDB/dbt modelling. MySQL is a separate downstream workflow.

## Bronze-to-Silver processing results

The completed ETL processed 11 source datasets.

| Measure | Result |
|---|---:|
| Bronze records | 12,875 |
| Silver records | 12,871 |
| Exact duplicate records excluded | 4 |
| Unexplained record-count variance | 0 |

The four exact duplicate records were excluded through documented transformation rules. Original Bronze datasets were preserved.

The Silver outputs retain source lineage and preserve missing business values as null where appropriate. Standardisation and validation include identifier and depot mapping, candidate-key checks, referential integrity checks, source-lineage validation, record-count reconciliation and exception recording.

## Silver dataset inventory

| Dataset | Silver records |
|---|---:|
| Drivers | 75 |
| Invoices | 1,652 |
| Jobs | 1,800 |
| Maintenance work orders | 500 |
| Quotes | 1,800 |
| Vehicles | 42 |
| Fuel transactions | 2,200 |
| EROAD vehicle trips | 1,690 |
| Finance general ledger | 2,800 |
| Incident register | 120 |
| Monthly operating budget | 192 |
| **Total** | **12,871** |

## Validation summary

The Silver technical validation report records:

| Control | Result |
|---|---|
| Candidate-key validation | 11 of 11 passed |
| Referential integrity | 6 of 6 passed |
| Source-lineage validation | 11 of 11 passed |
| Bronze-to-Silver count reconciliation | Passed |
| Duplicate exclusion verification | 4 of 4 passed |
| Consolidated technical review | 9 PASS, 0 REVIEW |

Six referential-integrity relationships were checked. There were 8,842 non-null foreign-key values checked and zero unmatched references. This does not mean every foreign-key field is populated; it means the non-null references tested matched their corresponding records.

**Approval status:** Technical validation passed. The Silver-layer report records formal approval as pending. Technical validation and formal sign-off are separate statuses.

## Documented data-quality exceptions

The Silver ETL recorded 684 exceptions across six categories:

| Dataset / field | Count | Severity |
|---|---:|---|
| Jobs — `scheduled_end` | 679 | Review |
| Jobs — `planned_distance_km` | 1 | Review |
| Fuel transactions — `litres` | 1 | Review |
| Vehicle trip activity — `distance_km` | 1 | Review |
| Maintenance work orders — `maintenance_cost_nzd` | 1 | High |
| Vehicle trip activity — `depot` | 1 | Review |
| **Total** | **684** | |

All six categories were documented in the exception disposition register and remain open for investigation. Recording and validating an exception does not resolve the underlying source-data issue.

### Significant scheduling anomaly

The Jobs dataset contains 679 records where `scheduled_end` is earlier than `scheduled_start`.

The affected records were present in Bronze and retained in Silver. The ETL did not reverse timestamps or remove these records solely because of the anomaly.

The Jobs dataset does not contain actual start and end timestamps. Actual journey duration cannot be established from the scheduled fields.

## Integration keys

The project uses the following candidate integration fields:

- Vehicle: standardised `vehicle_id`.
- Job: `job_id` and `linked_job_reference`.
- Booking: `booking_id`.
- Work order: `work_order_id`.
- Fuel transaction: `fuel_transaction_id`.
- Finance ledger: `reference`, where applicable.
- Time: service or transaction date and reporting month.
- Depot: canonical depot name.

These fields support integration and validation. A candidate key passing a technical uniqueness check does not, by itself, establish a permanent business-key guarantee.

## Analytical considerations

- EROAD-to-job matching is not guaranteed to be one-to-one. A vehicle movement may cover multiple jobs or include dead running, repositioning or other non-job activity.
- Missing job references require investigation; they are not automatically proof that a trip is invalid.
- Fuel spend from EROAD and the finance ledger is not guaranteed to match exactly. Reconcile using references where available and report unmatched records.
- Invoice totals and job quotes can differ for legitimate reasons, including variations, waiting time or additional charges.
- Distance and engine hours describe recorded vehicle activity. Do not calculate a time-based utilisation percentage without an available-capacity denominator.
- Incident records are synthetic and are not a measure of real-world safety performance.
- Preserve original Bronze data. Record transformations and exception decisions in Silver rather than silently overwriting source records.

## Related project components

- Repository-level ETL and validation scripts: `../python/`
- DuckDB and dbt analytics engineering project: `../fleetops_analytics/`
- Main project overview: `../README.md`
- Architecture documentation: `../docs/architecture.md`
- KPI definitions and caveats: `../docs/kpi_definitions.md`
- Silver technical validation report: `../docs/silver_layout_signoff_report.md`
