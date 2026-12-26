"""Run Streamlit's built-in UI checks without opening a web browser."""
import csv
from datetime import date
import json
from math import isclose
from pathlib import Path
from streamlit.testing.v1 import AppTest

app = AppTest.from_file(str(Path(__file__).resolve().with_name("app.py")), default_timeout=90)
results = []


def check(label):
    app.run()
    assert not app.exception, [e.message for e in app.exception]
    charts = len(app.get("plotly_chart"))
    results.append([label, "passed", len(app.tabs), len(app.metric), charts])
    print(label, "passed", charts, "charts", flush=True)


def current_map():
    plots = [json.loads(chart.proto.spec) for chart in app.get("plotly_chart")]
    maps = [plot for plot in plots if plot["data"][0]["type"] == "heatmap"]
    assert len(maps) == 2
    small, = [plot for plot in maps if len(plot["data"][0]["x"]) == 2]
    full, = [plot["data"][0] for plot in maps if len(plot["data"][0]["x"]) == 5]
    assert full["x"] == full["y"] == ["Brent USD", "Brent INR", "USD/INR", "Nifty 50", "Nifty 500"]
    assert all(isclose(full["z"][i][i], 1) for i in range(5))
    heat = small["data"][0]
    assert heat["x"] == ["Nifty 50", "Nifty 500"]
    assert heat["y"] == ["Brent USD", "Brent INR", "USD/INR"]
    if app.segmented_control(key="map_metric").value == "Correlation":
        for y in range(3):
            for x in range(2):
                assert isclose(heat["z"][y][x], full["z"][y][x+3], abs_tol=1e-10)
    return heat, small["layout"]["shapes"][0]


def stress_bars():
    chart, = app.tabs[-2].get("plotly_chart")
    return json.loads(chart.proto.spec)["data"][0]


def overview():
    panel, = [block.value for block in app.html if '<section class="study-overview"' in block.value]
    return panel


check("Default view")
saved = Path(__file__).resolve().parents[1] / "reports" / "analysis"
landing = overview()
assert "Next matched interval" in landing and "<h1>17.1% vs 9.6%" in landing
assert "25 of 146" in landing and "226 of 2,353" in landing
cards = landing.split('<article class="link-card ')[1:]
assert len(cards) == 4 and cards[0].startswith("negative lead")
with (saved.parent / "data_quality" / "return_validation.csv").open(encoding="utf-8") as stream:
    counts = {row["frequency"]: int(row["rows"]) for row in csv.DictReader(stream)}
for card, (driver, equity, frequency) in zip(cards, [
    ("USD/INR", "Nifty 50", "Daily"), ("Brent USD", "Nifty 50", "Daily"),
    ("Brent INR", "Nifty 50", "Daily"), ("Nifty 50", "Nifty 500", "Monthly"),
]):
    with (saved / f"{frequency.lower()}_correlations.csv").open(encoding="utf-8") as stream:
        r = next(float(row[equity]) for row in csv.DictReader(stream) if row[""] == driver)
    assert f"{driver} ↔ {equity}" in card and f"{r:+.4f}" in card
    assert f"{frequency} · {counts[frequency]:,} returns" in card
    assert card.startswith("negative" if r < 0 else "positive")
print("All four overview cards match the saved samples and correlations.", flush=True)
assert [tab.label for tab in app.tabs] == [
    "Committee review", "Correlations & betas", "Rolling trends", "Who moves first?",
    "Market conditions", "Stress Tests", "Data & methods",
]
assert len(app.metric) == 5 and len(app.get("plotly_chart")) == 7
correlations, slopes, diagnostics, matrix = [table.value for table in app.tabs[1].dataframe]
assert len(correlations) == 10 and {"p-value", "95% low", "95% high"} <= set(correlations)
assert set(slopes.method) == {"OLS", "HC3", "HAC(5)"} and len(diagnostics) == 4
assert {"DW", "JB_p", "BP_p", "LB_p"} <= set(diagnostics)
assert len(app.selectbox(key="event_focus").options) == 24
assert len(app.tabs[2].dataframe[0].value) == 24
lags = app.tabs[3].dataframe[0].value.set_index("lag")
assert len(lags) == 41 and lags.at[0, "n"] == 2353 and lags.at[1, "n"] == 2208
methods = app.tabs[-1]
assert any("2,660 official NSE reports" in item.value for item in methods.markdown)
assert len(methods.expander) == 11 and all(q.label.endswith("?") for q in methods.expander)
assert "2,499 comparisons" in methods.expander[0].label
assert any("How did we calculate 17.1% vs 9.6%?" in block.value for block in methods.html)
assert [len(table.value) for table in methods.dataframe] == [2, 4, 9, 10]
assert methods.dataframe[0].value["After alert"].tolist() == ["17.2%", "13.8%"]
assert methods.dataframe[0].value["Other dates"].tolist() == ["9.4%", "9.6%"]
assert isclose(methods.dataframe[-1].value["USD/INR"].iloc[-1], 92.31)
assert any("2,353 single-session returns" in t.value for t in methods.markdown)
assert {"compiled.csv", "excluded_dates.csv", "risk_pairs.csv", "outliers.csv",
        "Data dictionary", "Download prices for this window", "Same-date comparison",
        "Download Indian reference prices", "Download 24 event evidence notes"
        } <= {button.label for button in methods.download_button}
