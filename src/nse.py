"""Read the two price indices from the exchange's daily reports.

The archive contains original CSVs. Each daily record has an official URL in
nse_close_checks.csv. We use the equities price report on dates where the
ordinary index snapshot was unavailable.
"""
import csv
from datetime import datetime
from hashlib import sha256
from io import BytesIO, StringIO
from math import isfinite
from pathlib import Path
import re
from time import sleep
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

import pandas as pd

from .analysis import EQUITIES
from .paths import RAW

ARCHIVE = RAW / "nse_reports.zip"
REPORTS_PAGE = "https://www.niftyindices.com/reports/daily-reports"
DAILY = "https://archives.nseindia.com/content/indices/ind_close_all_{:%d%m%Y}.csv"
PRICE_REPORT = "https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR{:%d%m%y}.zip"


def report_details(name):
    if re.fullmatch(r"ind_close_all_\d{8}\.csv", name):
        date = datetime.strptime(name[14:22], "%d%m%Y")
        return date, DAILY.format(date), False
    if re.fullmatch(r"Pr\d{6}\.csv", name):
        date = datetime.strptime(name[2:8], "%d%m%y")
        return date, PRICE_REPORT.format(date), True
    raise ValueError(f"Unknown NSE report {name!r}")


def read_report(name, body):
    day, url, alternate = report_details(name)
    rows = csv.DictReader(StringIO(body.decode("utf-8-sig", errors="replace")))
    result = {}
    for row in rows:
        if alternate and row["MKT"].strip() != "Y":
            continue
        index = row["SECURITY" if alternate else "Index Name"].strip().title()
        if index not in EQUITIES:
            continue
        if index in result:
            raise ValueError(f"Duplicate {index} in {name}")
        if alternate:
            value = float(row["CLOSE_PRICE"])
            prior = float(row["PREV_CL_PR"])
        else:
            if datetime.strptime(row["Index Date"].strip(), "%d-%m-%Y") != day:
                raise ValueError(f"Unexpected index date in {name}")
            value = float(row["Closing Index Value"])
            prior = round(value - float(row["Points Change"]), 2)
        if not all(isfinite(x) and x > 0 for x in (value, prior)):
            raise ValueError(f"Bad price for {index} in {name}")
        result[index] = (value, prior)
    if set(result) != set(EQUITIES):
        raise ValueError(f"Incomplete index pair in {name}")
    return day, url, result


def read_indices(path=ARCHIVE):
    closes, audit = {}, []
    with ZipFile(path) as archive:
        for file in archive.infolist():
            body = archive.read(file)
            day, url, pair = read_report(file.filename, body)
            if day in closes:
                raise ValueError(f"Duplicate NSE session {day.date()}")
            closes[day] = {symbol: pair[symbol][0] for symbol in EQUITIES}
            digest = sha256(body).hexdigest()
            for symbol in EQUITIES:
                value, prior = pair[symbol]
                audit.append(dict(Date=day, series=symbol, nse_close=value, previous_close=prior,
                                  file=file.filename, url=url, sha256=digest))
    if not closes:
        raise ValueError("No NSE price reports")
    prices = pd.DataFrame.from_dict(closes, orient="index").sort_index().rename_axis("Date")
    checks = pd.DataFrame(audit).sort_values(["Date", "series"])
    checks["previous_observed"] = checks.groupby("series").nse_close.shift()
    delta = (checks.previous_close - checks.previous_observed).abs()
    checks["status"] = "Agrees"
    checks.loc[delta.isna(), "status"] = "First close"
    checks.loc[delta.gt(0.011), "status"] = "Review"
    return prices, checks


def fetch_report(name):
    """Download a single report directly from NSE. Keep only the price CSV from PR files."""
    _, url, alternate = report_details(name)
    with urlopen(url, timeout=45) as response:
        body = response.read()
    if alternate:
        with ZipFile(BytesIO(body)) as archive:
            body = archive.read(name)
    read_report(name, body)
    return body


def redownload(target):
    """Re-fetch the recorded sessions into a separate archive and check all hashes."""
    manifest = pd.read_csv(RAW / "nse_sessions.csv")
    with ZipFile(target, "x", compression=ZIP_DEFLATED) as archive:
        for row in manifest.itertuples():
            body = fetch_report(row.file)
            if sha256(body).hexdigest() != row.sha256:
                raise ValueError(f"NSE content changed for {row.file}. Review before updating.")
            archive.writestr(row.file, body)
            sleep(.4)
    read_indices(target)


if __name__ == "__main__":
    redownload(Path("nse_redownload.zip"))
