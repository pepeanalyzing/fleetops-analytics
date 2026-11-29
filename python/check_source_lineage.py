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
    raise FileNotFoundError("Bronze data directory not found.")

if SILVER is None:
    raise FileNotFoundError("Silver data directory not found.")

REPORTS = ROOT / "reports" / "silver"
REPORTS.mkdir(parents=True, exist_ok=True)

DEPOT_ALIASES = {
    "PALMY NORTH": "Palmerston North",
    "PALMERSTON NORTH": "Palmerston North",
    "NAPIER": "Napier",
    "HASTINGS": "Hastings",
    "WELLINGTON": "Wellington",
}


def normalise_vehicle_id(value):
    if pd.isna(value):
        return pd.NA

    value = str(value).strip().upper()
    value = value.replace(" ", "-").replace("_", "-")

    while "--" in value:
        value = value.replace("--", "-")

    return value


def normalise_depot(value):
    if pd.isna(value):
        return pd.NA

    cleaned = " ".join(str(value).strip().upper().split())

    return DEPOT_ALIASES.get(
        cleaned,
        str(value).strip().title()
    )


def transform_bronze_record(record):
    record = record.copy()

    if "vehicle_id" in record.index:
        record["vehicle_id"] = normalise_vehicle_id(
            record["vehicle_id"]
        )

    if "depot" in record.index:
        value = record["depot"]

        if not pd.isna(value):
            raw_norm = " ".join(
                str(value).strip().upper().split()
            )

            # Match the ETL treatment of Hawkes Bay:
            # retain the original value for later investigation.
            if raw_norm != "HAWKES BAY":
                record["depot"] = normalise_depot(value)

    return record


def values_match(bronze_record, silver_record):
    bronze_values = bronze_record.fillna("<NULL>").astype(str)
    silver_values = silver_record.fillna("<NULL>").astype(str)

    return bronze_values.equals(silver_values)


results = []

silver_files = sorted(SILVER.rglob("*.csv"))

for silver_path in silver_files:

    relative_path = silver_path.relative_to(SILVER)

    bronze_path = BRONZE / relative_path

    silver_df = pd.read_csv(
        silver_path,
        dtype="string",
        keep_default_na=True
    )

    total_records = len(silver_df)

    missing_lineage = 0
    invalid_row_numbers = 0
    missing_bronze_files = 0
    out_of_range_rows = 0
    mismatched_records = 0
    duplicate_lineage = 0

    required_columns = [
        "source_file",
        "source_row_number"
    ]

    if not all(col in silver_df.columns for col in required_columns):
        results.append({
            "dataset": str(relative_path),
            "silver_records": total_records,
            "missing_lineage": None,
            "invalid_row_numbers": None,
            "missing_bronze_files": None,
            "out_of_range_rows": None,
            "mismatched_records": None,
            "duplicate_lineage": None,
            "status": "FAIL - LINEAGE COLUMNS MISSING"
        })
        continue

    missing_lineage = int(
        silver_df[required_columns].isna().any(axis=1).sum()
    )

    row_numbers = pd.to_numeric(
        silver_df["source_row_number"],
        errors="coerce"
    )

    invalid_mask = (
        row_numbers.isna()
        | (row_numbers < 2)
        | (row_numbers % 1 != 0)
    )

    invalid_row_numbers = int(invalid_mask.sum())

    duplicate_lineage = int(
        silver_df.duplicated(
            subset=required_columns,
            keep=False
        ).sum()
    )

    if not bronze_path.exists():
        missing_bronze_files = total_records

    else:
        bronze_df = pd.read_csv(
            bronze_path,
            dtype="string",
            keep_default_na=True
        )

        for _, silver_record in silver_df.iterrows():

            source_file = silver_record["source_file"]

            source_row = pd.to_numeric(
                silver_record["source_row_number"],
                errors="coerce"
            )

            if pd.isna(source_file) or pd.isna(source_row):
                continue

            if str(source_file) != relative_path.as_posix():
                missing_bronze_files += 1
                continue

            if source_row < 2 or source_row % 1 != 0:
                continue

            bronze_index = int(source_row) - 2

            if bronze_index >= len(bronze_df):
                out_of_range_rows += 1
                continue

            bronze_record = bronze_df.iloc[bronze_index].copy()

            transformed_record = transform_bronze_record(
                bronze_record
            )

            silver_values = silver_record.drop(
                labels=required_columns
            )

            if not transformed_record.index.equals(silver_values.index):
                mismatched_records += 1
                continue

            if not values_match(
                transformed_record,
                silver_values
            ):
                mismatched_records += 1

    status = (
        "PASS"
        if all([
            missing_lineage == 0,
            invalid_row_numbers == 0,
            missing_bronze_files == 0,
            out_of_range_rows == 0,
            mismatched_records == 0,
            duplicate_lineage == 0
        ])
        else "REVIEW"
    )

    results.append({
        "dataset": str(relative_path),
        "silver_records": total_records,
        "missing_lineage": missing_lineage,
        "invalid_row_numbers": invalid_row_numbers,
        "missing_bronze_files": missing_bronze_files,
        "out_of_range_rows": out_of_range_rows,
        "mismatched_records": mismatched_records,
        "duplicate_lineage": duplicate_lineage,
        "status": status
    })


report = pd.DataFrame(results)

report.to_csv(
    REPORTS / "silver_source_lineage_validation.csv",
    index=False
)

print("\nSILVER SOURCE LINEAGE VALIDATION\n")
print(report.to_string(index=False))

print("\nOverall result:")
print(report["status"].value_counts().to_string())

print("\nTotal Silver records checked:", report["silver_records"].sum())

print("\nReport saved to:")
print(REPORTS / "silver_source_lineage_validation.csv")