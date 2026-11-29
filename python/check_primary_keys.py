from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

SILVER_CANDIDATES = [
    ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "silver",
    ROOT / "data" / "silver",
]

SILVER = next(
    (p for p in SILVER_CANDIDATES if p.exists()),
    None
)

if SILVER is None:
    raise FileNotFoundError("Silver data directory not found.")

REPORTS = ROOT / "reports" / "silver"
REPORTS.mkdir(parents=True, exist_ok=True)

# Dataset and expected business key
DATASETS = {
    "Drivers": ("ecoachmanager/drivers.csv", ["driver_id"]),
    "Invoices": ("ecoachmanager/invoices.csv", ["invoice_id"]),
    "Jobs": ("ecoachmanager/jobs.csv", ["job_id"]),
    "Maintenance": ("ecoachmanager/maintenance_work_orders.csv", ["work_order_id"]),
    "Quotes": ("ecoachmanager/quotes.csv", ["booking_id"]),
    "Vehicles": ("ecoachmanager/vehicles.csv", ["vehicle_id"]),
    "Fuel": ("eroad/fuel_transactions.csv", ["fuel_transaction_id"]),
    "EROAD Trips": ("eroad/vehicle_trip_activity.csv", ["eroad_trip_id"]),
    "Finance GL": ("excel/finance_general_ledger.csv", ["ledger_transaction_id"]),
    "Incidents": ("excel/incident_register.csv", ["incident_id"]),
    "Operating Budget": (
        "excel/monthly_operating_budget.csv",
        ["period_month", "depot", "cost_category"]
    ),
}

results = []

for dataset, (relative_path, keys) in DATASETS.items():

    path = SILVER / relative_path

    df = pd.read_csv(
        path,
        dtype="string",
        keep_default_na=True
    )

    missing_columns = [
        column for column in keys
        if column not in df.columns
    ]

    if missing_columns:
        results.append({
            "dataset": dataset,
            "primary_key": " + ".join(keys),
            "total_records": len(df),
            "missing_keys": None,
            "duplicate_key_records": None,
            "status": f"REVIEW - MISSING COLUMNS: {missing_columns}"
        })
        continue

    # Count records with at least one missing key component
    missing = int(df[keys].isna().any(axis=1).sum())

    # Count records involved in duplicate candidate keys
    duplicate = int(
        df.duplicated(subset=keys, keep=False).sum()
    )

    status = (
        "PASS"
        if missing == 0 and duplicate == 0
        else "REVIEW"
    )

    results.append({
        "dataset": dataset,
        "primary_key": " + ".join(keys),
        "total_records": len(df),
        "missing_keys": missing,
        "duplicate_key_records": duplicate,
        "status": status
    })

report = pd.DataFrame(results)

report.to_csv(
    REPORTS / "silver_primary_key_validation.csv",
    index=False
)

print("\nSILVER PRIMARY KEY VALIDATION\n")
print(report.to_string(index=False))

print("\nOverall result:")
print(report["status"].value_counts().to_string())

print("\nReport saved to:")
print(REPORTS / "silver_primary_key_validation.csv")