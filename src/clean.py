'''
This script is the reproducible version of thenotebook 01_explore.ipynb. 
It is used to clean and prepare the data for analysis. 
The script reads in the raw data, performs necessary cleaning and transformations, and outputs a cleaned dataset ready for analysis.
'''

from pathlib import Path 
import pandas as pd

## paths - built from file locations so it is able to run from any directory or laptop 
root = Path(__file__).resolve().parents[1]
raw_dir = root/'data'/'raw'
clean_dir = root/'data'/'clean'

# the 5 trusts in south yorkshire = they are the coded versions not the full names 
trust_codes = ['RHQ', 'RCU', 'RFF', 'RFR', 'RP5']

# loading the CSV files from the data/raw directory 
def load_raw(raw_dir):
    '''
    Load the raw data from CSV files in the specified directory.
    '''
    files = sorted(raw_dir.glob('*.csv'))
    if not files:
        raise FileNotFoundError(f"No CSV files found in {raw_dir}")

    frames = []
    for file in files:
        df = pd.read_csv(file)
        df['source_file'] = file.name  # Add a column to identify the source file - include int hat specific file 
        frames.append(df)
    return pd.concat(frames, ignore_index=True)

# ensuring that the loaded data includes the TRUSTs from the list ONLY 

def filter_trusts(df, codes):
    '''
    Keep only the trusts specified in the codes list.
    '''
    out = df[df['Org Code'].isin(codes)].copy()

    # create sets - unique no repeats - subtract and find which ones are missing from org code
    missing = set(codes) - set(out['Org Code'].unique())
    if missing:
        print(f"warning: The following trust codes are missing from the data: {missing}")

    return out 

## ensuring the month column is correctly formatted as a datetime object

def add_month(df):
    '''
    convert 'period' text into a date with the 1st of the month as the day. 
    '''
    text = df["Period"].str.extract(r"([A-Za-z]+-\d{4})")[0] # record for each row
    df['Month'] = pd.to_datetime(text, format='%B-%Y', errors='coerce') # convert to datetime object

    # account for erronous values 
    bad = df.loc[df["Month"].isna(), "Period"].unique() # any na values in month, go to period and list the unique values that are causing the problem
    if len(bad)>0:
        raise ValueError(f"Invalid month format found in 'Period' column: {bad}")
    
    return df

#adding the totals to get total attendances, total over 4 hour attendances, total type 1 attendances, total over 4 hour type 1 attendances, and total type 2 attendances
# source columns (exact names lifted from NHS England files)

att_cols = [
    "A&E attendances Type 1",
    "A&E attendances Type 2",
    "A&E attendances Other A&E Department",
    "A&E attendances Booked Appointments Type 1",
    "A&E attendances Booked Appointments Type 2",
    "A&E attendances Booked Appointments Other Department",
]

over4_cols = [
    "Attendances over 4hrs Type 1",
    "Attendances over 4hrs Type 2",
    "Attendances over 4hrs Other Department",
    "Attendances over 4hrs Booked Appointments Type 1",
    "Attendances over 4hrs Booked Appointments Type 2",
    "Attendances over 4hrs Booked Appointments Other Department",
]

att_type1_cols = [
    "A&E attendances Type 1",
    "A&E attendances Booked Appointments Type 1",
]

over4_type1_cols = [
    "Attendances over 4hrs Type 1",
    "Attendances over 4hrs Booked Appointments Type 1",
]

def add_totals(df):
    '''
    Add up attendances and over-4-hour visits: all types, and Type 1 only.
    '''
    df["attendances_total"] = df[att_cols].sum(axis=1)
    df["over_4_hrs_total"] = df[over4_cols].sum(axis=1)
    df["att_type1"] = df[att_type1_cols].sum(axis=1)      # 2 attendance columns only
    df["over4_type1"] = df[over4_type1_cols].sum(axis=1)
    return df    

# adding and calcualting percentages for the over 4 hour attendances and type 1 attendances
def add_percentages(df):
    '''
    % of visits dealth with within 4 hours (0-1): all types and type 1 only.
    '''
    att_all = df['attendances_total'].where(df['attendances_total'] > 0)  # avoid division by zero
    att_type1 = df['att_type1'].where(df['att_type1'] > 0)  # avoid division by zero

    df['pct_all_attendances_within_4hrs'] = 1 - (df['over_4_hrs_total'] / att_all)
    df['pct_type1_attendances_within_4hrs'] = 1 - (df['over4_type1'] / att_type1)
    return df

# function that encapsulates all functions for cleaning:
def clean_data(raw_dir, trust_codes):
    '''
    run every cleaning step in order and return the finalised cleaned table
    '''
    df = load_raw(raw_dir)            # 1. read all CSVs
    df = filter_trusts(df, trust_codes)     # 2. keep the 5 trusts
    df = add_month(df)                # 3. Period text -> Month date
    df = add_totals(df)               # 4. totals
    df = add_percentages(df)          # 5. % within 4 hours
    return df

# UNIT TESTING as i was developing the script 
# if __name__ == "__main__":
#     df = load_raw(raw_dir) # loading function
#     df = filter_trusts(df, trust_codes) # filtering function to get trusts
#     df = add_month(df) # converting period to month function
#     df = add_totals(df)
#     df = add_percentages(df)
#     check = df[df["Month"] == "2025-04-01"]
#     print(check[["Org Code", "pct_all_attendances_within_4hrs", "pct_type1_attendances_within_4hrs"]])


