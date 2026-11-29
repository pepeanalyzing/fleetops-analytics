# Business Requirements — FleetOps Intelligence

## Stakeholders
- Operations manager
- Fleet manager
- Workshop manager
- Finance manager
- Safety / compliance manager
- Reporting analyst

## Business questions
1. What jobs and services were scheduled and completed?
2. What revenue was quoted and invoiced?
3. How do EROAD vehicle movements compare with scheduled jobs?
4. What are vehicle distance, engine hours and idle time trends?
5. What are fuel costs and fuel efficiency indicators?
6. What maintenance work is open, overdue or driving downtime?
7. How do actual costs compare with budget by depot and month?
8. What incidents are recorded by type, severity, depot and status?
9. Which data records cannot be reconciled across source systems?

## Functional requirements
- Preserve raw source files.
- Standardise vehicle IDs, depot names and dates.
- Remove exact duplicates using source business keys.
- Validate referential integrity.
- Identify missing and invalid values.
- Match jobs to EROAD movements using reference where available; otherwise use documented fallback logic and confidence flags.
- Reconcile fuel and maintenance records to finance ledger where references exist.
- Produce exception tables with source row identifiers and reason codes.
- Create a star schema for Power BI.
- Document all KPI definitions and limitations.

## Non-functional requirements
- Repeatable transformations.
- Traceability to source file and record.
- Clear synthetic-data disclosure.
- No unsupported claims about actual Tranzit systems.
- Refreshable outputs and reproducible tests.
