"""All returns are in percentage points. Dates are common observation dates."""
import numpy as np
import pandas as pd

from .paths import PROCESSED

USD, FX, INR = "Brent USD", "USD/INR", "Brent INR"
N50, N500 = "Nifty 50", "Nifty 500"
FACTORS, EQUITIES = [USD, INR, FX], [N50, N500]
FREQS = {"Daily": None, "Weekly": "W-FRI", "Monthly": "M", "Annual": "Y-DEC"}


def returns(prices, frequency="Daily"):
    """Take the last shared price in each completed period before calculating changes."""
    rule = FREQS[frequency]
    if rule and len(prices):
        periods = prices.index.to_period(rule)
        # Keep real observed dates, dropping a still-open week, month or year.
        complete = periods.end_time.normalize() <= prices.index[-1]
        prices = prices.loc[complete & ~periods.duplicated(keep="last")]
    return prices.pct_change(fill_method=None).dropna() * 100


def lag_curve(daily, factor, equity):
    """At +k the factor is observed k common sessions before the equity return."""
    return pd.Series({k: daily[factor].corr(daily[equity].shift(-k))
                      for k in range(-20, 21)}, name="r").rename_axis("lag")


def sensitivity(rets):
    rows = []
    for equity in EQUITIES:
        for factor in FACTORS:
            x, y = rets[factor], rets[equity]
            rows.append([equity, factor, len(rets), x.corr(y), x.cov(y) / x.var() if x.var() > 0 else None])
    return pd.DataFrame(rows, columns=["Equity", "Driver", "Pairs", "Correlation", "Beta"])


def stress_test(daily, equity, moves):
    """Fit daily OLS and compare each shock with the fitted zero-move baseline.

    Keys in moves select the regressors. An included driver with a zero shock
    still participates in the fit. All moves and contributions use percent units.
    """
    drivers = list(moves)
    if equity not in EQUITIES or not drivers or not set(drivers) <= {USD, FX}:
        raise ValueError("Select a Nifty benchmark and Brent USD, USD/INR or both.")
    n = len(daily)
    if n < 30:
        raise ValueError(f"Only {n} daily returns available. Widen the date window to include at least 30.")
    y = daily[equity].to_numpy(dtype=float)
    x = np.column_stack([np.ones(n), daily[drivers].to_numpy(dtype=float)])
    shock = np.array(list(moves.values()), dtype=float)
    coef, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1] or np.ptp(y) == 0:
        raise ValueError("Too little independent variation to estimate this model. Select a wider window.")
    residual = y - x @ coef
    centered = y - y.mean()
    r_squared = 1 - (residual @ residual) / (centered @ centered)

    # HC1 slope covariance. The intercept cancels when comparing the two fits.
    influence = np.linalg.pinv(x)[1:] * residual
    covariance = (influence @ influence.T) * n / (n - rank)
    # The final contrast includes cross-covariance between the fitted slopes.
    contrasts = np.vstack([np.diag(shock), shock])
    values = contrasts @ coef[1:]
    variance = np.diag(contrasts @ covariance @ contrasts.T)
    radius = 1.96 * np.sqrt(np.maximum(variance, 0))
    impacts = pd.DataFrame({
        "Shock": [*shock, np.nan], "Beta": [*coef[1:], np.nan],
        "Change": values, "Low": values - radius, "High": values + radius,
    }, index=drivers + ["Total"])
    return impacts, float(r_squared)


def rolling(daily, factor, equity, window):
    return daily[factor].rolling(window).corr(daily[equity]).dropna()


def latest_windows(daily):
    start = daily.index[-1] - pd.DateOffset(years=10)
    rows = []
    for equity in EQUITIES:
        for factor in FACTORS:
            values = rolling(daily, factor, equity, 60).loc[start:]
            if len(values):
                rows.append([equity, factor, values.iloc[-1], values.mean(),
                             values.min(), values.max()])
    return pd.DataFrame(rows, columns=["Equity", "Driver", "Current 60", "10y mean", "Low", "High"])


def regime_table(daily, crude):
    # Classify volatility using the previous 20 matched returns.
    vol = daily[N50].rolling(20).std().shift(1)
    masks = {
        "Oil up": daily[crude] > 0, "Oil down": daily[crude] < 0,
        "Rupee weaker": daily[FX] > 0, "Rupee stronger": daily[FX] < 0,
        "High volatility": vol > vol.median(), "Low volatility": vol <= vol.median(),
    }
    rows = []
    for label, mask in masks.items():
        sub = daily.loc[mask]
        vals = [sub[f].corr(sub[e]) if len(sub) >= 3 else None
                for f in [crude, FX] for e in EQUITIES]
        rows.append([label, len(sub), *vals])
    return pd.DataFrame(rows, columns=["Group", "Days", "Oil / 50", "Oil / 500", "FX / 50", "FX / 500"])


