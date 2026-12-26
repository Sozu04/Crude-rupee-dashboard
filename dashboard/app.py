
import json
from pathlib import Path
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


project = str(Path(__file__).resolve().parents[1])
if project not in sys.path:
    sys.path.insert(0, project)

from src.paths import ANALYSIS, QUALITY, PROCESSED, INTERIM, ROOT
from src.analysis import (FREQS, N50, N500, EQUITIES, USD, FX, INR,
                          read_prices, returns, latest_windows,
                          regime_table, key_facts, shocks, loss_test, loss_rates)
from dashboard.relationships import show_relationships
from dashboard.time_views import show_lags, show_trends
from src.sessions import session_returns
from dashboard.overview import overview_html
from dashboard.methods import show_methods
from dashboard.stress import show_stress, sync_benchmark
from dashboard.research import show_source_test, show_prior_regimes
from src.reference_study import FEEDS

st.set_page_config(page_title="India | Oil, rupee & equity risk", layout="wide")
st.html(Path(__file__).with_name("research.css"))
NAVY, TEAL, AMBER, GRAY = "#132e46", "#00796e", "#b95129", "#617789"
st.markdown("""
<style>
.block-container {padding-top: 2.8rem; padding-bottom: 2.5rem; max-width: 1490px}
div[data-testid="stMetricValue"] {font-size:clamp(18px,1.65vw,28px)}
</style>
""", unsafe_allow_html=True)


def chart(fig, h=340, legend=False):
    fig.update_layout(height=h, template="plotly_white", font=dict(color=NAVY, size=13),
                      margin=dict(l=10, r=18, t=45 if legend else 18, b=10),
                      showlegend=legend, legend=dict(orientation="h", y=1.15),
                      paper_bgcolor="white", plot_bgcolor="white", hovermode="closest")
    st.plotly_chart(fig, width="stretch", theme=None,
                    config={"displaylogo": False, "scrollZoom": False})


def table(frame, digits=3):
    st.dataframe(frame.round(digits), hide_index=True, width="stretch")


prices = read_prices()
all_daily = returns(prices)
quality = json.loads((QUALITY / "quality.json").read_text())
events = pd.read_csv(ANALYSIS / "events.csv", parse_dates=["date", "published"])
proofs = pd.read_csv(ROOT / "docs" / "event_review.csv", parse_dates=["event_date"])
events = events.merge(proofs, left_on="date", right_on="event_date", validate="one_to_one")
risk = pd.read_csv(ANALYSIS / "risk_checks.csv")
facts, main = key_facts(all_daily), risk.iloc[0]
first, last = prices.index[0], prices.index[-1]
lo, hi = quality["gap_interval"]

st.html(overview_html(prices, all_daily, main))

st.caption(f"LATEST COMMON CLOSE  /  {last:%d %b %Y}   ·   Change since the last shared close of {last.year-1}")
base = prices.loc[prices.index.year < last.year].iloc[-1]
for col, name, unit_label in zip(st.columns(5), [USD, INR, FX, N50, N500],
                                 ["$/bbl", "₹/bbl", "₹ per $", "points", "points"]):
    val = prices[name].iloc[-1]
    col.metric(name, f"{val:,.2f}", f"{(val/base[name]-1)*100:+.2f}% YTD",
               delta_color="off", help=unit_label)

source = st.radio("USD/INR source", FEEDS, horizontal=True, key="research_source")
is_india = source == FEEDS[1]
research_prices = (pd.read_csv(PROCESSED / "india_reference.csv", index_col="Date", parse_dates=["Date"])
                   if is_india else prices)
calendar_data = pd.read_csv(INTERIM / "india_calendar.csv", index_col="Date", parse_dates=["Date"])
calendar = calendar_data.index
st.caption(f"{source} · {len(research_prices):,} shared closes · Research tabs use the selected data. "
           "The headline, price snapshot and Committee review retain the Federal Reserve sample.")
horizon, benchmark, driver, window = st.columns([1.1, 1, 1, 1.35])
freq = horizon.selectbox("Time horizon", list(FREQS), key="frequency",
                         help="Applies to Correlations & betas. The other research views use daily returns.")
equity = benchmark.selectbox("Stock benchmark", EQUITIES, key="benchmark",
                             on_change=sync_benchmark, args=("benchmark", "stress_benchmark"),
                             help="Both Nifty series are price indices and exclude dividends.")
factor = driver.selectbox("Market driver", [FX, USD, INR], key="driver")
dates = window.date_input("Date window", value=(first.date(), last.date()),
                          min_value=first.date(), max_value=last.date(), format="DD/MM/YYYY",
                          help="Research views use these dates. Committee review and the snapshot use the full history.")
if len(dates) != 2:
    st.info("Select an end date to see the charts.")
    st.stop()
p = research_prices.loc[pd.Timestamp(dates[0]):pd.Timestamp(dates[1])]
if len(p) < 3:
    st.info("Choose a wider date window to include at least three shared closes.")
    st.stop()
