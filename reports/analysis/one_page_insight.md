# Investment insight brief | Crude, rupee and Nifty

**Investment Committee** · 1 April 2016 – 18 December 2026 · [2,501 matched price dates](../../data/processed/compiled.csv)

**A Nifty 50 loss of at least 1% followed 17.1% of sharp rupee declines, compared with 9.6% of other observations.** The evidence supports a review of downside exposure. It is too sensitive to the exchange-rate source to justify an automatic hedge.

[Simple price returns](../../docs/returns.md) · 2,500 daily · 559 weekly · 127 monthly · 9 annual

## A. Research question

When the rupee weakens sharply (USD/INR rises by at least 0.5%), does the risk of a large equity loss increase in the next matched interval? Does Brent crude give a comparable warning?

## B. Key findings

- **Loss size matters.** A loss of at least 1% followed [25 of 146 alerts versus 226 of 2,353 other observations](risk_checks.csv). The gap was 7.52 percentage points ([95% interval](../data_quality/quality.json) +1.16 to +14.56). Excluding 2020 left a 6.84-point gap. The index fell by any amount after just 72 alerts (49.3%).
- **The rupee tracked both indices more closely than oil.** [Daily correlations](daily_betas.csv) with USD/INR were −0.325 for Nifty 50 and −0.324 for Nifty 500. Nifty 50 correlations with dollar and rupee Brent were +0.071 and +0.041. After rises of at least 3% in those oil prices, the corresponding loss rates were 12.6% and 13.0%.
- **The link weakened with a delay.** The USD/INR correlation with Nifty 50 weakened to [−0.061 one matched interval ahead](lead_lag.csv). Together, dollar Brent and USD/INR explained [11% of same-date Nifty 50 return variation](regression_diagnostics.csv).
- **The currency source changes the result.** On [2,071 identical opportunities](currency_source_results.csv), the estimated loss-rate gap was +7.83 points with Fed rates and +4.13 with RBI/FBIL. The Indian 95% interval spans −2.26 to +10.95 points, including zero. Only [47 alert dates](currency_source_gaps.csv) overlapped.

## C. Historical event evidence

[Monthly returns](../../data/processed/monthly_returns.csv) show opposite oil moves during two equity sell-offs. In March 2020, as the pandemic spread, dollar Brent fell 71.1% and Nifty 50 fell 23.2%. In March 2026, amid oil supply concerns, Brent rose 70.9% while Nifty 50 fell 11.3%.

Around the September 2024 Fed rate cut, the Brent–Nifty 50 correlation reversed from +0.512 to −0.514 across [20 matched returns on either side](event_windows.csv). These [episodes](../../docs/event_review.md) show why a fixed oil correlation can mislead. Timing alone cannot establish causation.

## D. Committee recommendation

After a sharp rupee decline, stress-test a 1% Nifty 50 fall against the portfolio’s risk budget and review existing protection. Test any proposed hedge on fresh, timestamped quotes and include execution costs before adopting a rule.

## E. Limitations

The thresholds were chosen after examining the data. [147 matched intervals](../data_quality/multi_session.csv) span multiple NSE sessions. The New York quote follows the Indian close, and [waiting one more session](currency_timing.csv) weakened the result for both rate sources.
