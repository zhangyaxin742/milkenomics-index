"""Refresh data/raw snapshots from the FRED API (AGENTS.md rule 2: only this
module touches the network).

Usage:
    export FRED_API_KEY=...   # free key: https://fred.stlouisfed.org/docs/api/api_key.html
    python -m milkenomics.fetch
"""
from __future__ import annotations

import csv
import json
import os
import sys
import urllib.parse
import urllib.request

from .config import DATA_RAW, SERIES

API_URL = "https://api.stlouisfed.org/fred/series/observations"
START = "2014-01-01"  # snapshot start (pre-sample buffer; PRD §3.3)


def fetch_series(series_id: str, api_key: str) -> list[tuple[str, str]]:
    params = urllib.parse.urlencode(
        {
            "series_id": series_id,
            "api_key": api_key,
            "file_type": "json",
            "observation_start": START,
        }
    )
    with urllib.request.urlopen(f"{API_URL}?{params}", timeout=30) as resp:
        obs = json.load(resp)["observations"]
    # FRED encodes missing values as "."; store them as empty cells.
    return [(o["date"], "" if o["value"] == "." else o["value"]) for o in obs]


def main() -> None:
    api_key = os.environ.get("FRED_API_KEY")
    if not api_key:
        sys.exit("FRED_API_KEY is not set; see data/README.md.")
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    for spec in SERIES.values():
        rows = fetch_series(spec.series_id, api_key)
        path = DATA_RAW / f"{spec.series_id}.csv"
        with path.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", spec.series_id])
            w.writerows(rows)
        print(f"refreshed {path.name}: {len(rows)} rows")
    print("Remember to update the retrieval date in data/README.md and config.DATA_RETRIEVED.")


if __name__ == "__main__":
    main()
