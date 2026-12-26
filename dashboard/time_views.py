"""Daily trends and lag explorer. The user can keep the original matched-date analysis."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.relationships import statistic_view
from src.analysis import N50, USD
from src.inference import lag_table
from src.sessions import MATCHED, STRICT, event_windows, extremes, window_series

TEAL, AMBER, GRAY = "#00796e", "#b95129", "#617789"


def choose_calendar(daily, strict, key, default):
    selected = st.radio("Session handling", [MATCHED, STRICT], horizontal=True, key=key, index=default)
    n = len(strict.dropna())
    st.caption(f"{len(daily):,} matched intervals · {len(daily)-n:,} span multiple observed Nifty 50 "
               f"sessions · {n:,} single-session returns. The official NSE price reports "
               "define the calendar, including special weekend sessions.")
    return daily if selected == MATCHED else strict, selected


def show_events(daily, marked, factor, equity):
    if marked.empty:
        st.caption("No research events fall inside this selection.")
        return
    comparisons = event_windows(daily, marked, factor, equity).merge(marked, on=["date", "label"])
    st.subheader("How did the relationship change around this event?" if len(marked) == 1 else
                 f"How did the relationship change around these {len(marked)} events?")
    st.caption("Each comparison uses 20 matched daily returns on each side, even in consecutive mode. "
               "We omit the event date and leave short windows blank. Nearby events share observations. "
               "These changes cannot establish a cause.")
    valid = comparisons.dropna(subset=["change"])
    if not valid.empty:
        high = valid.loc[valid.change.abs().idxmax()]
        st.write(f"The largest absolute change was around **[{high.label}]({high.source})** "
                 f"on {high.date:%d %b %Y}. Correlation went from **{high.before:+.3f}** to "
                 f"**{high.after:+.3f}**.")
    options = list(marked.label)
    event = st.selectbox("Explore a historical event", options, key="event_focus")
    item = comparisons.loc[comparisons.label == event].iloc[0]
    st.caption(f"Source check · {item.reported_fact} {item.review_note}")
    st.markdown(f"**{item.date:%d %b %Y}** · {item.context} "
                f"[{item.publisher} · {item.published:%d %b %Y}]({item.source})")
    if pd.notna(item.change):
        st.write(f"Before **{item.before:+.3f}** · After **{item.after:+.3f}** · Change **{item.change:+.3f}**")
    else:
        st.caption("Widen the date window to include 20 returns before and after the event.")
    with st.expander("Event dates, changes and sources"):
        columns = ["date", "label", "before", "after", "change", "publisher", "source"]
        st.dataframe(comparisons[columns].round({"before": 4, "after": 4, "change": 4}),
                     column_config={"source": st.column_config.LinkColumn("Source", display_text="Read"),
                                    "date": st.column_config.DateColumn("Date")},
                     hide_index=True, width="stretch")
        st.download_button("Download events and comparisons", comparisons.to_csv(index=False),
                           "event_windows.csv", "text/csv")


def show_trends(daily, strict, factor, equity, events, dates, chart):
    st.subheader(f"{factor} and {equity} over time")
    data, mode = choose_calendar(daily, strict, "rolling_calendar", 0)
    category = st.selectbox("Event markers", ["All events", *events.category.unique()], key="event_group")
    marked = events[events.date.between(*map(pd.Timestamp, dates))]
    if category != "All events":
        marked = marked[marked.category == category]
    windows = {size: window_series(data, factor, equity, size) for size in (60, 180)}
    st.caption(f"Complete windows · 60 returns — {windows[60].count():,} · "
               f"180 returns — {windows[180].count():,}")
    if mode == STRICT:
        st.info("Every return needs two adjacent observed closes. A missing price interrupts the line. "
                "Dots show complete windows, including isolated readings. A window with any missing return is omitted.")
    if not windows[60].count():
        st.info("No complete 60-return window. Extend the date range or choose Matched dates.")
    else:
        fig = go.Figure()
        for size, color in [(60, TEAL), (180, AMBER)]:
            line = windows[size]
            if line.count():
                fig.add_scatter(x=line.index, y=line, connectgaps=False,
                                mode="lines+markers" if mode == STRICT or line.count() == 1 else "lines",
                                name=f"{size} returns", line=dict(color=color, width=2), marker=dict(size=6),
                                hovertemplate="%{x|%d %b %Y} · %{y:+.3f}")
            else:
                st.caption(f"No complete {size}-return windows in this selection.")
        if len(marked):
            fig.add_scatter(x=marked.date, y=[.92] * len(marked), mode="markers", name="Events",
                            marker=dict(symbol="diamond", size=9, color=GRAY), text=marked.label,
                            hovertemplate="%{x|%d %b %Y} · %{text}<extra></extra>")
        fig.update_xaxes(range=[pd.Timestamp(dates[0]), pd.Timestamp(dates[1])])
        fig.update_yaxes(range=[-1, 1], zerolinecolor=GRAY)
        chart(fig, 410, True)
        st.markdown("**Which returns mattered most at the 60-return extremes?**")
        for row in extremes(data, factor, equity).itertuples():
            st.write(f"**{row.extreme} {row.r:+.3f}** · {row.start:%d %b %Y} – {row.end:%d %b %Y}. "
                     f"On {row.influential_date:%d %b %Y}, {factor} moved {row.driver_pct:+.2f}% and "
                     f"{equity} moved {row.equity_pct:+.2f}%. Removing only this pair changes the reading "
                     f"to **{row.r_without:+.3f}**.")
            nearby = marked[marked.date.between(row.influential_date - pd.Timedelta(days=7),
                                                row.influential_date)]
            if len(nearby):
                anchor = nearby.iloc[-1]
                st.caption(f"Nearby event · [{anchor.label}, {anchor.date:%d %b %Y}]({anchor.source}). "
                           f"{anchor.context} Timing alone cannot establish cause.")
        st.caption("We remove each return pair in turn and report the largest absolute change. "
                   "The chart keeps every valid pair. Neighbouring windows overlap.")
        st.download_button("Download rolling correlations", pd.DataFrame(windows).to_csv(),
                           "rolling_selection.csv", "text/csv")
    show_events(daily, marked, factor, equity)


def show_lags(daily, strict, factor, equity, full, chart):
    st.subheader(f"Does {factor} lead {equity}?")
    data, mode = choose_calendar(daily, strict, "lag_calendar", 1)
    unit = "observed Nifty sessions" if mode == STRICT else "matched intervals"
    st.caption(f"Positive lags put the driver first. Lag +k compares the driver with the index k {unit} later.")
    if mode == STRICT:
        st.caption("Missing sessions keep their place. Both endpoint returns must cover a single session. "
                   "The number of valid pairs can differ at each lag.")
    if len(data.dropna()) < 50:
        st.info("Choose at least 50 valid daily returns to inspect the full lag range.")
        return
    stats = lag_table(data, factor, equity)
    curve = stats.set_index("lag").r
    fig = go.Figure(go.Bar(x=curve.index, y=curve, customdata=stats[["n", "low", "high"]],
                           marker_color=[GRAY if k < 0 else AMBER if k == 0 else TEAL for k in curve.index],
                           hovertemplate="Lag %{x} · r = %{y:.3f}<br>n = %{customdata[0]:,.0f}"
                           "<br>95% interval [%{customdata[1]:.3f}, %{customdata[2]:.3f}]<extra></extra>"))
    fig.update_xaxes(title=f"Equity first   ←    {unit}    →   Driver first", dtick=2)
    fig.update_yaxes(title="Correlation", zerolinecolor=GRAY)
    chart(fig)
    if curve.loc[[0, 1]].notna().all():
        peak = curve.loc[1:].abs().idxmax()
        st.write(f"Same date **{curve[0]:+.3f}** · Lag +1 **{curve[1]:+.3f}** · "
                 f"Largest absolute lead **{curve[peak]:+.3f}** at +{peak}.")
    else:
        st.info("Too few varying pairs at zero or +1 to compare the two lags.")
    st.caption("Searching many lags can produce chance peaks. The markets also close at different times.")
    with st.expander("Pair counts, 95% intervals and p-values for all 41 lags"):
        st.caption("Fisher intervals and two-sided Pearson tests assume independent pairs. "
                   "These exploratory p-values have no correction for multiple testing or dependence.")
        st.dataframe(statistic_view(stats), hide_index=True, width="stretch")
        st.download_button("Download lag statistics", stats.to_csv(index=False), "lag_statistics.csv", "text/csv")
    if mode == MATCHED and factor == USD and equity == N50 and full:
        shifted = daily[N50].shift(17)
        no_2020 = daily.index.year != 2020
        alt = daily.loc[no_2020, USD].corr(shifted[no_2020])
        st.info(f"At −17 the Nifty comes first. The correlation of {curve[-17]:+.3f} shrinks to "
                f"{alt:+.3f} after removing oil observations from 2020. This reverse lag offers little "
                "evidence that crude predicts the Nifty.")
