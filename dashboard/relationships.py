"""Compare three drivers with two price indices using the same matched returns."""
from math import ceil

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analysis import EQUITIES, FACTORS, sensitivity
from src.inference import correlation_table, regression_tables


STYLES = """
<style>
.st-key-relationships {
    background:#101e2b; color:#eef5fa; padding:22px 26px 18px; border-radius:14px;
    font-variant-numeric:tabular-nums;
}
.st-key-relationships .relation-title {
    margin:0; font-size:clamp(20px,2vw,26px); font-weight:650; line-height:1.25; color:#f4f9ff;
}
.st-key-relationships .relation-guide {color:#c1d0df; font-size:15px; margin-top:6px}
.st-key-relationships .st-key-map_metric button {
    background:#192e40; border-color:#3d5163; color:#e5eef6;
}
.st-key-relationships .st-key-map_metric button[aria-pressed=true],
.st-key-relationships .st-key-map_metric button[kind*=Active] {
    color:#092a30; background:#83e0d0; border-color:#83e0d0;
}
.st-key-relationships .pair-table {
    width:100%; font-size:clamp(12px,1.1vw,15px); border-collapse:collapse; white-space:nowrap;
}
.st-key-relationships .table-wrap {overflow-x:auto}
.st-key-relationships .pair-table :is(td,th) {
    border:0; padding:10px 5px; text-align:center; color:#e7f0f7; border-bottom:1px solid #314352;
}
.st-key-relationships .pair-table th {font-weight:550}
.st-key-relationships .pair-table thead th {background:#182c3d; color:#c2d6e6; padding:6px 4px}
.st-key-relationships .pair-table th[scope=row] {text-align:left}
.st-key-relationships .pair-table .focus {background:#263d48; color:#ffda91; font-weight:650}
.st-key-relationships .pair-note {margin-top:18px; color:#d6e2ec; font-size:15px; line-height:1.45}
.st-key-relationships .pair-note strong {color:#ffda91}
.st-key-relationships .sample {color:#afc4d5; font-size:14px; border-top:1px solid #324556; padding-top:12px}
@media(max-width:1000px){
    .st-key-relationships {padding:16px 12px}
    .st-key-relationships .pair-table :is(td,th) {padding:8px 2px}
}
</style>
"""


def signed(value):
    return f"{value:+.4f}" if pd.notna(value) else "—"


def heatmap(pairs, metric, driver, benchmark, frequency, count):
    # Keep labels, hover details and the colour scale tied to the same six fits.
    values = pairs[metric].unstack("Equity").reindex(index=FACTORS, columns=EQUITIES)
    limit = 1 if metric == "Correlation" else max(0.5, ceil(values.abs().fillna(0).max().max() * 2) / 2)
    hover = [[f"Pearson r  {signed(pairs.loc[(f, e), 'Correlation'])}<br>"
              f"Beta  {signed(pairs.loc[(f, e), 'Beta'])}" for e in EQUITIES] for f in FACTORS]
    fig = go.Figure(go.Heatmap(
        x=EQUITIES, y=FACTORS, z=values.values.tolist(), zmin=-limit, zmax=limit,
        colorscale=[[0, "#aa354b"], [.33, "#783949"], [.5, "#1c3040"],
                    [.67, "#11665f"], [1, "#047a69"]],
        xgap=5, ygap=5, text=values.map(signed).values.tolist(), texttemplate="%{text}",
        textfont=dict(size=16, color="white"), customdata=hover, hoverongaps=False,
        hovertemplate=("<b>%{y} → %{x}</b><br>%{customdata}<br>"
                       f"{count:,} matched {frequency.lower()} returns<extra></extra>"),
        colorbar=dict(title="r" if metric == "Correlation" else "β", thickness=10,
                      tickvals=[-limit, -limit / 2, 0, limit / 2, limit], outlinewidth=0),
    ))
    x, y = EQUITIES.index(benchmark), FACTORS.index(driver)
    fig.add_shape(type="rect", x0=x-.49, x1=x+.49, y0=y-.48, y1=y+.48,
                  line=dict(color="#ffda91", width=2))
    fig.update_layout(
        height=305, template="plotly_dark", margin=dict(l=4, r=0, t=4, b=8),
        paper_bgcolor="#101e2b", plot_bgcolor="#101e2b", font=dict(color="#e1edf5", size=13),
        hoverlabel=dict(bgcolor="#0b141e", bordercolor="#85d9ca", font_color="white"),
        xaxis=dict(fixedrange=True, showgrid=False, automargin=True),
        yaxis=dict(fixedrange=True, showgrid=False, automargin=True, autorange="reversed"),
    )
    return fig


