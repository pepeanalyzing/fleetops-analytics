# FleetOps Intelligence
## Milestone 2 — Bronze-to-Silver ETL
### Silver Layer Technical Validation and Sign-off Report

**Project:** FleetOps Intelligence  
**Milestone:** 2 — Bronze-to-Silver ETL  
**Data architecture:** Bronze → Silver → Gold  
**Data classification:** Synthetic portfolio data  
**Validation status:** Technical validation passed  
**Formal approval:** Pending

---

## 1. Executive Summary

The FleetOps Bronze-to-Silver ETL process has been completed and subjected to independent technical validation.

Eleven source datasets were processed, producing 12,871 Silver records from 12,875 Bronze records.

Four exact duplicate records were excluded through documented transformation rules. Original Bronze datasets remain unchanged.

The consolidated validation review returned nine PASS results and zero REVIEW results.

The Silver layer has passed the principal technical controls covering:

- Candidate-key completeness and uniqueness.
- Referential integrity.
- Source lineage and record traceability.
- Bronze-to-Silver record-count reconciliation.
- Duplicate exclusion verification.
- Data-quality exception documentation.
- Transformation logging.

Six categories of data-quality exceptions remain open. These have been documented and retained for investigation rather than silently corrected or removed.

**Conclusion:** Silver-layer technical validation has passed. Formal approval for progression to MySQL loading remains pending.

## 2. Bronze-to-Silver Processing Summary

| Measure | Result |
|---|---:|
| Source datasets processed | 11 |
| Bronze records | 12,875 |
| Exact duplicate records excluded | 4 |
| Silver records produced | 12,871 |
| Unexplained record-count variance | 0 |

The ETL process:

- Preserved source lineage.
- Standardised vehicle identifiers.
- Standardised known depot aliases.
- Excluded exact duplicate records.
- Retained missing business values as null.
- Recorded data-quality exceptions.
- Preserved original Bronze data.

## 3. Candidate-Key Validation

All 11 Silver datasets passed candidate-key completeness and uniqueness validation.

| Dataset | Candidate key | Records | Result |
|---|---|---:|---|
| Drivers | driver_id | 75 | PASS |
| Invoices | invoice_id | 1,652 | PASS |
| Jobs | job_id | 1,800 | PASS |
| Maintenance | work_order_id | 500 | PASS |
| Quotes | booking_id | 1,800 | PASS |
| Vehicles | vehicle_id | 42 | PASS |
| Fuel | fuel_transaction_id | 2,200 | PASS |
| EROAD Trips | eroad_trip_id | 1,690 | PASS |
| Finance GL | ledger_transaction_id | 2,800 | PASS |
| Incidents | incident_id | 120 | PASS |
| Operating Budget | period_month + depot + cost_category | 192 | PASS |

No missing candidate-key components or duplicate candidate-key records were detected.

**Evidence:** `silver_primary_key_validation.csv`

## 4. Referential Integrity

Six cross-dataset relationships were tested.

| Relationship | Records checked | Unmatched | Result |
|---|---:|---:|---|
| Jobs → Vehicles | 1,800 | 0 | PASS |
| Jobs → Drivers | 1,800 | 0 | PASS |
| Invoices → Jobs | 1,652 | 0 | PASS |
| EROAD Trips → Vehicles | 1,690 | 0 | PASS |
| Maintenance → Vehicles | 500 | 0 | PASS |
| Fuel → Vehicles | 2,200 | 0 | PASS |

A total of 8,842 non-null foreign-key values were checked, with zero unmatched references.

This validation does not establish that every foreign-key field is populated; it establishes that the non-null references tested matched their corresponding records.

**Evidence:** `silver_referential_integrity_summary.csv`

## 5. Source-Lineage Validation

All 12,871 Silver records passed source-lineage validation.

The checks confirmed:

- No missing lineage fields.
- No invalid source row numbers.
- No missing Bronze file references.
- No out-of-range source rows.
- No Bronze-to-Silver record mismatches after accounting for the ETL transformations.
- No duplicate lineage references.

**Evidence:** `silver_source_lineage_validation.csv`

## 6. Duplicate Exclusion Verification

Four exact duplicate records were excluded.

