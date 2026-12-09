# South Yorkshire A&E flow: an automated, quality-checked monthly view

A one-command pipeline and Power BI dashboard showing how A&E is doing across Barnsley, Doncaster, Rotherham and Sheffield, built from NHS England's public monthly data.

## So what

**More people were seen within 4 hours, but waits for a bed got longer.**
Last 12 months (Nov 2025 – Oct 2026) compared with the 12 months before, across the 5 trusts:

- **73.7%** of A&E attendances were seen within 4 hours, up **1.2 points**. That is **3,458 fewer people** waiting over 4 hours, even though attendances rose **2.6%**.
- **1 of 5** trusts' major A&E departments (Type 1) is above the **82%** target set for March 2027.
- **12+ hour waits for a bed** (after the decision to admit) rose **64%**, from 2,117 to 3,478. **83%** of that rise was at one trust.

The pressure looks less like getting patients seen and more like getting them into a bed. That is where an urgent care team would look next: bed flow and discharge, not front-door triage.

![Dashboard summary](reports/dashboard_summary.png)

## Who it's for

Urgent and emergency care analysts and planners who need the same view every month, without rebuilding it by hand. It helps answer two questions:
- Are we on track for the 82% 4-hour target, trust by trust?
- Where is the pressure building?

## What I built

| Step | File | What it does |
|---|---|---|
| 1. Clean | `src/clean.py` | Reads every monthly CSV, keeps the 5 trusts, turns the period text into dates, adds up attendances and calculates % within 4 hours |
| 2. Check | `src/qc.py` | 6 data quality checks: duplicates, missing months, every trust every month, over-4-hours never above attendances, A&E types starting or stopping, revised files |
| 3. Save | `src/run.py` | Writes the tidy table the dashboard reads (`data/clean/ae_tidy.csv`) and the quality log (`reports/data_quality_log.csv`) |
| 4. Forecast | `src/forecast_SNB.py`, `src/forecast_L2LR.py` | Tests whether next month's 4-hour % can be forecast better than "same month last year" (`reports/forecast_scores.csv`) |

**Validated:** my England total for October 2026 is 73.97%, against NHS England's published 74.0%. The two match when booked appointments are included.

## Can next month be forecast?

Two models were scored on the last 3 months (Aug – Oct 2026), which neither had seen:
- **Seasonal naive:** copy the same month last year. This is the bar to beat.
- **Ridge regression:** past months' performance, attendances and bed waits, plus each trust's own baseline.

| Model | Average error (percentage points) |
|---|---|
| Seasonal naive | *[from reports/forecast_scores.csv]* |
| Ridge | *[from reports/forecast_scores.csv]* |

*[One sentence: which was closer, and what that means.]* Details are in `notebooks/modelling.ipynb`.

## Data quality and limitations

- **Revisions:** NHS England revises recent months. Only the latest files are published, so the original figures can't be compared. Recent months may change.
- **Flagged:** Sheffield Children's reports no "Other" A&E attendances in August 2025 and August 2026. It is kept and noted, not changed.
- **Geography:** Doncaster and Bassetlaw is one trust, and Bassetlaw is outside South Yorkshire.
- **12-hour waits** in this data are counted from the **decision to admit**, not from arrival.
- **Forecast:** only 12 months have a full year of history behind them, so the forecast is a first test, not a planning tool.

## How to refresh

1. Download the new month's CSV from NHS England into `data/raw/` (sources and links: `data/raw/sources.md`).
2. Run:
   ```
   python src/run.py
   ```
3. Open `reports/Dashboard to visualise A&E metics.pbix` and click **Refresh**.

## Data

Public data only: NHS England, Monthly A&E Attendances and Emergency Admissions, November 2024 – October 2026. Every file is listed in [`data/raw/sources.md`](data/raw/sources.md).
