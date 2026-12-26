"""Use only prior returns to define states, then test differences between correlations."""
from math import sqrt

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from .analysis import USD, INR, FX, N50, FACTORS, EQUITIES
from .paths import ANALYSIS

LABELS = {USD: ("Oil rising", "Oil falling"), INR: ("Oil rising", "Oil falling"),
          FX: ("Rupee weakening", "Rupee strengthening"), "Volatility": ("High", "Low")}
WINDOW, BLOCK, DRAWS, SEED = 20, 20, 2000, 1826


def classify(daily):
    out = pd.DataFrame(index=daily.index)
    history = daily.shift(1)
    for factor in FACTORS:
        compounded = np.expm1(np.log1p(history[factor]/100).rolling(WINDOW).sum()) * 100
        out[factor + " prior %"] = compounded
        out[factor] = np.select([compounded > 1e-10, compounded < -1e-10], LABELS[factor], default="")
    vol = history[N50].rolling(WINDOW).std()
    cutoff = vol.shift(1).expanding(min_periods=WINDOW).median()
    out["Prior volatility"] = vol
    out["Prior median"] = cutoff
    out["Volatility"] = np.select([vol > cutoff, vol <= cutoff], LABELS["Volatility"], default="")
    return out


def block_indices(n, draws=DRAWS):
    rng = np.random.default_rng(SEED)
    starts = rng.integers(0, n - BLOCK + 1, (draws, (n + BLOCK - 1) // BLOCK))
    stops = starts + BLOCK
    stops[:, -1] -= starts.shape[1] * BLOCK - n
    return starts, stops


def correlations(x, y, mask, blocks):
    """Sum six sufficient statistics by block. Use the same blocks for both groups."""
    values = np.column_stack([np.ones(len(x)), x, y, x*x, y*y, x*y])
    values[~mask] = 0
    cumulative = np.vstack([np.zeros(6), values.cumsum(axis=0)])
    starts, stops = blocks
    n, sx, sy, xx, yy, xy = (cumulative[stops] - cumulative[starts]).sum(axis=1).T
    vx, vy = n*xx-sx*sx, n*yy-sy*sy
    with np.errstate(invalid="ignore", divide="ignore"):
        result = (n*xy-sx*sy) / np.sqrt(vx*vy)
    return np.where((n >= 4) & (vx > 0) & (vy > 0), np.clip(result, -1, 1), np.nan)


def compare(daily, labels):
    if len(daily) < 2*BLOCK or not labels.index.equals(daily.index):
        raise ValueError("Regime inference needs an aligned series and at least two blocks.")
    blocks = block_indices(len(daily))
    rows = []
    for group, (a, b) in LABELS.items():
        ma, mb = (labels[group].eq(v).to_numpy(dtype=bool) for v in (a, b))
        na, nb = int(ma.sum()), int(mb.sum())
        for driver in FACTORS:
            for equity in EQUITIES:
                x, y = daily[driver].to_numpy(), daily[equity].to_numpy()
                row = dict(regime=group, driver=driver, equity=equity, A=a, B=b, n_A=na, n_B=nb,
                           r_A=np.nan, r_B=np.nan, change=np.nan, fisher_p=np.nan,
                           low=np.nan, high=np.nan, block_p=np.nan, valid_draws=0)
                rows.append(row)
                if min(na, nb) < 30:
                    continue
                ra, rb = [np.corrcoef(x[m], y[m])[0, 1] for m in (ma, mb)]
                if not (abs(ra) < 1 and abs(rb) < 1):
                    continue
                diff = ra-rb
                z = (np.arctanh(ra)-np.arctanh(rb))/sqrt(1/(na-3)+1/(nb-3))
                boot = correlations(x, y, ma, blocks) - correlations(x, y, mb, blocks)
                boot = boot[np.isfinite(boot)]
                row.update(r_A=ra, r_B=rb, change=diff, fisher_p=2*norm.sf(abs(z)), valid_draws=len(boot))
                if len(boot) >= .95*DRAWS:
                    low, high = np.quantile(boot, [.025, .975])
                    p = (np.count_nonzero(abs(boot-diff) >= abs(diff)) + 1)/(len(boot)+1)
                    row.update(low=low, high=high, block_p=p)
    out = pd.DataFrame(rows)
    out["holm_p"] = multipletests(out.block_p.fillna(1), method="holm")[1]
    out.loc[out.block_p.isna(), "holm_p"] = np.nan
    return out


def build_regimes(daily):
    labels = classify(daily)
    labels.to_csv(ANALYSIS / "regime_history.csv", float_format="%.10f")
    compare(daily, labels).to_csv(ANALYSIS / "regime_tests.csv", index=False, float_format="%.12g")
