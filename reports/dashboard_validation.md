# Dashboard Validation Report

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Validation date** — 25 December 2026  
**Result** — **19 of 19 scenarios passed** · 0 failures  
**Evidence** — [Streamlit test script](../dashboard/test_dashboard.py) · [Recorded results](dashboard_validation.csv) · [Dashboard entry point](../dashboard/app.py)

> The dashboard was rerun through Streamlit’s AppTest. Every scenario completed without an application exception, all scripted assertions passed, and the 19 result rows matched the saved CSV. The tests cover numerical outputs and control behaviour. Browser layout, accessibility and hosted deployment require separate checks.

---

## 1. What the default view establishes

The opening view displays **17.1% versus 9.6%**. The test checks the wording “Next matched interval” and the counts **25 of 146** and **226 of 2,353**. It also checks the labels, signs, values and sample sizes of the four overview cards.

| Overview card | Frequency | Returns | Pearson correlation |
|---|---|---:|---:|
| USD/INR and Nifty 50 | Daily | 2,500 | −0.3249 |
| Brent USD and Nifty 50 | Daily | 2,500 | +0.0710 |
| Brent INR and Nifty 50 | Daily | 2,500 | +0.0406 |
| Nifty 50 and Nifty 500 | Monthly | 127 | +0.9780 |

These values come from the [daily matrix](analysis/daily_correlations.csv), [monthly matrix](analysis/monthly_correlations.csv) and [return counts](data_quality/return_validation.csv). The overview stays fixed when the research source, frequency or date selection changes.

## 2. Scenario results

The CSV counts all tabs, metric elements and Plotly charts returned by AppTest, including elements on inactive tabs. A smaller chart count is expected when the selected sample cannot support an estimate. The final column reports **tabs / metrics / charts**.

| # | Scenario | Behaviour checked | Result | Counts |
|---:|---|---|---|---:|
| 1 | Default view | Headline counts, four cards, seven tab names, heatmaps, statistical tables, methods questions and download controls. | Pass | 7 / 5 / 7 |
| 2 | Session gaps and filtered events | The strict Fed chart shows 15 complete short windows. Matched lag +1 uses 2,499 pairs. The oil filter excludes the WHO marker. | Pass | 7 / 5 / 7 |
| 3 | RBI/FBIL and Nifty 500 | Indian data show 2,527 matched returns, 2,418 single-session returns, 2,310 lag +1 pairs and 76 short windows. Nifty 500 loss rates show 16.5% versus 10.4%. | Pass | 7 / 5 / 7 |
| 4 | Geopolitics and robust oil interval | The oil interval includes zero. Removing the influential observation leaves a rolling correlation of −0.401. | Pass | 7 / 5 / 7 |
| 5 | Event before and after | The US–Iran ceasefire briefing shows Brent USD and Nifty 50 correlations of +0.292 before and −0.388 after. | Pass | 7 / 5 / 7 |
| 6 | Beta heatmap | All six daily slopes agree with the saved estimates. The scale extends beyond ±1. | Pass | 7 / 5 / 7 |
| 7 | Weekly | All six driver–index correlations agree with the [weekly matrix](analysis/weekly_correlations.csv). | Pass | 7 / 5 / 7 |
| 8 | Monthly | All six correlations agree with the monthly matrix. | Pass | 7 / 5 / 7 |
| 9 | Annual | All six correlations agree with the [annual matrix](analysis/annual_correlations.csv). The nine-return sample remains small. | Pass | 7 / 5 / 7 |
| 10 | Brent INR and Nifty 500 | The highlight follows the selected pair and the stress-test benchmark follows the index selection. | Pass | 7 / 5 / 7 |
| 11 | Zero shocks | Oil, currency and total effects are all zero. The out-of-sample warning clears. | Pass | 7 / 5 / 7 |
| 12 | Oil only | The currency input is disabled and the oil control remains available. | Pass | 7 / 5 / 7 |
| 13 | Negative oil move | The −10% Brent bar agrees with the Nifty 50 oil beta multiplied by −10. | Pass | 7 / 5 / 7 |
| 14 | Currency only | The oil input is disabled and the currency control remains available. | Pass | 7 / 5 / 7 |
| 15 | Negative currency move | The −1% USD/INR bar agrees with the Nifty 50 currency beta multiplied by −1. | Pass | 7 / 5 / 7 |
| 16 | Short period | A March 2022 selection shows sample warnings. The stress chart is withheld below 30 daily returns. | Pass | 7 / 5 / 1 |
| 17 | No event and incomplete windows | The August–December 2017 selection reports that no research event falls inside the range. | Pass | 7 / 5 / 4 |
| 18 | Custom dates | With 2020–2023 selected, the preview ends in 2023, the heatmap updates and the combined stress chart returns. | Pass | 7 / 5 / 7 |
| 19 | Incomplete date range | Entering a start date alone preserves the overview. The CSV records no tabs or charts during the incomplete selection. | Pass | 0 / 5 / 0 |

## 3. Numerical and interface checks

- **Correlation and beta views.** The compact heatmap covers three drivers and two indices. In correlation mode its six cells agree with the matching cells of the 5 × 5 matrix. The full diagonal equals one. The test compares the compact cells with saved matrices and [daily betas](analysis/daily_betas.csv) using an absolute tolerance of `1e-7`.
- **Statistical reliability.** The default view supplies ten distinct pair estimates with confidence intervals and p-values. The test checks the presence of OLS, HC3 and HAC(5) estimates, four diagnostic rows for the selected index, and adjusted p-values in the market-condition view.
- **Calendar and source controls.** The test checks 41 lags, [source-specific pair counts](analysis/calendar_lags.csv) and the final rate in the preview. The Fed series ends at 92.31 INR per dollar and the Indian series at 92.3659.
- **Stress scenarios.** The initial combined model shows a positive oil contribution and a negative currency contribution. Their sum equals the displayed total. The single-driver checks compare the selected bars with independently saved slopes.
- **Methods and downloads.** The test checks 11 expandable questions and the presence of nine named download controls, including the data dictionary and 24 event notes. It does not download and inspect each file in a browser.

## 4. Reproduce the checks

After installing the [requirements](../requirements.txt), run the following command from the project root.

```bash
python dashboard/test_dashboard.py
```

The script writes [`dashboard_validation.csv`](dashboard_validation.csv) after all assertions complete. Check the process exit status as well as the file. An interrupted run can leave an earlier CSV in place. For the calculation checks behind the displayed values, see the [submission guide](submission.md) and [documentation review](documentation_qa.md).
