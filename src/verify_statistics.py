"""Cross-check exported statistics from prices, an observed session calendar and explicit formulas."""
from math import atanh, sqrt, tanh
from statistics import NormalDist

import numpy as np
import pandas as pd
from scipy.stats import t

from .analysis import N50, FX, FREQS, read_prices, returns
from .inference import pearson_stats, regression_tables
from .paths import ANALYSIS, INTERIM
from .sessions import MATCHED, STRICT, session_returns, window_series


def read(name):
    return pd.read_csv(ANALYSIS / f"{name}.csv")


def close(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-7, atol=1e-9)


def verify_sessions(prices, daily):
    dates = pd.date_range("2020-01-01", periods=9)
    toy = pd.DataFrame({FX: [10, 11, 15, 17, 13, 20, 25, 19, 27],
                        N50: [20, 13, 10, 25, 20, 12, 22, 23, 24]}, index=dates)
    strict = session_returns(toy.drop(dates[3]), dates)
    assert strict.dropna().index.tolist() == list(dates[[1, 2, 5, 6, 7, 8]])
    assert window_series(strict, FX, N50, 3).dropna().index.tolist() == list(dates[7:])
    assert (strict[FX].notna() & strict[N50].shift(-1).notna()).sum() == 4
    assert np.isnan(pearson_stats(toy[FX]*0, toy[N50])["r"])
    assert regression_tables(daily.head(29))[0].empty

    cal = pd.read_csv(INTERIM / "nifty50_calendar.csv", index_col="Date", parse_dates=["Date"])
    ids = cal.Session.reindex(prices.index)
    one = daily.loc[ids.diff().iloc[1:] == 1].copy()
    one.index = ids.loc[one.index].to_numpy()
    sessions = cal.loc[prices.index[0]:prices.index[-1]].iloc[1:]
    exported = read("session_returns").set_index("Date")
    assert list(exported.index) == list(sessions.index.strftime("%Y-%m-%d"))
    close(exported.to_numpy(), one.reindex(sessions.Session).to_numpy())
    rows = read("lag_statistics")
    assert len(rows) == 2 * 6 * 41
    for row in rows.itertuples():
        sample = one if row.calendar == STRICT else daily.reset_index(drop=True)
        assert row.calendar in (STRICT, MATCHED)
        # Join on the desired session ID, independent of the dashboard shift.
        x = sample[row.driver]
        y = sample[row.equity].copy()
        y.index = y.index - row.lag
        keys = x.index.intersection(y.index)
        assert len(keys) == row.n
        close(np.corrcoef(x.loc[keys], y.loc[keys])[0, 1], row.r)
    windows = read("rolling_sessions").set_index("Date")
    assert windows.index.equals(exported.index)
    for size in [60, 180]:
        column = windows[f"{FX} to {N50} ({size})"]
        expected = [i for i in sessions.Session if all(k in one.index for k in range(i-size+1, i+1))]
        assert list(sessions.Session[column.notna().to_numpy()]) == expected
        for i, result in zip(expected, column.dropna()):
            close(round(one.loc[i-size+1:i, FX].corr(one.loc[i-size+1:i, N50]), 8), result)
        print(size, "session windows verified", len(expected))
    print("Verified missing and multi-session intervals and all 492 lag estimates and counts.")


def verify_correlations(prices):
    frames = {freq: returns(prices, freq) for freq in FREQS}
    rows = read("correlation_statistics")
    assert len(rows) == 40
    for row in rows.itertuples():
        sample = frames[row.frequency]
        assert len(sample) == row.n
        r = sample[row.first].corr(sample[row.second])
        z = NormalDist().inv_cdf(.975) / sqrt(row.n - 3)
        p = 2 * t.sf(abs(r) * sqrt((row.n-2)/(1-r*r)), row.n-2)
        close([r, tanh(atanh(r)-z), tanh(atanh(r)+z)], [row.r, row.low, row.high])
        np.testing.assert_allclose(row.p, p, atol=1e-300, rtol=1e-7)
    print("Verified 40 Pearson estimates, two-sided p-values and Fisher intervals.")


