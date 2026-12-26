"""Explain the headline, the two data sources and the active research filters."""
import pandas as pd
import streamlit as st

from dashboard.research import download
from src.analysis import FX, N50, N500, USD
from src.paths import ANALYSIS, PROCESSED, QUALITY, ROOT, RAW
from src.reference_study import FEEDS


def headline_guide(main, quality):
    lo, hi = quality["gap_interval"]
    cases = int(main["Signals"] + main["Other"])
    st.html(f"""
        <h3>How did we calculate {main['Risk %']:.1f}% vs {main['Other %']:.1f}%?</h3>
        <div class="study-callout"><strong>What the percentages mean</strong> · They show how often
        the Nifty 50 lost at least 1% over the next matched interval. The headline always uses the
        full Federal Reserve sample, even when you change the research filters.</div>
        <div class="method-counts">
          <div><span>USD/INR rose at least 0.5%</span><strong>{main['Risk %']:.1f}%</strong>
            {int(main['Losses']):,} losses in {int(main['Signals']):,} alerts</div>
          <div><span>All other dates</span><strong>{main['Other %']:.1f}%</strong>
            {int(main['Other losses']):,} losses in {int(main['Other']):,} cases</div>
          <div><span>Difference in loss rates</span><strong>{main['Gap pp']:+.1f} points</strong>
            95% interval from {lo:+.1f} to {hi:+.1f} points</div>
        </div>
    """)
    with st.expander(f"01 · How did {quality['matched']:,} prices become {cases:,} comparisons?", expanded=True):
        st.markdown(f"""
1. **Calculate returns.** The first shared close is the starting price. The remaining
   {quality['matched']-1:,} closes give us percentage changes.
2. **Pair each currency move with the next Nifty 50 return.** The last currency move has no following
   return. That leaves **{cases:,} pairs**. The next shared close can be several trading sessions away.
3. **Separate the alerts.** A rise of 0.5% or more in USD/INR means the rupee weakened sharply.
   Other dates include smaller rises, unchanged rates and a stronger rupee.
4. **Count losses of 1% or more in each group.** Divide each loss count by its group size and multiply
   by 100. Subtracting the unrounded rates gives **{main['Gap pp']:.1f} percentage points**.

To check the estimate, we resampled blocks of 20 consecutive pairs 3,000 times. This keeps some
clustering of volatile days. The middle 95% of the resulting gaps ranged from **{lo:.1f} to {hi:.1f}
points**. We explored the thresholds using these same observations.

In **risk_pairs.csv**, each row shows the currency date, its move and the next equity return.
The `shock` and `loss` columns identify alerts and large losses.
""")

    with st.expander("02 · Does the result hold with Indian exchange rates?"):
        results = pd.read_csv(ANALYSIS / "currency_source_results.csv")
        matched = results[results.equity == N50].set_index("source")
        gap = pd.read_csv(ANALYSIS / "currency_source_gaps.csv").set_index("equity").loc[N50]
        india = matched.loc[FEEDS[1]]
        st.markdown(f"""
The Fed measures USD/INR at noon in New York, after India closes. Indian reference rates are measured
at a different time. To isolate the choice of rate, we required the same three consecutive closes
for both sources. That left **{int(gap.pairs):,} observations**. The Nifty 50 return and the alert
threshold stayed fixed. Both sources triggered an alert on **{int(gap.shared_alerts)} of the same dates**.
""")
        st.dataframe(pd.DataFrame({
            "Exchange rate": matched.index,
            "After alert": matched.alert_pct.map(lambda x: f"{x:.1f}%"),
            "Other dates": matched.other_pct.map(lambda x: f"{x:.1f}%"),
            "Gap (points)": matched.gap_pp.map(lambda x: f"{x:+.1f}"),
            "95% interval (points)": [f"{r.low_pp:+.1f} to {r.high_pp:+.1f}" for r in matched.itertuples()],
        }), hide_index=True, width="stretch")
        if india.low_pp <= 0 <= india.high_pp:
            st.markdown("The Indian interval includes zero. These observations leave uncertainty about "
                        "whether the loss rate is higher after an Indian currency alert.")
        st.markdown(f"The estimated difference between the two gaps was **{gap.fed_minus_india_pp:+.1f} "
                    f"points**. The paired 95% interval ran from {gap.low_pp:+.1f} to {gap.high_pp:+.1f} points.")
        timing = pd.read_csv(ANALYSIS / "currency_timing.csv")
        timing = timing[timing.equity == N50].pivot(index="source", columns="extra_sessions", values="gap_pp")
        st.markdown(f"""
**What if we wait one more session?** This test needs four consecutive closes. It compares the next
interval with the one after it using identical alert dates. The Fed gap went from
{timing.at[FEEDS[0], 0]:+.1f} to {timing.at[FEEDS[0], 1]:+.1f} points. The Indian gap went from
{timing.at[FEEDS[1], 0]:+.1f} to {timing.at[FEEDS[1], 1]:+.1f} points. See **Committee review** for
both indices and the uncertainty intervals.
""")


