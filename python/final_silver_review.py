from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "silver"

checks = []


def record_check(name, passed, detail):
    checks.append({
        "check": name,
        "status": "PASS" if passed else "REVIEW",
        "detail": detail
    })


def load_report(filename):
    path = REPORTS / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing report: {path}")

    return pd.read_csv(path)


# 1. Silver datasets
silver_candidates = [
    ROOT / "data" / "silver",
    ROOT / "FleetOps_MultiSource_Portfolio" / "data" / "silver"
]

SILVER = next(
    (path for path in silver_candidates if path.exists()),
    None
)

if SILVER is None:
    raise FileNotFoundError("Silver directory not found.")

silver_files = list(SILVER.rglob("*.csv"))

record_check(
    "Silver datasets",
    len(silver_files) == 11,
    f"{len(silver_files)} CSV datasets found"
)


# 2. Candidate-key validation
pk = load_report("silver_primary_key_validation.csv")

record_check(
    "Candidate-key validation",
    len(pk) == 11 and pk["status"].eq("PASS").all(),
    f"{pk['status'].eq('PASS').sum()} of {len(pk)} datasets passed"
)


# 3. Referential integrity
ri = load_report("silver_referential_integrity_summary.csv")

record_check(
    "Referential integrity",
    len(ri) == 6 and ri["status"].eq("PASS").all(),
    f"{ri['status'].eq('PASS').sum()} of {len(ri)} relationships passed"
)


# 4. Source lineage
lineage = load_report("silver_source_lineage_validation.csv")

record_check(
    "Source-lineage validation",
    len(lineage) == 11 and lineage["status"].eq("PASS").all(),
    f"{lineage['status'].eq('PASS').sum()} of {len(lineage)} datasets passed"
)


# 5. Bronze-to-Silver count reconciliation
counts = load_report("bronze_silver_count_reconciliation.csv")

count_totals_match = (
    counts["bronze_records"].sum()
    - counts["excluded_duplicates"].sum()
    == counts["actual_silver_records"].sum()
)

record_check(
    "Bronze-to-Silver reconciliation",
    len(counts) == 11
    and counts["status"].eq("PASS").all()
    and counts["variance"].eq(0).all()
    and count_totals_match,
    (
        f"Bronze: {counts['bronze_records'].sum()}; "
        f"Excluded: {counts['excluded_duplicates'].sum()}; "
        f"Silver: {counts['actual_silver_records'].sum()}"
    )
)


# 6. Duplicate exclusions
duplicates = load_report("duplicate_records_excluded.csv")

record_check(
    "Duplicate exclusion log",
    len(duplicates) == 4,
    f"{len(duplicates)} duplicate exclusions recorded"
)


# 7. Exception report
exceptions = load_report("data_quality_exceptions.csv")

record_check(
    "Data-quality exception report",
    len(exceptions) == 684,
    f"{len(exceptions)} exceptions recorded"
)


# 8. Exception disposition validation
disposition = load_report("exception_disposition_validation.csv")

disposition_pass = (
    len(disposition) == 6
    and disposition["status"].eq("PASS").all()
    and disposition["variance"].eq(0).all()
)

record_check(
    "Exception disposition validation",
    disposition_pass,
    f"{disposition['status'].eq('PASS').sum()} of 6 categories matched"
)


# 9. Transformation log
transformation = load_report("transformation_log.csv")

record_check(
    "Transformation log",
    len(transformation) > 0,
    f"{len(transformation)} log entries found"
)


# Final results
report = pd.DataFrame(checks)

output_file = REPORTS / "final_silver_review.csv"
report.to_csv(output_file, index=False)

print("\nFINAL SILVER-LAYER REVIEW")
print("=" * 75)
print(report.to_string(index=False))

passed = int(report["status"].eq("PASS").sum())
review = int(report["status"].eq("REVIEW").sum())

print("\nFINAL SUMMARY")
print("-" * 75)
print("Checks passed:", passed)
print("Checks requiring review:", review)

print(
    "\nOVERALL RESULT:",
    "PASS" if review == 0 else "REVIEW REQUIRED"
)

print("\nReport saved to:")
print(output_file)