"""Run python -m src.build to rebuild the study offline from data/raw/."""
import json
import csv
import re
from html import unescape
from datetime import datetime, timedelta
import pandas as pd

from .nse import read_indices
from .paths import RAW, INTERIM, PROCESSED, QUALITY, ANALYSIS
from .inference import correlation_table, lag_table, regression_tables
from .reference_study import build_reference
from .regime_checks import build_regimes
from .sessions import MATCHED, STRICT, event_windows, extremes, session_returns, window_series
from .analysis import (USD, INR, FX, N50, N500, FREQS, returns, key_facts, rolling,
                       lag_curve, FACTORS, EQUITIES, shocks, sensitivity, regime_table,
                       latest_windows, loss_test, checks, block_interval)

START = "2016-04-01"
SOURCE_FILES = {USD: "brent_usd.csv", FX: "usd_inr.csv", N50: "nifty50.csv", N500: "nifty500.csv"}


def rows(filename):
    page = (RAW / filename).read_text(encoding="utf-8", errors="replace")
    for block in re.findall(r"<tr\b[^>]*>(.*?)</tr>", page, re.I | re.S):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", block, re.I | re.S)
        if cells:
            yield [unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in cells]


def brent():
    dates, values = [], []
    with (RAW / "brent.csv").open(encoding="utf-8") as source:
        weeks = list(csv.reader(source))[1:]
    for row in weeks:
        first = re.search(r"(\d{4})\s+([A-Za-z]{3})-\s*(\d+)\s+to", row[0])
        if not first or len(row) < 6:
            continue
        monday = datetime.strptime("-".join(first.groups()), "%Y-%b-%d")
        if monday.weekday() != 0:
            raise ValueError(f"Unexpected EIA week start {monday}")
        for offset, value in enumerate(row[1:6]):
            dates.append(monday + timedelta(days=offset))
            values.append(float(value) if value not in ("", "-", "--", "NA") else None)
    return pd.Series(values, index=pd.to_datetime(dates), name=USD)


def exchange():
    dates, values = [], []
    for row in rows("fx.html"):
        if len(row) >= 2 and re.fullmatch(r"\d{1,2}-[A-Za-z]{3}-\d{2}", row[0]):
            dates.append(datetime.strptime(row[0], "%d-%b-%y"))
            values.append(float(row[1]) if row[1] not in ("ND", "") else None)
    return pd.Series(values, index=pd.to_datetime(dates), name=FX)