| Dataset | Exclusions | Result |
|---|---:|---|
| Jobs | 1 | PASS |
| Maintenance Work Orders | 1 | PASS |
| Fuel Transactions | 1 | PASS |
| Vehicle Trip Activity | 1 | PASS |

Independent validation confirmed that each excluded Bronze record had one corresponding retained record in Silver.

**Evidence:** `duplicate_records_excluded.csv`

## 7. Data-Quality Exceptions

A total of 684 exceptions were recorded across six categories.

| Dataset | Field | Count | Severity |
|---|---|---:|---|
| Jobs | scheduled_end | 679 | Review |
| Jobs | planned_distance_km | 1 | Review |
| Fuel Transactions | litres | 1 | Review |
| Vehicle Trip Activity | distance_km | 1 | Review |
| Maintenance Work Orders | maintenance_cost_nzd | 1 | High |
| Vehicle Trip Activity | depot | 1 | Review |
| **Total** | | **684** | |

All six categories were documented in the exception disposition register.

Independent validation confirmed that the register matches the original exception report exactly.

The underlying exceptions remain open. Documentation and validation of their treatment do not constitute resolution of the source-data issues.

**Evidence:**
- `data_quality_exceptions.csv`
- `exception_disposition_register.csv`
- `exception_disposition_validation.csv`

## 8. Significant Source-Data Finding

### Scheduled End Time Earlier Than Scheduled Start Time

**Dataset:** Jobs  
**Source system:** eCoachManager  
**Affected records:** 679 of 1,800 (37.7%)

Investigation established:

- 679 affected records exist in Bronze.
- 679 affected records remain in Silver.
- The ETL did not introduce the anomaly.

Treatment:

1. Retain original scheduled timestamps.
2. Do not automatically reverse timestamps.
3. Do not remove affected records solely because of the anomaly.
4. Flag affected records for investigation.
5. Do not interpret scheduled timestamps as actual journey durations.

**Limitation:** The Jobs dataset does not contain actual start and end timestamps. Actual journey duration cannot be established from these fields.

## 9. Consolidated Validation Results

| Control | Result |
|---|---|
| Silver datasets present | PASS — 11 |
| Candidate-key validation | PASS — 11/11 |
| Referential integrity | PASS — 6/6 |
| Source-lineage validation | PASS — 11/11 |
| Bronze-to-Silver reconciliation | PASS |
| Duplicate exclusion verification | PASS — 4/4 |
| Exception documentation | PASS |
| Exception disposition validation | PASS — 6/6 |
| Transformation log | PASS |

**Consolidated review: 9 PASS, 0 REVIEW.**

**Evidence:** `final_silver_review.csv`

## 10. Outstanding Limitations and Conditions

The following issues remain open:

1. Investigation of 679 scheduling anomalies.
2. Resolution of one missing planned distance.
3. Resolution of one missing fuel-litre value.
4. Resolution of one missing trip-distance value.
5. Investigation of one negative maintenance cost.
6. Resolution of one non-canonical depot value.

These limitations must be considered when developing analytical measures and the Gold data model.

No unsupported values should be imputed, and affected records should not contribute to calculations for which the required data is unavailable or unreliable.

## 11. Recommendation

Based on the completed technical validation, the Silver layer is recommended for conditional progression to the MySQL loading stage.

Conditions:

- Preserve the original Bronze datasets.
- Retain Silver lineage fields.
- Preserve the exception and transformation logs.
- Keep all six exception categories open until investigated.
- Implement appropriate data-quality flags and calculation exclusions in downstream models.
- Do not represent scheduled timestamps as actual journey durations.

The outstanding source-data anomalies do not automatically prevent loading the retained records, provided their limitations are preserved and appropriately handled.

## 12. Sign-off Record

| Approval item | Status |
|---|---|
| Bronze-to-Silver ETL completed | Complete |
| Technical validation | Passed |
| Exception documentation | Complete |
| Outstanding limitations documented | Complete |
| Formal Silver-layer approval | Pending |
| MySQL loading authorisation | Pending approval |

**Recommended decision:** Approve the Silver layer for conditional progression to MySQL loading, subject to review and acceptance of the documented limitations.

---

**End of Report**