# Return Construction Methodology

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Main input** — [`data/processed/compiled.csv`](../data/processed/compiled.csv) · 2,501 matched price dates · 1 April 2016 to 18 December 2026  
**Comparison input** — [`data/processed/india_reference.csv`](../data/processed/india_reference.csv) · 2,528 matched price dates · 4 April 2016 to 18 December 2026  
**Reproducible pipeline** — [`src/build.py`](../src/build.py) calls [`returns()`](../src/analysis.py) for the four frequencies and [`session_returns()`](../src/sessions.py) for the exchange-calendar checks.

---

> **Core transformation decisions**
>
> - **Return measure.** Calculate simple percentage changes for `Brent USD`, `USD/INR`, `Nifty 50`, `Nifty 500` and `Brent INR`. The two official NSE price indices exclude reinvested dividends.
> - **Daily returns.** Keep all 2,500 intervals between successive matched dates. Of these, 2,353 span one NSE session and 147 span multiple sessions. The separate consecutive-session analysis preserves gaps.
> - **Period-end returns.** Select the last shared price in each completed Friday-ending week, calendar month or calendar year. Calculate the change between successive endpoints. Each frequency uses the original price levels directly.
> - **Missing observations.** Never forward-fill or interpolate prices. Keep the actual observation date even when it precedes the calendar period end.

## 1. Frequency summary

The four main files use the Federal Reserve USD/INR series. The first eligible price at each frequency supplies the **base** for the first return. It cannot produce a return of its own because there is no preceding endpoint.

| Output file | Rule | Input dates or periods | Base price date | Trailing period excluded | Valid returns | Return date range |
|---|---|---:|---|---|---:|---|
| [`daily_returns.csv`](../data/processed/daily_returns.csv) | Successive matched dates | 2,501 dates | 2016-04-01 | None | **2,500** | 2016-04-04 to 2026-12-18 |
| [`weekly_returns.csv`](../data/processed/weekly_returns.csv) | Friday-ending week · `W-FRI` | 560 weeks | 2016-04-01 | None | **559** | 2016-04-08 to 2026-12-18 |
| [`monthly_returns.csv`](../data/processed/monthly_returns.csv) | Calendar month · `M` | 129 months | 2016-04-29 | December 2026 | **127** | 2016-05-31 to 2026-11-30 |
| [`annual_returns.csv`](../data/processed/annual_returns.csv) | Calendar year · `Y-DEC` | 11 years | 2016-12-30 | 2026 | **9** | 2017-12-29 to 2025-12-31 |

**Why the last dates differ.** The final matched observation, 18 December 2026, was a Friday. It completed the weekly period. December and the calendar year both ended after the data cutoff.

- **Weekly.** The study begins on Friday, 1 April 2016. That single observation supplies the first weekly endpoint. The first weekly return compares 8 April with 1 April.
- **Monthly.** The last shared April 2016 price was on 29 April. The 14 matched observations in December 2026 belong to an unfinished month. Removing that month leaves 128 endpoints and 127 returns.
- **Annual.** The last shared price in 2016 supplies the base for 2017. The 224 matched observations in 2026 cover only part of the year. The 10 eligible year-end prices yield nine annual returns for 2017–2025. A separate year-to-date calculation compares the latest shared level with the final shared level of the previous calendar year.

---

## 2. Methodological rules and limitations

### 2.1 Return formula and date traceability

For each series, let $P_t$ be the current observed level and $P_{t-1}$ the preceding eligible level at the chosen frequency. The return is expressed in percent.

$$
r_t = 100\left(\frac{P_t}{P_{t-1}}-1\right)
$$

**Worked example.** Nifty 50 closed at 7,713.05 on 1 April 2016 and 7,758.80 on 4 April. The first daily return is `100 × (7,758.80 / 7,713.05 − 1) = +0.593151%`. Three calendar days elapsed, but the two closes were consecutive NSE observations.

Each output stores `Date` and five return columns. `Date` identifies the ending observation. To recover the starting level, look up the preceding matched date or period endpoint in [`compiled.csv`](../data/processed/compiled.csv). For the first row of each file, use the base price date in Section 1. The CSVs store returns to ten decimal places.

### 2.2 Matched dates and consecutive NSE sessions

**Matched dates** provide the committee headline and the default rolling chart. The [gap distribution](../reports/data_quality/gap_distribution.csv) accounts for every interval between the 2,501 main prices.

