'''
SEASONAL NAIVE BASELINE - model 1 for prediction and forecasting

Concept:
    Each forecast = the same month last year for the same trust (y_t = y_{t-12}).
    Suits seasonal data that repeats yearly cycles (winter pressure vs summer lulls).

Role:
    The benchmark. Any real model has to beat "copy last year", otherwise it adds nothing.
    It also shows when last year is a good guide and when real changes in a trust make
    last year's numbers misleading.

Run on its own:  python src/forecast_SNB.py
Run with the pipeline:  python src/run.py  (step 4)
'''

from sklearn.metrics import mean_absolute_error
from features import load_tidy, add_lags, time_split, target


def predict_snb(test):
    '''
    Prediction = same month last year, same trust (the 12-month lag).
    '''
    return test[f"{target}_lag12"]


def run_snb():
    '''
    load -> lag -> split -> predict -> score.
    Returns the test rows with a pred_snb column, and the MAE (percentage points).
    '''
    df = add_lags(load_tidy())
    train, test = time_split(df)   # train unused: SNB learns nothing, but uses the same test rows as Ridge

    preds = predict_snb(test)
    mae = mean_absolute_error(test[target], preds)
    print(f"SNB MAE: {mae:.2f} percentage points ({len(test)} test rows)")

    return test.assign(pred_snb=preds), mae


if __name__ == "__main__":
    run_snb()
