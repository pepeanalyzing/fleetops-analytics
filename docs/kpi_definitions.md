# KPI Definitions — Initial Draft

| KPI | Definition | Caveat |
|---|---|---|
| Jobs Completed | Count distinct jobs with status Completed | Exclude cancelled/no-show |
| Job Completion Rate | Completed jobs / jobs due for service | Define eligible statuses |
| Quote Conversion Rate | Accepted quotes / decided quotes | Exclude pending quotes |
| Invoiced Revenue | Sum invoice amount | Not necessarily equal to quote |
| Vehicle Distance | Sum valid EROAD distance | Includes unassigned movements unless filtered |
| Job-linked Distance | EROAD distance linked to job reference | Incomplete links must be shown |
| Fuel Spend | Sum valid fuel transaction cost | Validate litres × price |
| Fuel Cost per km | Fuel spend / EROAD distance | Indicative fleet-level measure; period and coverage must align |
| Maintenance Spend | Sum valid work order cost | Negative values are exceptions |
| Downtime Days | Sum valid maintenance downtime | Check overlapping work orders |
| Budget Variance | Actual ledger spend − budget | Compare same depot, month and category |
| Budget Variance % | (Actual − Budget) / Budget | Blank if budget is zero |
| Incident Count | Count distinct incidents | Synthetic register only |
| Unmatched EROAD Movements | Count movements without a job match | Not necessarily errors; may be dead running/repositioning |

## Utilisation
Do not publish a time-based utilisation percentage until available vehicle hours or capacity is available. Report distance, engine hours and assigned activity separately.
