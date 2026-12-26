"""Audit official closes and isolate the effect of changing the currency source."""
import json
from hashlib import sha256

import numpy as np
import pandas as pd

from .analysis import EQUITIES, FACTORS, FX, INR, N50, N500, USD
from .collect_references import BASE, RBI_URL, FBIL_URL, ARCHIVE_URL
from .paths import RAW, INTERIM, PROCESSED, ANALYSIS, QUALITY
from .inference import lag_table
from .regime_checks import classify, compare
from .sessions import session_returns, window_series

FEEDS = ["Federal Reserve", "RBI / FBIL"]


def source_inventory():
    info = json.loads((RAW / "sources.json").read_text(encoding="utf8"))
    links = dict(info["urls"])
    links.update({"references/rbi_archive.csv": RBI_URL, "references/fbil_usd.csv": FBIL_URL,
                  "references/zenodo_22228722.csv": ARCHIVE_URL})
    inventory = []
    for name, url in sorted(links.items()):
        body = (RAW / name).read_bytes()
        day = info["commodity_fx_ist"][:10] if name in ("brent.csv", "fx.html") else (
            info["references_ist"] if name.startswith("references/") else info["nse_ist"][:10])
        inventory.append(dict(file=name, url=url, collected_ist=day, bytes=len(body),
                              sha256=sha256(body).hexdigest()))
    return pd.DataFrame(inventory)


def check_sources():
    manifest = pd.read_csv(RAW / "reference_manifest.csv")
    actual = source_inventory()
    if not actual.equals(manifest):
        raise ValueError("Raw input mismatch. Check reference_manifest.csv and saved file hashes.")
    actual.to_csv(QUALITY / "source_integrity.csv", index=False)


def reference_rates(start, end):
    rbi = pd.read_csv(BASE / "rbi_archive.csv", skiprows=4, index_col="Date")["USD (INR / 1 USD)"]
    rbi.index = pd.to_datetime(rbi.index, format="%d/%m/%Y")
    fbil = pd.read_csv(BASE / "fbil_usd.csv", index_col=0, parse_dates=[0])["INR / 1 USD"]
    archive = pd.read_csv(BASE / "zenodo_22228722.csv", index_col=0, parse_dates=[0])["USD"]
    for series in (rbi, fbil, archive):
        if not series.index.is_unique or series.index.hasnans or not series.dropna().between(1, 500).all():
            raise ValueError("Invalid INR per USD reference data.")
    rates = pd.concat([rbi, fbil, archive], axis=1, keys=["RBI", "FBIL", "Archive"]).sort_index().loc[start:end]
    if rates[["RBI", "FBIL"]].dropna().empty or (rates.RBI-rates.FBIL).abs().gt(.00005).any():
        raise ValueError("Check discrepancies between the two official rate tables before combining them.")
    rates[FX] = rates.RBI.combine_first(rates.FBIL)
    rates["source"] = np.select([rates.RBI.notna(), rates.FBIL.notna()], ["RBI", "FBIL"], default="")
    rates["archive_difference"] = (rates[FX]-rates.Archive).round(4)
    rates.index.name = "Date"
    rates.to_csv(QUALITY / "fx_reconciliation.csv")
    rates.loc[rates.archive_difference.abs().gt(.00005)].to_csv(QUALITY / "fx_discrepancies.csv")
    return rates


def india_panel(prices, rates):
    inputs = pd.read_csv(INTERIM / "aligned_prices.csv", index_col=0, parse_dates=[0]).loc[
        prices.index[0]:prices.index[-1]]
    # Both currency panels use the exact same official close series.
    panel = inputs.dropna(subset=EQUITIES)[[USD, FX, *EQUITIES]].rename(columns={FX: "Fed"})
    calendar = panel.index
    for name in EQUITIES:
        panel[name + " source"] = "NSE"
    panel[FX] = rates[FX]
    panel["FX source"] = rates.source
    panel[INR] = (panel[USD]*panel[FX]).round(6)
    panel["India complete"] = panel[FACTORS+EQUITIES].notna().all(axis=1)
    panel["Original date"] = calendar.isin(prices.index)
    panel.index.name = "Date"
    panel.to_csv(INTERIM / "india_calendar.csv")
    panel.loc[panel["India complete"], FACTORS+EQUITIES].to_csv(PROCESSED / "india_reference.csv")
    # A missing shared close invalidates the return ending there and the following return.
    values = panel[FACTORS+EQUITIES].where(panel["India complete"], axis=0)
    daily = (values.pct_change(fill_method=None)*100).dropna()
    daily.to_csv(PROCESSED / "india_session_returns.csv", float_format="%.10f")
    daily.corr().to_csv(ANALYSIS / "india_daily_matrix.csv", float_format="%.10f")
    return panel


