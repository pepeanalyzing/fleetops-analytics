from pathlib import Path
import os
import sys

import pandas as pd
import mysql.connector
from dotenv import load_dotenv


# ============================================================
# FLEETOPS INTELLIGENCE
# SILVER TO MYSQL DATA LOADER
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

SILVER_CANDIDATES = [
    ROOT / "data" / "silver",
    ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "silver",
]

SILVER_DIR = next(
    (p for p in SILVER_CANDIDATES if p.exists()),
    None
)

REPORT_DIR = ROOT / "reports" / "mysql"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_PATH = REPORT_DIR / "silver_mysql_load_reconciliation.csv"

# ============================================================
# DATABASE CONFIGURATION
# ============================================================

ENV_FILE = ROOT / ".env"
load_dotenv(ENV_FILE)

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
}

# ============================================================
# DATASET MAPPING AND LOADING ORDER
# ============================================================

DATASET_MAPPING = [
    ("ecoachmanager/vehicles.csv", "vehicles", 42),
    ("ecoachmanager/drivers.csv", "drivers", 75),
    ("ecoachmanager/jobs.csv", "jobs", 1800),
    ("ecoachmanager/invoices.csv", "invoices", 1652),
    ("ecoachmanager/quotes.csv", "quotes", 1800),
    (
        "ecoachmanager/maintenance_work_orders.csv",
        "maintenance_work_orders",
        500,
    ),
    ("eroad/fuel_transactions.csv", "fuel_transactions", 2200),
    ("eroad/vehicle_trip_activity.csv", "vehicle_trip_activity", 1690),
    ("excel/finance_general_ledger.csv", "finance_general_ledger", 2800),
    ("excel/incident_register.csv", "incident_register", 120),
    (
        "excel/monthly_operating_budget.csv",
        "monthly_operating_budget",
        192,
    ),
]


# ============================================================
# CONFIGURATION VALIDATION
# ============================================================

def validate_configuration():

    print("\n1. CONFIGURATION CHECK")
    print("-" * 60)

    if not ENV_FILE.exists():
        raise FileNotFoundError("Project .env file not found.")

    if SILVER_DIR is None:
        raise FileNotFoundError("Silver directory not found.")

    required = ["host", "user", "password", "database"]

    missing = [
        key for key in required
        if not DB_CONFIG[key]
    ]

    if missing:
        raise ValueError(
            f"Missing database settings: {missing}"
        )

    if DB_CONFIG["database"] != "fleetops_dw":
        raise ValueError("Unexpected target database.")

    print("Environment configuration: PASS")
    print(f"Silver directory: {SILVER_DIR}")
    print(f"Target database: {DB_CONFIG['database']}")


# ============================================================
# SOURCE FILE VALIDATION
# ============================================================

def validate_source_files():

    print("\n2. SOURCE FILE CHECK")
    print("-" * 60)

    for relative_path, table, expected_rows in DATASET_MAPPING:

        file_path = SILVER_DIR / relative_path

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing source file: {relative_path}"
            )

        df = pd.read_csv(file_path, dtype="string")

        if len(df) != expected_rows:
            raise ValueError(
                f"{table}: Expected {expected_rows} rows, "
                f"found {len(df)}."
            )

        print(
            f"{table}: {len(df):,} source rows — PASS"
        )


# ============================================================
# DATABASE PREFLIGHT
# ============================================================

def validate_database(cursor):

    print("\n3. DATABASE PREFLIGHT")
    print("-" * 60)

    cursor.execute("SELECT DATABASE()")
    database = cursor.fetchone()[0]

    if database != "fleetops_dw":
        raise ValueError(
            f"Incorrect database selected: {database}"
        )

    for _, table, _ in DATASET_MAPPING:

        cursor.execute(
            f"SELECT COUNT(*) FROM `{table}`"
        )

        count = cursor.fetchone()[0]

        print(f"{table}: {count} existing rows")

        if count != 0:
            raise RuntimeError(
                f"STOP: {table} is not empty. "
                "No data will be loaded."
            )

    print("\nAll destination tables are empty.")


# ============================================================
# DATABASE SCHEMA VALIDATION
# ============================================================

def validate_table_columns(cursor, table, csv_columns):

    cursor.execute(
        """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s
          AND TABLE_NAME = %s
        """,
        (DB_CONFIG["database"], table),
    )

    database_columns = {
        row[0] for row in cursor.fetchall()
    }

    source_columns = set(csv_columns)

    if source_columns != database_columns:

        missing = database_columns - source_columns
        unexpected = source_columns - database_columns

        raise ValueError(
            f"Column mismatch in {table}.\n"
            f"Missing from CSV: {sorted(missing)}\n"
            f"Unexpected in CSV: {sorted(unexpected)}"
        )


