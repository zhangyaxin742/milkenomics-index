"""Central configuration for the milkenomics pipeline.

All windows, series identifiers, and estimation settings live here so that
analysis modules stay pure and the PRD's pre-registered choices are encoded
in exactly one place (PRD §3).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = REPO_ROOT / "data" / "raw"
RESULTS_DIR = REPO_ROOT / "results"

SEED = 20260730  # determinism (AGENTS.md rule 3)
SCHEMA_VERSION = 1


@dataclass(frozen=True)
class Series:
    series_id: str
    name: str
    units: str
    citation: str


SERIES = {
    "milk": Series(
        "APU0000709112",
        "Avg. Price: Milk, Fresh, Whole, Fortified (per gallon), U.S. City Average",
        "USD, NSA, monthly",
        "U.S. Bureau of Labor Statistics via FRED (APU0000709112)",
    ),
    "sent": Series(
        "UMCSENT",
        "University of Michigan: Consumer Sentiment",
        "Index 1966:Q1=100, NSA, monthly",
        "Surveys of Consumers, University of Michigan © via FRED (UMCSENT)",
    ),
    "cpi": Series(
        "CPIAUCSL",
        "CPI-U: All Items, U.S. City Average",
        "Index 1982-84=100, SA, monthly",
        "U.S. Bureau of Labor Statistics via FRED (CPIAUCSL)",
    ),
}

# Pre-registered sample windows (PRD §3.3).
PRIMARY_WINDOW = ("2020-01-01", "2025-12-01")
ROBUSTNESS_WINDOW = ("2015-01-01", "2025-12-01")

# Estimation settings (PRD §3.4).
MAX_LAGS = 6
LAG_CRITERION = "bic"
IRF_HORIZON = 12
ALPHA = 0.05
DATA_RETRIEVED = "2026-07-30"
