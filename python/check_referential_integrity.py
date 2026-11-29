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

OUT = ROOT / "reports" / "silver"
OUT.mkdir(parents=True, exist_ok=True)


def load(source):
    return pd.read_csv(
        SILVER / source,
        dtype="string",
        keep_default_na=True
    )


def clean_vehicle_id(value):
    if pd.isna(value):
        return pd.NA

    value = str(value).strip().upper()
    value = value.replace(" ", "-").replace("_", "-")

    while "--" in value:
        value = value.replace("--", "-")

    return value


vehicles = load("ecoachmanager/vehicles.csv")
drivers = load("ecoachmanager/drivers.csv")
jobs = load("ecoachmanager/jobs.csv")
invoices = load("ecoachmanager/invoices.csv")

maintenance = load(
    "ecoachmanager/maintenance_work_orders.csv"
)

trips = load("eroad/vehicle_trip_activity.csv")
fuel = load("eroad/fuel_transactions.csv")

checks = []


def check_relationship(
    source_name,
    source_df,
    source_column,
    target_name,
    target_df,
    target_column,
    normalise_vehicle=False
):

    source_values = source_df[source_column].dropna()
    target_values = target_df[target_column].dropna()

    if normalise_vehicle:
        source_values = source_values.apply(clean_vehicle_id)
        target_values = target_values.apply(clean_vehicle_id)
    else:
        source_values = source_values.str.strip()
        target_values = target_values.str.strip()

    valid_values = set(target_values)

    unmatched = source_values[
        ~source_values.isin(valid_values)
    ]

    checks.append({
        "source": source_name,
        "target": target_name,
        "relationship": (
            f"{source_column} -> {target_column}"
        ),
        "source_records_checked": len(source_values),
        "unmatched_records": len(unmatched),
        "status": (
            "PASS" if len(unmatched) == 0 else "REVIEW"
        )
    })


# Jobs -> Vehicles
check_relationship(
    "Jobs", jobs, "vehicle_id",
    "Vehicles", vehicles, "vehicle_id", True
)

# Jobs -> Drivers
check_relationship(
    "Jobs", jobs, "driver_id",
    "Drivers", drivers, "driver_id"
)

# Invoices -> Jobs
check_relationship(
    "Invoices", invoices, "job_id",
    "Jobs", jobs, "job_id"
)

# EROAD Trips -> Vehicles
check_relationship(
    "EROAD Trips", trips, "vehicle_id",
    "Vehicles", vehicles, "vehicle_id", True
)

# Maintenance -> Vehicles
check_relationship(
    "Maintenance", maintenance, "vehicle_id",
    "Vehicles", vehicles, "vehicle_id", True
)

# Fuel -> Vehicles
check_relationship(
    "Fuel", fuel, "vehicle_id",
    "Vehicles", vehicles, "vehicle_id", True
)


results = pd.DataFrame(checks)

results.to_csv(
    OUT / "silver_referential_integrity_summary.csv",
    index=False
)

print("\nSILVER REFERENTIAL INTEGRITY RESULTS\n")
print(results.to_string(index=False))

print("\nReport saved to:")
print(OUT / "silver_referential_integrity_summary.csv")