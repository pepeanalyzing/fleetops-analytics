# FleetOps — Milestone 2: Bronze-to-Silver ETL

## 1. Before running

Make a backup copy of the whole project folder.

The ETL reads Bronze and writes new files to Silver. It does not modify Bronze.

## 2. Run

Open a terminal at the project root and run:

```powershell
python python/build_silver.py
```

No new package is required if pandas is already installed.

## 3. Expected outputs

- `data/silver/` — cleaned copies of source CSVs, preserving source lineage.
- `reports/silver/transformation_log.csv` — changes and file-level row counts.
- `reports/silver/data_quality_exceptions.csv` — missing values and invalid values requiring review.
- `reports/silver/duplicate_records_excluded.csv` — exact duplicate rows excluded from Silver.

## 4. Transformation policy

- Vehicle IDs are standardised to uppercase with hyphens.
- Known depot alias `Palmy North` is mapped to `Palmerston North`.
- `Hawkes Bay` is not treated as a depot. It is flagged for resolution against the vehicle master.
- Exact duplicate rows are excluded from Silver, while Bronze remains unchanged.
- Missing distances and litres are retained as null and flagged; they are not imputed.
- Negative maintenance cost is retained but flagged.
- Expected blank trip end times for `Unassigned Movement` are retained without being flagged.
- Source lineage is preserved using `source_file` and `source_row_number`.

## 5. Bronze-to-Silver reconciliation results

Independent validation completed across all 11 datasets.

| Measure | Result |
|---|---:|
| Bronze records | 12,875 |
| Exact duplicate exclusions | 4 |
| Expected Silver records | 12,871 |
| Actual Silver records | 12,871 |
| Unexplained variance | 0 |

All 11 datasets passed record-count reconciliation.

Report: `reports/silver/bronze_silver_count_reconciliation.csv`

## 6. Primary-key and referential-integrity validation

All 11 Silver datasets passed candidate-key completeness and uniqueness validation.

- Missing candidate-key values: 0.
- Duplicate candidate-key records: 0.
- Operating Budget uses the composite candidate key `period_month + depot + cost_category`.

Report: `reports/silver/silver_primary_key_validation.csv`

Six cross-dataset referential-integrity relationships were also tested:

| Relationship | Result |
|---|---|
| Jobs → Vehicles | PASS |
| Jobs → Drivers | PASS |
| Invoices → Jobs | PASS |
| EROAD Trips → Vehicles | PASS |
| Maintenance → Vehicles | PASS |
| Fuel → Vehicles | PASS |

A total of 8,842 non-null foreign-key values were checked, with zero unmatched references.

Report: `reports/silver/silver_referential_integrity_summary.csv`

## 7. Source-lineage validation

All 11 Silver datasets passed independent source-lineage validation.

The validation confirmed:

- No missing lineage fields.
- No invalid source row numbers.
- No missing Bronze file references.
- No out-of-range source rows.
- No Bronze-to-Silver record mismatches after accounting for ETL transformations.
- No duplicate lineage references.

Total Silver records checked: 12,871.

Report: `reports/silver/silver_source_lineage_validation.csv`

## 8. Duplicate exclusion verification

Four exact duplicate records were excluded from Silver.

Independent validation confirmed that each excluded Bronze record had exactly one corresponding retained record in Silver.

| Dataset | Excluded duplicates | Result |
|---|---:|---|
| Jobs | 1 | PASS |
| Maintenance Work Orders | 1 | PASS |
| Fuel Transactions | 1 | PASS |
| Vehicle Trip Activity | 1 | PASS |

Report: `reports/silver/duplicate_records_excluded.csv`

## 9. Data-quality exception review

A total of 684 exceptions were recorded across six exception categories.

| Exception | Count | Treatment |
|---|---:|---|
| Jobs — scheduled end before scheduled start | 679 | Retain and investigate |
| Jobs — missing planned distance | 1 | Retain; exclude from affected calculations |
| Fuel — missing litres | 1 | Retain; exclude from affected calculations |
| Vehicle trips — missing distance | 1 | Retain; exclude from affected calculations |
| Maintenance — negative cost | 1 | Retain and investigate |
| Vehicle trips — non-canonical depot | 1 | Retain and resolve against vehicle master |

Severity:

- Review: 683
- High: 1

The exception disposition register accounts for all 684 exceptions.

Independent validation confirmed that all six categories and their counts match the original exception report.

Reports:

- `reports/silver/data_quality_exceptions.csv`
- `reports/silver/exception_disposition_register.csv`
- `reports/silver/exception_disposition_validation.csv`

All six exception categories remain open pending further investigation. Documentation of an exception does not mean the underlying source issue has been resolved.

## 10. Finding: Scheduled End Time Earlier Than Scheduled Start Time

**Dataset:** Jobs  
**Source system:** eCoachManager  
**Affected Silver records:** 679 of 1,800 (37.7%)

### Investigation results

- Bronze records with end time earlier than start time: 679.
- Silver records with end time earlier than start time: 679.
- The issue originates in the Bronze source data and was not introduced by the Silver ETL process.

### Treatment decision

- Retain the original scheduled start and end times.
- Do not automatically reverse or modify timestamps.
- Do not exclude affected records solely because of this issue.
- Flag affected records for investigation.
- Do not interpret scheduled times as actual journey durations.

### Outstanding limitation

Actual start and end timestamps are not available in the Jobs dataset. Actual journey duration therefore cannot be established from these fields.

The 679 affected records remain an open source-data issue.

## 11. Outstanding work before Silver sign-off

- Complete final review of all validation reports.
- Confirm the transformation and exception documentation is consistent.
- Retain the outstanding source-data issues in the exception register.
- Formally approve the Silver datasets before loading them into MySQL.

**Status: Silver validation substantially completed. Formal sign-off outstanding.**