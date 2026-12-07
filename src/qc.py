# This file is for quality control checks 
# its turn sthe QC ipynb notebook into a script that can be run from the command line with reproducible Definitions 

# Check for duplicates rows in the df
import pandas as pd 
from clean import (load_raw, filter_trusts, add_month,
                   add_totals, add_percentages,
                   raw_dir, trust_codes)

# attendance columns for each A&E type (not booked + booked)
type_cols = {
    "Type 1": ["A&E attendances Type 1",
               "A&E attendances Booked Appointments Type 1"],
    "Type 2": ["A&E attendances Type 2",
               "A&E attendances Booked Appointments Type 2"],
    "Other":  ["A&E attendances Other A&E Department",
               "A&E attendances Booked Appointments Other Department"],
}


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

# a regulation check / sanity check just in case:
def check_over4(df):
    '''
    Sanity check to state: (late visits) over 4 hours should never be more than all visits (counts)
    '''
    bad_all = (df['over_4_hrs_total']>df['attendances_total']).sum() # for all attendances
    bad_t1 = (df["over4_type1"] > df["att_type1"]).sum() # for type 1 alone

    return {'check': " Over 4 hours <= attendances",
            'results': 'PASS' if bad_all + bad_t1 == 0 else 'FAIL',
            'detail': f"{bad_all} all-types rows, {bad_t1} type 1 rows break this rule"}


# final check - identify any trust that recently opens or recently closes and reopens a particular type of unit 
    # if an inflation of numbers is seen, it could be due to a new unit opening - so this will identify those differences

def check_type_changes(df):
    '''
    ID any trusts that start, stop or stop functioning midway though the months across any type of A&E unit (booked and unbooked attendances)
    '''
    n_months = df['Month'].nunique() # 24
    flags = []
    for trust, rows in df.groupby('Org Code'): # iterate through one trust at a time and its values 
        for type_name, cols in type_cols.items(): # iterate through each type
            active = rows[cols].sum(axis= 1)>0
            n_active = active.sum()

            #DECISION CRITERION:
                # 0 = never had it, 24 = always had it -> fine; in between -> flag
            if 0 < n_active < n_months:
                zero_months = rows.loc[~active, "Month"].dt.strftime("%Y-%m").tolist()
                flags.append(f"{trust} {type_name}: 0 in {', '.join(zero_months)}")

    return {"check": "Same A&E types reported every month",
            "result": "PASS" if not flags else "FLAG",
            "detail": "; ".join(flags) if flags else "no changes"}

# procedural cehck - look at how many CSVs that we are used are revised - since slightly newer datasets are not revised YET, they likely will be so treat these recent CSVs are PROVISIONAL background stats before the finals are released 
def check_revised_files(df):
    '''
    Count how many source files are revised versions (from their file names).
    '''

    files = df["source_file"].unique() # each file once
    revised = [f for f in files if "revised" in f.lower()] # ID names containing "revised"
    return {"check": "Revised source files",
            "result": "NOTE",
            "detail": f"{len(revised)} of {len(files)} files are revised versions; "
                      "originals aren't published, so before/after can't be compared"}


def run_checks(df):
    """Run every check, print the results as a table, and return it."""
    results = [
        check_duplicates(df),
        check_missing_months(df),
        check_trust_months(df),
        check_over4(df),
        check_type_changes(df),
        check_revised_files(df),
    ]
    table = pd.DataFrame(results)              # each dict becomes one row
    print(table.to_string(index=False))
    return table

# unit testing:
# if __name__ == "__main__":

#     df = load_raw(raw_dir)
#     df = filter_trusts(df, trust_codes)
#     df = add_month(df)
#     df = add_totals(df)
#     df = add_percentages(df)

#     print(check_duplicates(df))
#     print(check_missing_months(df))
#     print(check_trust_months(df))
#     print(check_over4(df))
#     print(check_type_changes(df))

