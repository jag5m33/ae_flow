'''
Run the whole pipeline in one command 
Raw CSVs --> clean table + quality logs and checks 
'''
from datetime import date
from clean import clean_data, raw_dir, clean_dir, trust_codes, root
from qc import run_checks

reports_dir = root/'reports'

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
trust_codes = ['RHQ', 'RCU', 'RFF', 'RFR', 'RP5']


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


def main():
    '''
    clean -> check -> save.
    '''
    # 1. clean
    df = clean_data(raw_dir, trust_codes)

    # 2. check
    checks = run_checks(df)
    checks.insert(0, "run_date", date.today().isoformat()) # record the timing of this run 
    
    # 3. save
    save_csv(select_output(df), clean_dir / "ae_tidy.csv")
    save_csv(checks, reports_dir / "data_quality_log.csv")

'''
MODELLING AND FORECASTING
'''



#run the whole pipeline 
if __name__ == "__main__":
    main()