| NSE sessions spanned | Intervals | Treatment |
|---:|---:|---|
| 1 | 2,353 | Included in both matched and consecutive-session calculations |
| 2 | 140 | Retained as cumulative moves in the matched series |
| 3 | 6 | Retained as cumulative moves in the matched series |
| 4 | 1 | Retained as a cumulative move in the matched series |
| **Total** | **2,500** | **2,353 one-session and 147 multi-session returns** |

The [interval log](../reports/data_quality/intervals.csv) records both elapsed calendar days and NSE sessions. The [multi-session report](../reports/data_quality/multi_session.csv) isolates the 147 longer intervals. For example, the return ending 29 December 2021 covers four NSE sessions from the previous shared close on 23 December.

The **Consecutive sessions** view restores missing rows on the [observed NSE calendar](../data/interim/nifty50_calendar.csv) before calculating percentage changes. A missing Tuesday price leaves the returns ending Tuesday and Wednesday blank. Thursday can have a valid return if both Wednesday and Thursday have prices. Special weekend sessions count when NSE reports a close.

| Exchange-rate source | Matched returns | Valid one-session returns | Valid lag +1 pairs | Complete 60-session windows | Complete 180-session windows |
|---|---:|---:|---:|---:|---:|
| Federal Reserve | 2,500 | 2,353 | 2,208 | 15 | 0 |
| RBI / FBIL | 2,527 | 2,418 | 2,310 | 76 | 0 |

Both sources use the same [2,656 exchange dates](../data/interim/india_calendar.csv) through 18 December 2026. The [Fed session file](../reports/analysis/session_returns.csv) keeps blank return rows. The [Indian session file](../data/processed/india_session_returns.csv) stores only valid returns. Restore its calendar positions before computing lags or rolling windows.

- **Rolling correlations** require every return in the 60- or 180-session window to be present. An empty window indicates insufficient continuous coverage. See [window counts](../reports/analysis/calendar_windows.csv).
- **Lead–lag correlations** shift the equity return by the specified number of exchange sessions before dropping pairs with a missing endpoint. Intermediate dates retain their positions. This is the default in **Who moves first?** See [lag estimates and pair counts](../reports/analysis/calendar_lags.csv).
- **The single-session loss check** requires both the currency move and the following equity move to span one session each. This leaves 2,208 eligible Fed pairs. The [main loss test](../reports/analysis/risk_checks.csv) uses 2,499 matched pairs because the final daily return has no following outcome.

### 2.3 Rupee-denominated Brent returns

First convert each observed price to rupees per barrel using `Brent INR = round(Brent USD × USD/INR, 6)`. Then apply the return formula to successive converted levels. The converted price excludes freight, taxes and local pricing differences.

For simple percentage returns, the oil and currency changes interact. Up to rounding of the converted prices,

$$
r_{\text{Brent INR}} =
r_{\text{Brent USD}} + r_{\text{USD/INR}}
+ \frac{r_{\text{Brent USD}}\,r_{\text{USD/INR}}}{100}.
$$

For example, a 10% rise in dollar Brent and a 5% rise in USD/INR together raise the rupee price by 15.5%. The main dataset uses the Fed rate. The [Indian comparison](../src/reference_study.py) repeats the conversion with RBI or FBIL quotes.

### 2.4 Validation and reproduction

The [return validation report](../reports/data_quality/return_validation.csv) records row counts, first and last dates, duplicate dates and missing cells. All four main files contain **zero duplicate dates and zero missing values**. The [outlier report](../reports/data_quality/outliers.csv) flags 37 dates for review. All remain in the matched daily sample.

To reproduce the results from the bundled sources, run the following commands from the project root after installing the [requirements](../requirements.txt).

```bash
python -m src.build
python -m src.verify
python -m src.verify_statistics
python -m src.verify_research
```

The build regenerates the tables. The [baseline verifier](../src/verify.py) independently reconstructs the endpoints and checks every return and correlation matrix. The [statistical checks](../src/verify_statistics.py) cover gaps, rolling windows and lags. The [research checks](../src/verify_research.py) validate the exchange-rate comparison.

See [data consolidation](consolidation.md) for source alignment, the [data dictionary](data_dictionary.md) for column definitions and [financial analysis](analysis.md) for the statistical interpretation.
