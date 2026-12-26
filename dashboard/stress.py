"""Interactive historical sensitivity scenarios for the two Nifty benchmarks."""
import plotly.graph_objects as go
import streamlit as st

from src.analysis import EQUITIES, FX, USD, stress_test


OIL_MOVES = [-30, -20, -10, -5, -3, 0, 3, 5, 10, 20, 30]
FX_MOVES = [-5, -3, -2, -1, -0.5, 0, 0.5, 1, 2, 3, 5]
MODELS = {"Combined · oil + currency": [USD, FX], "Oil only": [USD], "Currency only": [FX]}


def sync_benchmark(source, target):
    """Keep the two benchmark selectors in sync across tabs."""
    st.session_state[target] = st.session_state[source]


def move_label(value):
    return f"{value:+g}%" if value else "0%"


def fx_label(value):
    direction = "INR weaker" if value > 0 else "INR stronger"
    return f"{move_label(value)} ({direction})" if value else "0% (unchanged)"


def signed(value):
    return f"{value:+.2f}" if abs(value) >= 0.005 else "0.00"


def scenario_chart(impacts, equity):
    drivers = impacts.index[:-1]
    if len(drivers) == 2:
        labels = ["Brent USD", "USD/INR", "Combined"]
        values = impacts["Change"].tolist()
        title = "Contributions to the fitted change"
        focus = 2
    else:
        driver = drivers[0]
        options = OIL_MOVES if driver == USD else FX_MOVES
        labels = [move_label(v) for v in options]
        values = [float(impacts.loc[driver, "Beta"] * v) for v in options]
        title = f"{driver} scenarios · selected move outlined"
        focus = options.index(impacts.loc[driver, "Shock"])
    extent = max(0.1, max(abs(v) for v in values))
    fig = go.Figure(go.Bar(
        x=labels, y=values, width=0.62,
        marker=dict(color=["#48cbb2" if v >= 0 else "#ed7880" for v in values],
                    line=dict(color="#ffdb90", width=[2 if i == focus else 0 for i in range(len(values))])),
        text=[f"{signed(v)} pp" if len(drivers) == 2 or i == focus else "" for i, v in enumerate(values)],
        textposition="outside", textfont=dict(color="#f4f8ff", size=13), cliponaxis=False,
        hovertemplate=f"<b>%{{x}}</b><br>{equity} change %{{y:+.3f}} pp<extra></extra>",
    ))
    fig.update_layout(
        height=340, template="plotly_dark", title=dict(text=title, font_size=15, x=0.03),
        margin=dict(l=10, r=12, t=52, b=15), paper_bgcolor="#152838", plot_bgcolor="#152838",
        font=dict(color="#e1edf5", size=13), showlegend=False,
        xaxis=dict(type="category", fixedrange=True, automargin=True),
        yaxis=dict(title=f"{equity} change (pp)", fixedrange=True, automargin=True,
                   range=[min(0, min(values)) - extent*.24, max(0, max(values)) + extent*.24],
                   gridcolor="#304454", zerolinecolor="#b4c2cd", zerolinewidth=1.5),
    )
    return fig


def show_stress(daily, equity):
    with st.container(key="stresspanel"):
        st.html("""
            <h3>What if oil or the rupee moves sharply?</h3>
            <div class="study-callout caution"><strong>Illustrative scenario</strong> · These estimates use
            historical daily relationships. They cannot establish cause and effect or predict the next close.</div>
        """)
        oil, currency, stock, model = st.columns([1, 1.15, 1, 1.3])
        model_name = model.selectbox("Estimation model", list(MODELS), key="stress_model")
        drivers = MODELS[model_name]
        oil_move = oil.selectbox("Brent USD move", OIL_MOVES, index=OIL_MOVES.index(20),
                                 format_func=move_label, key="oil_shock", disabled=USD not in drivers)
        fx_move = currency.selectbox("USD/INR move", FX_MOVES, index=FX_MOVES.index(5),
                                     format_func=fx_label, key="fx_shock", disabled=FX not in drivers)
        if "stress_benchmark" not in st.session_state:
            st.session_state.stress_benchmark = equity
        equity = stock.selectbox("Stock benchmark", EQUITIES, key="stress_benchmark", on_change=sync_benchmark,
                                 args=("stress_benchmark", "benchmark"))
        inputs = {USD: oil_move, FX: fx_move}
        moves = {driver: inputs[driver] for driver in drivers}
        try:
            impacts, r2 = stress_test(daily, equity, moves)
        except ValueError as exc:
            st.info(str(exc))
            return

        for driver, move in moves.items():
            low, high = daily[driver].min(), daily[driver].max()
            if not low <= move <= high:
                st.html(f'<div class="study-callout caution"><strong>Outside the sample</strong> · '
                        f'The {move_label(move)} {driver} shock extends beyond the observed daily range '
                        f'of {low:+.2f}% to {high:+.2f}%. This estimate extrapolates the fitted relationship.</div>')

        plot, result = st.columns([1.25, 1], gap="medium")
        with plot:
            st.plotly_chart(scenario_chart(impacts, equity), width="stretch", theme=None,
                            config={"displayModeBar": False})
        total = impacts.loc["Total"]
        color = "#ef8891" if total.Change < 0 else "#73dfca" if total.Change > 0 else "#e1edf5"
        components = ""
        for driver in drivers:
            row = impacts.loc[driver]
            components += f"""
                <div class="stress-row"><b>{driver} {move_label(row.Shock)}</b>
                <strong>{signed(row.Change)} pp</strong></div>
                <div class="stress-small">Beta {row.Beta:+.4f} · 95% interval {signed(row.Low)} to {signed(row.High)} pp</div>
            """
        result.html(f"""
            <div class="stress-result">
                <div class="stress-label">{equity} · {model_name}</div>
                <div class="stress-value" style="color:{color}">{signed(total.Change)} pp</div>
                <div>Estimated change from zero shocks</div>
                <div class="stress-small">95% interval {signed(total.Low)} to {signed(total.High)} pp</div>
                {components}
                <div class="stress-fit">The model explains <b>{r2:.2%}</b> of daily return variation in this window.</div>
            </div>
        """)
        st.html(f'<div class="stress-small">{len(daily):,} matched daily returns · '
                f'{daily.index[0]:%d %b %Y} – {daily.index[-1]:%d %b %Y} · pp = percentage points. '
                'The intervals describe uncertainty in the estimated sensitivities. Actual moves can fall well outside them.</div>')
