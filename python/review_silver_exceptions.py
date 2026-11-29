from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

EXCEPTION_FILE = (
    ROOT / "reports" / "silver" / "data_quality_exceptions.csv"
)

REPORTS = ROOT / "reports" / "silver"

if not EXCEPTION_FILE.exists():
    raise FileNotFoundError(
        f"Exception report not found: {EXCEPTION_FILE}"
    )

df = pd.read_csv(
    EXCEPTION_FILE,
    dtype="string",
    keep_default_na=True
)

required_columns = [
    "source_file",
    "source_row_number",
    "field",
    "observed_value",
    "reason",
    "severity"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# Extract dataset names from source paths
df["dataset"] = df["source_file"].str.replace(
    "\\", "/", regex=False
).str.split("/").str[-1].str.replace(".csv", "", regex=False)

# 1. Summary by dataset
by_dataset = (
    df.groupby("dataset")
    .size()
    .reset_index(name="exception_count")
    .sort_values("exception_count", ascending=False)
)

# 2. Summary by field
by_field = (
    df.groupby("field")
    .size()
    .reset_index(name="exception_count")
    .sort_values("exception_count", ascending=False)
)

# 3. Summary by severity
by_severity = (
    df.groupby("severity")
    .size()
    .reset_index(name="exception_count")
    .sort_values("exception_count", ascending=False)
)

# 4. Summary by reason
by_reason = (
    df.groupby("reason")
    .size()
    .reset_index(name="exception_count")
    .sort_values("exception_count", ascending=False)
)

# 5. Detailed exception review
detail = df[
    [
        "dataset",
        "source_file",
        "source_row_number",
        "field",
        "observed_value",
        "reason",
        "severity"
    ]
].copy()

# Save reports
by_dataset.to_csv(
    REPORTS / "exception_summary_by_dataset.csv",
    index=False
)

by_field.to_csv(
    REPORTS / "exception_summary_by_field.csv",
    index=False
)

by_severity.to_csv(
    REPORTS / "exception_summary_by_severity.csv",
    index=False
)

by_reason.to_csv(
    REPORTS / "exception_summary_by_reason.csv",
    index=False
)

detail.to_csv(
    REPORTS / "exception_review_detail.csv",
    index=False
)

# Display results
print("\nSILVER DATA-QUALITY EXCEPTION REVIEW")
print("=" * 65)

print(f"\nTotal exceptions: {len(df)}")

print("\n1. EXCEPTIONS BY DATASET")
print(by_dataset.to_string(index=False))

print("\n2. EXCEPTIONS BY FIELD")
print(by_field.to_string(index=False))

print("\n3. EXCEPTIONS BY SEVERITY")
print(by_severity.to_string(index=False))

print("\n4. EXCEPTIONS BY REASON")
print(by_reason.to_string(index=False))

print("\nReports saved to:")
print(REPORTS)