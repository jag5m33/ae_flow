'''
SEASONAL NAIVE BASELINE - model 1 for prediction and forecasting 
    Concept: Sets each future forecast equal to the observed value from the same point in the previous seasonal cycle 
    (for monthly data, 12 months ago: $\hat{y}_t = y_{t-12}$
    Suitable for seasonal/cyclical data trends: Data which repeats annual/seasonal cycles 
    (e.g., recurring winter pressure vs. summer lulls).

    Purpose:
        Why it is a useful baseline: provides a baseline & reveals consecutive annual shifts
            - Shows when copying last year works well vs when underlying hospital/system changes make last year's numbers misleading.

'''

import pandas as pd


