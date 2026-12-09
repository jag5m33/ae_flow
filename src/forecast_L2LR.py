'''
RIDGE REGRESSION (L2 linear regression) - model 2 used for forecasting

Concept:
    A linear model on past values (lags) plus each trust's own baseline (org_code).
    L2 regularisation shrinks weights on weak features to prevent overfitting -
    important here, because there are only ~45 training rows.

Role:
    The challenger. Scored against the seasonal naive baseline on exactly the same test rows.

Metric:
    MAE (mean absolute error) in percentage points - honest, easy to explain
    ("on average the forecast is X points off") and less thrown by one bad month than MSE.

Run on its own:  python src/forecast_L2LR.py
Run with the pipeline:  python src/run.py  (step 4)
'''

from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from features import load_tidy, add_lags, time_split, target


def feature_cols(df):
    '''
    Trust code + every lag column. Nothing from the month being predicted (no leakage).
    '''
    return ["org_code"] + [c for c in df.columns if "_lag" in c]


def build_model(num_cols, alpha=1.0):
    '''
    One-hot the trust code (each trust gets its own baseline), scale the numbers
    (so the L2 penalty treats every feature fairly), then Ridge.
    No imputer needed: time_split already drops rows with missing lags.
    '''
    prep = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["org_code"]),
        ("num", StandardScaler(), num_cols),
    ])
    return Pipeline([("prep", prep), ("ridge", Ridge(alpha=alpha))])


def run_l2lr():
    '''
    load -> lag -> split -> fit -> predict -> score.
    Returns the test rows with a pred_ridge column, and the MAE (percentage points).
    '''
    df = add_lags(load_tidy())
    train, test = time_split(df)

    cols = feature_cols(df)
    model = build_model(num_cols=cols[1:])   # everything except org_code is numeric
    model.fit(train[cols], train[target])

    preds = model.predict(test[cols])
    mae = mean_absolute_error(test[target], preds)
    print(f"Ridge MAE: {mae:.2f} percentage points ({len(test)} test rows)")

    return test.assign(pred_ridge=preds), mae


if __name__ == "__main__":
    run_l2lr()
