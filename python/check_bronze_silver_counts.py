from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

BRONZE_CANDIDATES = [
    ROOT / "data" / "bronze",
    ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "bronze",
]

SILVER_CANDIDATES = [
    ROOT / "data" / "silver",
    ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "silver",
]

BRONZE = next((p for p in BRONZE_CANDIDATES if p.exists()), None)
SILVER = next((p for p in SILVER_CANDIDATES if p.exists()), None)

if BRONZE is None:
    raise FileNotFoundError("Bronze directory not found.")

if SILVER is None:
    raise FileNotFoundError("Silver directory not found.")

REPORTS = ROOT / "reports" / "silver"
REPORTS.mkdir(parents=True, exist_ok=True)

DUPLICATE_LOG = REPORTS / "duplicate_records_excluded.csv"

if not DUPLICATE_LOG.exists():
    raise FileNotFoundError("Duplicate exclusion log not found.")

duplicate_log = pd.read_csv(DUPLICATE_LOG, dtype="string")

required_columns = ["source_file", "source_row_number"]

if not all(column in duplicate_log.columns for column in required_columns):
    raise ValueError("Duplicate exclusion log is missing required columns.")

duplicate_log["source_file"] = (
    duplicate_log["source_file"].str.replace("\\", "/", regex=False)
)

duplicate_counts = (
    duplicate_log.groupby("source_file")
    .size()
    .to_dict()
)

results = []

bronze_files = sorted(BRONZE.rglob("*.csv"))

for bronze_path in bronze_files:

    relative_path = bronze_path.relative_to(BRONZE)
    source_name = relative_path.as_posix()

    silver_path = SILVER / relative_path

    bronze_df = pd.read_csv(bronze_path, dtype="string")
    bronze_count = len(bronze_df)

    excluded_count = int(duplicate_counts.get(source_name, 0))

    if not silver_path.exists():
        results.append({
            "dataset": source_name,
            "bronze_records": bronze_count,
            "excluded_duplicates": excluded_count,
            "expected_silver_records": bronze_count - excluded_count,
            "actual_silver_records": None,
            "variance": None,
            "status": "FAIL - SILVER FILE MISSING"
        })
        continue

    silver_df = pd.read_csv(silver_path, dtype="string")
    silver_count = len(silver_df)

    expected_count = bronze_count - excluded_count
    variance = silver_count - expected_count

    status = "PASS" if variance == 0 else "REVIEW"

    results.append({
        "dataset": source_name,
        "bronze_records": bronze_count,
        "excluded_duplicates": excluded_count,
        "expected_silver_records": expected_count,
        "actual_silver_records": silver_count,
        "variance": variance,
        "status": status
    })


report = pd.DataFrame(results)

report.to_csv(
    REPORTS / "bronze_silver_count_reconciliation.csv",
    index=False
)

print("\nBRONZE-TO-SILVER COUNT RECONCILIATION\n")
print(report.to_string(index=False))

print("\nTOTALS")
print("-" * 60)
print("Bronze records:", report["bronze_records"].sum())
print("Excluded duplicates:", report["excluded_duplicates"].sum())
print("Expected Silver records:", report["expected_silver_records"].sum())
print(
    "Actual Silver records:",
    report["actual_silver_records"].sum()
)

print("\nOverall result:")
print(report["status"].value_counts().to_string())

print("\nReport saved to:")
print(REPORTS / "bronze_silver_count_reconciliation.csv")