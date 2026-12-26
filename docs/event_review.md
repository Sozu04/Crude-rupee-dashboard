# AI-Assisted Event Research and Review (Day 5, Activity 1)

**Project** — Crude, Rupee and Nifty Correlation Dashboard  
**Market data** — 1 April 2016 to 18 December 2026 · 2,500 matched daily returns  
**Event coverage** — 8 November 2016 to 17 June 2026 · 24 events across five categories  
**Project records** — [Event register](../reports/analysis/events.csv) · [Evidence notes](event_review.csv) · [144 event comparisons](../reports/analysis/event_windows.csv)

> **Scope.** This review explains how the project connects historical events to changes in market relationships. Section 4 lists the source and interpretation caution for every dashboard marker. The before-and-after calculations describe how returns moved together around those dates. They cannot identify the cause of a change.

---

## 1. Purpose of the event research

The daily correlation between Brent USD and Nifty 50 was **+0.071** across the study. That small average hides substantial variation. The correlation over 60 matched returns reached **+0.725** in the window ending 18 March 2020 and **−0.493** in the window ending 10 July 2026.

USD/INR and Nifty 50 showed a different pattern. Their daily correlation was **−0.325**, and 2,374 of 2,441 rolling estimates were negative. Because a rise in USD/INR means a weaker rupee, a negative correlation indicates that rupee weakness tended to coincide with falling equity prices.

The event review asks when these relationships strengthened, weakened or reversed, and which public records help explain the circumstances. The [financial analysis](analysis.md) separately examines the frequency of a large equity loss after a currency move.

---

## 2. Period selection and comparison method

The [event register](../reports/analysis/events.csv) contains a retrospective selection of public events. The analysis covers **all 24 dates**. The examples below highlight unusually large changes, overlapping developments and periods when the sign differed across windows.

1. **Measure rolling extremes.** Compare [60- and 180-return correlations](../reports/analysis/rolling_correlations.csv) for three drivers against two indices. The [influence checks](../reports/analysis/rolling_anomalies.csv) remove one observation at a time from each minimum and maximum to see how much the result depends on one date.
2. **Identify months when oil and equities moved in opposite directions.** Among [127 monthly returns](../data/processed/monthly_returns.csv), Brent USD and Nifty 50 had opposite signs in 61 months. Ranking those months by the absolute product of their returns puts March 2026 first. Brent USD rose 70.89% while Nifty 50 fell 11.31%. This ranking highlights large joint moves and gives no evidence about which market moved first.
3. **Check the surrounding market conditions.** The [outlier report](../reports/data_quality/outliers.csv) flags 10 dates in March 2020 and eight in April. The [prior-volatility series](../reports/analysis/regime_history.csv) peaked on 16 April 2020 at 5.60 percentage points, the sample standard deviation of the preceding 20 matched Nifty 50 returns. All observations remain in the study.
4. **Apply the same comparison to each event.** [The event-window calculation](../src/sessions.py) takes the 20 matched returns strictly before the event date and the 20 strictly after it. It excludes the event date itself. The change equals the later Pearson correlation minus the earlier one. Five return series supply six driver–index pairs, giving 24 × 6 = **144 comparisons**.

The calculations use simple percentage returns, official NSE price indices and the main Federal Reserve USD/INR history. A matched interval can span more than one exchange session. Section 6 explains how that affects interpretation.

---

## 3. Financial relationships prioritised for investigation

### 3.1 Were the patterns similar across the two indices?

The table combines [full-period daily estimates](../reports/analysis/daily_betas.csv) with all 2,441 overlapping 60-return windows per pair. Each percentage is the share of windows with a negative correlation.

| Driver | Equity index | Daily correlation | 60-return low | 60-return high | Negative windows |
|---|---|---:|---:|---:|---:|
| Brent USD | Nifty 50 | +0.071 | −0.493 | +0.725 | 941 (38.5%) |
| Brent USD | Nifty 500 | +0.061 | −0.558 | +0.725 | 911 (37.3%) |
| Brent INR | Nifty 50 | +0.041 | −0.513 | +0.699 | 1,076 (44.1%) |
| Brent INR | Nifty 500 | +0.031 | −0.577 | +0.699 | 1,066 (43.7%) |
| USD/INR | Nifty 50 | −0.325 | −0.684 | +0.094 | 2,374 (97.3%) |
| USD/INR | Nifty 500 | −0.324 | −0.687 | +0.108 | 2,356 (96.5%) |

The exchange-rate relationship was usually negative for both indices, with occasional positive readings. Correlations with both oil measures changed sign. This makes it useful to examine episodes of falling global demand separately from periods of disrupted oil supply.

### 3.2 What changed around selected events?

All five examples use Nifty 50. Values are rounded to three decimals after calculating the change from the full-precision estimates. The [complete table](../reports/analysis/event_windows.csv) includes both indices and all three drivers.

