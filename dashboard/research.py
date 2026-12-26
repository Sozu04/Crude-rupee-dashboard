"""Committee comparison, pre-existing market conditions and audit trail."""
import pandas as pd
import streamlit as st

from src.paths import ANALYSIS
from src.reference_study import FEEDS


def download(path, label):
    mime = "text/markdown" if path.suffix == ".md" else "text/csv"
    st.download_button(label, path.read_bytes(), file_name=path.name, mime=mime)


def show_source_test():
    results = pd.read_csv(ANALYSIS / "currency_source_results.csv")
    gaps = pd.read_csv(ANALYSIS / "currency_source_gaps.csv").set_index("equity")
    st.subheader("Does the result depend on the exchange rate?")
    benchmark = st.radio("Loss comparison", gaps.index.tolist(), horizontal=True, key="loss_comparison")
    gap = gaps.loc[benchmark]
    st.caption(f"Same {int(gap.pairs):,} observations · Same {benchmark} price returns · "
               "Both rate sources and both indices had prices across three successive observed sessions. "
               "The headline includes additional dates.")
    for col, row in zip(st.columns(2), results[results.equity == benchmark].itertuples()):
        with col.container(border=True):
            st.markdown(f"**{row.source}**")
            st.subheader(f"{row.alert_pct:.1f}% vs {row.other_pct:.1f}%")
            st.write(f"{row.losses} losses in {row.alerts} alerts · {row.other_losses} in {row.other:,} other cases")
            st.caption(f"Gap {row.gap_pp:+.1f} percentage points · 95% interval {row.low_pp:+.1f} to {row.high_pp:+.1f}")
    st.write(f"The two rates flagged **{int(gap.shared_alerts)} of the same dates**. The Fed gap minus the "
             f"Indian gap was **{gap.fed_minus_india_pp:+.1f} points**. Its paired 95% interval ran from "
             f"{gap.low_pp:+.1f} to {gap.high_pp:+.1f} points.")
    if gap.low_pp <= 0 <= gap.high_pp:
        st.caption("That interval includes zero. The sample cannot establish which source gives a larger gap. "
                   "The rates are observed at different times, which can change which days trigger an alert.")
    with st.expander("What if we wait one more session?"):
        timing = pd.read_csv(ANALYSIS / "currency_timing.csv")
        view = timing.loc[timing.equity == benchmark, ["source", "extra_sessions", "pairs", "alerts",
                                                       "alert_pct", "other_pct", "gap_pp", "low_pp", "high_pp"]]
        st.caption("Zero measures the next close-to-close return. One skips that interval and measures "
                   "the following one. Both rows per source use the same trigger dates with four complete "
                   "closes. Intervals resample 20 consecutive eligible observations 3,000 times. "
                   "Actual publication times and execution costs remain untested.")
        st.dataframe(view.round(2), hide_index=True, width="stretch")
        download(ANALYSIS / "currency_source_pairs.csv", "Download paired alert dates")
        download(ANALYSIS / "currency_timing.csv", "Download timing checks")


def show_prior_regimes(is_india, equity, factor):
    filename = "india_regime_tests.csv" if is_india else "regime_tests.csv"
    results = pd.read_csv(ANALYSIS / filename)
    subset = results[(results.equity == equity) & (results.driver == factor)]
    st.markdown(f"#### Did earlier conditions change the {factor} and {equity} relationship?")
    st.caption(f"{FEEDS[int(is_india)]} · Full history for the selected source. Each day is labelled using "
               "the preceding 20 matched returns. Oil and rupee trends use compounded returns. Volatility "
               "compares the prior Nifty 50 standard deviation with the median of earlier windows.")
    st.dataframe(subset[["regime", "A", "B", "n_A", "n_B", "r_A", "r_B", "change", "low", "high",
                         "holm_p"]].rename(columns={"change": "A − B", "low": "95% low", "high": "95% high",
                                                    "holm_p": "Adjusted p"}).round(4),
                 hide_index=True, width="stretch")
    row = subset.loc[subset.change.abs().idxmax()]
    st.write(f"The largest observed difference was for **{row.regime}**. The correlation was "
             f"**{row.r_A:+.3f}** in the first group and **{row.r_B:+.3f}** in the second.")
    passed = int((results.holm_p < .05).sum())
    st.caption(f"{passed} of {len(results)} comparisons meet the 5% threshold after accounting for multiple "
               "tests. The 95% intervals apply to individual differences. Small samples and overlapping "
               "lookbacks make the results uncertain.")
    with st.expander("How did we test these differences?"):
        st.write("A and B identify two groups of dates. We compare their correlations using the same "
                 "return definition in both groups. The conventional Fisher test assumes independent dates. "
                 "The block test resamples runs of 20 labelled observations 2,000 times to retain some "
                 "clustering. Holm adjustment controls for the 24 comparisons within this source.")
        st.dataframe(subset[["regime", "fisher_p", "block_p", "holm_p", "valid_draws"]].round(6),
                     hide_index=True, width="stretch")
        download(ANALYSIS / filename, "Download all 24 comparisons")
        download(ANALYSIS / filename.replace("tests", "history"), "Download dated market classifications")
