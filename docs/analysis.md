# Financial Return Analysis Methodology (Day 4)

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Study period** — 1 April 2016 to 18 December 2026, the last common price date  
**Main inputs** — [Compiled prices](../data/processed/compiled.csv) on 2,501 dates, the four return files in Section 2A and the [NSE session calendar](../data/interim/nifty50_calendar.csv)  
**Alternative inputs** — [Indian reference prices](../data/processed/india_reference.csv) on 2,528 dates and the [aligned exchange calendar](../data/interim/india_calendar.csv)  
**Reproducible pipeline** — [Build the datasets](../src/build.py) → [Calculate returns and sensitivities](../src/analysis.py) → [Check trading sessions](../src/sessions.py) → [Estimate uncertainty](../src/inference.py)

---

> **Core analytical principles**
>
> - Calculate simple percentage returns from observed prices. Never carry a price forward or interpolate a missing quote.
> - Distinguish the **next matched observation** from the **next NSE session**. The headline uses matched observations. The calendar checks preserve missing sessions.
> - Retain the [37 dates flagged for unusually large returns](../reports/data_quality/outliers.csv). Measure how much individual observations influence the results.
> - Interpret correlations and betas as historical associations. Assess the proposed risk alert separately using subsequent equity returns.

## 1. Variables analysed

The five column names below appear in the [daily return file](../data/processed/daily_returns.csv). Each return is a percentage change in the corresponding level.

| Column | Underlying level | Interpretation |
|---|---|---|
| `Brent USD` | EIA Europe Brent spot price in US dollars per barrel | Change in the dollar price of crude oil |
| `USD/INR` | Rupees per US dollar from Federal Reserve H.10, with RBI/FBIL used for comparison | A positive return means the rupee weakened |
| `Brent INR` | Brent USD multiplied by USD/INR on the same date | Change in the rupee cost of a barrel, excluding freight, taxes and local pricing differences |
| `Nifty 50` | Official NSE Nifty 50 closing price index | Large-cap equity price return, excluding reinvested dividends |
| `Nifty 500` | Official NSE Nifty 500 closing price index | Broader equity price return, excluding reinvested dividends |

For an observed level $P_t$ and the preceding observation at the selected frequency $P_{t-1}$, the simple percentage return is

$$
r_t = 100\left(\frac{P_t}{P_{t-1}}-1\right).
$$

The Brent conversion happens **before** calculating returns. With simple percentage returns, the converted return includes an interaction term. For example, a 10% increase in Brent USD and a 5% increase in USD/INR together raise Brent INR by 15.5%.

$$
r_{\text{Brent INR}} = r_{\text{Brent USD}} + r_{\text{USD/INR}}
+ \frac{r_{\text{Brent USD}}\,r_{\text{USD/INR}}}{100}.
$$

See [source alignment](consolidation.md), [return construction](returns.md) and the [data dictionary](data_dictionary.csv) for the original units and cleaning rules.

---

## 2. Analytical specifications

### A. Correlation matrices by frequency

The main analysis uses the last shared observation in each completed period. The first endpoint supplies the base price. Incomplete trailing periods are excluded. The table shows two entries from each **5 × 5 Pearson correlation matrix**.

| Return file | Period definition | Returns | Brent USD vs Nifty 50 | USD/INR vs Nifty 50 |
|---|---|---:|---:|---:|
| [Daily](../data/processed/daily_returns.csv) | Successive matched dates | 2,500 | +0.071 | −0.325 |
| [Weekly](../data/processed/weekly_returns.csv) | Week ending Friday | 559 | −0.001 | −0.394 |
| [Monthly](../data/processed/monthly_returns.csv) | Calendar month | 127 | +0.124 | −0.525 |
| [Annual](../data/processed/annual_returns.csv) | Calendar years 2017–2025 | 9 | +0.528 | −0.894 |

Each symmetric matrix has a unit diagonal and ten distinct pairs. The [correlation statistics](../reports/analysis/correlation_statistics.csv) report the paired count, Pearson $r$, a two-sided test of zero correlation and a 95% Fisher interval for each pair at each frequency. For $n>3$, the [Pearson calculation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html) uses Fisher’s transformation $z=\operatorname{atanh}(r)$ and converts $z\pm1.96/\sqrt{n-3}$ back to the correlation scale.

