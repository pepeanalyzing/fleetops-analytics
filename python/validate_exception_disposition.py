from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

REPORTS = ROOT / "reports" / "silver"

EXCEPTIONS_FILE = REPORTS / "data_quality_exceptions.csv"
REGISTER_FILE = REPORTS / "exception_disposition_register.csv"

for file in [EXCEPTIONS_FILE, REGISTER_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"Required file not found: {file}")

exceptions = pd.read_csv(EXCEPTIONS_FILE, dtype="string")
register = pd.read_csv(REGISTER_FILE, dtype="string")

# Map source filenames to the dataset names used in the register.
dataset_mapping = {
    "jobs.csv": "Jobs",
    "fuel_transactions.csv": "Fuel Transactions",
    "vehicle_trip_activity.csv": "Vehicle Trip Activity",
    "maintenance_work_orders.csv": "Maintenance Work Orders",
}

# Extract source filename from the original exception report.
exceptions["source_filename"] = (
    exceptions["source_file"]
    .str.replace("\\", "/", regex=False)
    .str.split("/")
    .str[-1]
)

exceptions["dataset"] = exceptions["source_filename"].map(
    dataset_mapping
)

if exceptions["dataset"].isna().any():
    unknown = exceptions.loc[
        exceptions["dataset"].isna(), "source_filename"
    ].unique()

    raise ValueError(f"Unmapped source datasets: {unknown}")

# Count original exceptions by dataset and field.
original_summary = (
    exceptions.groupby(["dataset", "field"])
    .size()
    .reset_index(name="original_count")
)

# Convert register counts to numeric.
register["exception_count"] = pd.to_numeric(
    register["exception_count"],
    errors="coerce"
)

if register["exception_count"].isna().any():
    raise ValueError("Invalid exception counts in disposition register.")

# Compare the original report against the register.
comparison = original_summary.merge(
    register[["dataset", "field", "exception_count"]],
    on=["dataset", "field"],
    how="outer",
    indicator=True
)

comparison["original_count"] = comparison["original_count"].fillna(0)
comparison["exception_count"] = comparison["exception_count"].fillna(0)

comparison["variance"] = (
    comparison["exception_count"] - comparison["original_count"]
)

comparison["status"] = comparison.apply(
    lambda row: (
        "PASS"
        if row["_merge"] == "both" and row["variance"] == 0
        else "REVIEW"
    ),
    axis=1
)

comparison = comparison.drop(columns=["_merge"])

# Save detailed comparison.
output_file = REPORTS / "exception_disposition_validation.csv"

comparison.to_csv(output_file, index=False)

# Overall checks.
original_total = len(exceptions)
register_total = int(register["exception_count"].sum())

all_categories_match = (
    len(comparison) == len(register)
    and comparison["status"].eq("PASS").all()
)

overall_status = (
    "PASS"
    if all_categories_match and original_total == register_total
    else "REVIEW"
)

print("\nEXCEPTION DISPOSITION VALIDATION")
print("=" * 65)

print(comparison.to_string(index=False))

print("\nTOTALS")
print("-" * 65)
print("Original exceptions:", original_total)
print("Register exceptions:", register_total)
print("Original categories:", len(original_summary))
print("Register categories:", len(register))
print("Unaccounted exceptions:", original_total - register_total)

print("\nOVERALL RESULT:", overall_status)

print("\nValidation report saved to:")
print(output_file)