def source_guide(prices, quality, calendar):
    coverage = pd.read_csv(QUALITY / "coverage.csv")
    counts = coverage.set_index("series")["valid"]
    rates = pd.read_csv(QUALITY / "fx_reconciliation.csv")
    nse = pd.read_csv(QUALITY / "nse_close_checks.csv")
    inventory = pd.read_csv(QUALITY / "source_integrity.csv")
    collected = pd.to_datetime(inventory.loc[inventory.file.str.startswith("references/"), "collected_ist"]).max()
    refreshed = pd.Timestamp(quality["refresh"])
    with st.expander("03 · Where did the prices come from and when were they collected?"):
        st.markdown(f"""
**Federal Reserve currency sample** · {len(prices):,} shared closes from {prices.index[0]:%d %B %Y} to
{prices.index[-1]:%d %B %Y}. We assembled the study on {refreshed:%d %B %Y, %H:%M IST}.
The Fed and EIA snapshots were collected on {inventory.set_index('file').at['fx.html', 'collected_ist']}.

- **Brent USD** uses {counts[USD]:,} [EIA Brent spot prices](https://www.eia.gov/dnav/pet/hist/RBRTED.htm) in dollars per barrel.
- **USD/INR** uses {counts[FX]:,} [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/hist/dat00_in.htm) quotes in rupees per dollar.
- **Nifty 50 and Nifty 500** come directly from [NSE daily reports](https://www.niftyindices.com/reports/daily-reports). We read {counts[N50]:,} Nifty 50 closes and {counts[N500]:,} Nifty 500 closes. These price indices track quoted market moves and exclude reinvested dividends. Both currency samples use the same NSE values.
- **Brent INR** equals Brent USD multiplied by that dataset’s USD/INR rate. It excludes freight, taxes and local pricing differences.

The table shows the four original feeds before alignment.
""")
        st.dataframe(coverage, hide_index=True, width="stretch")
        overlap = rates.dropna(subset=["RBI", "FBIL"])
        reports = nse.dropna(subset=["nse_close"]).Date.nunique()
        sessions = nse.drop_duplicates("Date")
        alternates = sessions[sessions.file.str.startswith("Pr")]
        weekends = pd.to_datetime(sessions.Date).dt.dayofweek.ge(5).sum()
        st.markdown(f"""
**How were the NSE closes checked?**

The archive contains **{reports:,} official NSE reports**, including {weekends:,} weekend sessions.
We read the closing value for each index and checked the previous close using the reported point change
or the exchange’s previous-close field. **{nse.status.eq('Agrees').sum():,} comparisons passed**.
The first date for each index has no earlier observation in the study.

**Why did we use {len(alternates)} alternative NSE reports?** The usual snapshot was unavailable
on 20 June 2016. On 13 March 2023 its point change implied the wrong previous close. The 6, 10
and 11 April 2023 snapshots had ambiguous date labels. For these five dates we used the closing
values in NSE’s separate daily equity price reports. No missing prices were estimated.

Look up the session date in **NSE report index** below for the original exchange link and file checksum.

**Indian reference dataset** · {int(calendar['India complete'].sum()):,} shared closes. Reference files collected
on {collected:%d %B %Y}.

- The [RBI archive](https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx) supplied {rates.RBI.count():,}
  rates. [FBIL](https://www.fbil.org.in/) supplied {rates.source.eq('FBIL').sum():,} additional dates.
  The two feeds agreed on {len(overlap):,} overlapping dates.
- Both panels use the same NSE price indices. Changing USD/INR can change which dates qualify as
  alerts, the rupee value of Brent and the set of shared trading dates.
""")
    with st.expander("04 · Why are there missing days and how do unusual moves affect the study?"):
        st.markdown(f"""
The Fed sample excluded **{quality['excluded']:,} dates** missing at least one input. Holidays and
publication schedules differ. Carrying an old price forward could create a false zero return.

**{quality['multi_session']:,} intervals** between shared closes span multiple NSE sessions.
Both samples use **{len(calendar):,} observed exchange sessions** through the last shared close,
including special weekend sessions. A missing shared price breaks the return on that date and the next.

We kept the **{quality['flags']:,} dates** where an absolute return exceeded four times its series’
sample standard deviation. **Rolling trends** shows how removing one influential pair changes a
reading. **Committee review** also checks the result after removing 2020.
""")
    with st.expander("05 · Which sources disagreed and which values did we keep?"):
        issues = pd.read_csv(QUALITY / "fx_discrepancies.csv")
        st.markdown(f"The secondary [Zenodo archive](https://zenodo.org/records/22228722) disagreed on "
                    f"**{len(issues)} of {rates.archive_difference.count():,} comparable dates**. "
                    "We kept the official rates. The archive only serves as a cross-check. "
                    "The difference column subtracts the archive value from the official rate.")
        st.dataframe(issues, hide_index=True, width="stretch")