assert any("2,071" in t.value for t in app.tabs[0].caption)
assert any("13.8% vs 9.6%" in t.value for t in app.tabs[0].subheader)
assert len(app.tabs[4].dataframe[0].value) == 4
assert "Adjusted p" in app.tabs[4].dataframe[0].value
assert any("Stress tests, comparison groups" in e.label for e in app.tabs[0].expander)
assert any("Outside the sample" in block.value for block in app.tabs[-2].html)
initial = stress_bars()["y"]
assert len(initial) == 3 and initial[0] > 0 and initial[1] < 0
assert isclose(initial[0] + initial[1], initial[2])
heat, focus = current_map()
assert focus["x0"] < 0 < focus["x1"] and focus["y0"] < 2 < focus["y1"]
assert heat["text"][2][0] == "-0.3249" and "2,500" in heat["hovertemplate"]
app.radio(key="rolling_calendar").set_value("Consecutive sessions")
app.radio(key="lag_calendar").set_value("Matched dates")
app.selectbox(key="event_group").select("Oil")
check("Session gaps and filtered events")
assert any("180-return" in s.value for s in app.tabs[2].caption)
assert any("60 returns — 15" in s.value for s in app.tabs[2].caption)
assert "Saudi oil disruption" in app.selectbox(key="event_focus").options
assert "WHO pandemic assessment" not in app.selectbox(key="event_focus").options
assert app.tabs[3].dataframe[0].value.set_index("lag").at[1, "n"] == 2499
app.radio(key="lag_calendar").set_value("Consecutive sessions")
app.radio(key="research_source").set_value("RBI / FBIL")
app.radio(key="loss_comparison").set_value("Nifty 500")
check("RBI and FBIL research, NSE calendar and Nifty 500 comparison")
assert overview() == landing
assert any("60 returns — 76" in s.value for s in app.tabs[2].caption)
assert any("16.5% vs 10.4%" in t.value for t in app.tabs[0].subheader)
india_lags = app.tabs[3].dataframe[0].value.set_index("lag")
assert india_lags.at[0, "n"] == 2418 and india_lags.at[1, "n"] == 2310
assert "2,527" in current_map()[0]["hovertemplate"]
india_methods = app.tabs[-1]
assert isclose(india_methods.dataframe[-1].value["USD/INR"].iloc[-1], 92.3659)
assert any("2,418 single-session returns" in t.value for t in india_methods.markdown)
assert any("2,310 pairs" in t.value for t in india_methods.markdown)
assert any("17.1% vs 9.6%" in block.value for block in india_methods.html)
app.radio(key="research_source").set_value("Federal Reserve")
app.radio(key="loss_comparison").set_value("Nifty 50")
app.radio(key="lag_calendar").set_value("Matched dates")
app.radio(key="rolling_calendar").set_value("Matched dates")
app.selectbox(key="driver").select("Brent USD")
app.selectbox(key="event_group").select("Geopolitics")
check("Geopolitical events and robust oil interval")
assert any("includes zero" in text.value for text in app.tabs[1].markdown)
assert any("-0.401" in text.value for text in app.tabs[2].markdown)
app.selectbox(key="event_focus").select("US–Iran ceasefire briefing")
check("Event before and after")
assert any("+0.292" in text.value and "-0.388" in text.value for text in app.tabs[2].markdown)
app.selectbox(key="driver").select("USD/INR")
app.selectbox(key="event_group").select("All events")
app.radio(key="lag_calendar").set_value("Consecutive sessions")
with (saved / "daily_betas.csv").open(encoding="utf-8") as stream:
    reference = list(csv.DictReader(stream))
