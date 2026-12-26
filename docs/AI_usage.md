# AI Usage and Verification Note (Day 5)

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Study period** — 1 April 2016 to 18 December 2026, covering [2,501 matched price dates](../data/processed/compiled.csv)  
**Research outputs** — [24 historical events](../reports/analysis/events.csv), [24 evidence notes](event_review.csv), [144 before-and-after comparisons](../reports/analysis/event_windows.csv) and the [one-page insight brief](../reports/analysis/one_page_insight.md)

**What changed after verification?** A sharp rupee decline (USD/INR up at least 0.5%) was followed by a negative Nifty 50 return in 72 of 146 cases. The more useful question was how often the next loss reached 1%. That happened in **25 of 146 cases (17.1%)** after a sharp rupee decline and **226 of 2,353 cases (9.6%)** otherwise. Changing the exchange-rate source weakened the evidence. The brief therefore recommends a review of downside exposure.

---

## 1. AI tools and research workflow

**Tools used.** OpenAI Codex assisted with web research, Python development and local execution. It helped collect and reconcile data, identify historical events, write statistical checks, build the Streamlit dashboard, and draft the brief, documentation and presentation. A public reference project informed the choice of dashboard features. The calculations use this project's own [source files](../data/raw/) and [analysis code](../src/analysis.py). The dashboard runs without an AI service or API key.

**Where AI added value.** Codex helped turn a broad question about correlation into two testable questions. Does the rupee help identify the direction of the next equity move? Does it help identify unusually large losses? It also helped design a comparison that holds the equity returns and trading dates fixed while changing only the exchange-rate source.

**Representative prompts** *(summaries of the research approach)*

- *Find dated oil, monetary policy and geopolitical events near unusual movements in the rolling correlations. Give the institutional source, the event date, the publication date and a reason to be cautious about the interpretation.*
- *Count every eligible USD/INR move before filtering for sharp declines. Compare the frequency of any Nifty 50 fall with the frequency of a loss of at least 1% in the following matched interval.*
- *Repeat the loss test with RBI and FBIL rates on exactly the same NSE sessions. Which dates trigger both alerts? What happens if the equity outcome is measured one session later?*

---

## 2. Verification protocol

1. **Trace market observations to their sources.** The [source manifest](../data/raw/reference_manifest.csv) records URLs and SHA-256 hashes. The [NSE audit](../reports/data_quality/nse_close_checks.csv) covers 5,320 closing levels from 2,660 sessions for the Nifty 50 and Nifty 500 price indices. All 5,318 available previous-close comparisons agreed. Each index's first observation has no earlier close in the sample.
2. **Reconcile the two currency datasets.** Federal Reserve H.10 supplies the main USD/INR series. The [Indian reference series](../data/processed/india_reference.csv) uses RBI first and FBIL on 895 additional dates. The [reconciliation](../reports/data_quality/fx_reconciliation.csv) shows agreement on 1,134 overlapping dates. Both datasets use the same NSE closes and EIA Brent spot prices.
3. **Separate reported facts from interpretations.** Each [timeline entry](../reports/analysis/events.csv) records the event date, publisher, publication date and source URL. The [review file](event_review.csv) pairs each reported fact with a caution. The [research check](../src/verify_research.py) compares dates and source domains across both files.
4. **Recalculate the results.** A [second calculation](../src/verify.py) uses the Python standard library to check returns, correlation matrices, betas, rolling correlations, lag direction and loss counts. The [statistical checks](../src/verify_statistics.py) cover 40 correlation estimates, 54 regression rows across eight models, residual diagnostics and event windows. The [dashboard test report](../reports/dashboard_validation.csv) records 19 passing interaction checks. The scenario calculator was also checked against a separate calculation using centred returns for 30 hypothetical shocks.

