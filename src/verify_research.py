"""Independent checks for the reference series, source sensitivity and regime inference."""
import csv
import io
from zipfile import ZipFile
from urllib.parse import urlparse
from statistics import median, stdev
from hashlib import sha256

import numpy as np
import pandas as pd

from .analysis import FACTORS, EQUITIES, FX, N50, USD, INR, read_prices
from .paths import ROOT, RAW, INTERIM, PROCESSED, QUALITY, ANALYSIS
from .regime_checks import classify, LABELS


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=1e-8, rtol=1e-8, equal_nan=True)


def dated(path):
    return pd.read_csv(path, parse_dates=[0], index_col=0)


def check_sources():
    inventory = pd.read_csv(QUALITY / "source_integrity.csv")
    assert inventory.file.is_unique
    for row in inventory.itertuples():
        raw = (RAW / row.file).read_bytes()
        assert row.bytes == len(raw) and row.sha256 == sha256(raw).hexdigest()
        assert row.url.startswith("https://")
    fx = dated(QUALITY / "fx_reconciliation.csv")
    both = fx.dropna(subset=["RBI", "FBIL"])
    close(both.RBI, both.FBIL)
    direct = pd.read_csv(RAW / "references/rbi_archive.csv", skiprows=4)
    official = dict(zip(pd.to_datetime(direct.Date, format="%d/%m/%Y"), direct.iloc[:, 1]))
    supplement = dated(RAW / "references/fbil_usd.csv").iloc[:, 0].to_dict()
    for date, obs in fx.iterrows():
        expected = official.get(date, supplement.get(date, np.nan))
        close(obs[FX], expected)
        if pd.notna(expected):
            assert obs.source == ("RBI" if date in official else "FBIL")
    panel = dated(INTERIM / "india_calendar.csv")
    nse = pd.read_csv(QUALITY / "nse_close_checks.csv", parse_dates=["Date"])
    assert set(nse.status) == {"Agrees", "First close"}
    assert not nse.duplicated(["Date", "series"]).any()
    ledger = dated(RAW / "nse_sessions.csv")
    assert ledger.index.is_unique and ledger.index.is_monotonic_increasing
    prices = []
    with ZipFile(RAW / "nse_reports.zip") as archive:
        assert sorted(archive.namelist()) == sorted(ledger.file)
        for rec in ledger.itertuples():
            raw = archive.read(rec.file)
            assert rec.sha256 == sha256(raw).hexdigest()
            assert urlparse(rec.url).hostname == "archives.nseindia.com"
            rows = csv.reader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
            header = next(rows)
            if rec.file.startswith("Pr"):
                assert rec.file == rec.Index.strftime("Pr%d%m%y.csv")
                assert rec.url.endswith(rec.Index.strftime("/PR%d%m%y.zip"))
                name, value = header.index("SECURITY"), header.index("CLOSE_PRICE")
                rows = (r for r in rows if r and r[0].strip()=="Y")
            else:
                assert rec.file == rec.Index.strftime("ind_close_all_%d%m%Y.csv")
                assert rec.url.endswith("/" + rec.file)
                name, value = header.index("Index Name"), header.index("Closing Index Value")
            pair = {r[name].strip().title(): float(r[value]) for r in rows
                    if len(r)>value and r[name].strip().title() in EQUITIES}
            assert set(pair) == set(EQUITIES)
            prices.append(pair)
    official_levels = pd.DataFrame(prices, index=ledger.index)[EQUITIES]
    saved = nse.pivot(index="Date", columns="series", values="nse_close")[EQUITIES]
    assert saved.index.equals(ledger.index)
    close(saved, official_levels)
    for data in (read_prices(), panel, dated(PROCESSED / "india_reference.csv")):
        close(data[EQUITIES], official_levels.loc[data.index])
    assert panel.index.equals(ledger.loc[panel.index.min():panel.index.max()].index)
    india = dated(PROCESSED / "india_reference.csv")
    expected = panel[FACTORS+EQUITIES].dropna()
    assert india.index.equals(expected.index)
    close(india, expected)
    close(india[FX], fx.loc[india.index, FX])
    close(india[INR], (india[FX]*india[USD]).round(6))
    print("Checked source digests", len(inventory), "RBI/FBIL overlaps", len(both),
          "NSE priced rows", nse.nse_close.count())
    return panel, india