The daily USD/INR correlation was **−0.325 with Nifty 50** and **−0.324 with Nifty 500**. For Nifty 50 the daily interval was −0.360 to −0.289. A rising USD/INR rate indicates rupee weakness, so the negative sign means rupee weakness tended to coincide with lower equity returns.

### B. Rolling correlations and missing sessions

The [exchange archive](../data/raw/nse_sessions.csv) contains 2,660 observed sessions through 24 December 2026. Of these, 2,656 fall within the common study period. The dashboard compares three drivers against two indices, giving six pairs for each window length.

- **Matched dates** — The default rolling chart uses the latest 60 or 180 available matched returns. Of the 2,500 Fed returns, [147 span more than one NSE session](../reports/data_quality/multi_session.csv).
- **Consecutive sessions** — Restore every observed exchange date before computing returns. A missing close invalidates the return ending on that date and the following return. A rolling estimate requires all 60 or 180 returns in the window.

| Source and calendar | Valid returns | Complete 60-return windows per pair | Complete 180-return windows per pair |
|---|---:|---:|---:|
| Fed, matched dates | 2,500 | 2,441 | 2,321 |
| Fed, consecutive NSE sessions | 2,353 | 15 | 0 |
| RBI/FBIL, matched dates | 2,527 | 2,468 | 2,348 |
| RBI/FBIL, consecutive NSE sessions | 2,418 | 76 | 0 |

A blank 180-session chart means the data contain no uninterrupted run long enough to estimate the correlation. The [ten-year comparison](../reports/analysis/rolling_summary.csv) averages the overlapping 60-return correlations whose end dates fall in the last ten years. It gives each window equal weight.

### C. Lead–lag cross-correlations

For each driver $X$ and equity index $Y$, the analysis estimates

$$
\rho(k)=\operatorname{Corr}(r_{X,t},r_{Y,t+k}), \qquad k=-20,\ldots,+20.
$$

At **+1** the driver comes first. At **0** the observations share a date. At **−1** the equity return comes first. The **Who moves first?** view defaults to consecutive NSE sessions. It shifts the equity series on the full calendar before removing pairs with a missing endpoint. Intermediate dates keep their positions. The matched-date option counts available observations instead.

| USD/INR vs Nifty 50 | Same interval | One interval ahead | Pairs at +1 | Pairs at +20 |
|---|---:|---:|---:|---:|
| Fed, matched dates | −0.325 | −0.061 | 2,499 | 2,480 |
| Fed, consecutive NSE sessions | −0.333 | −0.058 | 2,208 | 2,065 |
| RBI/FBIL, consecutive NSE sessions | −0.316 | +0.049 | 2,310 | 2,185 |

The next-session correlations are small and have opposite signs across the two sources. Across all six Fed pairs on matched dates, the largest absolute correlation at lags +1 through +20 was 0.082. At lag −17, the Brent USD/Nifty 50 correlation changed from −0.199 to −0.041 when pairs with a 2020 Brent observation were omitted.

### D. Market conditions defined from prior returns

The [regime analysis](../src/regime_checks.py) assigns each date $t$ to a group using information through $t-1$. It compounds the previous 20 matched returns for each trend and uses the sample standard deviation of the previous 20 Nifty 50 returns for volatility.

| Condition | Classification rule | Fed group counts | Unclassified |
|---|---|---:|---:|
| Brent USD | Rising / falling | 1,372 / 1,106 | 22 |
| Brent INR | Rising / falling | 1,391 / 1,089 | 20 |
| USD/INR | Rupee weakening / strengthening | 1,375 / 1,091 | 34 |
| Nifty 50 volatility | High / low | 1,256 / 1,204 | 40 |

Trend labels require 20 earlier observations. Changes within $10^{-10}$ percentage points of zero remain unclassified. High volatility means the prior 20-return standard deviation exceeds the expanding median of earlier volatility windows. The median requires at least 20 earlier windows, leaving the first 40 returns unclassified.

