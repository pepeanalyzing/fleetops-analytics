# Build Checklist

## Milestone 1 — Source understanding

- [ ] Inspect all Bronze files.
- [ ] Record row counts, columns, types and candidate keys.
- [ ] Identify intentional and unexpected quality issues.
- [ ] Approve canonical depot and vehicle ID mappings.

## Milestone 2 — Silver ETL

### ETL and transformation

- [x] Standardise text, dates, IDs and depot names.
- [x] Remove duplicates with a logged rule.
- [x] Flag missing and invalid values.
- [x] Create exception tables.
- [x] Preserve source lineage.

### Data-quality validation

- [x] Compare Bronze and Silver row counts for all 11 datasets.
- [x] Validate candidate-key completeness and uniqueness across all 11 datasets.
- [x] Validate referential integrity across six relationships.
- [x] Validate source lineage across all 11 datasets.
- [x] Verify duplicate exclusions against the duplicate log.
- [x] Review all recorded data-quality exceptions.
- [x] Investigate 679 Jobs records where scheduled end time precedes scheduled start time.
- [x] Confirm source anomalies are retained and not silently corrected.
- [x] Record transformation and exception-handling decisions.
- [x] Validate the exception disposition register against the original exception report.

### Outstanding sign-off

- [x] Complete final review of Silver validation reports.
- [x] Confirm all transformation and exception documentation is consistent.
- [x] Obtain formal Silver-layer sign-off before MySQL loading.

## Milestone 3 — Reconciliation

- [ ] Match ECM jobs to EROAD trips.
- [ ] Reconcile fuel transactions to finance ledger.
- [ ] Reconcile maintenance work orders to finance ledger.
- [ ] Compare quoted and invoiced revenue.
- [ ] Record match status, variance and confidence.

## Milestone 4 — Gold model

- [ ] Create Date, Vehicle, Driver, Depot and Customer dimensions.
- [ ] Create separate fact tables for Jobs, Trips, Fuel, Maintenance, Invoices, Finance, Budgets and Incidents.
- [ ] Validate grain and relationships.

## Milestone 5 — Power BI

- [ ] Executive Overview.
- [ ] Operations & Jobs.
- [ ] Fleet & EROAD.
- [ ] Workshop & Maintenance.
- [ ] Finance & Reconciliation.
- [ ] Safety & Incidents.

## Milestone 6 — Assurance and publication

- [ ] Reconcile Power BI measures to SQL/Python outputs.
- [ ] Test filters and edge cases.
- [ ] Document limitations.
- [ ] Write management insights and recommendations.
- [ ] Publish synthetic-data case study and GitHub repository.