One price calculation can be checked by hand. On 18 December 2026, [EIA Brent](https://www.eia.gov/dnav/pet/hist/RBRTED.htm) was USD 90.39 per barrel and [Fed H.10](https://www.federalreserve.gov/releases/h10/hist/dat00_in.htm) was ₹92.31 per dollar. Multiplying them gives **₹8,343.9009 per barrel**, the value in the final row of the [compiled dataset](../data/processed/compiled.csv).

---

## 3. Examples of claims verified, corrected or rejected

| Claim or assumption tested | Evidence checked | Decision |
|---|---|---|
| Brent traded below zero on 20 April 2020. | The [EIA article published on 27 April](https://www.eia.gov/TodayinEnergy/detail.php?id=43495) identifies the front-month WTI futures contract. The dashboard tracks Brent spot. | **Corrected.** The timeline labels the event “Negative WTI futures” and records the two dates separately. |
| A missing NSE index snapshot indicates a holiday. | The [20 June 2016 exchange report](https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR200616.zip) contains both closing levels. The [collection notes](consolidation.md) document five alternate reports. | **Rejected.** Retain the session and both observed prices. |
| A secondary currency archive can replace the official rate. | The [discrepancy report](../reports/data_quality/fx_discrepancies.csv) lists nine disagreements. On 1 October 2021, FBIL reported 74.2644 versus 73.6395 in the archive. | **Rejected.** Use the official observation. Keep the archive for comparison only. |
| A sharp rupee decline usually precedes a Nifty 50 fall. | The [individual observations](../reports/analysis/risk_pairs.csv) show 72 negative returns out of 146 alerts, or 49.3%. Of these, 25 reached the 1% loss threshold. | **Reframed.** The headline describes the frequency of a large loss. It makes no directional forecast. |
| The positive daily Brent USD beta is reliable. | The [Nifty 50 single-driver regression](../reports/analysis/regression_results.csv) gives a slope of +0.0217. The ordinary 95% interval excludes zero. HC3 and Newey–West intervals both include zero. | **Qualified.** Report the positive estimate alongside its sensitivity to the choice of standard errors. |
| One extreme trading day explains the negative oil correlation in 2026. | In the [60-return window ending 10 July](../reports/analysis/rolling_anomalies.csv), omitting 8 April moves the Brent USD/Nifty 50 correlation from −0.493 to −0.401. | **Rejected.** The date affects the magnitude, but the relationship stays negative. The published series keeps the observation. |
| The currency relationship reliably strengthens in volatile markets. | The [Fed volatility comparison](../reports/analysis/regime_tests.csv) uses information available before each return. Its block-bootstrap p-value rises from 0.032 to 0.768 after the Holm adjustment for 24 tests. | **Qualified.** Show the observed difference and flag the uncertainty across multiple comparisons. |

---

## 4. Limitations of AI-assisted research

- **Source verification has limits.** File hashes detect changes to saved inputs. The offline checks compare recorded dates, domains and calculations. They cannot confirm the current contents of every publisher page. Codex assisted with both the main code and the checking code, so their agreement provides a computational cross-check. A separate human audit is outside this record.
- **Historical selection matters.** The event list and the 0.5% currency and 1% equity thresholds were chosen after exploring the data. The confidence intervals do not account for that selection. Several events share overlapping windows, and the comparisons cannot establish causation.
- **Market timing matters.** The New York quote can become available after the Indian close. A matched interval can span several NSE sessions. The [calendar checks](../reports/analysis/calendar_windows.csv) preserve gaps. Neither currency source supplies an uninterrupted 180-return window.
- **A live decision needs new evidence.** The [delay test](../reports/analysis/currency_timing.csv) holds 1,897 opportunities fixed. Moving the outcome one session later reduces the Fed gap from 5.58 to 3.85 percentage points and the Indian gap from 1.09 to −0.74. All four intervals include zero. Testing a trading rule would require fresh observations, actual publication times and transaction costs.

---

## 5. How the research informed the dashboard and brief

### What changed around the historical events?

For each event, Python calculates Pearson correlation over the **20 matched returns before** and **20 after** the event, excluding the event date. Three drivers and two equity indices give six comparisons per event. The following examples come from the [144 calculated comparisons](../reports/analysis/event_windows.csv).

| Dated source | Return pair | Before | After | Interpretation |
|---|---|---:|---:|---|
| [WHO pandemic assessment, 11 March 2020](https://www.who.int/news-room/speeches/item/who-director-general-s-opening-remarks-at-the-media-briefing-on-covid-19---11-march-2020) | Brent USD and Nifty 50 | +0.773 | +0.044 | Oil and equities had already been falling together. Their relationship weakened as the crisis unfolded. |
| [UN briefing on Ukraine, 24 February 2022](https://www.un.org/sg/en/content/highlight/2022-02-24.html) | USD/INR and Nifty 50 | −0.477 | −0.721 | The rupee and equities weakened together more closely in the later window. Demand for dollars during market stress is one possible explanation. |
| [UN ceasefire briefing, 8 April 2026](https://www.un.org/sg/en/content/highlight/2026-04-08.html) | Brent USD and Nifty 50 | +0.292 | −0.388 | The sign changed. Lower oil import costs could support equities, although the comparison cannot isolate that effect. |

### Does the headline survive a change of currency source?

The [full-sample calculation](../reports/analysis/risk_checks.csv) uses 2,499 pairs. An alert means USD/INR rose by at least 0.5%, indicating rupee weakness. A loss means the Nifty 50 fell by at least 1% in the following matched interval.

For the [source comparison](../reports/analysis/currency_source_results.csv), both feeds must cover the same three consecutive NSE closes. That leaves **2,071 identical opportunities**. The intervals use 3,000 moving-block bootstrap draws of 20 consecutive eligible rows.

| USD/INR source | Losses after alerts | Losses on other dates | Gap in percentage points | 95% interval for the gap |
|---|---:|---:|---:|---:|
| Federal Reserve | 20/116 (17.2%) | 184/1,955 (9.4%) | +7.83 | +1.03 to +14.89 |
| RBI / FBIL | 15/109 (13.8%) | 189/1,962 (9.6%) | +4.13 | −2.26 to +10.95 |

Only **47 alert dates** overlap. The Indian interval includes zero. The [difference between the two gaps](../reports/analysis/currency_source_gaps.csv) is 3.70 percentage points, with a 95% interval of −3.70 to +10.93. The evidence does not establish which source produces a larger underlying effect.

**Committee takeaway.** A sharp rupee decline can prompt a review of downside exposure. The historical comparison alone cannot justify an automatic trade.

### Reproduce the checks

After installing the [project requirements](../requirements.txt), run these commands from the project root. The first rebuilds the saved tables from the bundled sources. The remaining commands check the calculations, research records and dashboard.

```bash
python -m src.build
python -m src.verify
python -m src.verify_statistics
python -m src.verify_research
python dashboard/test_dashboard.py
```