| Event | Driver | Before | After | Change | Context to consider |
|---|---|---:|---:|---:|---|
| 30 Nov 2016 · OPEC supply agreement | USD/INR | −0.580 | +0.116 | +0.696 | The earlier window includes India’s 8 November banknote announcement. |
| 11 Mar 2020 · WHO pandemic assessment | Brent USD | +0.773 | +0.044 | −0.728 | The later window includes emergency US easing, the Indian lockdown announcement and an OPEC+ agreement. |
| 24 Feb 2022 · Invasion of Ukraine | USD/INR | −0.477 | −0.721 | −0.244 | The later window also includes an IEA stock release announcement and a Fed rate increase. |
| 18 Sep 2024 · Fed rate cut | Brent USD | +0.512 | −0.514 | −1.027 | This was the largest absolute change for all four oil–equity pairs. The announcement followed Indian trading. |
| 8 Apr 2026 · US–Iran ceasefire briefing | Brent USD | +0.292 | −0.388 | −0.680 | The earlier window includes the 11 March IEA agreement. Changes in supply expectations are one possible explanation. |

**Why the event label matters.** Around the November 2016 OPEC decision, the USD/INR correlation with Nifty 50 changed by +0.696, while the Brent USD correlation barely moved, from −0.190 to −0.191. Selecting an oil event alone would have given a misleading impression of which relationship changed most.

---

## 4. Event categories and source review

The dashboard groups the 24 entries into **oil (8)**, **US policy (8)**, **India (5)**, **geopolitics (2)** and **global health (1)**. The event date sets the chart marker. The link shows the publisher and publication date recorded in the project, which can be later than the decision or incident.

