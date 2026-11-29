from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

REPORTS = ROOT / "reports" / "silver"
REPORTS.mkdir(parents=True, exist_ok=True)

dispositions = [
    {
        "dataset": "Jobs",
        "field": "scheduled_end",
        "exception_count": 679,
        "issue": "Scheduled end time precedes scheduled start time.",
        "disposition": "Retain original timestamps; investigate source anomaly. Do not calculate reliable scheduled durations from affected records.",
        "business_impact": "May distort scheduled duration, operational efficiency and punctuality analysis.",
        "resolution_status": "Open"
    },
    {
        "dataset": "Jobs",
        "field": "planned_distance_km",
        "exception_count": 1,
        "issue": "Missing planned distance.",
        "disposition": "Retain record; exclude from calculations requiring planned distance until resolved.",
        "business_impact": "May affect planned-versus-actual distance comparisons.",
        "resolution_status": "Open"
    },
    {
        "dataset": "Fuel Transactions",
        "field": "litres",
        "exception_count": 1,
        "issue": "Missing fuel litres.",
        "disposition": "Retain record; exclude from fuel-volume and unit-cost calculations until resolved.",
        "business_impact": "May affect fuel consumption and cost-per-litre analysis.",
        "resolution_status": "Open"
    },
    {
        "dataset": "Vehicle Trip Activity",
        "field": "distance_km",
        "exception_count": 1,
        "issue": "Missing trip distance.",
        "disposition": "Retain record; exclude from distance-based calculations until resolved.",
        "business_impact": "May affect fleet distance and vehicle utilisation analysis.",
        "resolution_status": "Open"
    },
    {
        "dataset": "Maintenance Work Orders",
        "field": "maintenance_cost_nzd",
        "exception_count": 1,
        "issue": "Negative maintenance cost of NZD -450.",
        "disposition": "Retain and investigate; do not automatically classify as ordinary maintenance expenditure.",
        "business_impact": "May affect maintenance expenditure and financial reporting.",
        "resolution_status": "Open"
    },
    {
        "dataset": "Vehicle Trip Activity",
        "field": "depot",
        "exception_count": 1,
        "issue": "Hawkes Bay appears to be a region rather than a canonical depot.",
        "disposition": "Retain original value; investigate and resolve using the vehicle master.",
        "business_impact": "May affect depot-level fleet and operational reporting.",
        "resolution_status": "Open"
    }
]

register = pd.DataFrame(dispositions)

output_file = REPORTS / "exception_disposition_register.csv"

register.to_csv(output_file, index=False)

print("\nEXCEPTION DISPOSITION REGISTER")
print("=" * 65)

print(register[
    ["dataset", "field", "exception_count", "resolution_status"]
].to_string(index=False))

print("\nTotal exception categories:", len(register))
print("Total exceptions:", register["exception_count"].sum())
print("\nRegister saved to:")
print(output_file)