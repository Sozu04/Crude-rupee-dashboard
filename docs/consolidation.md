# Data Consolidation Methodology

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Study period** — 1 April 2016 to 18 December 2026, the last date with all four main inputs  
**Primary output** — [`data/processed/compiled.csv`](../data/processed/compiled.csv) · 2,501 rows × 6 columns · Federal Reserve USD/INR  
**Comparison output** — [`data/processed/india_reference.csv`](../data/processed/india_reference.csv) · 2,528 rows × 6 columns · RBI/FBIL USD/INR  
**Reproducible pipeline** — [Read NSE reports](../src/nse.py) → [Clean and align prices](../src/build.py) → [Reconcile Indian rates](../src/reference_study.py) → [Verify the datasets](../src/verify_research.py)

---

> **Core methodological decisions**
>
> - **Equities.** Both datasets use official NSE closing price indices for Nifty 50 and Nifty 500. These measure price movements and exclude reinvested dividends.
> - **Exchange rates.** The main dataset uses Federal Reserve H.10. The comparison dataset uses RBI rates wherever available and FBIL quotes on dates missing from the RBI archive. The two datasets share the same Brent and NSE sources.
> - **Alignment.** Keep a price row only when Brent, the chosen USD/INR rate and both index closes are available on the same date. Leave missing observations blank in the audit files. Never forward-fill or interpolate prices.
> - **Outliers.** Keep all 37 dates flagged by the main daily-return screen. Record unusually large moves separately so their influence can be examined.

## 1. Key formulas

### A. Brent in Indian rupees

For each complete date, multiply the dollar price per barrel by the number of rupees per dollar. Round the product to six decimal places.

```text
Brent INR = round(Brent USD × USD/INR, 6)
```

On **18 December 2026**, the Brent price was USD 90.39 per barrel in both files. The two exchange rates produce different rupee prices.

| Currency source | INR per USD | Calculation | INR per barrel |
|---|---:|---|---:|
| Federal Reserve | 92.31 | 90.39 × 92.31 | 8,343.900900 |
| RBI/FBIL | 92.3659 | 90.39 × 92.3659 | 8,348.953701 |

A higher USD/INR rate means a weaker rupee. With the dollar price of oil held constant, a weaker rupee raises the converted cost.

### B. Trading-session gaps

The [NSE calendar](../data/interim/nifty50_calendar.csv) assigns a consecutive `Session` number to each observed exchange date, starting at 1. The gap counts the exchange sessions elapsed between two successive matched prices.

```text
Session gap = current Session − previous matched Session
Intervening NSE sessions without a matched price = session gap − 1
```

The first matched price supplies the base and has no gap. From 1 to 4 April 2016, three calendar days elapsed but the session gap was one. From 23 to 29 December 2021, the gap was four because the Fed rate was missing on 24 December and Brent was missing on 27 and 28 December.

---

## 2. Transformations summary

The [collection log](../data/raw/sources.json) dates the EIA and Federal Reserve snapshots to 24 December 2026 and the NSE and Indian reference files to 25 December 2026. The [source manifest](../data/raw/reference_manifest.csv) records the original URLs, collection dates, file sizes and SHA-256 checksums. The build reads the saved files offline.

