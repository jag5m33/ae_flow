'''
RIDGE REGRESSION - model 2 used for forecasting  
L2 Regularisation - to prevent overfitting and penalise weights on poor features 
MAE > MSE - provides honest, realistic (non squared) outlier-resistant values in % value for error function 
'''

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

drop_from_x = [
    "pct_all_under4",
    "Period",
    "month",
    "attendances_total",
    "Patients who have waited 4-12 hs from DTA to admission",
    "Patients who have waited 12+ hrs from DTA to admission",
    "Emergency admissions via A&E - Type 1",
    "Emergency admissions via A&E - Type 2",
    "Emergency admissions via A&E - Other A&E department",
    "Other emergency admissions",
]

lag_cols = [
    "pct_all_under4",
    "attendances_total",
    "Patients who have waited 4-12 hs from DTA to admission",
    "Patients who have waited 12+ hrs from DTA to admission",
]

pct_cols = [
    "pct_all_under4",
    "pct_all_under4_lag1",
    "pct_all_under4_lag2",
    "pct_all_under4_lag12",
]

# creating columns with lagging values in them 
def prepare_lagged_cols(df):
    '''
    sort by trusts and period, create lags for 1 month, 2 month, and 12 months
    recent lagging months provide context 
    12 lagging month value - is the annual repeat value
    '''
    df_kept = df.copy()
    df_kept['month'] = pd.to_datetime(df_kept.Period)
    df_kept = df_kept.sort_values(['Ord Code', 'Period']).reset_index(drop = True)

    for col in lag_cols:
        for lag in 1,2,12:
            df_kept[f"{col}_lag{lag}"] = df_kept.groupby("Org Code")[col].shift(lag)

    # crate a list of percentage column ensure that it exists int he df_kept
    existing_pct = [col for col in pct_cols if col in df_kept.columns]
    #convert to % double checking
    df_kept[existing_pct] = df_kept[existing_pct] * 100
    return df_kept

# forcasting with ridge regression
class RidgeForcaster:
    '''
    L2 - regularised lienar regression forecaster for NHS sub-4 hour A&E D&A performance
    '''
    def __init__(self, alpha=1.0, test_size=0.25):
        self.alpha = alpha 
        self.test_size = test_size 

    def fit(self, df):
        self.df_kept = prepare_lagged_cols(df)
        model_df = self.df_kept.dropna().copy()

        x = model_df.drop(columns=drop_from_x)
        y = model_df["pct_all_under4"]

        x_train, self.x_test, y_train, self.y_test = train_test_split(
            x, y, test_size=self.test_size, shuffle=False
        )

        cat_cols = x_train.select_dtypes(include=["object", "category", "string"]).columns.tolist()
        num_cols = [c for c in x_train.columns if c not in cat_cols]

        preprocessor = ColumnTransformer([
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
            ("num", Pipeline([
                ("impute", SimpleImputer(strategy="median")),
                ("scale", StandardScaler()),
            ]), num_cols),
        ])

        self.model = Pipeline([
            ("prep", preprocessor),
            ("ridge", Ridge(alpha=self.alpha)),
        ])
        self.model.fit(x_train, y_train)
        return self

    def predict(self, x = None):
        target_x = self.x_test if x is None else x # ensure that the x value is full 
        return pd.Series(self.model.predict(target_x), index=target_x.index)

    def eval(self):
        preds = self.predict(self.x_test)
        return {
            "mae": mean_absolute_error(self.y_test, preds),
            "preds": preds,
            "y_test": self.y_test,
            "df_kept": self.df_kept,
        }