# ============================================================
# DATA INSERTION
# ============================================================

def load_dataset(cursor, relative_path, table, expected_rows):

    file_path = SILVER_DIR / relative_path

    df = pd.read_csv(file_path, dtype="string")

    if len(df) != expected_rows:
        raise ValueError(
            f"Unexpected row count in {relative_path}"
        )

    validate_table_columns(cursor, table, df.columns)

    columns = list(df.columns)

    column_sql = ", ".join(
        f"`{column}`" for column in columns
    )

    placeholders = ", ".join(
        ["%s"] * len(columns)
    )

    insert_sql = (
        f"INSERT INTO `{table}` "
        f"({column_sql}) "
        f"VALUES ({placeholders})"
    )

    # Convert Pandas missing values to Python None.
    # MySQL Connector converts None to SQL NULL.

    clean_df = df.astype(object).where(
        pd.notna(df),
        None
    )

    records = list(
        clean_df.itertuples(index=False, name=None)
    )

    cursor.executemany(insert_sql, records)

    inserted = cursor.rowcount

    if inserted != expected_rows:
        raise RuntimeError(
            f"{table}: Expected {expected_rows} inserts, "
            f"reported {inserted}."
        )

    print(
        f"LOADED: {table:<30} "
        f"{inserted:>6,} rows"
    )

    return inserted


# ============================================================
# POST-LOAD RECONCILIATION
# ============================================================

def reconcile_tables(cursor):

    print("\n5. ROW-COUNT RECONCILIATION")
    print("-" * 60)

    results = []

    for _, table, expected_rows in DATASET_MAPPING:

        cursor.execute(
            f"SELECT COUNT(*) FROM `{table}`"
        )

        actual_rows = cursor.fetchone()[0]

        variance = actual_rows - expected_rows

        status = (
            "PASS"
            if variance == 0
            else "FAIL"
        )

        results.append({
            "table_name": table,
            "expected_rows": expected_rows,
            "actual_rows": actual_rows,
            "variance": variance,
            "status": status,
        })

        print(
            f"{table:<30} "
            f"Expected: {expected_rows:>6,} | "
            f"Actual: {actual_rows:>6,} | "
            f"{status}"
        )

        if status == "FAIL":
            raise RuntimeError(
                f"Row-count mismatch in {table}."
            )

    return results


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():

    print("=" * 70)
    print("FLEETOPS SILVER-TO-MYSQL DATA LOADING")
    print("=" * 70)

    validate_configuration()

    validate_source_files()

    connection = None
    cursor = None

    try:

        connection = mysql.connector.connect(
            **DB_CONFIG
        )

        cursor = connection.cursor()

        print("\nConnected to MySQL successfully.")

        validate_database(cursor)

        # End the transaction opened by the pre-flight SELECT queries.
        connection.commit()

        print("\n4. LOADING SILVER DATA")
        print("-" * 60)

        # Start one explicit transaction for all 11 datasets.
        connection.start_transaction()

        total_inserted = 0

        for relative_path, table, expected_rows in DATASET_MAPPING:

            inserted = load_dataset(
                cursor,
                relative_path,
                table,
                expected_rows,
            )

            total_inserted += inserted

        if total_inserted != 12871:
            raise RuntimeError(
                f"Expected 12,871 records, "
                f"loaded {total_inserted}."
            )

        results = reconcile_tables(cursor)

        # Commit only after every table passes reconciliation.
        connection.commit()

        print("\nTransaction committed successfully.")

        # Save the reconciliation report.
        report = pd.DataFrame(results)

        report.to_csv(
            REPORT_PATH,
            index=False
        )

        print("\n" + "=" * 70)
        print("SILVER-TO-MYSQL LOADING SUMMARY")
        print("=" * 70)

        print(f"Tables loaded: {len(results)}")
        print(f"Total records loaded: {total_inserted:,}")
        print(
            f"Tables passing reconciliation: "
            f"{sum(r['status'] == 'PASS' for r in results)}"
        )
        print("Total variance: 0")

        print("\nReconciliation report saved:")
        print(REPORT_PATH)

        print("\nDATA LOADING COMPLETED SUCCESSFULLY.")

    except Exception:

        if connection and connection.is_connected():
            connection.rollback()
            print(
                "\nERROR: Transaction rolled back. "
                "No partial load was committed."
            )

        raise

    finally:

        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nDATA LOADING FAILED")
        print(error)
        sys.exit(1)