def verify_models(daily):
    estimates, diagnostics = read("regression_results"), read("regression_diagnostics")
    assert len(diagnostics) == 8 and len(estimates) == 54
    for row in diagnostics.itertuples():
        drivers = row.model.split(" + ")
        x = np.column_stack([np.ones(len(daily)), daily[drivers]])
        n, k = x.shape
        y = daily[row.equity].to_numpy()
        inv = np.linalg.inv(x.T @ x)
        beta = inv @ x.T @ y
        u = y - x @ beta
        close(row.R2, 1 - (u @ u) / ((y-y.mean()) @ (y-y.mean())))
        close(row.DW, np.diff(u) @ np.diff(u) / (u @ u))
        close(row.JB, n/6 * (row.skew**2 + (row.kurtosis-3)**2/4))
        sq = u**2
        close(row.BP, n * (1 - np.var(sq - x @ (inv @ x.T @ sq)) / np.var(sq)))
        close(row.LB10, n*(n+2) * sum((u[i:] @ u[:-i] / (u @ u))**2 / (n-i) for i in range(1, 11)))
        leverage = ((x @ inv) * x).sum(axis=1)
        scores = x * u[:, None]
        hc = scores / (1-leverage[:, None])
        hac = scores.T @ scores
        for lag in range(1, 6):
            cross = scores[lag:].T @ scores[:-lag]
            hac += (1-lag/6) * (cross + cross.T)
        covariances = {"HC3": inv @ hc.T @ hc @ inv, "HAC(5)": inv @ hac @ inv * n/(n-k),
                       "OLS": inv * (u @ u)/(n-k)}
        model = estimates[(estimates.model == row.model) & (estimates.equity == row.equity)]
        for method, covariance in covariances.items():
            result = model[model.method == method].set_index("term").loc[["Intercept", *drivers]]
            se = np.sqrt(covariance.diagonal())
            close(result.estimate, beta)
            close(result.se, se)
            close(result.low, beta - t.ppf(.975, n-k) * se)
            close(result.high, beta + t.ppf(.975, n-k) * se)
            np.testing.assert_allclose(result.p, 2*t.sf(abs(beta/se), n-k), atol=1e-300, rtol=1e-7)
    print("Verified eight models, four residual diagnostics and 54 coefficient rows including HC3 and HAC(5).")


def verify_history(daily):
    events = read("events")
    assert len(events) == 24 and events.date.is_unique and events.date.is_monotonic_increasing
    assert events.source.str.startswith("https://").all() and (events.published >= events.date).all()
    results = read("event_windows")
    assert len(results) == len(events)*6 and set(results.date) == set(events.date)
    for row in results.itertuples():
        start, end = daily.index.searchsorted(row.date), daily.index.searchsorted(row.date, side="right")
        pre, post = daily.iloc[start-20:start], daily.iloc[end:end+20]
        assert len(pre) == row.before_n == len(post) == row.after_n == 20
        a = pre[row.driver].corr(pre[row.equity])
        b = post[row.driver].corr(post[row.equity])
        close([row.before, row.after, row.change], [a, b, b-a])
    anomalies = read("rolling_anomalies")
    assert len(anomalies) == 24
    for row in anomalies.itertuples():
        block = daily.loc[row.start:row.end, [row.driver, row.equity]]
        assert len(block) == row.window
        close(block.corr().iloc[0, 1], row.r)
        trials = {str(day.date()): block.drop(day).corr().iloc[0, 1] for day in block.index}
        assert max(trials, key=lambda d: abs(trials[d]-row.r)) == row.influential_date
        close(row.r_without, trials[row.influential_date])
    print("Verified 24 event records, 144 before/after comparisons and all 24 extreme windows.")


if __name__ == "__main__":
    prices = read_prices()
    daily = returns(prices)
    verify_sessions(prices, daily)
    verify_correlations(prices)
    verify_models(daily)
    verify_history(daily)
