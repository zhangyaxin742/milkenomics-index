"""End-to-end pipeline: data -> transforms -> tests/models -> results.json.

Run with:  python -m milkenomics.pipeline
"""
from __future__ import annotations

import numpy as np

from . import analysis, transforms
from .config import PRIMARY_WINDOW, ROBUSTNESS_WINDOW, SEED
from .data import load_panel, window
from .export import series_records, write_results

# Variables entering the VAR systems (PRD §3.4.4).
BIVARIATE = ["dln_rmilk", "d_sent"]
TRIVARIATE = ["dln_rmilk", "d_sent", "cpi_yoy"]
GRANGER_PAIRS = [("d_sent", "dln_rmilk"), ("dln_rmilk", "d_sent")]


def run_window(features, start: str, end: str, label: str) -> dict:
    """All estimation for one sample window; returns a results fragment."""
    out: dict = {"label": label, "start": start, "end": end}

    biv = window(features[BIVARIATE], start, end)
    tri = window(features[TRIVARIATE], start, end)
    out["n_obs"] = int(len(biv))

    out["lag_selection"] = analysis.select_lags(biv)
    p = out["lag_selection"]["chosen"]

    res_biv, diag_biv = analysis.fit_var(biv, p)
    res_tri, diag_tri = analysis.fit_var(tri, p)
    out["var"] = {"bivariate": diag_biv, "trivariate": diag_tri}

    out["granger"] = {
        "bivariate": analysis.granger_tests(res_biv, GRANGER_PAIRS),
        "trivariate": analysis.granger_tests(res_tri, GRANGER_PAIRS),
    }

    levels = window(features[["ln_rmilk", "ln_sent"]], start, end)
    out["johansen"] = analysis.johansen_test(levels)

    irf, fevd = analysis.irf_fevd(res_biv, ordering=BIVARIATE)
    out["irf"] = irf
    out["fevd"] = fevd
    return out


def evaluate_hypotheses(primary: dict) -> list[dict]:
    """Map pre-registered H1-H3 (PRD §3.2) to test outcomes on the primary window."""
    g = {t["direction"]: t for t in primary["granger"]["trivariate"]}
    h1 = g["dln_rmilk -> d_sent"]
    h2 = g["d_sent -> dln_rmilk"]
    rank = primary["johansen"]["rank"]
    return [
        {
            "id": "H1",
            "statement": "Lagged real milk price changes Granger-cause sentiment changes (controlling for CPI inflation).",
            "test": f"Wald Granger test, trivariate VAR({h1['lags']}), primary window",
            "result": f"p = {h1['p_value']}",
            "supported": h1["p_value"] < 0.05,
        },
        {
            "id": "H2",
            "statement": "Lagged sentiment changes do NOT Granger-cause milk price changes.",
            "test": f"Wald Granger test, trivariate VAR({h2['lags']}), primary window",
            "result": f"p = {h2['p_value']}",
            "supported": h2["p_value"] >= 0.05,
        },
        {
            "id": "H3",
            "statement": "Log real milk price and log sentiment are not cointegrated (Johansen rank 0).",
            "test": "Johansen trace test on log levels, primary window",
            "result": f"rank = {rank}",
            "supported": rank == 0,
        },
    ]


def main() -> None:
    np.random.seed(SEED)
    panel, n_interp = load_panel()
    features = transforms.build_features(panel)
    rc = transforms.rolling_corr(features)

    stationarity = {
        name: analysis.stationarity_tests(window(features[[name]], *PRIMARY_WINDOW)[name])
        for name in ["ln_rmilk", "ln_sent", "dln_rmilk", "d_sent", "cpi_yoy"]
    }

    primary = run_window(features, *PRIMARY_WINDOW, label="primary_2020_2025")
    robustness = run_window(features, *ROBUSTNESS_WINDOW, label="robustness_2015_2025")

    payload = {
        "meta": {
            "primary_window": list(PRIMARY_WINDOW),
            "robustness_window": list(ROBUSTNESS_WINDOW),
            "n_obs_primary": primary["n_obs"],
            "n_interpolated": n_interp,
        },
        "series": {
            "milk": series_records(features["milk"]),
            "rmilk": series_records(features["rmilk"]),
            "sent": series_records(features["sent"]),
            "milk_yoy": series_records(features["milk_yoy"], 2),
            "cpi_yoy": series_records(features["cpi_yoy"], 2),
            "rolling_corr_12m": series_records(rc),
        },
        "stationarity": stationarity,
        "windows": {"primary": primary, "robustness": robustness},
        "hypotheses": evaluate_hypotheses(primary),
    }
    write_results(payload)


if __name__ == "__main__":
    main()
