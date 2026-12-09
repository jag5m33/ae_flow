'''
FORECASTING PREP - shared by forecast_SNB.py and forecast_L2LR.py

Role in the pipeline:
    clean.py -> qc.py -> run.py saves data/clean/ae_tidy.csv -> THIS FILE -> the two forecast models

Why it is its own file:
    Both models must be built and scored on exactly the same rows, otherwise comparing their
    errors is unfair. Keeping the loading, lagging and splitting in one place guarantees that.

Steps:
    1. load_tidy  - read the pipeline's output (not a notebook CSV), so the forecast is reproducible
    2. add_lags   - add past values only (1, 2 and 12 months back) so nothing from the month being
                    predicted leaks in
    3. time_split - train on earlier months, test on the latest months, all 5 trusts in both
'''

import pandas as pd
from clean import clean_dir

# what we are predicting: % of A&E attendances (all types) seen within 4 hours, per trust per month
target = "pct_all_within_4hrs"

# columns we lag - only their past values go into the models
lag_source_cols = [
    "pct_all_within_4hrs",   # recent performance
    "attendances_total",     # demand
    "dta_4_12hrs",           # waits for a bed after decision to admit (4-12 hours)
    "dta_12hrs_plus",        # waits for a bed after decision to admit (12+ hours)
]

# lag1 = last month (momentum), lag2 = 2 months ago, lag12 = same month last year (seasonal baseline)
lags = (1, 2, 12)

# hold back the latest 3 months for scoring - a forecast has to be tested on months it has never seen
test_months = 3


def load_tidy(path=clean_dir / "ae_tidy.csv"):
    '''
    Read the pipeline output, turn % into percentage points, sort by trust then month.
    '''
    df = pd.read_csv(path, parse_dates=["month"])
    df[target] = df[target] * 100   # 0.74 -> 74.0, so errors read as percentage points
    return df.sort_values(["org_code", "month"]).reset_index(drop=True)


def add_lags(df, cols=lag_source_cols, lags=lags):
    '''
    For each trust, add each column's value from 1, 2 and 12 months earlier.
    groupby('org_code') stops one trust's values shifting into the next trust's rows.
    qc.py has already confirmed every trust has every month, so a shift of 1 row = 1 month.
    '''
    for col in cols:
        for lag in lags:
            df[f"{col}_lag{lag}"] = df.groupby("org_code")[col].shift(lag)
    return df


def time_split(df, test_months=test_months):
    '''
    Keep rows with full lag history, then train on earlier months and test on the latest months.
    Split by MONTH, not by row: rows are sorted by trust, so a row-based split would test on
    whole trusts the model never saw, and would use later months to predict earlier ones.
    '''
    lag_cols = [c for c in df.columns if "_lag" in c]
    model_df = df.dropna(subset=lag_cols).copy()   # first 12 months per trust have no lag12

    cutoff = model_df["month"].max() - pd.DateOffset(months=test_months)
    train = model_df[model_df["month"] <= cutoff]
    test = model_df[model_df["month"] > cutoff]
    return train, test
