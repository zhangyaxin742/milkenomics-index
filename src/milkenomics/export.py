"""Serialization of pipeline outputs to results/results.json (PRD §5).

The site renders this file verbatim; keep the schema stable and bump
SCHEMA_VERSION on breaking changes.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd

from .config import DATA_RETRIEVED, RESULTS_DIR, SCHEMA_VERSION, SERIES


def series_records(s: pd.Series, ndigits: int = 4) -> list[dict]:
    out = []
    for ts, v in s.dropna().items():
        out.append({"date": ts.strftime("%Y-%m-%d"), "value": round(float(v), ndigits)})
    return out


def write_results(payload: dict) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    payload["meta"]["schema_version"] = SCHEMA_VERSION
    payload["meta"]["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload["meta"]["data_retrieved"] = DATA_RETRIEVED
    payload["meta"]["citations"] = [s.citation for s in SERIES.values()]
    path = RESULTS_DIR / "results.json"
    text = json.dumps(payload, indent=1) + "\n"
    path.write_text(text)
    # Mirror for the static site: GitHub Pages serves only /docs, so the site
    # reads this copy. results/results.json remains the canonical artifact.
    mirror = RESULTS_DIR.parent / "docs" / "assets" / "results.json"
    mirror.parent.mkdir(parents=True, exist_ok=True)
    mirror.write_text(text)
    print(f"wrote {path} ({path.stat().st_size/1024:.1f} KiB) and mirrored to {mirror}")