def check_calendars(panel, india, original):
    windows = pd.read_csv(ANALYSIS / "calendar_windows.csv")
    lags = pd.read_csv(ANALYSIS / "calendar_lags.csv")
    for source, prices in [("Federal Reserve", original), ("RBI / FBIL", india)]:
        seq = prices.copy()
        seq.index = panel.index.get_indexer(prices.index)
        assert (seq.index >= 0).all()
        daily = (seq / seq.shift() - 1)*100
        daily = daily.loc[seq.index.to_series().diff() == 1]
        if source == "RBI / FBIL":
            saved = dated(PROCESSED / "india_session_returns.csv")
            assert saved.index.equals(panel.index[daily.index])
            close(saved, daily)
            close(daily.corr(), pd.read_csv(ANALYSIS / "india_daily_matrix.csv", index_col=0))
        for row in windows.loc[windows.source == source].itertuples():
            assert row.single_returns == len(daily)
            ends = daily.index.to_series().diff(row.window-1).eq(row.window-1)
            values = daily[row.driver].rolling(row.window).corr(daily[row.equity])[ends]
            assert len(values) == row.windows
            close([row.low, row.high], [values.min(), values.max()])
        for row in lags.loc[lags.source == source].itertuples():
            x = daily[row.driver]
            y = daily[row.equity].rename(index=lambda i: i - row.lag)
            assert len(x.index.intersection(y.index)) == row.n
            close(x.corr(y), row.r)
    print("Checked official NSE calendar estimates", len(windows), "windows and", len(lags), "lags")


