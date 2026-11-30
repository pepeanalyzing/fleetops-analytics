# FleetOps Intelligence — Bronze Data Quality Assessment

> Synthetic portfolio dataset. Fictional transport operator. No real company data.

## 1. Profiling summary
- CSV files discovered: **11**
- Files loaded successfully: **11**
- Total source rows: **12,875**
- Exact duplicate rows across files: **4**
- Null cells across files: **594**
- Duplicate candidate-key rows: **8**
- Null candidate-key rows: **0**
- Unparseable nonblank date values: **0**

## 2. File inventory
| Source file | Rows | Columns | Status |
|---|---:|---:|---|
| ecoachmanager/drivers.csv | 75 | 6 | OK |
| ecoachmanager/invoices.csv | 1652 | 7 | OK |
| ecoachmanager/jobs.csv | 1801 | 13 | OK |
| ecoachmanager/maintenance_work_orders.csv | 501 | 10 | OK |
| ecoachmanager/quotes.csv | 1800 | 8 | OK |
| ecoachmanager/vehicles.csv | 42 | 9 | OK |
| eroad/fuel_transactions.csv | 2201 | 8 | OK |
| eroad/vehicle_trip_activity.csv | 1691 | 11 | OK |
| excel/finance_general_ledger.csv | 2800 | 7 | OK |
| excel/incident_register.csv | 120 | 8 | OK |
| excel/monthly_operating_budget.csv | 192 | 4 | OK |

## 3. Key findings and interpretation
- This is an initial source-profile, not a completed cleansing or reconciliation exercise.
- Duplicate counts are reported separately from candidate-key duplicates; a repeated key is not automatically safe to delete.
- Missing values must be assessed against business meaning. For example, a blank trip end time may be structurally valid for an unassigned movement.
- Date parsing results should be reviewed against source-specific formats before any transformation.
- Bronze source files were read only; this script does not modify them.

## 4. Required analyst review
1. Confirm canonical vehicle identifiers and depot names.
2. Review each duplicate candidate and decide whether it is an exact duplicate or a legitimate repeated business event.
3. Classify missing values as invalid, optional or structurally expected.
4. Investigate invalid numeric values and cross-system mismatches.
5. Record every Silver transformation and rejected record with a reason.

## 5. Output files
- `row_counts.csv`
- `null_summary.csv`
- `duplicate_summary.csv`
- `key_checks.csv`
- `date_ranges.csv`

This report is generated from the files currently present in `data/bronze`. Re-run the script after any source-file changes.