def compile_prices():
    for folder in (INTERIM, PROCESSED, QUALITY, ANALYSIS):
        folder.mkdir(parents=True, exist_ok=True)
    meta = json.loads((RAW / "sources.json").read_text(encoding="utf-8"))
    timestamp = pd.Timestamp(meta["retrieved_ist"])
    # Ignore today's still-changing Indian index close if refreshed before 16:00 IST.
    end = timestamp.tz_localize(None).normalize() - pd.Timedelta(days=int(timestamp.hour < 16))
    equities, daily_audit = read_indices()
    sessions = daily_audit.drop_duplicates("Date")[["Date", "file", "url", "sha256"]].reset_index(drop=True)
    listed = pd.read_csv(RAW / "nse_sessions.csv", parse_dates=["Date"])
    pd.testing.assert_frame_equal(listed, sessions, check_dtype=False)
    daily_audit.to_csv(QUALITY / "nse_close_checks.csv", index=False)
    if daily_audit.status.eq("Review").any():
        raise ValueError("NSE previous-close mismatch. Check nse_close_checks.csv for missing sessions.")
    series = [brent(), exchange(), equities[N50], equities[N500]]
    report, cleaned, blanks = [], [], []
    for s in series:
        s = s.sort_index().loc[START:end]
        if s.index.has_duplicates or s.index.hasnans:
            raise ValueError(f"Check date format and duplicates for {s.name}")
        if not s.dropna().between(0.001, 1_000_000).all():
            raise ValueError(f"Bad units or non-positive values for {s.name}")
        valid = s.dropna()
        blanks.extend((day, s.name) for day in s.index[s.isna()])
        report.append(dict(series=s.name, first=str(valid.index.min().date()),
                           last=str(valid.index.max().date()), valid=len(valid),
                           blanks=int(s.isna().sum()), duplicates=0,
                           minimum=valid.min(), maximum=valid.max()))
        cleaned.append(valid)
    union = pd.concat(cleaned, axis=1, sort=True).sort_index().rename_axis("Date")
    p = union.dropna().copy()
    if p.empty or p.index[0] > pd.Timestamp("2016-04-15") or p.index[-1] < p.index[0] + pd.DateOffset(years=10):
        raise ValueError("The matched series must cover at least ten years beginning April 2016.")
    if (p.index.to_series().diff().dt.days > 15).any():
        raise ValueError("Investigate the large gap in coverage before using this dataset.")
    for s in cleaned:
        s.to_csv(INTERIM / SOURCE_FILES[s.name], index_label="Date")
    union.to_csv(INTERIM / "aligned_prices.csv")
    p.to_csv(INTERIM / "matched_prices.csv")
    p[INR] = (p[USD] * p[FX]).round(6)
    p.to_csv(PROCESSED / "compiled.csv")

    pd.DataFrame(blanks, columns=["Date", "series"]).to_csv(QUALITY / "source_blanks.csv", index=False)
    annual = union.notna()
    annual["matched"] = annual.all(axis=1)
    annual.groupby(union.index.year).sum().to_csv(QUALITY / "annual_coverage.csv", index_label="Year")
    p.agg(["count", "min", "max"]).T.assign(
        missing=p.isna().sum(), nonpositive=p.le(0).sum()
    ).to_csv(QUALITY / "price_validation.csv", index_label="series")
    omitted = union[union.isna().any(axis=1)].copy()
    omitted["Missing"] = omitted.apply(lambda row: ", ".join(row.index[row.isna()]), axis=1)
    omitted.to_csv(QUALITY / "excluded_dates.csv")
    omitted.groupby("Missing").size().to_csv(QUALITY / "missing_patterns.csv", header=["dates"])
    quality = pd.DataFrame(report)
    quality["not_matched"] = quality.valid - len(p)
    quality.to_csv(QUALITY / "coverage.csv", index=False)
    print(quality.to_string(index=False))
    d = returns(p)
    unusual = d.abs().gt(4 * d.std())
    flagged = d.loc[unusual.any(axis=1)].copy()
    flagged["Flagged"] = unusual.loc[flagged.index].apply(lambda r: ", ".join(r.index[r]), axis=1)
    flagged.to_csv(QUALITY / "outliers.csv", float_format="%.8f")
    pd.DataFrame({"threshold_pct": 4 * d.std(), "flagged_dates": unusual.sum()}).to_csv(
        QUALITY / "outlier_summary.csv", index_label="series", float_format="%.8f")
    # Gaps are measured against available Nifty 50 observations, including special sessions.
    sessions = union[N50].dropna().index
    session = pd.Series(range(1, len(sessions) + 1), index=sessions, name="Session")
    calendar = session.to_frame().assign(matched=sessions.isin(p.index))
    calendar.to_csv(INTERIM / "nifty50_calendar.csv")
    omitted.loc[omitted[N50].notna(), ["Missing"]].to_csv(QUALITY / "unmatched_sessions.csv")
    gaps = session.loc[p.index].diff().dropna().rename("Nifty 50 intervals").rename_axis("Date")
    gaps[gaps > 1].to_csv(QUALITY / "multi_session.csv")
    intervals = gaps.astype(int).to_frame()
    intervals["calendar_days"] = p.index.to_series().diff().dt.days.dropna().astype(int)
    intervals.to_csv(QUALITY / "intervals.csv")
    gaps.astype(int).value_counts().sort_index().to_csv(QUALITY / "gap_distribution.csv", header=["count"])
    strict = d.loc[gaps == 1]
    pairs = loss_test(d)
    tests = checks(d, gaps == 1)
    tests.to_csv(ANALYSIS / "risk_checks.csv", index=False, float_format="%.6f")
    pairs.assign(next_date=d.index[1:]).to_csv(ANALYSIS / "risk_pairs.csv", float_format="%.10f")
    summary = dict(refresh=meta["retrieved_ist"], matched=len(p), excluded=len(omitted),
                   gap_interval=block_interval(pairs),
                   flags=len(flagged), multi_session=int((gaps > 1).sum()),
                   single_r=strict[FX].corr(strict[N50]),
                   ex2020_r=d.loc[d.index.year != 2020, FX].corr(d.loc[d.index.year != 2020, N50]))
    (QUALITY / "quality.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(summary)
    return p


def build_checks(prices, daily):
    def save(frame, name):
        frame.to_csv(ANALYSIS / f"{name}.csv", index=False, float_format="%.12g")

    save(pd.concat([correlation_table(returns(prices, freq)).assign(frequency=freq)
                    for freq in FREQS]), "correlation_statistics")
    coefficients, residuals = regression_tables(daily)
    save(coefficients, "regression_results")
    save(residuals, "regression_diagnostics")
    events = pd.read_csv(ANALYSIS / "events.csv")
    pairs = [(f, e) for f in FACTORS for e in EQUITIES]
    strict = session_returns(prices)
    strict.to_csv(ANALYSIS / "session_returns.csv", float_format="%.10f")
    pd.DataFrame({f"{f} to {e} ({w})": window_series(strict, f, e, w)
                  for w in (60, 180) for f, e in pairs}).to_csv(
        ANALYSIS / "rolling_sessions.csv", float_format="%.8f")
    save(pd.concat([lag_table(frame, f, e).assign(driver=f, equity=e, calendar=mode)
                    for mode, frame in [(MATCHED, daily), (STRICT, strict)] for f, e in pairs]),
         "lag_statistics")
    save(pd.concat([extremes(daily, f, e, size).assign(driver=f, equity=e, window=size)
                    for size in (60, 180) for f, e in pairs]), "rolling_anomalies")
    save(pd.concat([event_windows(daily, events, f, e).assign(driver=f, equity=e)
                    for f, e in pairs]), "event_windows")


def build():
    prices = compile_prices()
    validation = []
    for freq in FREQS:
        r = returns(prices, freq)
        r.to_csv(PROCESSED / f"{freq.lower()}_returns.csv", float_format="%.10f")
        r.corr().to_csv(ANALYSIS / f"{freq.lower()}_correlations.csv", float_format="%.8f")
        validation.append(dict(frequency=freq, rows=len(r), first=r.index.min(), last=r.index.max(),
                               duplicates=r.index.duplicated().sum(), missing=r.isna().sum().sum()))
        print(freq, len(r))
        print(r.corr().round(3))
    pd.DataFrame(validation).to_csv(QUALITY / "return_validation.csv", index=False)
    d = returns(prices)
    build_reference(prices)
    build_regimes(d)
    build_checks(prices, d)
    curves = {f"{f} to {e}": lag_curve(d, f, e) for f in FACTORS for e in EQUITIES}
    pd.DataFrame(curves).to_csv(ANALYSIS / "lead_lag.csv", float_format="%.8f")
    sensitivity(d).to_csv(ANALYSIS / "daily_betas.csv", index=False, float_format="%.8f")
    latest_windows(d).to_csv(ANALYSIS / "rolling_summary.csv", index=False, float_format="%.8f")
    windows = {f"{f} to {e} ({w})": rolling(d, f, e, w)
               for w in (60, 180) for f in FACTORS for e in EQUITIES}
    pd.DataFrame(windows).to_csv(ANALYSIS / "rolling_correlations.csv", float_format="%.8f")
    for crude, unit in [(USD, "usd"), (INR, "inr")]:
        regime_table(d, crude).to_csv(ANALYSIS / f"regimes_{unit}.csv", index=False, float_format="%.8f")
    event_frames = [shocks(d, f, e).assign(Driver=f, Equity=e) for f in FACTORS for e in EQUITIES]
    pd.concat(event_frames).to_csv(ANALYSIS / "shocks.csv", index=False, float_format="%.8f")
    print(key_facts(d))
    print(shocks(d))


if __name__ == "__main__":
    build()
