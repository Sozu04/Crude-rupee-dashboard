# Submission guide | Crude, Rupee and Nifty Correlation Dashboard

**Audience** — Investment Committee  
**Study period** — 1 April 2016 to 18 December 2026  
**Start here** — [One-page investment insight](analysis/one_page_insight.md) · [Dashboard](../dashboard/app.py) · [Setup instructions](../README.md)

## 1. The decision

**Should a sharp rupee decline trigger an equity hedge?** The evidence supports reviewing downside exposure. It is too sensitive to the exchange-rate source and timing to justify an automatic trade.

The main study defines an alert as a rise of at least 0.5% in USD/INR. It then measures how often the Nifty 50 price index fell by at least 1% in the **next matched interval**.

| Observations | Losses after alerts | Losses on other dates | Difference |
|---|---:|---:|---:|
| All 2,499 eligible Fed pairs | 25/146 (17.1%) | 226/2,353 (9.6%) | +7.52 pp |
| Fed on 2,071 common opportunities | 20/116 (17.2%) | 184/1,955 (9.4%) | +7.83 pp |
| RBI/FBIL on the same 2,071 opportunities | 15/109 (13.8%) | 189/1,962 (9.6%) | +4.13 pp |

The differences use unrounded loss rates and are expressed in percentage points (pp). The [Indian 95% interval](analysis/currency_source_results.csv) runs from −2.26 to +10.95 points. Only [47 alert dates](analysis/currency_source_gaps.csv) coincide. The [extra-session test](analysis/currency_timing.csv) also weakens the result. A matched interval may cover multiple NSE sessions, and the New York currency quote follows the Indian close.

**Committee action.** When an alert occurs, stress-test a 1% equity decline against the portfolio’s risk budget and review existing protection. Test any proposed rule with fresh, timestamped observations and realistic hedge costs before deployment.

## 2. Submission contents

| Deliverable | Files and review instructions |
|---|---|
| Interactive dashboard | Run [`dashboard/app.py`](../dashboard/app.py) with Streamlit. The landing page displays the full-sample finding. The research controls change the detailed views. |
| Compiled data | [Main dataset](../data/processed/compiled.csv) · [Indian reference dataset](../data/processed/india_reference.csv) · [Data dictionary](../docs/data_dictionary.md) · [Downloadable CSV dictionary](../docs/data_dictionary.csv) |
| Source records and rebuild code | [Source inventory](../data/raw/reference_manifest.csv) · [NSE report ledger](../data/raw/nse_sessions.csv) · [Python build](../src/build.py) · [Source alignment](../docs/consolidation.md) |
| Methodology and findings | [Return construction](../docs/returns.md) · [Financial analysis](../docs/analysis.md) · [Historical event review](../docs/event_review.md) · [One-page insight brief](analysis/one_page_insight.md) |
| AI disclosure | [Tools, research approach, corrections and verification](../docs/AI_usage.md) |
| Validation | [Dashboard validation](dashboard_validation.md) · [Documentation QA](documentation_qa.md) |
| Ten-minute presentation | Use the live dashboard with the timed outline in Section 4. |

## 3. Run and reproduce the project

From the directory containing [`requirements.txt`](../requirements.txt), use Python 3.12 or newer. In a fresh virtual environment, install the dependencies and start the dashboard.

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

The dashboard reads the bundled data. To rebuild and verify the outputs, stop Streamlit or use another terminal in the same environment.

```bash
python -m src.build
python -m src.verify
python -m src.verify_statistics
python -m src.verify_research
python dashboard/test_dashboard.py
```

The build regenerates the data and analysis tables from the saved sources. The three verifiers check the baseline calculations, statistical results and source comparisons. The last command refreshes [`dashboard_validation.csv`](dashboard_validation.csv). The Markdown reports describe the reviewed snapshot and require a fresh review if the underlying data change.

## 4. Ten-minute dashboard presentation outline

| Time | Dashboard view | What to demonstrate |
|---|---|---|
| 0:00–1:00 | Landing page | Explain the 0.5% currency threshold and 1% equity loss threshold. Distinguish the frequency of a loss from its size. |
| 1:00–3:00 | Committee review | Trace the [2,499 pairs](analysis/risk_pairs.csv) to the [12 sensitivity checks](analysis/risk_checks.csv). Compare both rate sources on identical dates. |
| 3:00–4:30 | Correlations & betas | Switch between the two indices and return frequencies. Compare the currency and oil slopes, then inspect the [robust intervals](analysis/regression_results.csv). |
| 4:30–6:00 | Rolling trends | Compare the 2020 and 2026 oil episodes. Switch to consecutive sessions and explain why the [180-session windows](analysis/calendar_windows.csv) disappear. |
| 6:00–7:00 | Who moves first? | Compare the same-date and next-interval readings. Explain why a later US quote complicates execution. |
| 7:00–8:00 | Market conditions | Compare high and low volatility. Show how the [multiple-testing adjustment](analysis/regime_tests.csv) changes the strength of the evidence. |
| 8:00–9:00 | Stress Tests | Set both shocks to zero, then vary each driver. Explain how fitted changes differ from observed next-interval loss rates. |
| 9:00–10:00 | Data & methods | Show [NSE close checks](data_quality/nse_close_checks.csv) and [FX reconciliation](data_quality/fx_reconciliation.csv). Close with the proposed risk review and what a live test would require. |
