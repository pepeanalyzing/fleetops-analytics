"""
FleetOps Intelligence — Bronze Data Profiling
Run from the project root:
    python python/profile_bronze.py

Dependencies:
    pip install pandas openpyxl
Outputs:
    reports/profiling/row_counts.csv
    reports/profiling/null_summary.csv
    reports/profiling/duplicate_summary.csv
    reports/profiling/key_checks.csv
    reports/profiling/date_ranges.csv
    reports/profiling/data_quality_assessment.md

This script profiles source files without modifying Bronze data.
All project data is synthetic.
"""
from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
BRONZE = ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "bronze"
OUT = ROOT / "reports" / "profiling"
OUT.mkdir(parents=True, exist_ok=True)

# Candidate business keys. A missing file or key is reported, not silently ignored.
KEYS = {
    "ecoachmanager/jobs.csv": ["job_id"],
    "ecoachmanager/quotes.csv": ["booking_id"],
    "ecoachmanager/drivers.csv": ["driver_id"],
    "ecoachmanager/vehicles.csv": ["vehicle_id"],
    "ecoachmanager/invoices.csv": ["invoice_id"],
    "ecoachmanager/maintenance_work_orders.csv": ["work_order_id"],
    "eroad/vehicle_trip_activity.csv": ["eroad_trip_id"],
    "eroad/fuel_transactions.csv": ["fuel_transaction_id"],
    "excel/incident_register.csv": ["incident_id"],
    "excel/monthly_operating_budget.csv": ["period_month", "depot", "cost_category"],
    "excel/finance_general_ledger.csv": ["ledger_transaction_id"],
}

DATE_COLUMNS = {
    "invoice_date",
    "service_date",
    "opened_date",
    "closed_date",
    "quote_date",
    "transaction_datetime",
    "trip_date",
    "transaction_date",
    "incident_date",
    "period_month",
    "start_time",
    "end_time",
}

def load_csv(path):
    # Read identifiers as strings so leading zeroes and mixed formats are preserved.
    return pd.read_csv(path, dtype="string", keep_default_na=True)

