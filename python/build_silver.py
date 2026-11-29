"""
FleetOps Intelligence — Bronze to Silver ETL

Run from the project root:
    python python/build_silver.py

Dependencies:
    pip install pandas

The script:
- reads Bronze CSV files without modifying them;
- adds source lineage;
- standardises vehicle IDs and known depot aliases;
- standardises trip category names (Intercity -> Interstate);
- removes exact duplicate rows only;
- retains records with missing/invalid business values;
- writes exception and transformation logs;
- writes cleaned CSVs to data/silver.

All data is synthetic. This script does not connect to any real organisation's systems.
"""

from pathlib import Path
import pandas as pd


# ============================================================
# 1. PROJECT PATHS AND CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

# Support both possible local layouts:
# A) project_root/data/bronze
# B) project_root/FleetOps_MultiSource_Portfolio/data/bronze

BRONZE_CANDIDATES = [
    ROOT / "data" / "bronze",
    ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "bronze",
]

BRONZE = next((p for p in BRONZE_CANDIDATES if p.exists()), None)

if BRONZE is None:
    raise FileNotFoundError(
        "Could not find data/bronze. Expected either "
        "'data/bronze' or 'FleetOps_MultiSource_Portfolio/data/bronze' "
        "under the project root."
    )

# If Bronze is nested, keep outputs at the same project-data level.
DATA_ROOT = BRONZE.parent
SILVER = DATA_ROOT / "silver"

REPORTS = ROOT / "reports" / "silver"

SILVER.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. STANDARDISATION REFERENCE DATA
# ============================================================

DEPOT_ALIASES = {
    "PALMY NORTH": "Palmerston North",
    "PALMERSTON NORTH": "Palmerston North",
    "NAPIER": "Napier",
    "HASTINGS": "Hastings",
    "WELLINGTON": "Wellington",
}

TRIP_CATEGORY_ALIASES = {
    "Intercity": "Interstate",
}


# ============================================================
# 3. STANDARDISATION FUNCTIONS
# ============================================================

def normalise_vehicle_id(value):
    """Standardise vehicle identifiers."""

    if pd.isna(value):
        return pd.NA

    value = str(value).strip().upper()
    value = value.replace(" ", "-").replace("_", "-")

    while "--" in value:
        value = value.replace("--", "-")

    return value


def normalise_depot(value):
    """Standardise known depot names."""

    if pd.isna(value):
        return pd.NA

    cleaned = " ".join(str(value).strip().upper().split())

    return DEPOT_ALIASES.get(
        cleaned,
        str(value).strip().title()
    )


def add_exception(
    rows,
    source_file,
    source_row,
    field,
    value,
    reason,
    severity="Review"
):
    """Record a data-quality exception."""

    rows.append({
        "source_file": source_file,
        "source_row_number": source_row,
        "field": field,
        "observed_value": "" if pd.isna(value) else str(value),
        "reason": reason,
        "severity": severity,
    })


# ============================================================
# 4. MAIN BRONZE-TO-SILVER ETL PROCESS
# ============================================================