for field in ["Correlation", "Beta"]:
    if field == "Beta":
        app.segmented_control(key="map_metric").set_value("Beta")
        check("Beta heatmap")
        heat, focus = current_map()
        assert heat["zmin"] < -1 and heat["zmax"] > 1
    for row in reference:
        x, y = heat["x"].index(row["Equity"]), heat["y"].index(row["Driver"])
        assert isclose(heat["z"][y][x], float(row[field]), abs_tol=1e-7)
app.segmented_control(key="map_metric").set_value("Correlation")
app.selectbox(key="benchmark").select("Nifty 500")
for choice in ["Weekly", "Monthly", "Annual"]:
    app.selectbox(key="frequency").select(choice)
    check(choice)
    assert overview() == landing
    heat, focus = current_map()
    with (saved / f"{choice.lower()}_correlations.csv").open(encoding="utf-8") as stream:
        matrix = {r[""]: r for r in csv.DictReader(stream)}
    for y, driver in enumerate(heat["y"]):
        for x, index in enumerate(heat["x"]):
            assert isclose(heat["z"][y][x], float(matrix[driver][index]), abs_tol=1e-7)
app.selectbox(key="driver").select("Brent INR")
check("Brent INR / Nifty 500")
assert app.selectbox(key="stress_benchmark").value == "Nifty 500"
heat, focus = current_map()
assert focus["x0"] < 1 < focus["x1"] and focus["y0"] < 1 < focus["y1"]
app.selectbox(key="stress_benchmark").select("Nifty 50")
app.selectbox(key="oil_shock").select(0)
app.selectbox(key="fx_shock").select(0)
check("Zero shocks")
assert app.selectbox(key="benchmark").value == "Nifty 50"
assert stress_bars()["y"] == [0, 0, 0]
assert not any("Outside the sample" in block.value for block in app.tabs[-2].html)
for choice, shocked, excluded, driver, move in [
    ("Oil only", "oil_shock", "fx_shock", "Brent USD", -10),
    ("Currency only", "fx_shock", "oil_shock", "USD/INR", -1),
]:
    app.selectbox(key="stress_model").select(choice)
    check(choice)
    assert app.selectbox(key=excluded).disabled and not app.selectbox(key=shocked).disabled
    app.selectbox(key=shocked).select(move)
    check(f"{choice} negative move")
    bars = stress_bars()
    beta = next(float(r["Beta"]) for r in reference if r["Equity"] == "Nifty 50" and r["Driver"] == driver)
    assert isclose(bars["y"][bars["x"].index(f"{move}%")], beta * move, abs_tol=1e-7)
app.selectbox(key="stress_model").select("Combined · oil + currency")
app.date_input[0].set_value((date(2022, 3, 1), date(2022, 3, 31)))
check("Short period")
assert any("three returns" in warning.value for warning in app.warning)
assert any("at least 30" in i.value for i in app.tabs[-2].info)
assert not app.tabs[-2].get("plotly_chart")
app.radio(key="rolling_calendar").set_value("Consecutive sessions")
app.date_input[0].set_value((date(2017, 8, 1), date(2017, 12, 31)))
check("No event and incomplete windows")
assert any("No research events" in s.value for s in app.tabs[2].caption)
app.radio(key="rolling_calendar").set_value("Matched dates")
app.date_input[0].set_value((date(2020, 1, 1), date(2023, 12, 31)))
app.selectbox(key="frequency").select("Daily")
check("Custom dates")
preview = app.tabs[-1].dataframe[-1].value
assert preview.index.min().year == 2023 and preview.index.max().year == 2023
assert overview() == landing
assert len(stress_bars()["y"]) == 3
heat, focus = current_map()
assert "2,500" not in heat["hovertemplate"]
app.date_input[0].set_value((date(2022, 3, 1),))
check("Incomplete date range")
assert overview() == landing

if __name__ == "__main__":
    report = Path(__file__).resolve().parents[1] / "reports" / "dashboard_validation.csv"
    with report.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["View", "Result", "Tabs", "Metrics", "Charts"])
        writer.writerows(results)