| Step | Transformation | What the pipeline does | Purpose and output |
|---:|---|---|---|
| 1 | Load Brent spot prices | Read the [EIA table export](../data/raw/brent.csv). Parse Monday from each weekly label, then add zero through four days to recover the weekday dates. Treat blanks, dashes and `NA` as missing. | Converts the wide table into dated USD prices in [`brent_usd.csv`](../data/interim/brent_usd.csv). |
| 2 | Load Federal Reserve rates | Parse the [H.10 HTML table](../data/raw/fx.html) using `DD-Mon-YY` dates. Read rupees per US dollar and treat `ND` and blank cells as missing. | Preserves the currency direction and records observed quotes in [`usd_inr.csv`](../data/interim/usd_inr.csv). |
| 3 | Extract the two NSE indices | Read the [dated NSE reports](../data/raw/nse_reports.zip). Check each date and require exactly one positive, finite close for each index. | Creates [`nifty50.csv`](../data/interim/nifty50.csv) and [`nifty500.csv`](../data/interim/nifty500.csv) from a common exchange calendar. |
| 4 | Standardise dates and values | Sort in ascending order, reject duplicate or invalid dates and check that observed main inputs fall between 0.001 and 1,000,000. Write dates as `YYYY-MM-DD`. | Exposes parsing and unit errors. The [coverage report](../reports/data_quality/coverage.csv) records ranges, blanks and duplicates. |
| 5 | Apply the study cutoff | Start on 1 April 2016. For a refresh before 16:00 IST, stop at the previous calendar day. This snapshot therefore accepts reports through 24 December 2026. | Avoids a still-changing same-day close. The [annual coverage report](../reports/data_quality/annual_coverage.csv) shows the available history by year. |
| 6 | Align all observed dates | Combine the four cleaned series by date, retaining every date with at least one valid observation. | [`aligned_prices.csv`](../data/interim/aligned_prices.csv) preserves 2,803 distinct dates for the missing-data audit. |
| 7 | Select complete dates | Keep rows with all four inputs. This is a four-way inner join. Record each excluded date and the missing fields. | [`matched_prices.csv`](../data/interim/matched_prices.csv) contains 2,501 complete dates. The [exclusion log](../reports/data_quality/excluded_dates.csv) accounts for the other 302. |
| 8 | Convert oil to rupees | Apply the formula in Section 1A using the Fed rate and retain all four original levels. | [`compiled.csv`](../data/processed/compiled.csv) contains the date and five price or rate series. |
| 9 | Construct the Indian comparison | Reconcile RBI and FBIL, join their combined rate to the observed NSE calendar, select complete dates and recalculate Brent INR. | [`india_calendar.csv`](../data/interim/india_calendar.csv) preserves source labels and missing dates. [`india_reference.csv`](../data/processed/india_reference.csv) contains the complete observations. |
| 10 | Audit intervals and unusual moves | Calculate session gaps between matched prices. Flag any date where at least one absolute daily return exceeds four times that series' sample standard deviation. | [Intervals](../reports/data_quality/intervals.csv) and [outliers](../reports/data_quality/outliers.csv) support sensitivity checks while preserving the original prices. |

### A. Source coverage and missing dates

