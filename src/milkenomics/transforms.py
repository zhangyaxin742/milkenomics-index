"""Deterministic transformations of the aligned panel.

Every function documents its units. Naming convention used throughout the
pipeline and results schema:

- ``rmilk``      real milk price, USD of 2020-01 purchasing power
- ``dln_rmilk``  month-over-month log difference of real milk price
- ``d_sent``     month-over-month first difference of the sentiment index
- ``milk_yoy``   12-month % change of nominal milk price
- ``cpi_yoy``    12-month % change of CPI (headline inflation, %)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BASE_PERIOD = "2020-01-01"  # real-price base month (arbitrary, disclosed)


def build_features(panel: pd.DataFrame) -> pd.DataFrame:
    """Augment the raw panel (columns: milk, sent, cpi) with study variables."""
    out = panel.copy()
    base_cpi = panel.loc[BASE_PERIOD, "cpi"]
    out["rmilk"] = panel["milk"] / panel["cpi"] * base_cpi
    out["ln_rmilk"] = np.log(out["rmilk"])
    out["ln_sent"] = np.log(panel["sent"])
    out["dln_rmilk"] = out["ln_rmilk"].diff()
    out["d_sent"] = panel["sent"].diff()
    out["milk_yoy"] = panel["milk"].pct_change(12) * 100
    out["cpi_yoy"] = panel["cpi"].pct_change(12) * 100
    return out


def rolling_corr(features: pd.DataFrame, window: int = 12) -> pd.Series:
    """Rolling Pearson correlation of dln_rmilk vs d_sent (PRD §3.4.1)."""
    return (
        features["dln_rmilk"].rolling(window).corr(features["d_sent"]).rename("rolling_corr_12m")
    )