def comparison_table(pairs, driver, benchmark):
    headers = "".join(f'<th colspan="2" scope="colgroup">{name}</th>' for name in EQUITIES)
    rows = []
    for f in FACTORS:
        cells = []
        for e in EQUITIES:
            pair = pairs.loc[(f, e)]
            style = ' class="focus"' if (f, e) == (driver, benchmark) else ""
            cells.extend(f'<td{style}>{signed(pair[field])}</td>' for field in ("Correlation", "Beta"))
        rows.append(f'<tr><th scope="row">{f}</th>{"".join(cells)}</tr>')
    focus = pairs.loc[(driver, benchmark)]
    beta = focus["Beta"]
    if pd.isna(beta):
        note = "Beta is undefined because the driver did not vary in this window."
    elif abs(beta) < 0.00005:
        note = f"The fitted {benchmark} return barely changed as the {driver} return varied."
    else:
        direction = "higher" if beta > 0 else "lower"
        note = (f"When the {driver} return was one percentage point higher, the fitted "
                f"{benchmark} return was {abs(beta):.4f} percentage points {direction}.")
    st.html(f"""
        <div class="table-wrap">
        <table class="pair-table" aria-label="Pearson correlations and regression betas">
        <thead><tr><th rowspan="2" scope="col">Driver</th>{headers}</tr>
        <tr>{'<th scope="col">r</th><th scope="col">Beta</th>' * len(EQUITIES)}</tr></thead>
        <tbody>{''.join(rows)}</tbody></table></div>
        <div class="pair-note"><strong>{driver} → {benchmark}</strong><br>{note}</div>
    """)


def statistic_view(frame):
    """Keep p-values visible even when they would round to zero."""
    view = frame.copy()
    for col in view:
        if col == "p" or col.endswith("_p"):
            view[col] = view[col].map(lambda p: "—" if pd.isna(p) else "<0.0001" if p < .0001 else f"{p:.4f}")
    return view.round(4).rename(columns={"low": "95% low", "high": "95% high", "p": "p-value"})


def full_matrix(selected, frequency, driver, benchmark):
    names = FACTORS + EQUITIES
    matrix = selected[names].corr()
    stats = correlation_table(selected)
    st.subheader("How do all five markets move together?")
    st.caption(f"{frequency} Pearson correlations · {len(selected):,} returns · "
               "The two oil series share a dollar price. Both indices hold many of the same stocks.")
    left, right = st.columns([1, 1.12], vertical_alignment="center")
    with left:
        fig = go.Figure(go.Heatmap(
            x=names, y=names, z=matrix.values.tolist(), text=matrix.map(signed).values.tolist(),
            zmin=-1, zmax=1, texttemplate="%{text}", textfont=dict(size=13, color="white"),
            colorscale=[[0, "#ac344b"], [.34, "#813b4a"], [.5, "#203748"],
                        [.66, "#12685f"], [1, "#007767"]],
            xgap=3, ygap=3, hoverongaps=False, showscale=False,
            hovertemplate="%{y} ↔ %{x}<br>Pearson r  %{text}<extra></extra>"))
        for a, b in [(driver, benchmark), (benchmark, driver)]:
            x, y = names.index(a), names.index(b)
            fig.add_shape(type="rect", x0=x-.49, x1=x+.49, y0=y-.49, y1=y+.49,
                          line=dict(color="#ffda91", width=2))
        fig.update_layout(height=400, margin=dict(l=0, r=0, t=0, b=0), template="plotly_white",
                          xaxis=dict(automargin=True, fixedrange=True, tickangle=-30),
                          yaxis=dict(automargin=True, fixedrange=True, autorange="reversed"))
        st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
    with right:
        st.dataframe(statistic_view(stats), hide_index=True, width="stretch", height="content")
    st.caption("Each distinct pair appears once in the table. Two-sided p-values test zero correlation. "
               "Fisher 95% intervals assume independent pairs. Clustering and repeated comparisons can "
               "make evidence look stronger. Very short samples give imprecise estimates.")
    st.download_button("Download correlation intervals and p-values", stats.to_csv(index=False),
                       f"{frequency}_correlation_statistics.csv", "text/csv")


