# Data Dictionary

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Main price history** — 1 April 2016 to 18 December 2026 · 2,501 matched dates  
**Indian reference history** — 4 April 2016 to 18 December 2026 · 2,528 matched dates  
**Methodology** — [Data consolidation](consolidation.md) · [Return construction](returns.md) · [Financial analysis](analysis.md)  
**Related files** — [Dashboard CSV dictionary](data_dictionary.csv) · [AI usage and verification](AI_usage.md)

> **Key conventions**
>
> - **Dates.** Processed files use `YYYY-MM-DD`. The date on a return is the end of its interval. Dates identify published observations across markets with different closing times.
> - **Price levels and returns.** The same five column names appear in both kinds of file. In `compiled.csv`, `Nifty 50` is an index level. In `daily_returns.csv` it is a simple percentage change. A return of `-1` means a 1% decline.
> - **Currency sources.** The main file uses Federal Reserve H.10. The comparison file uses RBI first, then FBIL where RBI has no quote. An increase in `USD/INR` means a weaker rupee.
> - **Equities.** Both files use official NSE Nifty 50 and Nifty 500 closing price indices. They exclude reinvested dividends.
> - **Missing values.** The compiled price files require all four inputs on the same date. Calendar and audit files keep gaps visible. A blank can indicate a missing observation, an unclassified date or an unavailable estimate. No price is forward-filled or interpolated.

