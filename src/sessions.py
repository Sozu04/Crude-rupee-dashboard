"""Keep missing observed Nifty sessions on the time axis for strict analysis."""
import numpy as np
import pandas as pd

from .paths import INTERIM

MATCHED = "Matched dates"
STRICT = "Consecutive sessions"


def session_returns(prices, calendar=None):
    if calendar is None:
        calendar = pd.read_csv(INTERIM / "nifty50_calendar.csv", parse_dates=["Date"],
                               index_col="Date").index
    if not calendar.is_unique or not calendar.is_monotonic_increasing or not prices.index.isin(calendar).all():
        raise ValueError("The observed Nifty calendar must contain each shared date once in time order.")
    full = prices.reindex(calendar[(calendar >= prices.index[0]) & (calendar <= prices.index[-1])])
    return full.pct_change(fill_method=None).iloc[1:] * 100


def window_series(frame, factor, equity, size):
    return frame[factor].rolling(size, min_periods=size).corr(frame[equity]).replace(
        [np.inf, -np.inf], np.nan)


def extremes(frame, factor, equity, size=60):
    """Identify the single observation with the largest leave-one-out impact at each extreme."""
    series = window_series(frame, factor, equity, size).dropna()
    if series.empty:
        return pd.DataFrame()
    rows = []
    for label, end in [("Low", series.idxmin()), ("High", series.idxmax())]:
        block = frame.loc[:end, [factor, equity]].tail(size)
        x, y = (block - block.mean()).to_numpy().T
        # Subtract each observation's centred contribution, adjusting for the new mean.
        scale = size / (size - 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            without = (x @ y - scale*x*y) / np.sqrt((x @ x - scale*x*x) * (y @ y - scale*y*y))
        effects = abs(without - series[end])
        if not np.isfinite(effects).any():
            continue
        i = np.argmax(np.where(np.isfinite(effects), effects, -1))
        rows.append(dict(extreme=label, start=block.index[0], end=end, r=series[end],
                         influential_date=block.index[i], driver_pct=block.iloc[i, 0],
                         equity_pct=block.iloc[i, 1], r_without=without[i]))
    return pd.DataFrame(rows)


def event_windows(frame, events, factor, equity, size=20):
    """Compare equal, non-overlapping samples strictly before and after the calendar date."""
    rows = []
    for item in events.itertuples():
        date = pd.Timestamp(item.date)
        before, after = frame.loc[frame.index < date].tail(size), frame.loc[frame.index > date].head(size)
        row = dict(date=date, label=item.label, before_n=len(before), after_n=len(after))
        for key, sample in [("before", before), ("after", after)]:
            row[key] = sample[factor].corr(sample[equity]) if len(sample) == size else np.nan
        rows.append(dict(**row, change=row["after"] - row["before"]))
    return pd.DataFrame(rows)