**Comparison tests.** Four conditions across six pairs give 24 comparisons per source. Each compares the first group's correlation with the second's. Alongside the Fisher test, the analysis resamples 20-row blocks of labelled returns 2,000 times with seed `1826`. Both groups use the same draws, and the original labels stay fixed. The 2.5th and 97.5th percentiles give the interval. The two-sided bootstrap test compares centred differences with the observed difference. Holm adjustment covers all 24 tests within each source.

For Fed USD/INR and Nifty 50, the high- and low-volatility correlations were −0.352 and −0.258. The block-bootstrap p-value rose from 0.032 to 0.768 after adjustment. The Indian estimates were −0.344 and −0.272, with an unadjusted block p-value of 0.115. No comparison met the 5% threshold after adjustment in either dataset.

**Descriptive view.** The second market-conditions table groups oil and currency returns by their current sign and uses the selected sample's median for volatility. This describes the chosen history. Only the first table applies the strictly backward-looking classification.

### E. Sensitivity regressions and residual diagnostics

The main analysis fits **eight ordinary least squares models** on the same 2,500 matched Fed returns. Each index has three single-driver regressions and one joint regression. Every fit includes an intercept.

| Model | Specification | Interpretation |
|---|---|---|
| Single driver | $r_{Y,t}=\alpha+\beta r_{X,t}+\varepsilon_t$ | Fit Brent USD, Brent INR and USD/INR separately. The slope equals covariance divided by driver variance. |
| Joint model | $r_{Y,t}=\alpha+\beta_o r_{\text{Brent USD},t}+\beta_f r_{\text{USD/INR},t}+\varepsilon_t$ | Estimate each association holding the other driver fixed. Brent INR already combines the two inputs and is omitted. |

A one-percentage-point increase in the USD/INR return was associated with a fitted decrease of 1.052 percentage points in Nifty 50 return and 1.047 points in Nifty 500 return in the single-driver models.

The [regression code](../src/inference.py) reports conventional OLS, leverage-adjusted HC3 and [Newey–West HAC](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html) standard errors. HAC uses Bartlett weights, five ordered return lags and the small-sample correction $n/(n-k)$, where $k$ includes the intercept. Confidence intervals and two-sided tests use Student's $t$ with $n-k$ degrees of freedom. The dashboard requires at least 30 observations and a full-rank design for these checks.

| Nifty 50 daily model | Slope | Ordinary 95% interval | HC3 95% interval | HAC 95% interval |
|---|---:|---:|---:|---:|
| Brent USD alone | +0.0217 | +0.0097 to +0.0336 | −0.0076 to +0.0509 | −0.0183 to +0.0616 |
| USD/INR alone | −1.0520 | −1.1722 to −0.9319 | −1.2526 to −0.8514 | −1.2612 to −0.8429 |

Both robust oil intervals include zero. The currency slope stays negative under all three methods. The joint Nifty 50 model explains **10.99%** of daily return variation. Its Durbin–Watson statistic is 2.155. Ljung–Box through lag 10, the Koenker version of Breusch–Pagan and Jarque–Bera each give p-values below 0.001, indicating serial dependence, unequal residual variance and departures from normality.

### F. Downside risk and sensitivity to the exchange-rate source

The dashboard asks whether a large loss occurred more often after a sharp rupee decline. The calculation first pairs each USD/INR return with the **following matched Nifty 50 return**. The last observation has no subsequent outcome, leaving 2,499 eligible pairs.

- An **alert** occurs when USD/INR rises by at least 0.5%. The comparison group contains every other observation, including small rises.
- A **loss** occurs when the following index return is −1% or lower.
- The **risk difference** equals the loss rate after alerts minus the loss rate on other dates, in percentage points.

| Nifty 50 sample | Eligible pairs | Losses after alerts | Losses on other dates | Difference | 95% block interval |
|---|---:|---:|---:|---:|---:|
| Fed, all matched intervals | 2,499 | **25/146 (17.1%)** | **226/2,353 (9.6%)** | +7.52 pp | +1.16 to +14.56 pp |
| Fed, common NSE dates | 2,071 | 20/116 (17.2%) | 184/1,955 (9.4%) | +7.83 pp | +1.03 to +14.89 pp |
| RBI/FBIL, common NSE dates | 2,071 | 15/109 (13.8%) | 189/1,962 (9.6%) | +4.13 pp | −2.26 to +10.95 pp |

