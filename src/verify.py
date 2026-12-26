"""Independent numerical checks. No Streamlit, pandas or online services required."""
import csv
from datetime import date, timedelta
import json
from math import isclose
from statistics import correlation, covariance, variance

from .paths import ANALYSIS, RAW, PROCESSED


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def close(a, b, tol=1e-7):
    if not isclose(float(a), float(b), abs_tol=tol):
        raise ValueError(f"Mismatch {a} vs {b}")


def run():
    p = rows(PROCESSED / "compiled.csv")
    dates = [date.fromisoformat(row["Date"]) for row in p]
    assert sorted(set(dates)) == dates and dates[0].year == 2016 and dates[0].month == 4
    assert (dates[-1] - dates[0]).days >= 3652
    fields = list(p[0])[1:]
    for row in p:
        assert all(float(row[c]) > 0 for c in fields)
        close(row["Brent INR"], float(row["Brent USD"]) * float(row["USD/INR"]), 0.000001)
    returns = {}
    for freq in ["daily", "weekly", "monthly", "annual"]:
        end = {}
        for day, row in zip(dates, p):
            if freq == "daily":
                period = day
            elif freq == "weekly":
                period = day + timedelta(days=(4 - day.weekday()) % 7)
            elif freq == "monthly":
                period = (day.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
            else:
                period = date(day.year, 12, 31)
            if period <= dates[-1]:
                end[period] = row
        points = list(end.values())
        saved = rows(PROCESSED / f"{freq}_returns.csv")
        assert len(saved) == len(points) - 1
        matrix = rows(ANALYSIS / f"{freq}_correlations.csv")
        vals = {}
        for col in fields:
            vals[col] = []
            for before, after, output in zip(points, points[1:], saved):
                assert output["Date"] == after["Date"]
                v = (float(after[col]) - float(before[col])) * 100 / float(before[col])
                close(v, output[col])
                vals[col].append(v)
        for line, field in zip(matrix, fields):
            for col in fields:
                close(correlation(vals[field], vals[col]), line[col])
        returns[freq] = vals
        print(f"{freq}: {len(saved)} returns and all matrix entries verified")
    d = returns["daily"]
    for r in rows(ANALYSIS / "daily_betas.csv"):
        x, y = d[r["Driver"]], d[r["Equity"]]
        close(covariance(x, y) / variance(x), r["Beta"])
    for r in rows(ANALYSIS / "rolling_summary.csv"):
        x, y = d[r["Driver"]], d[r["Equity"]]
        close(correlation(x[-60:], y[-60:]), r["Current 60"])
    for r in rows(ANALYSIS / "lead_lag.csv"):
        k = int(r["lag"])
        for label, value in r.items():
            if label == "lag":
                continue
            left, right = label.split(" to ")
            x, y = d[left], d[right]
            close(correlation(x[:len(x)-k], y[k:]) if k>=0 else correlation(x[-k:], y[:k]), value)
    x, y = d["USD/INR"], d["Nifty 50"]
    alerts = [move for rate, move in zip(x, y[1:]) if rate >= .5]
    others = [move for rate, move in zip(x, y[1:]) if rate < .5]
    main = rows(ANALYSIS / "risk_checks.csv")[0]
    for group, n, num, pct in [(alerts, "Signals", "Losses", "Risk %"),
                               (others, "Other", "Other losses", "Other %")]:
        lost = sum(move <= -1 for move in group)
        assert len(group) == int(main[n]) and lost == int(main[num])
        close(100 * lost / len(group), main[pct], .000001)
        print(f"{lost}/{len(group)} = {lost/len(group):.2%}")
    assert len(alerts) + len(others) == len(p) - 2
    for source in json.loads((RAW / "sources.json").read_text())["urls"]:
        assert (RAW / source).stat().st_size > 0
    print("Verified dates, rupee oil, returns, correlations, betas, current windows, lags and headline.")


if __name__ == "__main__":
    run()