def calendar_results(prices, panel):
    indian = panel.loc[panel["India complete"], FACTORS+EQUITIES]
    daily = indian.pct_change(fill_method=None).dropna()*100
    labels = classify(daily)
    labels.to_csv(ANALYSIS / "india_regime_history.csv", float_format="%.10f")
    compare(daily, labels).to_csv(ANALYSIS / "india_regime_tests.csv", index=False, float_format="%.12g")
    summaries, lags = [], []
    for name, data in zip(FEEDS, [prices, indian]):
        strict = session_returns(data, panel.index)
        for factor in FACTORS:
            for equity in EQUITIES:
                lags.append(lag_table(strict, factor, equity).assign(source=name, driver=factor, equity=equity))
                for size in (60, 180):
                    series = window_series(strict, factor, equity, size).dropna()
                    summaries.append(dict(source=name, driver=factor, equity=equity, window=size,
                                          single_returns=len(strict.dropna()), windows=len(series),
                                          low=series.min(), high=series.max()))
    pd.DataFrame(summaries).to_csv(ANALYSIS / "calendar_windows.csv", index=False, float_format="%.10f")
    pd.concat(lags).to_csv(ANALYSIS / "calendar_lags.csv", index=False, float_format="%.12g")


def paired_sample(panel, delay=0):
    # Keep the exact same start, trigger and outcome dates for both FX sources.
    joint = panel["Original date"] & panel["India complete"]
    levels = panel[["Fed", FX, *EQUITIES]].where(joint, axis=0)
    changes = levels.pct_change(fill_method=None)*100
    pairs = changes[["Fed", FX]].copy()
    pairs.columns = FEEDS
    dates = panel.index.to_series()
    pairs["start"] = dates.shift(1)
    pairs["next"] = dates.shift(-1-delay)
    for equity in EQUITIES:
        pairs[equity] = changes[equity].shift(-1-delay)
    pairs = pairs.dropna()
    for feed in FEEDS:
        pairs[feed + " alert"] = pairs[feed].ge(.5)
    return pairs


def source_comparison(pairs, draws=3000, length=20):
    n = len(pairs)
    if n < 2*length:
        raise ValueError("The common sample is too short for the currency comparison.")
    rng = np.random.default_rng(2026)
    # Use identical moving-block draws across sources and indices.
    starts = rng.integers(0, n-length+1, size=(draws, (n+length-1)//length))
    stops = starts+length
    stops[:, -1] -= starts.shape[1]*length-n

    def totals(flag):
        c = np.r_[0, np.cumsum(flag)]
        return (c[stops]-c[starts]).sum(axis=1)

    rows, diffs = [], []
    for equity in EQUITIES:
        loss = pairs[equity].to_numpy() <= -1
        samples, gaps = [], []
        for feed in FEEDS:
            alert = pairs[feed].to_numpy() >= .5
            hit, other = loss[alert].mean(), loss[~alert].mean()
            count = totals(alert)
            with np.errstate(divide="ignore", invalid="ignore"):
                boot = 100*(totals(loss & alert)/count - totals(loss & ~alert)/(n-count))
            samples.append(boot)
            gaps.append(100*(hit-other))
            low, high = np.nanpercentile(boot, [2.5, 97.5])
            rows.append(dict(equity=equity, source=feed, pairs=n, alerts=alert.sum(), losses=loss[alert].sum(),
                             other=n-alert.sum(), other_losses=loss[~alert].sum(), alert_pct=100*hit,
                             other_pct=100*other, gap_pp=gaps[-1], low_pp=low, high_pp=high))
        low, high = np.nanpercentile(samples[0]-samples[1], [2.5, 97.5])
        diffs.append(dict(equity=equity, pairs=n, shared_alerts=pairs[FEEDS].ge(.5).all(axis=1).sum(),
                          fed_minus_india_pp=gaps[0]-gaps[1], low_pp=low, high_pp=high))
    return pd.DataFrame(rows), pd.DataFrame(diffs)


def build_reference(prices):
    check_sources()
    rates = reference_rates(prices.index[0], prices.index[-1])
    panel = india_panel(prices, rates)
    calendar_results(prices, panel)
    pairs = paired_sample(panel)
    pairs.to_csv(ANALYSIS / "currency_source_pairs.csv", float_format="%.12g")
    results, differences = source_comparison(pairs)
    results.to_csv(ANALYSIS / "currency_source_results.csv", index=False, float_format="%.10f")
    differences.to_csv(ANALYSIS / "currency_source_gaps.csv", index=False, float_format="%.10f")
    # Hold trigger dates fixed while moving the outcome forward by one more observed close.
    later = paired_sample(panel, delay=1)
    common = pairs.index.intersection(later.index)
    timing = []
    for delay, sample in enumerate((pairs, later)):
        test, _ = source_comparison(sample.loc[common])
        timing.append(test.assign(extra_sessions=delay))
    pd.concat(timing).to_csv(ANALYSIS / "currency_timing.csv", index=False, float_format="%.10f")