**Uncertainty.** The moving-block bootstrap resamples blocks of 20 consecutive eligible pairs with replacement, truncates each draw to the original sample length and uses 3,000 draws with seed `2026`. The interval uses the 2.5th and 97.5th percentiles. Blocks preserve some local dependence but can span calendar gaps.

**Why the samples differ.** The [source comparison](../src/reference_study.py) requires both feeds to cover the same three consecutive NSE closes. This fixes the start, trigger and outcome dates and the equity return. Both feeds use identical bootstrap draws. They triggered together on only 47 dates. The Fed gap exceeded the Indian gap by 3.70 points, with a paired interval of −3.70 to +10.93 points. The data cannot establish which source has the larger underlying gap.

**Robustness checks.** The [12 scenarios](../reports/analysis/risk_checks.csv) vary the threshold, date range, volatility group, session continuity, driver and benchmark. On common dates, the Nifty 500 gap was +5.03 points for the Fed and +6.07 points for RBI/FBIL. Both intervals include zero.

The [extra-session test](../reports/analysis/currency_timing.csv) requires four consecutive closes and holds 1,897 trigger opportunities fixed. Moving the outcome one more session ahead reduces the Nifty 50 gap from +5.58 to +3.85 points for the Fed and from +1.09 to −0.74 points for RBI/FBIL. All four intervals include zero.

### G. Hypothetical stress tests

The dashboard fits a single-driver or joint model to at least 30 matched daily returns in the selected date range. It multiplies each fitted slope by its hypothetical percentage move and sums the contributions. Comparing this scenario with zero shocks cancels the intercept. A driver assigned a zero shock still participates in the joint fit.

The approximate 95% interval uses the HC1 slope covariance and a 1.96 multiplier. The total includes covariance between the two slopes. This interval covers uncertainty in the fitted average response, leaving future market shocks outside its scope. The dashboard flags shocks outside the observed range, although even two individually plausible moves may rarely occur together.

### H. Historical events and influential observations

The [event register](../reports/analysis/events.csv) separates event dates from publication dates. For each of 24 events, the analysis compares the 20 matched returns immediately before and after the event, excluding the event date itself. Six pairs produce 144 comparisons. A weekend event can fall inside the next matched return.

A separate check examines the minimum and maximum of each 60- and 180-return series. It omits each observation in turn, identifies the date that changes the correlation most and retains the original observation in the dashboard.

