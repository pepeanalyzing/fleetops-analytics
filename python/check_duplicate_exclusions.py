from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

BRONZE = ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "bronze"
SILVER = ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "silver"

LOG = ROOT / "reports" / "silver" / "duplicate_records_excluded.csv"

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

    aliases = {
        "PALMY NORTH": "Palmerston North",
        "PALMERSTON NORTH": "Palmerston North",
        "NAPIER": "Napier",
        "HASTINGS": "Hastings",
        "WELLINGTON": "Wellington",
    }

    if cleaned == "HAWKES BAY":
        return str(value).strip().title()

    return aliases.get(cleaned, str(value).strip().title())


def main():
    log = pd.read_csv(LOG)

    print("\nDUPLICATE EXCLUSION VALIDATION")
    print("=" * 55)

    for _, record in log.iterrows():

        source_file = record["source_file"]
        source_row = int(record["source_row_number"])

        bronze_path = BRONZE / source_file
        silver_path = SILVER / source_file

        bronze = pd.read_csv(
            bronze_path,
            dtype="string",
            keep_default_na=True
        )

        silver = pd.read_csv(
            silver_path,
            dtype="string",
            keep_default_na=True
        )

        # Reconstruct the excluded Bronze record.
        excluded = bronze.iloc[source_row - 2].copy()

        # Reapply the same standardisation used by the ETL.
        if "vehicle_id" in excluded.index:
            excluded["vehicle_id"] = normalise_vehicle_id(
                excluded["vehicle_id"]
            )

        if "depot" in excluded.index:
            if str(excluded["depot"]).strip().upper() != "HAWKES BAY":
                excluded["depot"] = normalise_depot(
                    excluded["depot"]
                )

        # Compare business fields, excluding source lineage.
        excluded_values = excluded.drop(
            labels=["source_file", "source_row_number"],
            errors="ignore"
        )

        silver_values = silver.drop(
            columns=["source_file", "source_row_number"],
            errors="ignore"
        )

        matches = silver_values.eq(excluded_values, axis="columns").all(axis=1)

        match_count = int(matches.sum())

        print(f"\nDataset: {source_file}")
        print(f"Excluded source row: {source_row}")
        print(f"Matching Silver records: {match_count}")

        if match_count == 1:
            print("RESULT: PASS")
        elif match_count == 0:
            print("RESULT: FAIL - No matching retained record")
        else:
            print("RESULT: REVIEW - Multiple matching records")


if __name__ == "__main__":
    main()