def main():
    row_counts, null_rows, duplicate_rows, key_rows, date_rows = [], [], [], [], []
    frames = {}

    for path in sorted(BRONZE.rglob("*.csv")):
        rel = path.relative_to(BRONZE).as_posix()
        try:
            df = load_csv(path)
            frames[rel] = df
            row_counts.append({
                "source_file": rel, "rows": len(df), "columns": len(df.columns),
                "load_status": "OK", "error": ""
            })
            for col in df.columns:
                null_rows.append({
                    "source_file": rel, "column": col,
                    "null_count": int(df[col].isna().sum()),
                    "null_pct": round(float(df[col].isna().mean() * 100), 2)
                })
            duplicate_rows.append({
                "source_file": rel,
                "exact_duplicate_rows": int(df.duplicated().sum())
            })

            if rel in KEYS:
                cols = KEYS[rel]
                missing_cols = [c for c in cols if c not in df.columns]
                if missing_cols:
                    key_rows.append({
                        "source_file": rel, "key": " + ".join(cols),
                        "duplicate_key_rows": None, "null_key_rows": None,
                        "status": "MISSING COLUMNS: " + ", ".join(missing_cols)
                    })
                else:
                    key_rows.append({
                        "source_file": rel, "key": " + ".join(cols),
                        "duplicate_key_rows": int(df.duplicated(cols, keep=False).sum()),
                        "null_key_rows": int(df[cols].isna().any(axis=1).sum()),
                        "status": "CHECKED"
                    })

            for col in df.columns:
               if col.lower() in DATE_COLUMNS:
                    parsed = pd.to_datetime(df[col], errors="coerce")
                    nonblank = df[col].notna()
                    date_rows.append({
                        "source_file": rel, "column": col,
                        "nonblank_values": int(nonblank.sum()),
                        "unparseable_values": int((nonblank & parsed.isna()).sum()),
                        "min_date": str(parsed.min()) if parsed.notna().any() else "",
                        "max_date": str(parsed.max()) if parsed.notna().any() else ""
                    })
        except Exception as exc:
            row_counts.append({
                "source_file": rel, "rows": None, "columns": None,
                "load_status": "ERROR", "error": str(exc)
            })

    # Save machine-readable outputs.
    pd.DataFrame(row_counts).to_csv(OUT / "row_counts.csv", index=False)
    pd.DataFrame(null_rows).to_csv(OUT / "null_summary.csv", index=False)
    pd.DataFrame(duplicate_rows).to_csv(OUT / "duplicate_summary.csv", index=False)
    pd.DataFrame(key_rows).to_csv(OUT / "key_checks.csv", index=False)
    pd.DataFrame(date_rows).to_csv(OUT / "date_ranges.csv", index=False)

    # Produce a concise report with measured results.
    total_files = len(row_counts)
    loaded = sum(1 for r in row_counts if r["load_status"] == "OK")
    total_rows = sum(r["rows"] or 0 for r in row_counts)
    exact_dupes = sum(r["exact_duplicate_rows"] for r in duplicate_rows)
    total_nulls = sum(r["null_count"] for r in null_rows)
    unparseable = sum(r["unparseable_values"] for r in date_rows)
    duplicate_key_rows = sum((r["duplicate_key_rows"] or 0) for r in key_rows
                             if r["duplicate_key_rows"] is not None)
    null_key_rows = sum((r["null_key_rows"] or 0) for r in key_rows
                        if r["null_key_rows"] is not None)

    lines = [
        "# FleetOps Intelligence — Bronze Data Quality Assessment",
        "",
        "> Synthetic portfolio dataset. Fictional transport operator. No real company data.",
        "",
        "## 1. Profiling summary",
        f"- CSV files discovered: **{total_files}**",
        f"- Files loaded successfully: **{loaded}**",
        f"- Total source rows: **{total_rows:,}**",
        f"- Exact duplicate rows across files: **{exact_dupes:,}**",
        f"- Null cells across files: **{total_nulls:,}**",
        f"- Duplicate candidate-key rows: **{duplicate_key_rows:,}**",
        f"- Null candidate-key rows: **{null_key_rows:,}**",
        f"- Unparseable nonblank date values: **{unparseable:,}**",
        "",
        "## 2. File inventory",
        "| Source file | Rows | Columns | Status |",
        "|---|---:|---:|---|",
    ]
    for r in row_counts:
        lines.append(f"| {r['source_file']} | {r['rows'] if r['rows'] is not None else '—'} | "
                     f"{r['columns'] if r['columns'] is not None else '—'} | {r['load_status']} |")

    lines += [
        "",
        "## 3. Key findings and interpretation",
        "- This is an initial source-profile, not a completed cleansing or reconciliation exercise.",
        "- Duplicate counts are reported separately from candidate-key duplicates; a repeated key is not automatically safe to delete.",
        "- Missing values must be assessed against business meaning. For example, a blank trip end time may be structurally valid for an unassigned movement.",
        "- Date parsing results should be reviewed against source-specific formats before any transformation.",
        "- Bronze source files were read only; this script does not modify them.",
        "",
        "## 4. Required analyst review",
        "1. Confirm canonical vehicle identifiers and depot names.",
        "2. Review each duplicate candidate and decide whether it is an exact duplicate or a legitimate repeated business event.",
        "3. Classify missing values as invalid, optional or structurally expected.",
        "4. Investigate invalid numeric values and cross-system mismatches.",
        "5. Record every Silver transformation and rejected record with a reason.",
        "",
        "## 5. Output files",
        "- `row_counts.csv`",
        "- `null_summary.csv`",
        "- `duplicate_summary.csv`",
        "- `key_checks.csv`",
        "- `date_ranges.csv`",
        "",
        "This report is generated from the files currently present in `data/bronze`. Re-run the script after any source-file changes.",
    ]
    (OUT / "data_quality_assessment.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Profiling complete. Outputs saved to: {OUT}")
    print(f"Files loaded: {loaded}/{total_files}; rows profiled: {total_rows:,}")

if __name__ == "__main__":
    main()