| 60-return window ending | Influential observation and context | Correlation with / without that observation |
|---|---|---:|
| 18 March 2020 | Brent USD fell 18.52% and Nifty 50 fell 5.56% that day. The [IEA documented falling transport demand](https://www.iea.org/reports/global-energy-review-2020/oil). | +0.725 / +0.686 |
| 26 April 2022 | On [24 February](https://www.un.org/sg/en/content/highlight/2022-02-24.html), USD/INR rose 1.35% and Nifty 50 fell 4.78%. Demand for dollars during market stress could accompany equity selling. | −0.684 / −0.616 |
| 10 July 2026 | On [8 April](https://www.un.org/sg/en/content/highlight/2026-04-08.html), Brent USD fell 11.65% and Nifty 50 rose 3.78%. Lower oil costs could benefit importers. The [EIA later described volatile supply conditions](https://www.eia.gov/todayinenergy/detail.php?id=67865). | −0.493 / −0.401 |

Around 24 February 2022, the 20-return correlation moved from −0.477 to −0.721 for USD/INR and Nifty 50. Around 8 April 2026, Brent USD and Nifty 50 changed from +0.292 to −0.388. The before-and-after comparisons measure change across periods. The omission checks measure how much a single date influenced one window.

---

## 3. Output files

The [analysis folder](../reports/analysis/) holds the estimates. The data quality folder also records the headline interval.

| Files | What to check |
|---|---|
| [Daily](../reports/analysis/daily_correlations.csv), [weekly](../reports/analysis/weekly_correlations.csv), [monthly](../reports/analysis/monthly_correlations.csv) and [annual](../reports/analysis/annual_correlations.csv) matrices | Five series at each frequency |
| [Correlation statistics](../reports/analysis/correlation_statistics.csv) and [daily betas](../reports/analysis/daily_betas.csv) | 40 pair estimates with sample counts, intervals and p-values, plus six daily slopes |
| [Matched rolling series](../reports/analysis/rolling_correlations.csv), [session rolling series](../reports/analysis/rolling_sessions.csv) and [window counts](../reports/analysis/calendar_windows.csv) | Rolling correlations and the effect of missing observations |
| [Fed lag statistics](../reports/analysis/lag_statistics.csv) and [calendar lags by source](../reports/analysis/calendar_lags.csv) | 492 rows each, comparing two calendars for the Fed or two rate sources on the NSE calendar |
| [Fed classifications](../reports/analysis/regime_history.csv) and [Indian classifications](../reports/analysis/india_regime_history.csv) | Prior trends, volatility and expanding thresholds |
| [Fed regime tests](../reports/analysis/regime_tests.csv) and [Indian regime tests](../reports/analysis/india_regime_tests.csv) | 24 group comparisons per source, bootstrap intervals and adjusted p-values |
| [Regression results](../reports/analysis/regression_results.csv) and [diagnostics](../reports/analysis/regression_diagnostics.csv) | 54 coefficient rows and eight model summaries |
| [Risk pairs](../reports/analysis/risk_pairs.csv), [risk checks](../reports/analysis/risk_checks.csv) and [bootstrap summary](../reports/data_quality/quality.json) | Observations, alternative specifications and the headline interval |
| [Common dates](../reports/analysis/currency_source_pairs.csv), [source results](../reports/analysis/currency_source_results.csv) and [paired differences](../reports/analysis/currency_source_gaps.csv) | Identical-date comparisons for both indices |
| [Event comparisons](../reports/analysis/event_windows.csv) and [rolling extremes](../reports/analysis/rolling_anomalies.csv) | 144 before-and-after comparisons and 24 checks of influential dates |

To reproduce the analysis from the bundled sources, run the following commands from the project root after installing the [requirements](../requirements.txt). The first rebuilds the tables. The remaining commands verify the baseline calculations, statistical estimates and research checks.

```bash
python -m src.build
python -m src.verify
python -m src.verify_statistics
python -m src.verify_research
```

---

## 4. Methodological limitations and potential biases

1. **Calendar gaps and quote timing.** Matched intervals can cover several exchange sessions. The New York currency observation follows the Indian close, so part of the subsequent equity move may occur before the quote is available.
2. **Small annual sample.** Nine returns give limited precision. The annual Brent USD/Nifty 50 correlation of +0.528 has a 95% interval from −0.210 to +0.883. A single year can materially change it.
3. **Dependence and overlapping samples.** Consecutive rolling windows share most observations. The two Nifty indices also share constituents. Standard Pearson intervals can overstate precision when returns cluster.
4. **Regression uncertainty.** Unequal variance and serial dependence affect conventional standard errors. HC3 and HAC address different problems. The five-lag HAC specification covers five ordered observations, whose elapsed time varies with frequency and missing dates.
5. **Multiple comparisons and threshold selection.** Each lead–lag scan covers 41 lags across six pairs. Its p-values are unadjusted. The regime adjustment applies only to its own 24 comparisons. The loss thresholds were explored using this history, and the bootstrap does not account for that selection.
6. **Historical interpretation.** Short event windows overlap and other market news can affect the same returns. The observed associations cannot isolate a cause or establish trading profitability.

**Implication for the investment committee.** The [insight brief](../reports/analysis/one_page_insight.md) uses the higher historical loss frequency as a reason to review downside exposure. The Indian risk-difference interval includes zero, and delaying the outcome weakens the evidence. Any trading rule would require a threshold fixed in advance, fresh timestamped observations and a test of transaction costs.