def main():

    transformation_log = []
    exception_rows = []
    duplicate_rows = []

    files = sorted(BRONZE.rglob("*.csv"))

    if not files:
        raise FileNotFoundError(
            f"No CSV files found under {BRONZE}"
        )

    for source_path in files:

        relative = source_path.relative_to(BRONZE)
        source_name = relative.as_posix()

        df = pd.read_csv(
            source_path,
            dtype="string",
            keep_default_na=True
        )

        original_count = len(df)

        # ----------------------------------------------------
        # 4.1 ADD SOURCE LINEAGE
        # ----------------------------------------------------

        df.insert(0, "source_file", source_name)

        df.insert(
            1,
            "source_row_number",
            range(2, original_count + 2)
        )

        # ----------------------------------------------------
        # 4.2 STANDARDISE TRIP CATEGORIES
        # ----------------------------------------------------

        if "trip_category" in df.columns:

            for old_category, new_category in TRIP_CATEGORY_ALIASES.items():

                category_mask = df["trip_category"].eq(old_category)

                changed_count = int(category_mask.sum())

                if changed_count > 0:

                    df.loc[
                        category_mask,
                        "trip_category"
                    ] = new_category

                    for idx in df.index[category_mask]:

                        transformation_log.append({
                            "source_file": source_name,
                            "transformation": "standardise_trip_category",
                            "source_row_number": int(
                                df.loc[idx, "source_row_number"]
                            ),
                            "details": (
                                f"{old_category} -> {new_category}"
                            ),
                        })

                    print(
                        f"Standardised {changed_count} "
                        f"{old_category} records to {new_category} "
                        f"in {source_name}"
                    )

        # ----------------------------------------------------
        # 4.3 STANDARDISE VEHICLE IDENTIFIERS
        # ----------------------------------------------------

        if "vehicle_id" in df.columns:

            before = df["vehicle_id"].copy()

            df["vehicle_id"] = df["vehicle_id"].apply(
                normalise_vehicle_id
            )

            changed = (
                before.fillna("")
                != df["vehicle_id"].fillna("")
            )

            for idx in df.index[changed]:

                transformation_log.append({
                    "source_file": source_name,
                    "transformation": "standardise_vehicle_id",
                    "source_row_number": int(
                        df.loc[idx, "source_row_number"]
                    ),
                    "details": (
                        f"{before.loc[idx]} -> "
                        f"{df.loc[idx, 'vehicle_id']}"
                    ),
                })

        # ----------------------------------------------------
        # 4.4 STANDARDISE DEPOT NAMES
        # ----------------------------------------------------

        # Hawkes Bay is not a depot in this dataset.
        # It is retained as an exception for a later
        # vehicle-based resolution step.

        if "depot" in df.columns:

            before = df["depot"].copy()

            for idx, value in before.items():

                if pd.isna(value):
                    continue

                raw_norm = " ".join(
                    str(value).strip().upper().split()
                )

                if raw_norm == "HAWKES BAY":

                    add_exception(
                        exception_rows,
                        source_name,
                        int(df.loc[idx, "source_row_number"]),
                        "depot",
                        value,
                        (
                            "Value appears to be a region, not a "
                            "canonical depot; resolve using vehicle master."
                        ),
                        "Review"
                    )

                    continue

                new_value = normalise_depot(value)

                df.loc[idx, "depot"] = new_value

                if str(value).strip() != str(new_value):

                    transformation_log.append({
                        "source_file": source_name,
                        "transformation": "standardise_depot",
                        "source_row_number": int(
                            df.loc[idx, "source_row_number"]
                        ),
                        "details": f"{value} -> {new_value}",
                    })

        # ----------------------------------------------------
        # 4.5 RECORD MISSING NUMERIC VALUES
        # ----------------------------------------------------

        # Do not impute or delete missing business values.

        missing_numeric_fields = {
            "planned_distance_km": (
                "Missing planned distance; investigate source job record."
            ),
            "distance_km": (
                "Missing trip distance; exclude from distance-based "
                "calculations until resolved."
            ),
            "litres": (
                "Missing fuel litres; exclude from volume and "
                "unit-cost calculations until resolved."
            ),
        }

        for field, reason in missing_numeric_fields.items():

            if field in df.columns:

                for idx in df.index[df[field].isna()]:

                    add_exception(
                        exception_rows,
                        source_name,
                        int(df.loc[idx, "source_row_number"]),
                        field,
                        df.loc[idx, field],
                        reason,
                        "Review"
                    )

        # ----------------------------------------------------
        # 4.6 FLAG NEGATIVE MAINTENANCE COSTS
        # ----------------------------------------------------

        # Negative maintenance cost is retained but flagged.

        if "maintenance_cost_nzd" in df.columns:

            numeric_cost = pd.to_numeric(
                df["maintenance_cost_nzd"],
                errors="coerce"
            )

            for idx in df.index[numeric_cost < 0]:

                add_exception(
                    exception_rows,
                    source_name,
                    int(df.loc[idx, "source_row_number"]),
                    "maintenance_cost_nzd",
                    df.loc[idx, "maintenance_cost_nzd"],
                    (
                        "Negative maintenance cost requires investigation; "
                        "do not treat as ordinary spend."
                    ),
                    "High"
                )

        # ----------------------------------------------------
        # 4.7 CHECK MISSING TRIP END TIMES
        # ----------------------------------------------------

        # Blank trip end time is expected for Unassigned Movement rows.

        if {"end_time", "trip_category"}.issubset(df.columns):

            expected_blank = (
                df["end_time"].isna()
                & df["trip_category"].eq("Unassigned Movement")
            )

            unexpected_blank = (
                df["end_time"].isna()
                & ~expected_blank
            )

            for idx in df.index[unexpected_blank]:

                add_exception(
                    exception_rows,
                    source_name,
                    int(df.loc[idx, "source_row_number"]),
                    "end_time",
                    df.loc[idx, "end_time"],
                    (
                        "Missing trip end time on a "
                        "non-unassigned movement."
                    ),
                    "Review"
                )

        # ----------------------------------------------------
        # 4.8 CHECK INVALID JOB SCHEDULES
        # ----------------------------------------------------

        # Flag Jobs records where scheduled end time precedes start time.
        # Retain original values and records.

        if {"scheduled_start", "scheduled_end"}.issubset(df.columns):

            scheduled_start = pd.to_datetime(
                df["scheduled_start"],
                errors="coerce"
            )

            scheduled_end = pd.to_datetime(
                df["scheduled_end"],
                errors="coerce"
            )

            invalid_schedule = (
                scheduled_start.notna()
                & scheduled_end.notna()
                & (scheduled_end < scheduled_start)
            )

            for idx in df.index[invalid_schedule]:

                add_exception(
                    exception_rows,
                    source_name,
                    int(df.loc[idx, "source_row_number"]),
                    "scheduled_end",
                    (
                        f"start={df.loc[idx, 'scheduled_start']}; "
                        f"end={df.loc[idx, 'scheduled_end']}"
                    ),
                    (
                        "Scheduled end time precedes scheduled start time; "
                        "source-data anomaly. Retain original timestamps "
                        "and investigate."
                    ),
                    "Review"
                )

        # ----------------------------------------------------
        # 4.9 DETECT AND EXCLUDE EXACT DUPLICATES
        # ----------------------------------------------------

        # Retain the first occurrence.
        # Record later duplicate occurrences.
        # Bronze remains unchanged.

        duplicate_mask = (
            df.drop(
                columns=["source_file", "source_row_number"]
            ).duplicated(keep="first")
        )

        duplicate_indices = df.index[duplicate_mask]

        for idx in duplicate_indices:

            duplicate_rows.append({
                "source_file": source_name,
                "source_row_number": int(
                    df.loc[idx, "source_row_number"]
                ),
                "action": (
                    "Excluded exact duplicate from Silver; "
                    "Bronze preserved."
                ),
            })

        silver_df = df.loc[~duplicate_mask].copy()

        # ----------------------------------------------------
        # 4.10 WRITE SILVER CSV
        # ----------------------------------------------------

        target = SILVER / relative

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        silver_df.to_csv(
            target,
            index=False
        )

        # ----------------------------------------------------
        # 4.11 RECORD FILE-LEVEL TRANSFORMATION SUMMARY
        # ----------------------------------------------------

        transformation_log.append({
            "source_file": source_name,
            "transformation": "file_summary",
            "source_row_number": "",
            "details": (
                f"Bronze rows={original_count}; "
                f"Silver rows={len(silver_df)}; "
                f"exact duplicates excluded="
                f"{int(duplicate_mask.sum())}"
            ),
        })

    # ========================================================
    # 5. EXPORT ETL REPORTS
    # ========================================================

    pd.DataFrame(transformation_log).to_csv(
        REPORTS / "transformation_log.csv",
        index=False
    )

    pd.DataFrame(
        exception_rows,
        columns=[
            "source_file",
            "source_row_number",
            "field",
            "observed_value",
            "reason",
            "severity",
        ]
    ).to_csv(
        REPORTS / "data_quality_exceptions.csv",
        index=False
    )

    pd.DataFrame(
        duplicate_rows,
        columns=[
            "source_file",
            "source_row_number",
            "action",
        ]
    ).to_csv(
        REPORTS / "duplicate_records_excluded.csv",
        index=False
    )

    # ========================================================
    # 6. FINAL ETL SUMMARY
    # ========================================================

    print("\n" + "=" * 65)
    print("FLEETOPS BRONZE-TO-SILVER ETL COMPLETED")
    print("=" * 65)

    print(f"Bronze source: {BRONZE}")
    print(f"Silver output: {SILVER}")
    print(f"Reports: {REPORTS}")

    print(f"Files processed: {len(files)}")
    print(f"Exact duplicate rows excluded: {len(duplicate_rows)}")
    print(f"Exceptions recorded: {len(exception_rows)}")

    print("\nBronze files were not modified.")
    print("Trip category standardisation: Intercity -> Interstate")

    print("=" * 65)


# ============================================================
# 7. SCRIPT ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()