| Event date | Source and publication date | Reported fact | Interpretation caution |
|---|---|---|---|
| 8 Nov 2016 | [PMO · 8 Nov 2016](https://www.pmindia.gov.in/en/news_updates/historic-announcements-on-ending-corruption-and-black-money-by-pm/) | The PM announced the withdrawal of the existing ₹500 and ₹1,000 notes. | Indian trading had already ended when the evening announcement was made. |
| 30 Nov 2016 | [EIA · 9 Dec 2016](https://www.eia.gov/Todayinenergy/detail.php?id=29092) | OPEC members agreed to reduce production by roughly 1.2 million barrels a day. | The November decision, December report and January implementation refer to different dates. |
| 1 Jul 2017 | [PMO · 1 Jul 2017](https://www.pmindia.gov.in/en/news_updates/india-ushers-in-gst-amid-historic-midnight-session-of-parliament/) | GST took effect at midnight at the start of July. | The launch fell on Saturday. The study adds no artificial Saturday close. |
| 19 Dec 2018 | [Fed · 19 Dec 2018](https://www.federalreserve.gov/newsevents/pressreleases/monetary20181219a.htm) | The FOMC raised its target range to 2.25–2.50%. | The announcement came after the Indian close. |
| 31 Jul 2019 | [Fed · 31 Jul 2019](https://www.federalreserve.gov/newsevents/pressreleases/monetary20190731a.htm) | The FOMC lowered its target to 2.00–2.25%. | The direction of the rate change alone cannot establish portfolio flows. |
| 14 Sep 2019 | [EIA · 23 Sep 2019](https://www.eia.gov/TODAYinENERGY/detail.php?id=41413) | An attack damaged Saudi oil facilities on 14 September. | The EIA published its account nine days after the attack. |
| 11 Mar 2020 | [WHO · 11 Mar 2020](https://www.who.int/news-room/speeches/item/who-director-general-s-opening-remarks-at-the-media-briefing-on-covid-19---11-march-2020) | WHO characterised COVID-19 as a pandemic. | The assessment date does not establish when the economic shock began. |
| 15 Mar 2020 | [Fed · 15 Mar 2020](https://www.federalreserve.gov/newsevents/pressreleases/monetary20200315a.htm) | The FOMC lowered its target range to 0–0.25%. | The Sunday announcement shares a window with the pandemic assessment. |
| 24 Mar 2020 | [PMO · 24 Mar 2020](https://www.pmindia.gov.in/en/news_updates/pm-calls-for-complete-lockdown-of-entire-nation-for-21-days/) | The PM announced a national lockdown lasting 21 days. | Implementation began at midnight after the announcement. |
| 12 Apr 2020 | [OPEC · 12 Apr 2020](https://opec.org/pr-detail/310-12-apr-2020.html) | Producers agreed to an initial cut of 9.7 million barrels per day starting in May. | The agreement preceded the start of production cuts in May. |
| 20 Apr 2020 | [EIA · 27 Apr 2020](https://www.eia.gov/TodayinEnergy/detail.php?id=43495) | Front-month WTI futures traded below zero on 20 April. | The dashboard tracks Brent spot. The negative price applied to WTI futures. |
| 3 Nov 2021 | [Fed · 3 Nov 2021](https://www.federalreserve.gov/newsevents/pressreleases/monetary20211103a.htm) | The Fed announced smaller monthly net asset purchases. | Slower purchases can still increase the stock of assets held. |
| 24 Feb 2022 | [UN · 24 Feb 2022](https://www.un.org/sg/en/content/highlight/2022-02-24.html) | The UN discussed the start of large-scale Russian military operations in Ukraine. | The observed market moves coincided with the event. Other shocks also occurred. |
| 1 Mar 2022 | [IEA · 1 Mar 2022](https://www.iea.org/news/iea-member-countries-to-make-60-million-barrels-of-oil-available-following-russias-invasion-of-ukraine) | The IEA announced an initial commitment of 60 million barrels. | The figure records the initial commitment. Later totals can differ. |
| 16 Mar 2022 | [Fed · 16 Mar 2022](https://www.federalreserve.gov/newsevents/pressreleases/monetary20220316a.htm) | The Fed lifted the target range to 0.25–0.50%. | Energy supply disruptions also occurred during this period. |
| 1 Apr 2022 | [IEA · 22 Apr 2022](https://www.iea.org/news/an-update-on-member-countries-contributions-to-iea-collective-actions) | IEA members agreed to make another 120 million barrels available. | The date marks the decision. The contribution update was published later. |
| 15 Jun 2022 | [Fed · 15 Jun 2022](https://www.federalreserve.gov/newsevents/pressreleases/monetary20220615a.htm) | The US target range became 1.50–1.75%. | The upper bound gives the new rate ceiling. It does not measure the size of the rise. |
| 26 Jul 2023 | [Fed · 26 Jul 2023](https://www.federalreserve.gov/newsevents/pressreleases/monetary20230726a.htm) | The US target range became 5.25–5.50%. | The event label gives the upper bound. The statement specifies the full range. |
| 18 Sep 2024 | [Fed · 18 Sep 2024](https://www.federalreserve.gov/newsevents/pressreleases/monetary20240918a.htm) | The Fed cut its target range by 50 basis points. | The decision came after the Indian market closed. |
| 9 Apr 2025 | [PIB · 9 Apr 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2120509) | The RBI reduced its repo rate by 25 basis points to 6%. | The dated PIB release is the source retained after the alternate share link failed. |
| 6 Jun 2025 | [PIB · 6 Jun 2025](https://www.pib.gov.in/PressNoteDetails.aspx?ModuleId=3&NoteId=154573&id=154573&lang=2&reg=48) | The RBI cut its repo rate by 50 basis points to 5.50%. | The cut was 50 basis points. The resulting rate was 5.50%. |
| 11 Mar 2026 | [IEA · 11 Mar 2026](https://www.iea.org/news/iea-member-countries-to-carry-out-largest-ever-oil-stock-release-amid-market-disruptions-from-middle-east-conflict) | IEA members agreed to make 400 million barrels available. | The agreement records a commitment. Delivery can occur later. |
| 8 Apr 2026 | [UN · 8 Apr 2026](https://www.un.org/sg/en/content/highlight/2026-04-08.html) | The UN briefing discussed the announcement of a two-week US–Iran ceasefire. | The date marks the UN briefing. It does not identify the cause of an equity move. |
| 17 Jun 2026 | [EIA · 15 Jul 2026](https://www.eia.gov/todayinenergy/detail.php?id=67865) | The US and Iran signed an agreement seeking to restore shipping through Hormuz. | The agreement alone cannot establish that shipping returned to normal. |

---

## 5. Evidence standards and AI verification

- **Reported facts.** The [review CSV](event_review.csv) records the event date, publisher domain, publication date, factual summary and review note. The [event register](../reports/analysis/events.csv) provides the corresponding link, category and economic context. Join `event_date` to `date`.
- **Observed results.** The numerical comparisons come from the [compiled prices](../data/processed/compiled.csv). The [statistical verifier](../src/verify_statistics.py) checks the event windows and rolling extremes. The [research verifier](../src/verify_research.py) checks the dates, source domains and presence of evidence notes.
- **Possible explanations.** Codex assisted with event discovery, summaries and the checking code. A common demand shock could depress oil and equities together. A fall in oil prices could also help importers by reducing costs. These explanations require evidence beyond the correlations. The [AI usage note](AI_usage.md) documents specific corrections and limitations.

One example shows why the instrument and dates matter. The EIA article published on 27 April 2020 described **WTI futures** trading below zero on 20 April. The review keeps 20 April as the marker and identifies WTI explicitly. The Brent spot series used in the dashboard stays unchanged.

---

## 6. Selection and interpretation limitations

1. **Calendar coverage.** The main Fed series provides 2,441 complete 60-return windows and 2,321 complete 180-return windows on matched dates. Requiring consecutive NSE sessions leaves [15 short windows and no long windows](../reports/analysis/calendar_windows.csv). A weekend announcement may fall inside the first subsequent matched return.
2. **Overlapping events.** The 20 returns following the WHO assessment also cover several policy announcements. Shared observations make it difficult to separate the contribution of each event. Short windows can also produce large changes in correlation.
3. **Selection after observing the data.** The register is selective. Examining the largest changes across 144 comparisons can favour striking coincidences. The two indices also share constituents, which limits the independence of their evidence.
4. **Publication timing.** A later report can establish what happened earlier. It cannot establish what a trader knew at the Indian close. The offline checks verify the saved records and arithmetic. They do not detect later changes to publisher pages.

**Use in the dashboard.** In **Rolling trends**, use **Event markers** to filter categories and **Explore a historical event** to compare the two windows with the wider trend. Check the source date and caution above before using the event to explain a chart.
