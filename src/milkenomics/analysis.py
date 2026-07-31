"""Econometric tests and models (PRD §3.4).

Pure functions from DataFrames to plain dicts/lists so the exporter can
serialize without knowing statsmodels internals. All randomness is seeded by
the caller via numpy's global state (pipeline sets config.SEED once).
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tsa.vector_ar.vecm import coint_johansen

from .config import ALPHA, IRF_HORIZON, LAG_CRITERION, MAX_LAGS


def stationarity_tests(series: pd.Series) -> dict:
    """ADF (H0: unit root) + KPSS (H0: stationary); joint verdict per PRD §3.4.2."""
    x = series.dropna()
    adf_stat, adf_p, *_ = adfuller(x, autolag="AIC")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # KPSS p-value interpolation warnings
        kpss_stat, kpss_p, *_ = kpss(x, regression="c", nlags="auto")
    if adf_p < ALPHA and kpss_p >= ALPHA:
        verdict = "stationary"
    elif adf_p >= ALPHA and kpss_p < ALPHA:
        verdict = "unit_root"
    else:
        verdict = "inconclusive"
    return {
        "n": int(len(x)),
        "adf_stat": round(float(adf_stat), 4),
        "adf_p": round(float(adf_p), 4),
        "kpss_stat": round(float(kpss_stat), 4),
        "kpss_p": round(float(kpss_p), 4),
        "verdict": verdict,
    }


def select_lags(data: pd.DataFrame) -> dict:
    sel = VAR(data).select_order(maxlags=MAX_LAGS)
    orders = {k: int(v) for k, v in sel.selected_orders.items()}
    chosen = max(1, orders[LAG_CRITERION])  # p=0 is not a usable VAR order
    return {**orders, "chosen": chosen, "criterion": LAG_CRITERION}


def fit_var(data: pd.DataFrame, lags: int):
    """Fit VAR(p); returns (results, diagnostics dict)."""
    res = VAR(data).fit(lags)
    eigs = np.abs(res.roots) ** -1  # companion eigenvalue moduli
    lb = {
        col: round(float(acorr_ljungbox(res.resid[col], lags=[12]).iloc[0]["lb_pvalue"]), 4)
        for col in data.columns
    }
    diag = {
        "order": int(res.k_ar),
        "n": int(res.nobs),
        "stable": bool(res.is_stable()),
        "max_eig_modulus": round(float(eigs.max()), 4),
        "ljung_box_p_lag12": lb,
    }
    return res, diag


def granger_tests(res, caused_causing_pairs: list[tuple[str, str]]) -> list[dict]:
    """Wald Granger-causality tests on a fitted VAR for the given pairs."""
    out = []
    for caused, causing in caused_causing_pairs:
        t = res.test_causality(caused, [causing], kind="wald")
        p = float(t.pvalue)
        out.append(
            {
                "direction": f"{causing} -> {caused}",
                "lags": int(res.k_ar),
                "wald_stat": round(float(t.test_statistic), 4),
                "p_value": round(p, 4),
                "verdict_05": "reject_no_causality" if p < 0.05 else "fail_to_reject",
                "verdict_10": "reject_no_causality" if p < 0.10 else "fail_to_reject",
            }
        )
    return out


def johansen_test(levels: pd.DataFrame) -> dict:
    """Johansen trace test on log levels (PRD §3.4.6). det_order=0, k=2."""
    j = coint_johansen(levels.dropna(), det_order=0, k_ar_diff=2)
    trace = [round(float(v), 4) for v in j.lr1]
    crit95 = [round(float(v), 4) for v in j.cvt[:, 1]]
    rank = 0
    for stat, cv in zip(trace, crit95):
        if stat > cv:
            rank += 1
        else:
            break
    return {"trace_stats": trace, "crit_vals_95": crit95, "rank": rank}


def irf_fevd(res, ordering: list[str]) -> tuple[dict, dict]:
    """Orthogonalized IRFs with 95% asymptotic bands, plus FEVD at horizon."""
    irf = res.irf(IRF_HORIZON)
    bands = irf.errband_mc(orth=True, repl=500, signif=0.05, seed=1)
    lower, upper = bands
    names = list(res.names)
    responses = {}
    for i, resp in enumerate(names):
        for j, shock in enumerate(names):
            key = f"{shock}->{resp}"
            responses[key] = [
                {
                    "h": h,
                    "value": round(float(irf.orth_irfs[h, i, j]), 6),
                    "lo": round(float(lower[h, i, j]), 6),
                    "hi": round(float(upper[h, i, j]), 6),
                }
                for h in range(IRF_HORIZON + 1)
            ]
    fevd = res.fevd(IRF_HORIZON)
    shares = {
        resp: {shock: round(float(fevd.decomp[i, -1, j]), 4) for j, shock in enumerate(names)}
        for i, resp in enumerate(names)
    }
    irf_out = {"horizon": IRF_HORIZON, "ordering": ordering, "responses": responses}
    fevd_out = {"horizon": IRF_HORIZON, "shares": shares}
    return irf_out, fevd_out