daily, selected = returns(p), returns(p, freq)
strict = session_returns(p, calendar)
review, matrix, change, timing, scenarios, stress, notes = st.tabs(
    ["Committee review", "Correlations & betas", "Rolling trends", "Who moves first?",
     "Market conditions", "Stress Tests", "Data & methods"])

with review:
    left, right = st.columns([1.12, 1], gap="large")
    with left:
        st.subheader("How often did a large loss follow?")
        st.caption("Nifty 50 loss of at least 1% over the next matched interval · full study")
        fig = go.Figure()
        for label, col, color in [("USD/INR up ≥0.5%", "Risk %", AMBER), ("All other dates", "Other %", TEAL)]:
            sample = risk.iloc[:3]
            fig.add_bar(name=label, x=sample["Test"], y=sample[col], marker_color=color,
                        text=sample[col].map(lambda x: f"{x:.1f}%"), textposition="outside",
                        hovertemplate="%{x} · %{y:.2f}%<extra></extra>")
        fig.update_yaxes(ticksuffix="%", range=[0, max(21, risk.iloc[:3]["Risk %"].max()+4)])
        chart(fig, 308, True)
        st.caption(f"{main['Losses']} losses in {main['Signals']} alerts, compared with {main['Other losses']} in {main['Other']:,} other cases. The split uses the date of the currency move.")
    with right:
        st.subheader("What the committee can use")
        st.caption("A rise of at least 0.5% in USD/INR warrants a risk review. Most alerts passed without a large loss in the next matched session.")
        st.write(f"**The risk gap was {main['Gap pp']:.1f} percentage points.** The gap remained positive after 2020 and when we excluded multi-session gaps. The estimated 95% interval is wide, from {lo:.1f} to {hi:.1f} points.")
        st.write(f"**Direction was uncertain.** The Nifty 50 closed lower after {facts['down']:.1f}% of alerts. Its average return was {facts['same']:+.2f}% on the currency date and {facts['after']:+.2f}% over the next interval.")
        st.write("**Decision.** Check portfolio losses under a 1% index stress and review existing hedges against the risk budget. Test a live, timestamped rate and trading costs before changing exposure.")
        st.caption("The New York quote follows India's close. Official publication can be later still. These are historical associations.")
    with st.expander("Stress tests, comparison groups and uncertainty"):
        table(risk, 2)
        st.caption("Each test changes one condition. Other dates miss that test's trigger. The interval resamples 20 consecutive pairs at a time, 3,000 times. Thresholds were explored on this sample.")
    show_source_test()
    st.subheader("Current 60-return correlation vs its 10-year average")
    table(latest_windows(all_daily))
    st.caption("The mean, low and high use overlapping 60-return windows ending within the last ten years. The six rows use daily returns.")

with matrix:
    show_relationships(selected, freq, factor, equity)

with change:
    show_trends(daily, strict, factor, equity, events, dates, chart)

with timing:
    show_lags(daily, strict, factor, equity, p.index.equals(prices.index), chart)
    if len(daily) >= 50:
        st.caption(f"The following loss comparison uses {source} matched dates in the selected window.")
        st.markdown(f"#### After a rise of at least {'0.5' if factor == FX else '3'}% in {factor}")
        table(shocks(daily, factor, equity).query("Events > 0"), 2)
        loss = loss_rates(loss_test(daily, factor, equity))
        if loss["Signals"] and loss["Other"]:
            st.write(f"{equity} fell by at least 1% next in **{loss['Risk %']:.1f}%** of {loss['Signals']} triggers and **{loss['Other %']:.1f}%** of other cases.")
        else:
            st.info("This date range has too few events for a comparison.")

with scenarios:
    st.subheader("How market conditions change the relationship")
    show_prior_regimes(is_india, equity, factor)
    st.markdown("#### What happened on up and down days in the selected window?")
    crude = factor if factor != FX else st.radio("Oil price", [USD, INR], horizontal=True)
    st.caption(f"Daily correlations · oil is {crude} · FX is USD/INR")
    if len(daily) < 30:
        st.info("Select a longer period to split the sample.")
    else:
        regimes = regime_table(daily, crude)
        table(regimes)
        fig = go.Figure()
        for name, color in [("FX / 50", TEAL), ("FX / 500", NAVY), ("Oil / 50", AMBER), ("Oil / 500", "#db9c4d")]:
            fig.add_bar(x=regimes.Group, y=regimes[name], name=name, marker_color=color)
        fig.update_yaxes(title="Correlation")
        chart(fig, 345, True)
        st.caption("Up and down exclude zero returns. A higher USD/INR means a weaker rupee. High volatility means the prior 20-return Nifty 50 standard deviation exceeds the median in the selection. The first 20 returns have no label. Groups can overlap.")

with stress:
    show_stress(daily, equity)

with notes:
    show_methods(prices, quality, main, source, p, calendar_data)
