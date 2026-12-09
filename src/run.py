'''
Run the whole pipeline in one command:  python src/run.py

Raw CSVs --> clean table --> quality checks --> forecasts
    1. clean     clean.py          raw NHS England CSVs -> 5 South Yorkshire trusts, totals and %
    2. check     qc.py             data quality checks -> reports/data_quality_log.csv
    3. save      this file         tidy table for Power BI -> data/clean/ae_tidy.csv
    4. forecast  forecast_SNB.py   seasonal naive baseline  } both scored on the same last 3 months
                 forecast_L2LR.py  ridge regression         } -> reports/forecast_scores.csv
'''
from datetime import date

import pandas as pd

from clean import clean_data, raw_dir, clean_dir, trust_codes, root
from qc import run_checks
from forecast_SNB import run_snb
from forecast_L2LR import run_l2lr

reports_dir = root / 'reports'

output_cols = {
    "Month": "month",
    "Org Code": "org_code",
    "Org name": "trust",
    "attendances_total": "attendances_total",
    "over_4_hrs_total": "over_4_hrs_total",
    "pct_all_attendances_within_4hrs": "pct_all_within_4hrs",
    "att_type1": "att_type1",
    "over4_type1": "over4_type1",
    "pct_type1_attendances_within_4hrs": "pct_type1_within_4hrs",
    "Patients who have waited 4-12 hs from DTA to admission": "dta_4_12hrs",
    "Patients who have waited 12+ hrs from DTA to admission": "dta_12hrs_plus",
    "Emergency admissions via A&E - Type 1": "em_adm_type1",
    "Emergency admissions via A&E - Type 2": "em_adm_type2",
    "Emergency admissions via A&E - Other A&E department": "em_adm_other",
    "Other emergency admissions": "em_adm_not_via_ae",
    "source_file": "source_file",
}


def select_output(df):
    '''
    Keep only the columns the dashboard needs, rename them, sort by month then trust.
    '''
    out = df[list(output_cols)].rename(columns=output_cols)
    return out.sort_values(["month", "org_code"]).reset_index(drop=True)


def save_csv(df, path):
    '''
    Save a table as a CSV file, creating the folder first if it doesn't exist.
    '''
    path.parent.mkdir(parents=True, exist_ok=True)              # make the folder if missing
    df.to_csv(path, index=False, date_format="%Y-%m-%d")        # dates saved as 2025-04-01
    print(f"saved {len(df)} rows -> {path}")


def score_forecasts():
    '''
    Run both models on the tidy table and return one row per model with its error.
    '''
    _, snb_mae = run_snb()
    _, ridge_mae = run_l2lr()
    return pd.DataFrame([
        {"model": "Seasonal naive (same month last year)", "mae_pct_points": round(snb_mae, 2)},
        {"model": "Ridge regression", "mae_pct_points": round(ridge_mae, 2)},
    ])


def main():
    '''
    clean -> check -> save -> forecast.
    '''
    run_date = date.today().isoformat()

    # 1. clean
    df = clean_data(raw_dir, trust_codes)

    # 2. check
    checks = run_checks(df)
    checks.insert(0, "run_date", run_date)   # record the timing of this run

    # 3. save (the forecasts in step 4 read this file)
    save_csv(select_output(df), clean_dir / "ae_tidy.csv")
    save_csv(checks, reports_dir / "data_quality_log.csv")

    # 4. forecast
    scores = score_forecasts()
    scores.insert(0, "run_date", run_date)
    save_csv(scores, reports_dir / "forecast_scores.csv")


# run the whole pipeline
if __name__ == "__main__":
    main()