def analysis_guide(source):
    with st.expander("06 · How do we calculate daily, weekly, monthly and annual returns?"):
        st.markdown("""
Prices can trend together for years. To compare movements we calculate **100 × (current price /
previous price − 1)**. A rise from 100 to 102 gives a 2% return.

Daily returns link successive shared closes. For Friday-ending weeks, calendar months and calendar years
we use the last shared close in each completed period. We drop an incomplete final period.
The time horizon controls **Correlations & betas**. The other analytical tabs use daily returns.
""")
    with st.expander("07 · What do the heatmaps, betas and reliability checks measure?"):
        st.markdown("""
**Correlation** measures linear co-movement from −1 to +1. A positive value means the two returns tend
to move together. A negative value means they tend to move in opposite directions. A value near zero
suggests a weak linear link. The 5×5 map includes every series. A two-sided test compares each pair
with zero correlation. The 95% Fisher intervals assume independent observations.

**Beta** estimates the change in index return for a one percentage point increase in a driver return.
The first heatmap fits each driver separately with an intercept. The joint regression holds the
other driver fixed when estimating an oil or currency slope.

**Regression checks** use at least 30 observations. HC3 allows for uneven error variance.
Newey–West also accounts for dependence over five return intervals. We check residuals for serial
dependence, unequal variance and departures from normality. A small p-value alone cannot establish
economic importance.
""")
    with st.expander("08 · Why do some rolling lines disappear and how are leads measured?"):
        windows = pd.read_csv(ANALYSIS / "calendar_windows.csv")
        stats = windows[(windows.source == source) & (windows.driver == FX) &
                        (windows.equity == N50)].set_index("window")
        lags = pd.read_csv(ANALYSIS / "calendar_lags.csv")
        lag = lags[(lags.source == source) & (lags.driver == FX) & (lags.equity == N50) & (lags.lag == 1)].iloc[0]
        st.markdown(f"""
**{source} · full study · USD/INR and Nifty 50**. With consecutive sessions there are
**{int(stats.at[60, 'single_returns']):,} single-session returns**, **{int(stats.at[60, 'windows']):,}**
complete 60-return windows and **{int(stats.at[180, 'windows']):,}** complete 180-return windows.
A missing return interrupts a window. A narrower date filter can reduce the count.

**Matched dates** counts the most recent 60 or 180 shared returns, some spanning multiple sessions.
Neighbouring windows overlap. The committee table averages 60-return correlations ending within the
last ten years.

**Lag +1** compares a driver return with the next equity return. We shift on the observed calendar
before dropping missing pairs. That leaves **{int(lag.n):,} pairs** and a correlation of **{lag.r:+.3f}**
in this full-study comparison. Lag −1 puts the equity first. Zero compares the same date.
Searching many lags can produce apparent peaks by chance.
""")
    with st.expander("09 · How do we test market conditions without using future returns?"):
        name = "india_regime_tests.csv" if source == FEEDS[1] else "regime_tests.csv"
        tests = pd.read_csv(ANALYSIS / name)
        st.markdown(f"""
The first table in **Market conditions** uses the 20 matched returns preceding each date. Oil and
currency trends use compounded changes. Volatility compares the prior Nifty 50 standard deviation
with the median of earlier windows. The first 20 dates lack trend labels and the first 40 lack
volatility labels.

For **{source}** we resampled blocks of 20 labelled rows 2,000 times. After the Holm adjustment for
multiple tests, **{int(tests.holm_p.lt(.05).sum())} of {len(tests)}** differences met the 5% threshold.
This leaves uncertainty about whether the correlations change across conditions.

The second table groups the selected dates by same-day direction and volatility relative to the
selected sample median. It describes the period after the fact.
""")
    with st.expander("10 · How does the hypothetical stress test differ from an observed loss?"):
        st.markdown("""
**Stress Tests** fits daily index returns against oil alone, currency alone or both together in
the selected window. Multiply each slope by its hypothetical move and add the contributions.
The intercept cancels when comparing with zero shocks. The result is a fitted same-day change in
percentage points. R² describes the share of historical variation the model explains.

The approximate 95% intervals use HC1 standard errors for changing variance and include covariance
between slopes. They measure estimation uncertainty and omit serial dependence and future market
surprises. The headline counts actual losses in the following matched interval.
""")
    with st.expander("11 · How did we check AI-assisted research and what can the results tell us?"):
        reviews = pd.read_csv(ROOT / "docs" / "event_review.csv")
        st.markdown(f"""
Codex helped research historical events and write the calculations. Each of the **{len(reviews)} events**
has a source, publication date and review note. For example, the April 2020 negative price involved
WTI futures. The study uses Brent spot. The event comparison omits the event date and uses 20 matched
returns on either side. Nearby events may share many observations.

Separate calculations checked the alert counts, source dates, uncertainty intervals and market
classifications. The comparison with Indian rates weakened the evidence for using a fixed alert.

The New York quote follows the Indian close and publication may come later. The two indices share
stocks. These historical associations cannot establish cause or guarantee future returns.
A live decision would require time-stamped prices, trading costs and tests on fresh data.
""")