def check_pairs(panel):
    saved = dated(ANALYSIS / "currency_source_pairs.csv")
    controls = pd.read_csv(ANALYSIS / "currency_source_results.csv")
    delays = pd.read_csv(ANALYSIS / "currency_timing.csv")
    gaps = pd.read_csv(ANALYSIS / "currency_source_gaps.csv").set_index("equity")
    allowed = set(read_prices().index) & set(dated(PROCESSED / "india_reference.csv").index)
    days = list(panel.index)
    days3 = [k for k in range(1, len(days)-1) if set(days[k-1:k+2]) <= allowed]
    days4 = [k for k in days3 if k+2 < len(days) and days[k+2] in allowed]
    assert list(saved.index) == [days[k] for k in days3]
    assert list(saved.start) == [str(days[k-1].date()) for k in days3]
    assert list(saved.next) == [str(days[k+1].date()) for k in days3]
    for positions, delay, frame in [(days3, 0, controls), (days4, 0, delays[delays.extra_sessions == 0]),
                                    (days4, 1, delays[delays.extra_sessions == 1])]:
        k = np.array(positions)
        for row in frame.itertuples():
            rates = panel["Fed" if row.source == "Federal Reserve" else FX].to_numpy()
            index = panel[row.equity].to_numpy()
            dx = 100*(rates[k]-rates[k-1])/rates[k-1]
            dy = 100*(index[k+1+delay]-index[k+delay])/index[k+delay]
            signal, loss = dx >= .5, dy <= -1
            assert row.pairs == len(k) and row.alerts == signal.sum() and row.other == (~signal).sum()
            assert row.losses == loss[signal].sum() and row.other_losses == loss[~signal].sum()
            close(row.gap_pp, 100*(loss[signal].mean()-loss[~signal].mean()))
            if positions is days3:
                close(saved[row.source], dx)
                close(saved[row.equity], dy)
    # Explicitly reconstruct each 20-pair bootstrap sample, using the same draw for both rates.
    rng = np.random.default_rng(2026)
    alerts = saved[["Federal Reserve", "RBI / FBIL"]].to_numpy() >= .5
    loss = saved[EQUITIES].to_numpy() <= -1
    bootstrap = []
    for _ in range(3000):
        starts = rng.integers(0, len(saved)-19, (len(saved)+19)//20)
        take = (starts[:, None]+np.arange(20)).ravel()[:len(saved)]
        y = loss[take]
        bootstrap.append([100*(y[mask].mean(axis=0)-y[~mask].mean(axis=0)) for mask in alerts[take].T])
    bounds = np.percentile(bootstrap, [2.5, 97.5], axis=0)
    for row in controls.itertuples():
        i = int(row.source == "RBI / FBIL")
        close([row.low_pp, row.high_pp], bounds[:, i, EQUITIES.index(row.equity)])
    diff = np.array(bootstrap)[:, 0, :] - np.array(bootstrap)[:, 1, :]
    close(gaps.loc[EQUITIES, ["low_pp", "high_pp"]], np.percentile(diff, [2.5, 97.5], axis=0).T)
    assert (gaps.shared_alerts == alerts.all(axis=1).sum()).all()
    print("Verified three-close cases", len(days3), "four-close cases", len(days4), "and paired intervals")


def check_regimes(prices, prefix):
    history = dated(ANALYSIS / f"{prefix}regime_history.csv")
    tests = pd.read_csv(ANALYSIS / f"{prefix}regime_tests.csv")
    daily = prices.pct_change(fill_method=None).dropna()*100
    assert history.index.equals(daily.index) and len(tests) == 24
    for name in FACTORS:
        change = (prices[name].iloc[20:].to_numpy()[:-1]/prices[name].to_numpy()[:-21]-1)*100
        close(history[name+" prior %"].iloc[20:], change)
        assert history[name].iloc[:20].isna().all()
        labels = [LABELS[name][int(v < 0)] if abs(v) > 1e-10 else "" for v in change]
        assert labels == history[name].iloc[20:].fillna("").tolist()
    series = daily[N50].tolist()
    vol = [stdev(series[i-20:i]) for i in range(20,len(series))]
    close(history["Prior volatility"].iloc[20:], vol)
    cuts = [median(vol[:i]) for i in range(20,len(vol))]
    close(history["Prior median"].iloc[40:], cuts)
    assert history.Volatility.isna().sum() == 40
    assert history.Volatility.iloc[40:].tolist() == ["High" if value > cutoff else "Low"
                                                    for value, cutoff in zip(vol[20:], cuts)]
    # An extreme change today or in the future must leave today's label unchanged.
    disturbed = daily.copy()
    disturbed.iloc[150:] = 55
    pd.testing.assert_frame_equal(classify(disturbed).iloc[:151], classify(daily).iloc[:151])
    for row in tests.itertuples():
        for group, n, r in [(row.A, row.n_A, row.r_A), (row.B, row.n_B, row.r_B)]:
            sample = daily[history[row.regime] == group]
            assert len(sample) == n
            close(sample[row.driver].corr(sample[row.equity]), r)
        close(row.r_A-row.r_B, row.change)
    sorted_p = tests.sort_values("block_p")
    close(sorted_p.holm_p, np.minimum(1, np.maximum.accumulate(sorted_p.block_p.to_numpy()*np.arange(24, 0, -1))))
    # Recalculate one full bootstrap without using cumulative sums.
    example = tests[(tests.regime == "Volatility") & (tests.driver == FX) & (tests.equity == N50)].iloc[0]
    xy = daily[[FX,N50]].to_numpy()
    group = history.Volatility.fillna("").to_numpy()
    rng = np.random.default_rng(1826)
    draws = []
    for _ in range(2000):
        start = rng.integers(0, len(xy)-19, (len(xy)+19)//20)
        idx = (start[:, None]+np.arange(20)).ravel()[:len(xy)]
        a, b = [np.corrcoef(xy[idx[group[idx] == tag]].T)[0, 1] for tag in ["High","Low"]]
        draws.append(a-b)
    close([example.low, example.high], np.percentile(draws, [2.5, 97.5]))
    close(example.block_p, (1+np.count_nonzero(abs(np.array(draws)-example.change) >= abs(example.change)))/2001)
    print("Verified pre-return labels, 24 comparisons, Holm adjustment and volatility bootstrap", prefix or "fed")


def check_events():
    events = pd.read_csv(ANALYSIS / "events.csv").set_index("date")
    review = pd.read_csv(ROOT / "docs/event_review.csv").set_index("event_date")
    assert review.index.is_unique and review.index.equals(events.index)
    assert (review.publication_date == events.published).all()
    assert (review.host == events.source.map(lambda u: urlparse(u).hostname)).all()
    assert review[["reported_fact", "review_note"]].notna().all().all()
    print("Verified event dates, publishers and review fields for", len(events), "records")


if __name__ == "__main__":
    panel, india = check_sources()
    check_calendars(panel, india, read_prices())
    check_pairs(panel)
    check_regimes(read_prices(), "")
    check_regimes(india, "india_")
    check_events()