All four main series begin on 1 April 2016. Their last available dates differ. The [EIA Europe Brent table](https://www.eia.gov/dnav/pet/hist/RBRTED.htm) and [Federal Reserve H.10 table](https://www.federalreserve.gov/releases/h10/hist/dat00_in.htm) supplied the primary observations when the FRED downloads timed out.

| Main input | Last valid date | Valid observations | Explicit source blanks | Valid observations outside the four-way match |
|---|---|---:|---:|---:|
| Brent USD | 22 Dec 2026 | 2,724 | 76 | 223 |
| USD/INR, Fed | 18 Dec 2026 | 2,677 | 119 | 176 |
| Nifty 50 | 24 Dec 2026 | 2,660 | 0 | 159 |
| Nifty 500 | 24 Dec 2026 | 2,660 | 0 | 159 |

A [source blank](../reports/data_quality/source_blanks.csv) is a dated entry with no value. A date can also be absent from a source altogether. The last column counts valid observations lost from each series during alignment. **Those counts overlap.** For example, both Nifty indices can have a close on a day when Brent is missing.

The [missing-field combinations](../reports/data_quality/missing_patterns.csv) reconcile the 302 excluded dates. There were 159 NSE sessions missing Brent, the Fed rate or both, plus 143 dates with an oil or currency quote and no observed NSE close. This leaves **2,803 − 302 = 2,501 matched dates**.

### B. How each NSE close can be traced

The bulk history service timed out, so the study uses [NSE daily reports](https://www.niftyindices.com/reports/daily-reports). Each entry in the [session ledger](../data/raw/nse_sessions.csv) identifies the exchange URL, archived CSV filename and checksum.

- **2,655 standard reports.** Match `Index Name` to Nifty 50 or Nifty 500, verify `Index Date` against the filename and read `Closing Index Value`. Subtract `Points Change` and round to two decimals to recover the reported previous close.
- **Five alternate equity price reports.** Select rows with `MKT = Y`, match `SECURITY` and read `CLOSE_PRICE` and `PREV_CL_PR`. The dated report filename identifies the session.

| Session | Reason for using the alternate report |
|---|---|
| 20 June 2016 | The ordinary snapshot was unavailable. The [exchange price report](https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR200616.zip) supplied both closes. |
| 13 March 2023 | The [index snapshot](https://archives.nseindia.com/content/indices/ind_close_all_13032023.csv) measured changes from 9 March. The [price report](https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR130323.zip) confirmed the 13 March closes and the correct 10 March previous closes. |
| 6, 10 and 11 April 2023 | Ambiguous snapshot dates led to the use of the three dated equity price reports. |

The [close audit](../reports/data_quality/nse_close_checks.csv) contains **5,320 index observations**. Each index's first close has no earlier observation in the study. The remaining **5,318 previous-close checks** agreed within 0.011 index points, allowing for rounding.

### C. RBI and FBIL reconciliation

The [collection script](../src/collect_references.py) saves the [RBI reference archive](https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx) and [FBIL](https://www.fbil.org.in/) observations separately. The comparison uses the same end date as the main dataset.

1. Read [`rbi_archive.csv`](../data/raw/references/rbi_archive.csv), skip four header rows and parse `Date` as `DD/MM/YYYY`. The series contains 1,685 USD quotes, with a long gap between 24 July 2018 and 12 April 2022.
2. Read [`fbil_usd.csv`](../data/raw/references/fbil_usd.csv) by `processRunDate`. The collector selects the `INR / 1 USD` label and saves 2,029 observations.
3. Compare the 1,134 dates reported by both sources. All agree to four decimals. Keep RBI on overlaps and use the 895 FBIL-only observations. This gives **1,685 + 895 = 2,580 distinct official rates** before matching to oil and equities.
4. Align the rates with Brent and both NSE closes. The 2,528 complete Indian rows use **1,648 RBI quotes and 880 FBIL quotes**. The first complete date is 4 April 2016 because the saved Indian sources lack a rate for 1 April.

The [reconciliation file](../reports/data_quality/fx_reconciliation.csv) also compares the combined rates with [Pranesh Prakash's archived reference series](https://zenodo.org/records/22228722), which ends on 1 September 2026. The [discrepancy log](../reports/data_quality/fx_discrepancies.csv) lists nine differences across 2,447 overlapping dates. The secondary archive serves only as a cross-check. Its values never fill a missing official quote.

---

## 3. Compiled dataset structure

The main file, [`compiled.csv`](../data/processed/compiled.csv), has one row per complete date. Its six columns appear in the following order.

| Column | Type when loaded | Unit | Definition and source |
|---|---|---|---|
| `Date` | Date | `YYYY-MM-DD` | Observation date shared by all four inputs |
| `Brent USD` | Numeric | USD per barrel | EIA Europe Brent spot price FOB |
| `USD/INR` | Numeric | INR per US dollar | Federal Reserve H.10 [New York noon rate](https://fred.stlouisfed.org/series/DEXINUS) |
| `Nifty 50` | Numeric | Index points | Official NSE Nifty 50 closing price index |
| `Nifty 500` | Numeric | Index points | Official NSE Nifty 500 closing price index |
| `Brent INR` | Numeric | INR per barrel | Same-date Brent USD multiplied by USD/INR and rounded to six decimal places |

[`india_reference.csv`](../data/processed/india_reference.csv) contains the same six fields in a different order, with `Brent INR` immediately after `Brent USD`. Select columns by name. Join `Date` to `india_calendar.csv` for the `FX source` label or to `nifty50_calendar.csv` for the session number. The [data dictionary](data_dictionary.csv) defines the remaining audit fields.

The two compiled files share **2,442 dates**. Another 59 appear only in the Fed file and 86 only in the Indian file. On shared dates, the Brent USD and both Nifty values agree exactly. A comparison intended to isolate the exchange-rate source must also hold the dates fixed.

---

## 4. Key limitations and programmatic validation

### A. Session gaps and return interpretation

The full NSE calendar contains 2,660 sessions, including 11 weekend sessions. Of the [159 unmatched NSE sessions](../reports/data_quality/unmatched_sessions.csv), four fall after the last Fed observation. That leaves **155 missing sessions within the 2,656-session study window**. Several missing sessions can occur in a single interval.

| Session gap | Matched Fed intervals | Intervening unmatched sessions |
|---:|---:|---:|
| 1 | 2,353 | 0 |
| 2 | 140 | 140 |
| 3 | 6 | 12 |
| 4 | 1 | 3 |
| **Total** | **2,500** | **155** |

The [gap distribution](../reports/data_quality/gap_distribution.csv) therefore contains [147 multi-session intervals](../reports/data_quality/multi_session.csv). Matched-date analysis keeps their cumulative moves. Consecutive-session analysis restores missing calendar rows before computing returns, leaving 2,353 valid one-session Fed returns and 2,418 Indian returns.

> **Indian rate coverage in February 2021.** The saved RBI and FBIL extracts contain no quote for 11 NSE sessions from 1 to 15 February. The Indian matched return from 29 January to 16 February therefore spans 12 exchange sessions. The collector checks the exact product label `INR / 1 USD`. A differently spaced label would be skipped, but the saved export alone cannot establish why those quotes are absent. The [Indian calendar](../data/interim/india_calendar.csv) preserves the gap.

### B. Interpretation limits

- **Market timing.** A shared calendar date does not synchronise the New York currency quote, the European oil assessment and the Indian close. The converted Brent price excludes freight, taxes and local pricing differences.
- **Coverage.** An absent report alone cannot establish a trading holiday. Agreement between RBI and FBIL checks date alignment and transcription because both can publish the same underlying benchmark.
- **Extreme returns.** The [outlier summary](../reports/data_quality/outlier_summary.csv) counts flags separately by series. A date can trigger several flags. All 37 distinct dates remain in the sample, including the 12.98% Nifty 50 decline on 23 March 2020.

### C. Validation and reproduction

| Check | Result for the saved files |
|---|---|
| [Source integrity](../reports/data_quality/source_integrity.csv) | All seven inventory entries matched their recorded hashes. All 2,660 archived NSE CSVs matched the session ledger. |
| Dates and [price validation](../reports/data_quality/price_validation.csv) | Both compiled files have unique dates in ascending order, zero missing values and strictly positive levels. |
| Brent conversion | Recomputing the product from the stored decimal values gave zero discrepancy across all 2,501 main rows and 2,528 comparison rows. |
| Completeness | The main file contains exactly the complete rows of the aligned source table. The Indian file contains exactly the dates marked `India complete` in the comparison calendar. |

To rebuild the tables offline after installing the [project requirements](../requirements.txt), run these commands from the project root. The first command regenerates the outputs. The remaining commands check the compiled prices, returns, session calculations and source comparisons.

```bash
python -m src.build
python -m src.verify
python -m src.verify_statistics
python -m src.verify_research
```

See [percentage return construction](returns.md) for the next processing step and [financial return analysis](analysis.md) for rolling correlations, lead–lag tests and the equal-date currency comparison.
