# Crude, Rupee and Nifty Correlation Dashboard

## Video Demonstration

10-Minute Dashboard Presentation: [Watch Presentation](https://drive.google.com/file/d/1OYW1eA1tMya_iXxaikrctoPn7WPUa9Ri/view?usp=drive_link)

**A Nifty 50 loss of at least 1% followed 17.1% of sharp rupee declines, compared with 9.6% of other observations.** A sharp rupee decline means USD/INR rose by at least 0.5%. The outcome is measured over the next interval with complete market data.

This Python, Streamlit and Plotly dashboard examines how Brent crude, USD/INR and Indian equities moved together. It lets an investment committee compare two exchange-rate sources, inspect historical events and test hypothetical oil and currency shocks.

| Study at a glance | Coverage |
|---|---|
| Study period | 1 April 2016 to 18 December 2026, the last common price date |
| Main dataset | [2,501 matched dates × 6 columns](data/processed/compiled.csv) using the Federal Reserve rate |
| Indian reference dataset | [2,528 matched dates × 6 columns](data/processed/india_reference.csv) using RBI and FBIL rates |
| Simple percentage returns | [Daily](data/processed/daily_returns.csv) 2,500 · [Weekly](data/processed/weekly_returns.csv) 559 · [Monthly](data/processed/monthly_returns.csv) 127 · [Annual](data/processed/annual_returns.csv) 9 |
| Research outputs | 33 analysis tables, [24 historical events](reports/analysis/events.csv) and 19 dashboard test scenarios |

### Main analytical questions

1. How closely do oil and currency returns move with the Nifty 50 and Nifty 500 at each frequency?
2. How much do those relationships change across 60- and 180-return windows, and what happens when every NSE session must be present?
3. Do oil or currency changes precede equity moves by 1–20 trading sessions?
4. Do the relationships differ when oil prices rise, the rupee weakens or equity volatility increases?
5. Does pricing Brent in rupees change the estimated sensitivity of Indian equities?
6. Does the higher frequency of large equity losses persist when Indian reference rates replace the Fed rate on identical dates?

---

## 1. Financial series and public data sources

| Series | Unit | Publisher and saved input | Valid observations | Matched dates |
|---|---|---|---:|---:|
| Brent USD | USD per barrel | [EIA Europe Brent spot FOB](https://www.eia.gov/dnav/pet/hist/RBRTED.htm) · [Raw table](data/raw/brent.csv) | 2,724 | 2,501 |
| USD/INR | INR per USD | [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/hist/dat00_in.htm) · [Raw table](data/raw/fx.html) | 2,677 | 2,501 |
| Nifty 50 | Price index points | [NSE daily reports](https://www.niftyindices.com/reports/daily-reports) · [Exchange archive](data/raw/nse_reports.zip) | 2,660 | 2,501 |
| Nifty 500 | Price index points | NSE daily reports · [Dated report ledger](data/raw/nse_sessions.csv) | 2,660 | 2,501 |
| Brent INR | INR per barrel | Same-date Brent USD × USD/INR, rounded to six decimals | Derived | 2,501 |
| USD/INR comparison | INR per USD | [RBI](https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx) and [FBIL](https://www.fbil.org.in/) · [Rate reconciliation](reports/data_quality/fx_reconciliation.csv) | 2,580 | 2,528 |

The Indian series uses 1,685 RBI quotes and 895 additional FBIL observations. The two official sources agree on 1,134 overlapping dates. Both datasets use the same NSE price indices, which exclude reinvested dividends. The [source inventory](data/raw/reference_manifest.csv) records collection dates, original URLs, file sizes and checksums.

---

## 2. Project structure

```text
crude-rupee-nifty-dashboard/
├── data/
│   ├── raw/                # Publisher snapshots, NSE archive and source records
│   ├── interim/            # 8 CSVs with cleaned inputs, calendars and aligned prices
│   └── processed/          # 7 CSVs with main and Indian reference prices and returns
├── src/                    # Data readers, calculations, builds and verification
├── dashboard/              # Streamlit application, Plotly charts and interaction tests
├── reports/
│   ├── data_quality/       # 17 audit CSVs and a JSON summary
│   ├── analysis/           # 33 analysis CSVs
│   ├── dashboard_validation.md
│   ├── documentation_qa.md
│   └── *.csv               # Saved validation records
├── docs/                   # Methodology, dictionaries, event evidence and AI disclosure
├── requirements.txt        # Pinned Python dependencies
├── README.md
└── .gitignore
```

---

## 3. Environment setup and dashboard launch

Use Python 3.12 or newer. Run these PowerShell commands from the project root, the folder containing [`requirements.txt`](requirements.txt). The local Windows build was tested with Python 3.15.3.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit. Press **Ctrl+C** to stop the server. The app reads the bundled files offline after installation. It needs no API key. For Streamlit hosting, use [`dashboard/app.py`](dashboard/app.py) as the entry point.

### Explore the dashboard

The landing page keeps the full-study finding visible while the research controls change the detailed views.

| View | What to try |
|---|---|
| **Committee review** | Check the loss counts, switch indices and compare the two currency sources on identical dates. |
| **Correlations & betas** | Toggle the six driver–index pairs between correlation and beta. The full 5 × 5 matrix stays on correlation. Hover for sample sizes and expand the reliability checks. |
| **Rolling trends** | Switch between matched dates and consecutive sessions. Filter the event markers and inspect a correlation before and after an event. |
| **Who moves first?** | Compare lag 0 with +1. A positive lag places the driver first. Switch calendars to see how gaps affect the number of pairs. |
| **Market conditions** | Compare groups defined from prior returns. Check the adjusted p-values before interpreting a difference. |
| **Stress Tests** | Start with zero shocks, then change Brent USD or USD/INR. The combined model shows each contribution and the total change relative to zero shocks. |
| **Data & methods** | Read the 11 methodology questions, inspect the selected prices and download the data, dictionary and source checks. |

---

## 4. Rebuild the datasets and verify the results

The saved outputs are ready to explore. To regenerate them from the bundled inputs, run the following commands from the same folder.

```powershell
.\.venv\Scripts\python.exe -m src.build
.\.venv\Scripts\python.exe -m src.verify
.\.venv\Scripts\python.exe -m src.verify_statistics
.\.venv\Scripts\python.exe -m src.verify_research
.\.venv\Scripts\python.exe dashboard/test_dashboard.py
```

| Script | What it does |
|---|---|
| [`src.build`](src/build.py) | Reads the raw snapshots and event register. Regenerates prices, returns, quality reports and statistical tables. |
| [`src.verify`](src/verify.py) | Recomputes return dates, correlations, betas, rolling estimates, lag direction and headline counts using the Python standard library. |
| [`src.verify_statistics`](src/verify_statistics.py) | Checks calendar gaps, confidence intervals, regression diagnostics, event comparisons and influential dates. |
| [`src.verify_research`](src/verify_research.py) | Verifies source records, Indian rates, common-date comparisons, market-condition labels and event evidence. |
| [`dashboard/test_dashboard.py`](dashboard/test_dashboard.py) | Runs Streamlit AppTest and refreshes the `reports/dashboard_validation.csv` after the assertions pass. |

Keep the NSE archive and its session ledger together. For an optional online recheck, `python -m src.nse` fetches the recorded reports into a separate archive. Run `python -m src.download` in a separate working copy if refreshing EIA and Fed snapshots. Extending the study also requires updated NSE reports, Indian rates and source checksums.

---

## 5. Methodological boundaries and limitations

- **Date alignment.** Of 2,803 dates with at least one main input, [302 lacked a complete set](reports/data_quality/excluded_dates.csv). The build uses observed prices without forward-filling or interpolation.
- **Daily and period returns.** Calculate `100 × (current level / previous level − 1)`. The main daily series retains [147 multi-session intervals](reports/data_quality/multi_session.csv). Weekly, monthly and annual changes use the last matched price of each completed Friday-ending week, calendar month or calendar year. The nine annual observations cover 2017–2025.
- **Rolling coverage.** The Fed sample supplies 2,441 matched 60-return windows. Requiring consecutive NSE sessions leaves [15 Fed windows and 76 Indian windows](reports/analysis/calendar_windows.csv). Neither source has an uninterrupted 180-return window.
- **Oil conversion and unusual moves.** Brent INR measures a converted spot cost and excludes freight, taxes and local pricing differences. The study retains all [37 flagged dates](reports/data_quality/outliers.csv).
- **Timing and inference.** The New York currency quote follows the Indian close. The alert thresholds were selected after exploring historical data. Short event windows can overlap, and correlation cannot establish causation or trading profitability.

---

## 6. Key findings

### What the investment committee can use

**Loss frequency.** A Nifty 50 loss of at least 1% followed [25 of 146 alerts and 226 of 2,353 other observations](reports/analysis/risk_checks.csv). The gap was 7.52 percentage points. Of the 146 alerts, only 72 were followed by any decline. The [individual pairs](reports/analysis/risk_pairs.csv) show why loss size and market direction are separate questions.

**Source sensitivity.** The [common-date comparison](reports/analysis/currency_source_results.csv) holds 2,071 opportunities fixed. The gap was +7.83 percentage points with Fed rates and +4.13 with RBI/FBIL. The Indian 95% interval spans −2.26 to +10.95 points. Both sources triggered together on [47 dates](reports/analysis/currency_source_gaps.csv). [Waiting one extra session](reports/analysis/currency_timing.csv) weakened the result for both.

**Oil and currency exposure.** [Daily correlations](reports/analysis/daily_betas.csv) with USD/INR were −0.325 for Nifty 50 and −0.324 for Nifty 500. Nifty 50 correlations with dollar and rupee Brent were +0.071 and +0.041. The [60-return Brent USD correlation](reports/analysis/rolling_anomalies.csv) ranged from −0.493 to +0.725. The USD/INR relationship with Nifty 50 weakened to [−0.061 one matched interval ahead](reports/analysis/lead_lag.csv).

**Committee recommendation.** After a sharp rupee decline, stress-test a 1% Nifty 50 loss against the portfolio’s risk budget and review existing protection. Test any automatic hedge with fresh, timestamped observations and realistic execution costs before adopting it.


