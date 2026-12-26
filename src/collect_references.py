import csv
import io
import json
from datetime import datetime
from html import unescape
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from .paths import RAW

BASE = RAW / "references"
RBI_URL = "https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx"
ARCHIVE_URL = "https://zenodo.org/records/22228722/files/rbi_forex_reference_rates_wide.csv?download=1"
FBIL_URL = ("https://www.fbil.org.in/wasdm/refrates/fetchfiltered?"
            "fromDate=2018-7-10&toDate=2026-12-18&authenticated=false")


def fetch_fbil():
    rows = json.loads(fetch(FBIL_URL))
    rates = [(entry["processRunDate"][:10], entry["rate"]) for entry in rows
             if entry["subProdName"] == "INR / 1 USD"]
    if not rates:
        raise ValueError("No USD observations received from FBIL.")
    print("FBIL", len(rates), min(rates), max(rates))
    with (BASE / "fbil_usd.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["processRunDate", "INR / 1 USD"])
        writer.writerows(rates)


def fetch(url, *args, body=None):
    result = subprocess.run(["curl.exe", "-4", "-fsSL", "--max-time", "25", *args, url],
                            input=body, capture_output=True, check=True)
    return result.stdout


def rbi_table(start, end):
    """Submit the public USD date form. Persist only the visible table, never session fields."""
    with TemporaryDirectory() as tmp:
        jar = str(Path(tmp) / "session")
        initial = fetch(RBI_URL, "-c", jar).decode("utf8")
        form = dict(re.findall(r'<input type="hidden" name="([\w$]+)"[^>]*?value="([^"]*)"', initial))
        form.update({"UsrFontCntr$txtSearch": "", "chkUSD": "on", "txtFromDate": start.strftime("%d/%m/%Y"),
                     "txtToDate": end.strftime("%d/%m/%Y"), "btnSubmit": " GO "})
        response = fetch(RBI_URL, "-b", jar, "-e", RBI_URL, "--data-binary", "@-",
                         body=urlencode(form).encode()).decode("utf8")
    output = io.StringIO()
    writer = csv.writer(output)
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", response, re.S | re.I):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.S | re.I)
        writer.writerow([" ".join(unescape(re.sub(r"<[^>]*>", "", c)).split()) for c in cells])
    if "Date,USD (INR / 1 USD)" not in output.getvalue() or output.getvalue().count("\n") < 1000:
        raise ValueError("Incomplete response from the RBI archive.")
    return output.getvalue().encode("utf8")


def collect():
    BASE.mkdir(exist_ok=True)
    rbi = BASE / "rbi_archive.csv"
    if not rbi.exists():
        rbi.write_bytes(rbi_table(datetime(2016, 4, 1), datetime(2026, 12, 18)))
    archive = BASE / "zenodo_22228722.csv"
    if not archive.exists():
        data = fetch(ARCHIVE_URL)
        if b"USD" not in data[:200] or data.count(b"\n") < 6000:
            raise ValueError("Check the archived reference rates.")
        archive.write_bytes(data)
    if not (BASE / "fbil_usd.csv").exists():
        fetch_fbil()


if __name__ == "__main__":
    collect()
