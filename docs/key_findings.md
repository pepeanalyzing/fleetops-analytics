# FleetOps Analytics — Key Findings

## 1. Dataset Overview

The analysis uses synthetic 2025 operational data representing a fictional New Zealand transport operator.

| Metric | Result |
|---|---:|
| Total trip records | 1,690 |
| Total recorded distance | 322,065 km |
| Total engine hours | 7,107 |
| Vehicles represented | 42 |

## 2. Trip Activity by Category

| Trip Category | Trip Records |
|---|---:|
| Charter | 315 |
| Corporate Transfer | 311 |
| Interstate | 308 |
| School Contract | 299 |
| Urban Service | 297 |
| Unassigned Movement | 160 |
| **Total** | **1,690** |

Charter recorded the highest number of trips among the six categories. Unassigned Movement accounted for 160 records, which is a distinct category in the source data.

## 3. Distance by Reported Depot

| Reported Depot | Recorded Distance |
|---|---:|
| Napier | 84,395 km |
| Hastings | 82,192 km |
| Palmerston North | 80,601 km |
| Wellington | 74,487 km |
| Hawkes Bay | 390 km |
| **Total** | **322,065 km** |

Napier recorded the highest total distance in the dashboard. The Hawkes Bay entry is retained as a reported depot value and should not be treated as a canonical depot without further review.

## 4. Fleet Utilisation

The vehicle-level analysis identifies vehicles with the highest recorded distance and engine hours.

| Vehicle | Recorded Distance | Engine Hours | Trips |
|---|---:|---:|---:|
| BUS-013 | 10,337.90 km | 219.55 | 55 |

BUS-013 ranked highest in both recorded distance and engine hours in the reviewed results. These measures indicate recorded workload; they do not independently establish vehicle efficiency or performance.

## 5. Data Quality Findings

### Time-related records

| Time Quality Status | Records |
|---|---:|
| Valid Time Order | 870 |
| End Before Start | 563 |
| Missing Time | 160 |
| Identical Times | 97 |
| **Total** | **1,690** |

There were 820 records classified with time-related exceptions.

### Missing job references

A total of 271 trip records were identified as having missing job references.

| Trip Category | Missing Job References |
|---|---:|
| Corporate Transfer | 64 |
| Urban Service | 60 |
| Interstate | 59 |
| School Contract | 47 |
| Charter | 41 |
| Unassigned Movement | 0 |
| **Total** | **271** |

The missing references are data quality exceptions requiring review. They should not automatically be interpreted as evidence that the underlying trips were invalid.

### Depot exceptions

The dashboard reports two depot exceptions flagged for review. Reported depot values and vehicle home depots are retained as separate information rather than silently overwritten.

## 6. Key Analytical Observations

1. Charter had the highest trip volume among the recorded trip categories.
2. Napier had the highest recorded distance by reported depot.
3. BUS-013 had the highest recorded vehicle distance and engine hours in the reviewed results.
4. Time-related exceptions affected 820 of the 1,690 trip records.
5. Missing job references affected 271 trip records, with the highest count in Corporate Transfer.
6. Depot exceptions demonstrate the importance of distinguishing reported operational values from reference data.

## 7. Business Intelligence Implications

The analysis demonstrates how operational reporting can help management:

- Monitor trip activity across service categories and depots.
- Identify vehicles with high recorded workloads.
- Investigate incomplete or inconsistent operational records.
- Improve the reliability of reporting through data validation.
- Distinguish operational activity from data quality issues.

## 8. Interpretation and Limitations

All data is synthetic and created for portfolio demonstration purposes.

The results describe the supplied dataset only. They should not be generalised to a real transport operator.

The analysis focuses on operational activity and data quality. It does not establish profitability, fuel efficiency, vehicle reliability or service quality.

