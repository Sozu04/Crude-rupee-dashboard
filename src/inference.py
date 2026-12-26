"""Statistical checks for historical associations. Returns are in percentage points."""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.diagnostic import acorr_ljungbox, het_breuschpagan
from statsmodels.stats.stattools import durbin_watson, jarque_bera

from .analysis import EQUITIES, FACTORS, FX, USD


def pearson_stats(x, y):
    data = pd.concat([x, y], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    n = len(data)
    row = dict(n=n, r=np.nan, low=np.nan, high=np.nan, p=np.nan)
    if n >= 3 and data.nunique().min() > 1:
        result = pearsonr(*data.to_numpy(dtype=float).T)
        ci = result.confidence_interval(confidence_level=0.95)
        row.update(r=result.statistic, low=ci.low, high=ci.high, p=result.pvalue)
    return row


def correlation_table(frame):
    return pd.DataFrame([dict(first=a, second=b, **pearson_stats(frame[a], frame[b]))
                         for a, b in combinations(FACTORS + EQUITIES, 2)])


def lag_table(frame, factor, equity):
    # Shift on the entire index. Only exclude missing endpoints after setting the lag.
    return pd.DataFrame([dict(lag=k, **pearson_stats(frame[factor], frame[equity].shift(-k)))
                         for k in range(-20, 21)])


def regression_tables(frame):
    """Six individual fits and two joint fits. All include an intercept."""
    estimates, diagnostics = [], []
    for equity in EQUITIES:
        for drivers in [[f] for f in FACTORS] + [[USD, FX]]:
            data = frame[[equity, *drivers]].replace([np.inf, -np.inf], np.nan).dropna()
            n = len(data)
            if n < 30 or data[equity].nunique() < 2:
                continue
            x = np.column_stack([np.ones(n), data[drivers]])
            if np.linalg.matrix_rank(x) < x.shape[1]:
                continue
            fit = OLS(data[equity].to_numpy(), x).fit()
            if fit.ssr <= np.finfo(float).eps * fit.centered_tss:
                continue  # Inference is undefined for an exact fit.
            model = dict(equity=equity, model=" + ".join(drivers), n=n)
            tests = {
                "OLS": fit,
                "HC3": fit.get_robustcov_results(cov_type="HC3", use_t=True),
                "HAC(5)": fit.get_robustcov_results(cov_type="HAC", maxlags=5,
                                                     use_correction=True, use_t=True),
            }
            for method, test in tests.items():
                ci = test.conf_int(alpha=.05)
                for i, term in enumerate(["Intercept", *drivers]):
                    estimates.append(dict(**model, term=term, method=method, estimate=fit.params[i],
                                          se=test.bse[i], low=ci[i, 0], high=ci[i, 1], p=test.pvalues[i]))
            resid = fit.resid
            jb, jb_p, skew, kurtosis = jarque_bera(resid)
            bp, bp_p, _, _ = het_breuschpagan(resid, x, robust=True)
            lb = acorr_ljungbox(resid, lags=[10], return_df=True).iloc[0]
            diagnostics.append(dict(**model, R2=fit.rsquared, adjusted_R2=fit.rsquared_adj,
                                    DW=durbin_watson(resid), LB10=lb.lb_stat, LB_p=lb.lb_pvalue,
                                    BP=bp, BP_p=bp_p, JB=jb, JB_p=jb_p, skew=skew, kurtosis=kurtosis))
    return pd.DataFrame(estimates), pd.DataFrame(diagnostics)