def show_methods(prices, quality, main, source, selection, calendar):
    with st.container(key="methodguide"):
        headline_guide(main, quality)
        source_guide(prices, quality, calendar)
        analysis_guide(source)

    st.subheader("Prices in your selected window")
    st.caption(f"{source} · {selection.index[0]:%d %b %Y} – {selection.index[-1]:%d %b %Y} · "
               f"Showing the last {min(len(selection), 10)} of {len(selection):,} matched closes. "
               "The prices are daily levels regardless of the return frequency.")
    st.dataframe(selection.tail(10), width="stretch")
    st.download_button("Download prices for this window", selection.to_csv(),
                       "india_selected_prices.csv" if source == FEEDS[1] else "fed_selected_prices.csv",
                       mime="text/csv")

    st.subheader("Full-study downloads")
    st.caption("These files cover the saved study. The date and source selectors only change the preview above.")
    left, middle, right = st.columns(3)
    with left:
        st.markdown("**Prices and definitions**")
        download(PROCESSED / "compiled.csv", "compiled.csv")
        download(PROCESSED / "india_reference.csv", "Download Indian reference prices")
        download(ROOT / "docs" / "data_dictionary.csv", "Data dictionary")
        download(QUALITY / "source_integrity.csv", "Source inventory and checksums")
    with middle:
        st.markdown("**Headline and comparisons**")
        download(ANALYSIS / "risk_pairs.csv", "risk_pairs.csv")
        download(ANALYSIS / "risk_checks.csv", "Loss-rate checks")
        download(ANALYSIS / "currency_source_results.csv", "Same-date comparison")
        download(ANALYSIS / "currency_source_gaps.csv", "Differences between sources")
        download(ROOT / "docs" / "event_review.csv", "Download 24 event evidence notes")
        download(ROOT / "docs" / "AI_usage.md", "AI verification note")
    with right:
        st.markdown("**Data quality**")
        download(QUALITY / "excluded_dates.csv", "excluded_dates.csv")
        download(QUALITY / "outliers.csv", "outliers.csv")
        download(RAW / "nse_sessions.csv", "NSE report index")
        download(QUALITY / "nse_close_checks.csv", "NSE closes and source links")
        download(QUALITY / "fx_reconciliation.csv", "RBI and FBIL reconciliation")
        download(QUALITY / "fx_discrepancies.csv", "Archive discrepancies")