def shocks(daily, factor=FX, equity=N50):
    """Pair each date with its actual next observation before selecting large moves."""
    threshold = 0.5 if factor == FX else 3.0
    pairs = daily[[factor, equity]].copy()
    pairs["Next"] = daily[equity].shift(-1)
    pairs = pairs.dropna()
    groups = {
        "All dates": pairs,
        "Through 2020": pairs.loc[:"2020-12-31"],
        "From 2021": pairs.loc["2021-01-01":],
    }
    result = []
    for period, frame in groups.items():
        hit = frame[factor] >= threshold
        sub = frame.loc[hit]
        result.append([period, len(sub), sub[equity].mean(), sub.Next.mean(),
                       frame.loc[~hit, "Next"].mean(), (sub.Next < 0).mean() * 100,
                       (frame.loc[~hit, "Next"] < 0).mean() * 100])
    return pd.DataFrame(result, columns=["Period", "Events", "Same %", "Next %",
                                         "Other next %", "Next down %", "Other down %"])


def read_prices():
    return pd.read_csv(PROCESSED / "compiled.csv", index_col="Date", parse_dates=["Date"])


def loss_test(daily, factor=FX, equity=N50, threshold=None):
    """The outcome is a fall of at least 1% over the following matched interval."""
    cutoff = (0.5 if factor == FX else 3.0) if threshold is None else threshold
    pair = pd.DataFrame({"move": daily[factor], "next": daily[equity].shift(-1)}).dropna()
    pair["shock"] = pair.move >= cutoff
    pair["loss"] = pair["next"] <= -1
    return pair


def loss_rates(pair):
    a = pair.loc[pair.shock, "loss"]
    b = pair.loc[~pair.shock, "loss"]
    return {"Signals": len(a), "Losses": int(a.sum()), "Risk %": 100 * a.mean(),
            "Other": len(b), "Other losses": int(b.sum()), "Other %": 100 * b.mean(),
            "Gap pp": 100 * (a.mean() - b.mean())}


def checks(daily, single):
    pair = loss_test(daily)
    vol = daily[N50].rolling(20).std().shift(1).reindex(pair.index)
    clean = single & single.shift(-1, fill_value=False)
    cases = {
        "All dates": pair,
        "Through 2020": pair.loc[:"2020-12-31"],
        "From 2021": pair.loc["2021-01-01":],
        "Exclude 2020": pair.loc[(pair.index.year != 2020) & (daily.index[1:].year != 2020)],
        "Single sessions only": pair.loc[clean.reindex(pair.index)],
        "Higher volatility": pair.loc[vol > vol.median()],
        "Lower volatility": pair.loc[vol <= vol.median()],
        "USD/INR +0.4%": loss_test(daily, threshold=0.4),
        "USD/INR +0.6%": loss_test(daily, threshold=0.6),
        "Nifty 500": loss_test(daily, equity=N500),
        "Brent USD +3%": loss_test(daily, USD),
        "Brent INR +3%": loss_test(daily, INR),
    }
    return pd.DataFrame([{"Test": name, **loss_rates(frame)} for name, frame in cases.items()])


def block_interval(pair, block=20, reps=3000):
    """Resample contiguous blocks of event/outcome pairs to preserve local clustering."""
    rng = np.random.default_rng(2026)
    shock, loss = pair.shock.to_numpy(), pair.loss.to_numpy()
    n = len(pair)
    gaps = []
    for _ in range(reps):
        starts = rng.integers(0, n - block + 1, size=(n + block - 1) // block)
        idx = (starts[:, None] + np.arange(block)).ravel()[:n]
        a, y = shock[idx], loss[idx]
        if a.any() and not a.all():
            gaps.append(100 * (y[a].mean() - y[~a].mean()))
    return np.percentile(gaps, [2.5, 97.5]).tolist()


def key_facts(daily):
    """Headline numbers use the entire saved sample, independent of drill-downs."""
    obs = shocks(daily).iloc[0]
    curve = lag_curve(daily, FX, N50)
    return dict(n=int(obs["Events"]), same=obs["Same %"], after=obs["Next %"],
                other=obs["Other next %"], down=obs["Next down %"], base=obs["Other down %"],
                r0=curve[0], r1=curve[1], peak=curve.loc[1:].abs().max())
