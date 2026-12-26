"""Optional internet refresh. The dashboard and offline rebuild use local files."""
import json
import csv
import io
import re
from html import unescape
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from urllib.request import Request, urlopen

from .paths import RAW

IST = timezone(timedelta(hours=5, minutes=30))
URLS = {
    "brent.csv": "https://www.eia.gov/dnav/pet/hist/RBRTED.htm",
    "fx.html": "https://www.federalreserve.gov/releases/h10/hist/dat00_in.htm",
}


def eia_csv(page):
    """Export the week label and five weekday cells from EIA's daily table."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Week Of", "Mon", "Tue", "Wed", "Thu", "Fri"])
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", page, re.I | re.S):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", row, re.I | re.S)
        cells = [unescape(re.sub(r"<[^>]*>", "", v)).strip() for v in cells]
        if len(cells) == 6 and re.match(r"\d{4}\s+\w{3}-", cells[0]) and cells[0][:4] >= "2016":
            writer.writerow(cells)
    if len(output.getvalue().splitlines()) < 520:
        raise ValueError("Check the EIA web table. Keep the included snapshot if it is unavailable.")
    return output.getvalue().encode()


def fetch(item):
    name, url = item
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36"})
    with urlopen(req, timeout=125) as response:
        body = response.read()
    if len(body) < 60000:
        raise ValueError(f"Unexpected response for {name}")
    if name == "brent.csv":
        body = eia_csv(body.decode("utf-8", errors="replace"))
    print(name, len(body), "bytes", flush=True)
    return name, body


def download():
    from .reference_study import check_sources
    check_sources()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = dict(pool.map(fetch, URLS.items()))
    for name, body in results.items():
        (RAW / name).write_bytes(body)
    record_sources()
    print("Updated Brent and Fed observations. The exchange calendar is a separately versioned snapshot.")


def record_sources():
    from .reference_study import source_inventory
    path = RAW / "sources.json"
    info = json.loads(path.read_text(encoding="utf-8"))
    info["commodity_fx_ist"] = datetime.now(IST).isoformat(timespec="seconds")
    info["retrieved_ist"] = info["commodity_fx_ist"]
    info["urls"].update(URLS)
    path.write_text(json.dumps(info, indent=2), encoding="utf-8")
    source_inventory().to_csv(RAW / "reference_manifest.csv", index=False)


if __name__ == "__main__":
    download()
