# Milestone 1 — Bronze Data Profiling

## Naming and disclosure
This project is entirely fictional and uses synthetic data. Do not use a real transport company's name, logo, screenshots, confidential information or internal terminology in public materials.

## Run the profiler
Open PowerShell in the project root and run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install pandas openpyxl
python python/profile_bronze.py
```

The script reads CSVs under `data/bronze` and writes reports under `reports/profiling`. It does not modify source files.

## Review
Open `reports/profiling/data_quality_assessment.md` and the CSV outputs. Review the findings before beginning cleansing.