**Jump to** [File inventory](#1-file-inventory) · [Prices](#2-compiled-and-matched-prices) · [Returns](#3-return-datasets) · [Sources and calendars](#4-source-files-and-trading-calendars) · [Quality checks](#5-data-quality-and-audit-reports) · [Analysis](#6-statistical-analysis-outputs) · [Limitations](#7-interpretation-and-limitations)

---

## 1. File inventory

Rows exclude headers. Columns include the date or row label, so each 5 × 5 correlation matrix occupies six CSV columns. The last column gives the range of the relevant date field or the scope of a summary table. Each filename opens the corresponding project file.

### Processed datasets · `data/processed/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`compiled.csv`](../data/processed/compiled.csv) | Main prices and rates | 2,501 | 6 | 2016-04-01 to 2026-12-18 |
| [`india_reference.csv`](../data/processed/india_reference.csv) | Prices using the Indian exchange rate | 2,528 | 6 | 2016-04-04 to 2026-12-18 |
| [`daily_returns.csv`](../data/processed/daily_returns.csv) | Successive matched dates | 2,500 | 6 | 2016-04-04 to 2026-12-18 |
| [`weekly_returns.csv`](../data/processed/weekly_returns.csv) | Completed Friday-ending weeks | 559 | 6 | 2016-04-08 to 2026-12-18 |
| [`monthly_returns.csv`](../data/processed/monthly_returns.csv) | Completed calendar months | 127 | 6 | 2016-05-31 to 2026-11-30 |
| [`annual_returns.csv`](../data/processed/annual_returns.csv) | Completed calendar years | 9 | 6 | 2017-12-29 to 2025-12-31 |
| [`india_session_returns.csv`](../data/processed/india_session_returns.csv) | Valid Indian one-session returns | 2,418 | 6 | 2016-04-05 to 2026-12-18 |

### Cleaned inputs and calendars · `data/interim/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`brent_usd.csv`](../data/interim/brent_usd.csv) | Observed EIA Brent prices | 2,724 | 2 | 2016-04-01 to 2026-12-22 |
| [`usd_inr.csv`](../data/interim/usd_inr.csv) | Observed Fed exchange rates | 2,677 | 2 | 2016-04-01 to 2026-12-18 |
| [`nifty50.csv`](../data/interim/nifty50.csv) | Nifty 50 closes | 2,660 | 2 | 2016-04-01 to 2026-12-24 |
| [`nifty500.csv`](../data/interim/nifty500.csv) | Nifty 500 closes | 2,660 | 2 | 2016-04-01 to 2026-12-24 |
| [`aligned_prices.csv`](../data/interim/aligned_prices.csv) | Dates with at least one valid input | 2,803 | 5 | 2016-04-01 to 2026-12-24 |
| [`matched_prices.csv`](../data/interim/matched_prices.csv) | Complete main inputs before conversion | 2,501 | 5 | 2016-04-01 to 2026-12-18 |
| [`nifty50_calendar.csv`](../data/interim/nifty50_calendar.csv) | All observed NSE sessions | 2,660 | 3 | 2016-04-01 to 2026-12-24 |
| [`india_calendar.csv`](../data/interim/india_calendar.csv) | Both rate sources on the study calendar | 2,656 | 12 | 2016-04-01 to 2026-12-18 |

### Source records · `data/raw/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`nse_sessions.csv`](../data/raw/nse_sessions.csv) | Exchange report ledger | 2,660 | 4 | 2016-04-01 to 2026-12-24 |
| [`reference_manifest.csv`](../data/raw/reference_manifest.csv) | Frozen input inventory | 7 | 5 | 2026-12-24 to 2026-12-25 |
| [`references/rbi_archive.csv`](../data/raw/references/rbi_archive.csv) | RBI dollar rates after four introductory rows | 1,685 | 2 | 2016-04-04 to 2026-12-18 |
| [`references/fbil_usd.csv`](../data/raw/references/fbil_usd.csv) | FBIL dollar quotes | 2,029 | 2 | 2018-07-10 to 2026-12-17 |
| [`references/zenodo_22228722.csv`](../data/raw/references/zenodo_22228722.csv) | Secondary currency archive for comparison | 6,656 | 7 | 1998-08-25 to 2026-09-01 |

### Data quality · `reports/data_quality/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`coverage.csv`](../reports/data_quality/coverage.csv) | Source availability before matching | 4 | 9 | Four inputs |
| [`annual_coverage.csv`](../reports/data_quality/annual_coverage.csv) | Valid observations by year | 11 | 6 | 2016–2026 |
| [`source_blanks.csv`](../reports/data_quality/source_blanks.csv) | Explicit blanks in source tables | 195 | 2 | 2016-05-30 to 2026-12-24 |
| [`excluded_dates.csv`](../reports/data_quality/excluded_dates.csv) | Incomplete dates in the four-source union | 302 | 6 | 2016-04-14 to 2026-12-24 |
| [`missing_patterns.csv`](../reports/data_quality/missing_patterns.csv) | Distinct sets of missing inputs | 6 | 2 | 302 dates |
| [`unmatched_sessions.csv`](../reports/data_quality/unmatched_sessions.csv) | NSE dates without complete main inputs | 159 | 2 | 2016-05-30 to 2026-12-24 |
| [`intervals.csv`](../reports/data_quality/intervals.csv) | Calendar days and trading sessions elapsed | 2,500 | 3 | 2016-04-04 to 2026-12-18 |
| [`multi_session.csv`](../reports/data_quality/multi_session.csv) | Matched intervals longer than one session | 147 | 2 | 2016-05-31 to 2026-11-27 |
| [`gap_distribution.csv`](../reports/data_quality/gap_distribution.csv) | Counts by session gap | 4 | 2 | 1–4 sessions |
| [`price_validation.csv`](../reports/data_quality/price_validation.csv) | Checks of complete price columns | 5 | 6 | Five series |
| [`return_validation.csv`](../reports/data_quality/return_validation.csv) | Counts and boundaries by frequency | 4 | 6 | Four frequencies |
| [`outliers.csv`](../reports/data_quality/outliers.csv) | Retained unusual return dates | 37 | 7 | 2016-11-15 to 2026-11-04 |
| [`outlier_summary.csv`](../reports/data_quality/outlier_summary.csv) | Thresholds and counts by series | 5 | 3 | Five series |
| [`source_integrity.csv`](../reports/data_quality/source_integrity.csv) | Build-time inventory | 7 | 5 | 2026-12-24 to 2026-12-25 |
| [`nse_close_checks.csv`](../reports/data_quality/nse_close_checks.csv) | Two closing-level checks per report | 5,320 | 9 | 2016-04-01 to 2026-12-24 |
| [`fx_reconciliation.csv`](../reports/data_quality/fx_reconciliation.csv) | Official and archived currency observations | 2,594 | 7 | 2016-04-04 to 2026-12-18 |
| [`fx_discrepancies.csv`](../reports/data_quality/fx_discrepancies.csv) | Conflicting official and archive values | 9 | 7 | 2019-08-22 to 2021-10-01 |

### Correlations, rolling windows and lags · `reports/analysis/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`daily_correlations.csv`](../reports/analysis/daily_correlations.csv) | Main daily correlation matrix | 5 | 6 | 2,500 returns |
| [`weekly_correlations.csv`](../reports/analysis/weekly_correlations.csv) | Main weekly correlation matrix | 5 | 6 | 559 returns |
| [`monthly_correlations.csv`](../reports/analysis/monthly_correlations.csv) | Main monthly correlation matrix | 5 | 6 | 127 returns |
| [`annual_correlations.csv`](../reports/analysis/annual_correlations.csv) | Main annual correlation matrix | 5 | 6 | 9 returns |
| [`india_daily_matrix.csv`](../reports/analysis/india_daily_matrix.csv) | Indian one-session correlation matrix | 5 | 6 | 2,418 returns |
| [`correlation_statistics.csv`](../reports/analysis/correlation_statistics.csv) | Distinct pairs and uncertainty | 40 | 8 | 10 pairs × 4 frequencies |
| [`daily_betas.csv`](../reports/analysis/daily_betas.csv) | Single-driver slopes | 6 | 5 | 3 drivers × 2 indices |
| [`session_returns.csv`](../reports/analysis/session_returns.csv) | Fed returns with missing sessions preserved | 2,655 | 6 | 2016-04-04 to 2026-12-18 |
| [`rolling_correlations.csv`](../reports/analysis/rolling_correlations.csv) | Matched rolling correlations | 2,441 | 13 | 2016-06-30 to 2026-12-18 |
| [`rolling_sessions.csv`](../reports/analysis/rolling_sessions.csv) | Rolling correlations on the NSE calendar | 2,655 | 13 | 2016-04-04 to 2026-12-18 |
| [`rolling_summary.csv`](../reports/analysis/rolling_summary.csv) | Latest and historical 60-return readings | 6 | 6 | Six pairs |
| [`calendar_windows.csv`](../reports/analysis/calendar_windows.csv) | Consecutive windows by rate source | 24 | 8 | 2 sources × 6 pairs × 2 lengths |
| [`lead_lag.csv`](../reports/analysis/lead_lag.csv) | Matched correlations by lag | 41 | 7 | −20 to +20 |
| [`lag_statistics.csv`](../reports/analysis/lag_statistics.csv) | Fed estimates on two calendars | 492 | 9 | 2 calendars × 6 pairs × 41 lags |
| [`calendar_lags.csv`](../reports/analysis/calendar_lags.csv) | NSE-session estimates by source | 492 | 9 | 2 sources × 6 pairs × 41 lags |

### Market conditions, regressions and historical events · `reports/analysis/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`regime_history.csv`](../reports/analysis/regime_history.csv) | Fed classifications using prior history | 2,500 | 10 | 2016-04-04 to 2026-12-18 |
| [`india_regime_history.csv`](../reports/analysis/india_regime_history.csv) | Indian classifications using prior history | 2,527 | 10 | 2016-04-05 to 2026-12-18 |
| [`regime_tests.csv`](../reports/analysis/regime_tests.csv) | Fed group comparisons | 24 | 16 | 4 conditions × 6 pairs |
| [`india_regime_tests.csv`](../reports/analysis/india_regime_tests.csv) | Indian group comparisons | 24 | 16 | 4 conditions × 6 pairs |
| [`regimes_usd.csv`](../reports/analysis/regimes_usd.csv) | Descriptive groups using dollar oil | 6 | 6 | Six groups |
| [`regimes_inr.csv`](../reports/analysis/regimes_inr.csv) | Descriptive groups using rupee oil | 6 | 6 | Six groups |
| [`regression_results.csv`](../reports/analysis/regression_results.csv) | Coefficients and uncertainty | 54 | 10 | 18 terms × 3 methods |
| [`regression_diagnostics.csv`](../reports/analysis/regression_diagnostics.csv) | Model fit and residual tests | 8 | 14 | Eight models |
| [`events.csv`](../reports/analysis/events.csv) | Historical event register | 24 | 7 | 2016-11-08 to 2026-06-17 |
| [`event_windows.csv`](../reports/analysis/event_windows.csv) | Correlations around event dates | 144 | 9 | 2016-11-08 to 2026-06-17 |
| [`rolling_anomalies.csv`](../reports/analysis/rolling_anomalies.csv) | Most influential observation per extreme | 24 | 11 | 24 extreme windows |

### Downside risk and currency comparisons · `reports/analysis/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`shocks.csv`](../reports/analysis/shocks.csv) | Equity returns around large moves | 18 | 9 | 6 pairs × 3 periods |
| [`risk_pairs.csv`](../reports/analysis/risk_pairs.csv) | Trigger dates and next matched outcomes | 2,499 | 6 | 2016-04-04 to 2026-12-17 |
| [`risk_checks.csv`](../reports/analysis/risk_checks.csv) | Headline test and sensitivity checks | 12 | 8 | 12 scenarios |
| [`currency_source_pairs.csv`](../reports/analysis/currency_source_pairs.csv) | Common trigger dates for both rate sources | 2,071 | 9 | 2016-04-05 to 2026-12-17 |
| [`currency_source_results.csv`](../reports/analysis/currency_source_results.csv) | Loss rates and intervals | 4 | 12 | 2 sources × 2 indices |
| [`currency_source_gaps.csv`](../reports/analysis/currency_source_gaps.csv) | Paired differences between rate sources | 2 | 6 | Two indices |
| [`currency_timing.csv`](../reports/analysis/currency_timing.csv) | Comparison with one extra session | 8 | 13 | 1,897 opportunities per row |

### Event evidence · `docs/`

| File | Role | Rows | Columns | Dates or scope |
|---|---|---:|---:|---|
| [`event_review.csv`](event_review.csv) | Source facts and interpretation cautions | 24 | 5 | 2016-11-08 to 2026-06-17 |

---

## 2. Compiled and matched prices

[`compiled.csv`](../data/processed/compiled.csv) is the main price dataset. [`india_reference.csv`](../data/processed/india_reference.csv) substitutes the Indian rate and recalculates rupee oil. Both use `Date` as a unique key. The table follows the main file's column order and gives its observed ranges.

| Field | Kind and type | Unit | Source or formula | Meaning and observed range |
|---|---|---|---|---|
| `Date` | Key · date | Calendar day | Common date across four inputs | One complete row per observation date, 2016-04-01 to 2026-12-18. |
| `Brent USD` | Observed · decimal | USD per barrel | [EIA Europe Brent spot FOB](https://www.eia.gov/dnav/pet/hist/RBRTED.htm) | Spot price, free on board. Range 9.12–138.21. |
| `USD/INR` | Observed · decimal | INR per USD | [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/hist/dat00_in.htm) | New York noon rupees per dollar. Range 63.38–96.82. |
| `Nifty 50` | Observed · decimal | Index points | [NSE daily reports](https://www.niftyindices.com/reports/daily-reports) | Nifty 50 closing price index. Range 7,546.45–26,328.55. |
| `Nifty 500` | Observed · decimal | Index points | Same dated NSE reports | Nifty 500 closing price index. Range 6,243.00–24,496.90. |
| `Brent INR` | Derived · decimal | INR per barrel | `round(Brent USD × USD/INR, 6)` | Converted cost of a barrel. Range 701.784000–12,848.001600. Excludes freight, taxes and local price differences. |

**Indian reference file.** The columns appear in the order `Date`, `Brent USD`, `Brent INR`, `USD/INR`, `Nifty 50`, `Nifty 500`. In this file, the rate ranges from 63.3482 to 96.8441 and the converted oil price from 699.062592 to 12,848.347125. There are 1,648 RBI quotes and 880 FBIL quotes after matching. The two price files share **2,442 dates** on which both equity closes and Brent USD agree.

**Intermediate price files.** `aligned_prices.csv` contains `Date` and the four original inputs, including incomplete dates. `matched_prices.csv` keeps the 2,501 complete rows. Both omit the derived `Brent INR` field. Join the calendar files in Section 4 by `Date` to recover the session number and the Indian rate source.

**Example from 18 December 2026.** The same USD 90.39 barrel converts to ₹8,343.900900 using the Fed quote of 92.31 and ₹8,348.953701 using the Indian quote of 92.3659.

---

## 3. Return datasets

[`src/analysis.py`](../src/analysis.py) calculates simple percentage returns. For each series, the first price supplies the base. The first return appears on the next eligible date.

```text
Return (%) = 100 × (current level / preceding level − 1)
```

| Field | Type | Unit | Interpretation in a return file |
|---|---|---|---|
| `Date` | Date | Calendar day | Last observed date of the interval. For period returns it can precede the calendar boundary. |
| `Brent USD` | Decimal | % | Change in the dollar spot price. |
| `USD/INR` | Decimal | % | Change in rupees per dollar. A positive value indicates rupee depreciation. |
| `Nifty 50`, `Nifty 500` | Decimal | % | Change in each closing price index. |
| `Brent INR` | Decimal | % | Change in the converted rupee oil price. Convert both levels before calculating the return. |

### 3.1 Daily returns and exchange sessions

| File | Which observations are compared? | Handling of gaps |
|---|---|---|
| `daily_returns.csv` | Successive complete Fed dates | All 2,500 matched intervals are present. Of these, 147 span multiple NSE sessions. |
| `reports/analysis/session_returns.csv` | Adjacent observed NSE closes for the Fed dataset | Of the 2,655 positions, 2,353 contain valid returns. Missing endpoints leave the return blank. |
| `india_session_returns.csv` | Adjacent observed NSE closes for the Indian dataset | Only 2,418 complete returns are stored. Reindex by `india_calendar.csv` before shifting or rolling. |

The Indian dashboard's matched-date view calculates 2,527 returns from 2,528 prices. The saved `india_daily_matrix.csv` uses the 2,418 one-session returns. These two views answer different calendar questions.

### 3.2 Completed periods

| File | Period rule | Base and coverage |
|---|---|---|
| `weekly_returns.csv` | Week ending Friday | Last matched price in each completed week. The first return ends on 2016-04-08. |
| `monthly_returns.csv` | Calendar month | Last matched price in each completed month. April 2016 provides the base. |
| `annual_returns.csv` | Calendar year ending December | The last matched price of 2016 provides the base for nine returns covering 2017–2025. |

The build discards unfinished trailing periods. These files store the actual observation date and five returns. To inspect the underlying price at either endpoint, use `Date` in the corresponding price file.

---

## 4. Source files and trading calendars

### 4.1 Raw market observations

[`sources.json`](../data/raw/sources.json) records the collection times in India and source links. [`src/build.py`](../src/build.py), [`src/nse.py`](../src/nse.py) and [`src/reference_study.py`](../src/reference_study.py) read the saved inputs.

| Source | Fields read | How the values enter the project |
|---|---|---|
| [`brent.csv`](../data/raw/brent.csv) | `Week Of`, `Mon`, `Tue`, `Wed`, `Thu`, `Fri` | The week label gives Monday. Add weekday offsets to obtain individual dates. Blanks, dashes and `NA` indicate missing quotes. |
| [`fx.html`](../data/raw/fx.html) | HTML date and rate cells | Parse `DD-Mon-YY` and the Fed rupees-per-dollar value. Treat `ND` and empty rates as missing. |
| [`nse_reports.zip`](../data/raw/nse_reports.zip) · standard reports | `Index Name`, `Index Date`, `Closing Index Value`, `Points Change` | Select both named indices, check the date against the filename and subtract the points change to obtain the prior close. Covers 2,655 sessions. |
| Same archive · alternate equity price reports | `MKT`, `SECURITY`, `CLOSE_PRICE`, `PREV_CL_PR` | Select index rows where `MKT` equals `Y`. Read the close and previous close directly for the five [alternate dates](consolidation.md). |
| [RBI archive](https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx) · `rbi_archive.csv` | `Date`, `USD (INR / 1 USD)` | Skip the first four rows and parse `DD/MM/YYYY`. RBI takes priority when both official sources publish a quote. |
| [FBIL](https://www.fbil.org.in/) · `fbil_usd.csv` | `processRunDate`, `INR / 1 USD` | Published reference date and rupees per dollar. Keep the original date and use the value when RBI is absent. |
| [Zenodo archive](https://zenodo.org/records/22228722) · `zenodo_22228722.csv` | `date`, `USD` | Secondary comparison only. The build ignores `AED`, `EUR`, `GBP`, `IDR` and `JPY` and never substitutes an archived rate. |

### 4.2 Cleaned series and calendars

The four two-column files in `data/interim/` pair `Date` with one observed level. `brent_usd.csv` stores `Brent USD`, `usd_inr.csv` stores the Fed `USD/INR` rate, and `nifty50.csv` and `nifty500.csv` store the respective closing indices. Each series is sorted by date and contains positive, non-missing observations.

| Calendar | Field | Type and unit | Definition |
|---|---|---|---|
| `nifty50_calendar.csv` | `Date`, `Session` | Date, integer | Number the observed exchange dates from 1 to 2,660, including 11 weekend sessions. |
| Same | `matched` | Boolean | True when all four main inputs are available on that session. |
| `india_calendar.csv` | `Date`, `Brent USD`, `Nifty 50`, `Nifty 500` | Date and original levels | The 2,656 NSE dates through the last common Fed date. Missing oil quotes stay blank. |
| Same | `Fed`, `USD/INR` | INR per USD | The Fed rate and Indian reference rate, respectively. |
| Same | `Brent INR` | INR per barrel | Brent USD multiplied by the Indian rate, rounded to six decimals. |
| Same | `Nifty 50 source`, `Nifty 500 source`, `FX source` | Text | Both equity labels are `NSE`. The Indian rate label is `RBI`, `FBIL` or blank. |
| Same | `India complete`, `Original date` | Boolean | The first marks dates included in `india_reference.csv`. The second marks dates included in `compiled.csv`. |

---

## 5. Data quality and audit reports

The files in [`reports/data_quality/`](../reports/data_quality/) distinguish missing source records, dates lost during matching and returns spanning multiple sessions.

### 5.1 Coverage and validation

| File | Fields | Meaning and units |
|---|---|---|
| `coverage.csv` | `series`, `first`, `last`, `valid`, `blanks`, `duplicates` | Input label, first and last valid dates, valid count, explicit missing entries and repeated dates. Entirely absent dates do not count as blanks. |
| Same | `minimum`, `maximum`, `not_matched` | Extremes in source units and the number of valid observations outside the main four-way match. |
| `annual_coverage.csv` | `Year`, `Brent USD`, `USD/INR`, `Nifty 50`, `Nifty 500`, `matched` | Calendar year and counts of valid observations per input and complete dates. The market columns contain counts here. |
| `source_blanks.csv` | `Date`, `series` | One row per explicit missing entry, including 76 Brent blanks and 119 Fed blanks. |
| `excluded_dates.csv` | `Date`, four input levels, `Missing` | Available prices and the names of absent inputs on each of the 302 incomplete dates. |
| `missing_patterns.csv` | `Missing`, `dates` | Distinct combinations of absent fields and the number of dates in each combination. |
| `unmatched_sessions.csv` | `Date`, `Missing` | The 159 NSE trading dates missing at least one main input. Four follow the final matched price date. |
| `price_validation.csv` | `series`, `count`, `min`, `max`, `missing`, `nonpositive` | Main price observations, extrema in level units and counts of missing or nonpositive values. |
| `return_validation.csv` | `frequency`, `rows`, `first`, `last`, `duplicates`, `missing` | Number of returns, date boundaries and counts of duplicate dates and missing cells per frequency. |

### 5.2 Session gaps and outliers

| File | Fields | Meaning and units |
|---|---|---|
| `intervals.csv` | `Date`, `Nifty 50 intervals`, `calendar_days` | Ending matched date, difference in `Session` numbers and elapsed calendar days. A Friday-to-Monday interval can span one exchange session. |
| `multi_session.csv` | `Date`, `Nifty 50 intervals` | Matched intervals with session gap greater than one. Subtract one from the gap to count skipped exchange dates. |
| `gap_distribution.csv` | `Nifty 50 intervals`, `count` | Gaps of 1, 2, 3 and 4 sessions occur 2,353, 140, 6 and 1 times respectively. |
| `outlier_summary.csv` | `series`, `threshold_pct`, `flagged_dates` | Four times each series' sample standard deviation of matched daily percentage returns, and the count above that threshold in absolute value. |
| `outliers.csv` | `Date`, five returns, `Flagged` | Percentage returns on all 37 flagged dates and the names of the series that crossed their thresholds. The observed values remain unchanged. |

### 5.3 Source integrity and rate reconciliation

| File | Fields | Definition |
|---|---|---|
| `reference_manifest.csv` and `source_integrity.csv` | `file`, `url`, `collected_ist`, `bytes`, `sha256` | Path relative to `data/raw/`, original URL, Indian collection date, file size in bytes and SHA-256 digest. The build compares the second inventory with the first. |
| `nse_sessions.csv` | `Date`, `file`, `url`, `sha256` | Session date, CSV member of the exchange archive, download URL and digest of the member's bytes. |
| `nse_close_checks.csv` | `Date`, `series`, `file`, `url`, `sha256` | One row per session and index, linked to the ledger by date and filename. |
| Same | `nse_close`, `previous_close`, `previous_observed`, `status` | Current, reported prior and preceding observed closes in index points. The first row per index is `First close`. Remaining rows are `Agrees` within 0.011 points or `Review` otherwise. |
| `fx_reconciliation.csv` | `Date`, `RBI`, `FBIL`, `Archive`, `USD/INR`, `source` | Rates in INR per USD, the chosen official rate and its provider. All 1,134 official overlaps agree to four decimals. The 1,685 RBI and 895 FBIL-only dates give 2,580 official rates before matching. |
| Same and `fx_discrepancies.csv` | `archive_difference` | Official rate minus secondary archive rate, rounded to four decimals. The discrepancy file retains all seven columns for nine disagreements among 2,447 overlapping dates. |

[`quality.json`](../reports/data_quality/quality.json) records `refresh` (snapshot timestamp in IST), `matched` and `excluded` (date counts), `flags` (distinct outlier dates), `multi_session` (interval count) and `gap_interval` (95% bounds for the main risk difference in percentage points). `single_r` and `ex2020_r` are USD/INR–Nifty 50 correlations for one-session returns and for matched returns excluding 2020, respectively.

---

## 6. Statistical analysis outputs

The tables in [`reports/analysis/`](../reports/analysis/) use the exact field names shown below. `Driver` or `driver` identifies Brent USD, Brent INR or USD/INR. `Equity` or `equity` identifies Nifty 50 or Nifty 500. Correlations are unitless and range from −1 to +1. A percentage-point difference is labelled `pp`.

### 6.1 Correlations, rolling windows and lags

| File | Fields | Definition and units |
|---|---|---|
| `daily_correlations.csv`, `weekly_correlations.csv`, `monthly_correlations.csv`, `annual_correlations.csv` | Unnamed first column and five named columns | The first cell in each row names the series. The remaining cells give Pearson correlations between the row and column returns at that frequency. |
| `india_daily_matrix.csv` | Same five series, in Indian file order | Pearson correlations of valid single-session Indian returns. |
| `correlation_statistics.csv` | `first`, `second`, `frequency`, `n`, `r`, `low`, `high`, `p` | Two series names, horizon, valid pair count, Pearson correlation, 95% Fisher interval and two-sided p-value for zero correlation. |
| `daily_betas.csv` | `Equity`, `Driver`, `Pairs`, `Correlation`, `Beta` | Response, driver, matched count, Pearson correlation and single-driver slope. Beta equals covariance divided by driver variance, in equity return points per driver return point. |
| `rolling_correlations.csv`, `rolling_sessions.csv` | `Date` and twelve columns such as `USD/INR to Nifty 50 (60)` | Window end date and Pearson correlation for each of six pairs over 60 or 180 returns. The first file uses matched dates. The second requires uninterrupted NSE sessions. |
| `rolling_summary.csv` | `Equity`, `Driver`, `Current 60`, `10y mean`, `Low`, `High` | Latest 60-return reading and the mean, minimum and maximum of overlapping readings ending within the final ten years. |
| `calendar_windows.csv` | `source`, `driver`, `equity`, `window`, `single_returns`, `windows`, `low`, `high` | Currency source, pair, required length, count of valid one-session returns, complete window count and observed extrema. Bounds stay blank where no window qualifies. |
| `lead_lag.csv` | `lag` and six columns such as `Brent USD to Nifty 50` | Pearson correlation of the driver at time `t` and the index at `t + lag`, measured in matched intervals. |
| `lag_statistics.csv`, `calendar_lags.csv` | `lag`, `driver`, `equity`, `n`, `r`, `low`, `high`, `p` | Signed offset, pair, valid count, correlation, 95% Fisher limits and two-sided p-value. Shift the equity series before excluding missing endpoints. |
| Same, respectively | `calendar` or `source` | `calendar` distinguishes matched dates from consecutive sessions for the Fed. `source` compares the Fed and RBI/FBIL on the NSE calendar. |

<details>
<summary>Exact column names for the six return pairs</summary>

| Lead–lag column | 60-return column | 180-return column |
|---|---|---|
| `Brent USD to Nifty 50` | `Brent USD to Nifty 50 (60)` | `Brent USD to Nifty 50 (180)` |
| `Brent USD to Nifty 500` | `Brent USD to Nifty 500 (60)` | `Brent USD to Nifty 500 (180)` |
| `Brent INR to Nifty 50` | `Brent INR to Nifty 50 (60)` | `Brent INR to Nifty 50 (180)` |
| `Brent INR to Nifty 500` | `Brent INR to Nifty 500 (60)` | `Brent INR to Nifty 500 (180)` |
| `USD/INR to Nifty 50` | `USD/INR to Nifty 50 (60)` | `USD/INR to Nifty 50 (180)` |
| `USD/INR to Nifty 500` | `USD/INR to Nifty 500 (60)` | `USD/INR to Nifty 500 (180)` |

</details>

**Lag convention.** At +1 the driver comes first. At −1 the equity return comes first. Zero compares returns ending on the same date. Pair counts can change with the lag. The reported pairwise and lag p-values are unadjusted and extremely small values can round to zero.

### 6.2 Market conditions

The [classification code](../src/regime_checks.py) evaluates each return using prior observations. The two history files share one schema, as do the two comparison files.

| File | Fields | Definition and units |
|---|---|---|
| `regime_history.csv`, `india_regime_history.csv` | `Date`, `Brent USD prior %`, `Brent INR prior %`, `USD/INR prior %` | Return date and compounded percentage change over the preceding 20 matched returns for each driver. |
| Same | `Brent USD`, `Brent INR`, `USD/INR` | **Text labels** for rising or falling oil and a weakening or strengthening rupee. A flat trend or insufficient history leaves the label empty. |
| Same | `Prior volatility`, `Prior median`, `Volatility` | Sample standard deviation of the preceding 20 Nifty 50 returns in percentage points, expanding median of earlier windows, and `High` or `Low` label. The first 40 volatility labels are blank. |
| `regime_tests.csv`, `india_regime_tests.csv` | `regime`, `driver`, `equity`, `A`, `B`, `n_A`, `n_B` | Condition, return pair, two group labels and counts for those groups. |
| Same | `r_A`, `r_B`, `change`, `fisher_p` | Within-group correlations, difference `r_A − r_B` and two-sided Fisher test p-value. |
| Same | `low`, `high`, `block_p`, `valid_draws`, `holm_p` | 95% interval for the difference, centred two-sided bootstrap p-value, usable draw count and Holm-adjusted p-value across 24 tests per source. The bootstrap draws 2,000 samples in blocks of 20 rows. |
| `regimes_usd.csv`, `regimes_inr.csv` | `Group`, `Days`, `Oil / 50`, `Oil / 500`, `FX / 50`, `FX / 500` | Descriptive group, number of matched returns and four correlations. Oil uses the currency in the filename. FX is USD/INR. These tables use current return signs and a sample-wide volatility median. |

### 6.3 Regression results and diagnostics

[`src/inference.py`](../src/inference.py) fits three single-driver models and one joint Brent USD plus USD/INR model for each index. All include an intercept. Each model uses the same 2,500 main daily returns.

| File | Fields | Definition and units |
|---|---|---|
| `regression_results.csv` | `equity`, `model`, `term`, `n`, `method` | Response, driver set, coefficient name, sample size and standard error method. Methods are `OLS`, `HC3` and `HAC(5)`, the last using Newey–West estimates with five lags. |
| Same | `estimate`, `se`, `low`, `high`, `p` | Coefficient, standard error, 95% Student t limits and two-sided p-value for zero. Intercepts use percentage points. Slopes measure equity return points per driver point. |
| `regression_diagnostics.csv` | `equity`, `model`, `n`, `R2`, `adjusted_R2` | One row per fit. Explained share of variance and its adjustment for the number of predictors are stored as proportions. |
| Same | `DW`, `LB10`, `LB_p` | Durbin–Watson statistic, Ljung–Box statistic through lag 10 and its p-value for residual autocorrelation. |
| Same | `BP`, `BP_p`, `JB`, `JB_p` | Koenker version of the Breusch–Pagan test for unequal variance and Jarque–Bera test for normality, each with its p-value. |
| Same | `skew`, `kurtosis` | Residual skewness and Pearson kurtosis. Normal-reference values are 0 and 3, respectively. |

### 6.4 Shocks and subsequent losses

The distinction between **any decline** and **a loss of at least 1%** is central to the dashboard. The former appears in `shocks.csv`. The latter defines `loss` in `risk_pairs.csv`.

| File | Fields | Definition and units |
|---|---|---|
| `shocks.csv` | `Period`, `Events`, `Driver`, `Equity` | Trigger-date period, eligible trigger count and selected pair. Thresholds are a rise of at least 0.5% for USD/INR or 3% for either oil series. An equity outcome must follow. |
| Same | `Same %`, `Next %`, `Other next %` | Mean equity return on trigger dates, after triggers and after comparison dates. |
| Same | `Next down %`, `Other down %` | Percentage of following equity returns strictly below zero in the trigger and comparison groups. |
| `risk_pairs.csv` | `Date`, `next_date`, `move`, `next` | Trigger date, next matched date, USD/INR return ending on the trigger date and Nifty 50 return ending on the next date. Both returns are percentages. |
| Same | `shock`, `loss` | Boolean indicators for `move >= 0.5` and `next <= -1`. There are 2,499 eligible pairs because the final return has no following outcome. |
| `risk_checks.csv` | `Test`, `Signals`, `Losses`, `Risk %` | Scenario name, number of triggers, following losses and `100 × Losses / Signals`. |
| Same | `Other`, `Other losses`, `Other %`, `Gap pp` | Remaining dates, losses on those dates, `100 × Other losses / Other` and the difference `Risk % − Other %` in percentage points. |

**How to reproduce the headline.** In the `All dates` row, 25 of 146 alerts were followed by a loss of at least 1% (17.1%), compared with 226 of 2,353 other observations (9.6%). Subtracting the unrounded rates gives a gap of 7.52 percentage points. The percentages describe how often the loss threshold was reached.

### 6.5 Exchange-rate source comparison

[`src/reference_study.py`](../src/reference_study.py) holds the NSE dates and equity observations fixed while changing the exchange-rate source.

| File | Fields | Definition and units |
|---|---|---|
| `currency_source_pairs.csv` | `start`, `Date`, `next` | Start, trigger and outcome dates for three consecutive complete NSE closes under both sources. Here `next` is a date. In `risk_pairs.csv` it is a percentage return. |
| Same | `Federal Reserve`, `RBI / FBIL`, `Nifty 50`, `Nifty 500` | Two currency returns ending on `Date` and two equity returns ending on `next`, all in percent. |
| Same | `Federal Reserve alert`, `RBI / FBIL alert` | Source-specific Boolean flags for a currency return of at least +0.5%. Both sources triggered on 47 of the same dates. |
| `currency_source_results.csv` | `equity`, `source`, `pairs`, `alerts`, `losses`, `other`, `other_losses` | Benchmark, rate source, eligible pair count, triggered observations and losses, then comparison observations and losses. The common sample contains 2,071 opportunities. |
| Same | `alert_pct`, `other_pct`, `gap_pp`, `low_pp`, `high_pp` | Loss percentages by group, alert rate minus other rate, and 95% percentile limits for that gap. The last three fields use percentage points. |
| `currency_source_gaps.csv` | `equity`, `pairs`, `shared_alerts`, `fed_minus_india_pp`, `low_pp`, `high_pp` | Counts and the Fed gap minus the Indian gap. Bounds use the same resampled rows for both sources, with 3,000 draws of 20-row blocks. |
| `currency_timing.csv` | All fields in `currency_source_results.csv` plus `extra_sessions` | Restrict both timings to 1,897 trigger dates with four consecutive closes. Zero uses the next interval. One skips that interval and measures the following return. |

### 6.6 Historical events and rolling extremes

| File | Fields | Definition and units |
|---|---|---|
| `events.csv` | `date`, `label`, `category`, `context` | Event date, short name, category and possible connection to market movements. |
| Same | `publisher`, `published`, `source` | Institution, publication date and source URL. A retrospective account can appear after the event. |
| `docs/event_review.csv` | `event_date`, `host`, `publication_date`, `reported_fact`, `review_note` | Join `event_date` to `date` in `events.csv`. Source domain and publication date accompany a factual summary and a separate interpretation caution. |
| `event_windows.csv` | `date`, `label`, `driver`, `equity`, `before_n`, `after_n` | Event, return pair and sample sizes. Each comparison takes 20 matched returns on either side, excluding the event date. |
| Same | `before`, `after`, `change` | Pearson correlations in the two windows and the difference `after − before`. |
| `rolling_anomalies.csv` | `extreme`, `start`, `end`, `r`, `window`, `driver`, `equity` | Minimum or maximum, window boundaries, original correlation, length in matched returns (60 or 180) and pair. |
| Same | `influential_date`, `driver_pct`, `equity_pct`, `r_without` | Date whose omission changes the correlation most, the two percentage returns on that date and the recalculated correlation. The original observations stay in the study. |

---

## 7. Interpretation and limitations

1. **Calendar coverage.** The four main inputs cover 2,803 distinct dates. The 302 incomplete dates leave 2,501 complete observations. Exclusions overlap across sources, so adding the individual `not_matched` counts would double-count some dates.
2. **Session continuity.** A matched return may span multiple exchange sessions. For example, the saved Indian rate series lacks 11 NSE observations from 1 to 15 February 2021. In strict calendar calculations, missing prices invalidate both adjacent returns. Neither rate source has a complete 180-session window.
3. **Timing and units.** The Indian equity close, the New York exchange-rate quote and the European Brent assessment occur at different times. `Brent INR` estimates a converted spot cost. It cannot establish an executable domestic price.
4. **Sample size.** Only nine completed annual returns are available. Short samples, overlapping windows and repeated lag tests limit the precision of comparisons.
5. **Scope of the risk result.** The 17.1% versus 9.6% comparison uses the full matched Fed history. On common NSE dates the Indian risk difference is +4.13 percentage points, with a 95% interval from −2.26 to +10.95. The interval includes zero. The thresholds were explored on historical data, and the comparison cannot establish causality or a profitable trading rule.
