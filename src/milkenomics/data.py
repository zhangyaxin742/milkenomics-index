"""Loading and validation of raw FRED snapshots.

Responsibilities (and nothing more): read `data/raw/*.csv`, validate schema
and monthly continuity, interpolate the known single-month gap (PRD §3.3),
and return one aligned monthly DataFrame indexed by period start date.
"""
from __future__ import annotations

import pandas as pd

from .config import DATA_RAW, SERIES


def load_series(key: str) -> pd.Series:
    """Load one snapshot as a float Series indexed by Timestamp.

    Empty cells (source gaps) become NaN and are counted by the caller.
    """
    spec = SERIES[key]
    path = DATA_RAW / f"{spec.series_id}.csv"
    df = pd.read_csv(path, parse_dates=["date"])
    expected_cols = ["date", spec.series_id]
    if list(df.columns) != expected_cols:
        raise ValueError(f"{path.name}: expected columns {expected_cols}, got {list(df.columns)}")
    s = df.set_index("date")[spec.series_id].astype(float)
    s.name = key
    if not s.index.is_monotonic_increasing:
        raise ValueError(f"{path.name}: dates are not sorted ascending")
    # Monthly continuity: every month between first and last must be present.
    full = pd.date_range(s.index[0], s.index[-1], freq="MS")
    missing_rows = full.difference(s.index)
    if len(missing_rows) > 0:
        raise ValueError(f"{path.name}: missing month rows {list(missing_rows)}")
    return s


def load_panel() -> tuple[pd.DataFrame, int]:
    """Return (aligned panel, n_interpolated).

    Interior single-month NaNs are linearly interpolated (the 2025-10 BLS
    gap); the count is reported so results disclose it (results.json
    ``meta.n_interpolated``). Leading/trailing NaNs are left untouched and
    trimmed by window selection downstream.
    """
    panel = pd.concat([load_series(k) for k in SERIES], axis=1)
    filled = panel.interpolate(method="linear", limit=1, limit_area="inside")
    n_interpolated = int((panel.isna() & filled.notna()).sum().sum())
    return filled, n_interpolated


def window(panel: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Slice an inclusive [start, end] window and drop incomplete rows."""
    return panel.loc[start:end].dropna()
