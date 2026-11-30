# Build Checklist

## Milestone 1 — Source understanding
- [ ] Inspect all Bronze files
- [ ] Record row counts, columns, types and candidate keys
- [ ] Identify intentional and unexpected quality issues
- [ ] Approve canonical depot and vehicle ID mappings

## Milestone 2 — Silver ETL
- [ ] Standardise text, dates, IDs and depot names
- [ ] Remove duplicates with a logged rule
- [ ] Flag missing and invalid values
- [ ] Create exception tables
- [ ] Preserve source lineage

## Milestone 3 — Reconciliation
- [ ] Match ECM jobs to EROAD trips
- [ ] Reconcile fuel transactions to finance ledger
- [ ] Reconcile maintenance work orders to finance ledger
- [ ] Compare quoted and invoiced revenue
- [ ] Record match status, variance and confidence

## Milestone 4 — Gold model
- [ ] Create Date, Vehicle, Driver, Depot and Customer dimensions
- [ ] Create separate fact tables for Jobs, Trips, Fuel, Maintenance, Invoices, Finance, Budgets and Incidents
- [ ] Validate grain and relationships

## Milestone 5 — Power BI
- [ ] Executive Overview
- [ ] Operations & Jobs
- [ ] Fleet & EROAD
- [ ] Workshop & Maintenance
- [ ] Finance & Reconciliation
- [ ] Safety & Incidents

## Milestone 6 — Assurance and publication
- [ ] Reconcile Power BI measures to SQL/Python outputs
- [ ] Test filters and edge cases
- [ ] Document limitations
- [ ] Write management insights and recommendations
- [ ] Publish synthetic-data case study and GitHub repository
