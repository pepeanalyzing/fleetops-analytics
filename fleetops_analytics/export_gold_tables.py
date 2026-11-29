# PURPOSE: Export the three final Gold tables from DuckDB to CSV for Power BI.

import duckdb
from pathlib import Path

# PURPOSE: Locate the DuckDB database and Gold export directory.
BASE_DIR = Path(__file__).resolve().parent
EXPORT_DIR = BASE_DIR.parent / "reports" / "gold"
DATABASE = BASE_DIR / "dev.duckdb"

# PURPOSE: Define the Gold tables to export.
GOLD_TABLES = [
    "gold_trip_performance",
    "gold_vehicle_performance",
    "gold_data_quality",
]

# PURPOSE: Create the export directory if it does not exist.
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# PURPOSE: Connect to the FleetOps analytics database.
connection = duckdb.connect(str(DATABASE))

# PURPOSE: Export each Gold table as a CSV file.
for table in GOLD_TABLES:
    output_file = EXPORT_DIR / f"{table}.csv"

    connection.execute(
        f"COPY (SELECT * FROM {table}) "
        f"TO '{output_file.as_posix()}' "
        "(HEADER, DELIMITER ',')"
    )

    row_count = connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"EXPORTED: {table}")
    print(f"RECORDS: {row_count}")
    print(f"FILE: {output_file}")
    print("-" * 50)

# PURPOSE: Close the database connection.
connection.close()

print("GOLD EXPORT COMPLETED.")