def regression_checks(selected, frequency, benchmark, driver):
    with st.expander("How reliable are the betas? · OLS, HC3, Newey–West and residuals"):
        if len(selected) < 30:
            st.info(f"Only {len(selected)} {frequency.lower()} returns. Choose at least 30 for regression checks.")
            return
        estimates, residuals = regression_tables(selected)
        if estimates.empty or benchmark not in estimates.equity.values:
            st.info("These returns have too little independent variation for the reliability checks.")
            return
        st.markdown(f"**{benchmark} · {frequency.lower()} returns** · Each fit includes an intercept. "
                    "The joint model estimates oil and currency effects holding the other driver fixed.")
        st.caption("OLS uses constant error variance. HC3 allows unequal variance and adjusts for leverage. "
                   "Newey–West HAC(5) also allows dependence across five return intervals. "
                   "These methods change standard errors and intervals while leaving each slope unchanged.")
        slopes = estimates.loc[(estimates.equity == benchmark) & (estimates.term != "Intercept")]
        focus = slopes.loc[slopes.model == driver].set_index("method")
        if not focus.empty:
            ordinary, robust = focus.loc["OLS"], focus.loc["HAC(5)"]
            verdict = "includes" if robust.low <= 0 <= robust.high else "excludes"
            st.write(f"**{driver} alone** · Beta **{robust.estimate:+.4f}**. The ordinary 95% interval "
                     f"runs from {ordinary.low:+.4f} to {ordinary.high:+.4f}. The Newey–West interval "
                     f"runs from **{robust.low:+.4f} to {robust.high:+.4f}** and {verdict} zero.")
        st.dataframe(statistic_view(slopes.drop(columns="equity")), hide_index=True, width="stretch",
                     height="content")
        st.markdown("**What remains unexplained?**")
        st.caption("R² is the fraction of index variation explained in the sample. DW near 2 suggests little "
                   "first-order dependence. Small p-values flag serial correlation through lag 10 (LB), "
                   "uneven variance (BP) or departures from normality (JB).")
        diag = residuals.loc[residuals.equity == benchmark]
        st.dataframe(statistic_view(diag[["model", "n", "R2", "adjusted_R2", "DW", "LB_p", "BP_p", "JB_p"]]),
                     hide_index=True, width="stretch")
        joint = diag[diag.model.str.contains(" + ", regex=False)]
        if not joint.empty:
            row = joint.iloc[0]
            flags = [label for key, label in [("LB_p", "serial correlation"), ("BP_p", "unequal variance"),
                    ("JB_p", "non-normal residuals")] if row[key] < .05]
            st.write(f"The joint fit explains **{row.R2:.1%}** of the variation. " +
                     ("At the 5% level, the checks flag " + ", ".join(flags) + "." if flags else
                      "None of the three tests flags a problem at 5%. These checks cannot prove the model is valid."))
        st.caption("Downloads include both indices, intercepts, test statistics and residual distribution measures.")
        a, b = st.columns(2)
        a.download_button("Download regression estimates", estimates.to_csv(index=False),
                          f"{frequency}_regression_results.csv", "text/csv")
        b.download_button("Download residual diagnostics", residuals.to_csv(index=False),
                          f"{frequency}_regression_diagnostics.csv", "text/csv")


def show_relationships(selected, frequency, driver, benchmark):
    if len(selected) < 3:
        st.warning("At least three returns are needed. Widen the date window or choose a higher frequency.")
        return
    if len(selected) < 30:
        st.warning(f"Only {len(selected)} matched returns. One unusual period can change the results substantially.")
    fits = sensitivity(selected)
    pairs = fits.set_index(["Driver", "Equity"])
    st.html(STYLES)
    with st.container(key="relationships"):
        title, controls = st.columns([2.5, 1], vertical_alignment="center")
        with controls:
            metric = st.segmented_control("Heatmap metric", ["Correlation", "Beta"],
                                          default="Correlation", required=True, key="map_metric",
                                          label_visibility="collapsed", width="stretch")
        if metric == "Correlation":
            heading = "How do oil and the rupee move with stocks?"
            guide = "Pearson r ranges from −1 to +1. Teal shows returns moving together, red shows opposite moves."
        else:
            heading = "How sensitive are the Nifty indices?"
            guide = "Beta measures the fitted change in index return for a one percentage point increase in the driver return."
        title.html(f'<h3 class="relation-title">{heading}</h3><div class="relation-guide">{guide}</div>')
        left, right = st.columns([1.3, 1], gap="medium", vertical_alignment="center")
        with left:
            fig = heatmap(pairs, metric, driver, benchmark, frequency, len(selected))
            st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
        with right:
            comparison_table(pairs, driver, benchmark)
        st.html(f'<div class="sample">{len(selected):,} matched {frequency.lower()} returns'
                f' &nbsp; · &nbsp; {selected.index[0]:%d %b %Y} – {selected.index[-1]:%d %b %Y}'
                ' &nbsp; · &nbsp; Simple percentage returns &nbsp; · &nbsp; Nifty price indices</div>')
    full_matrix(selected, frequency, driver, benchmark)
    regression_checks(selected, frequency, benchmark, driver)
    with st.expander("Full correlation matrix and downloads"):
        st.dataframe(selected.corr().round(4), width="stretch")
        st.caption("Each beta comes from a separate regression with an intercept. Weekly periods end on Friday. "
                   "Weeks, months and years use the last shared close of each completed period.")
        returns_file, results_file = st.columns(2)
        returns_file.download_button("Download selected returns", selected.to_csv(),
                                     f"{frequency}_returns.csv", "text/csv")
        results_file.download_button("Download correlations and betas", fits.to_csv(index=False),
                                     f"{frequency}_correlations_betas.csv", "text/csv")
