# This file is for quality control checks 
# its turn sthe QC ipynb notebook into a script that can be run from the command line with reproducible Definitions 

# Check for duplicates rows in the df
import pandas as pd 
from clean import (load_raw, filter_trusts, add_month,
                   add_totals, add_percentages,
                   raw_dir, trust_codes)

def check_duplicates(df):
    '''
    Check for duplicate rows in the DataFrame.
    Returns a DataFrame containing the duplicate rows.
    '''
    dupes = df.duplicated(subset = ['Org Code', 'Period']).sum()
    return {"check": "No duplicate trust-months",
            "result": "PASS" if dupes == 0 else "FAIL",
            "detail": f"{dupes} duplicate rows"}

# Checking for missing months:
def check_missing_months(df):
    '''
    No month should be missing between the first and the last.
    '''
    # Every month that SHOULD exist, from the earliest to the latest month in the data.
    # freq="MS" = "Month Start": one date per month  =  matches how the Month column is stored.
    expected = pd.date_range(df["Month"].min(), df["Month"].max(), freq="MS")
    # expected - shows the 'ideal' from the start and end dates and fills in each per month = you get 24 entries
    
    # set() keeps each value once, so the 5 rows per month (one per trust) collapse to 1.
    # set(expected) - set(df["Month"]) = months that should exist but aren't in the data.
    # sorted() puts any missing months in date order.
    gaps = sorted(set(expected) - set(df["Month"]))

    # Return one result as a dictionary with 3 keys:
    #   "check"  - what was tested
    #   "result" - PASS if gaps is empty (nothing missing), otherwise FAIL
    #   "detail" - the evidence: how many months we have, and which are missing
    #              (strftime('%Y-%m') prints each missing date as e.g. '2025-06')
    return {"check": "No missing months",
            "result": "PASS" if not gaps else "FAIL",
            "detail": f"{df['Month'].nunique()} months; " # number of unique months 
                      f"missing: {[d.strftime('%Y-%m') for d in gaps]}"} # the months that were missing and the months that we have


## checking if each month comes up twice per trust (5 trusts = 10 records per month)
def check_trust_months(df):
    '''
    Every trust shoudl have every month twice
    '''
    # how many different months exist in the data overall (should be 24) 
        # note: Month - holds the full date not just the month hence the 24 value per trust
    n_months = df.Month.nunique()

    #for each trust how many different months does it have?
    per_trust = df.groupby(['Org Code'])['Month'].nunique()

    # keep only the trusts with few months than the total 
    short = per_trust[per_trust < n_months]

    return {"check": "Every trust has every month",
            "result": "PASS" if short.empty else "FAIL",
            "detail": f"{n_months} months; short: {short.to_dict()}"}
# testing:
if __name__ == "__main__":

    df = load_raw(raw_dir)
    df = filter_trusts(df, trust_codes)
    df = add_month(df)
    df = add_totals(df)
    df = add_percentages(df)

    print(check_duplicates(df))
    print(check_missing_months(df))
    print(check_trust_months(df))