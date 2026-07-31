# Milkenomics Index — Product & Research Requirements Document

**Version:** 1.0 · **Date:** 2026-07-30 · **Status:** Approved for build

---

## 1. Purpose

Milkenomics Index is a reproducible research project that models the
relationship between U.S. retail milk prices and consumer sentiment over
2020–2025, and publishes the results on a public site where findings can be
inspected, replicated, challenged, and discussed under scientific-method
norms.

The one-line thesis being tested: **the shelf price of a gallon of milk is a
high-salience price signal, so movements in milk prices should carry
predictive content for (and/or respond to) aggregate consumer sentiment beyond
what headline inflation explains.**

## 2. Deliverables

1. **`milkenomics/` Python package** — a modular pipeline: load → validate →
   transform → test → model → export.
2. **`results/` artifacts** — machine-readable JSON (and CSV) outputs of every
   statistic the site displays. The site never computes statistics; it renders
   what the pipeline exported. One source of truth.
3. **Website (`docs/`, GitHub Pages)** — overview, data, methodology, results
   with interactive charts, and a discussion page wired to GitHub Discussions
   (giscus) with a structured scientific-method template.
4. **Documentation** — this PRD, `AGENTS.md` (working agreements for
   AI/human contributors), and `data/README.md` (provenance & citations).

## 3. Research design

### 3.1 Variables

| Symbol | Series | Transformation(s) |
| --- | --- | --- |
| `milk` | APU0000709112 — avg. price, gallon of fortified whole milk, U.S. city average (USD, NSA, monthly) | log level; log first difference (`Δln`); YoY % change |
| `sent` | UMCSENT — Univ. of Michigan Consumer Sentiment (index, NSA, monthly) | level; first difference; YoY % change |
| `cpi`  | CPIAUCSL — CPI-U all items (SA, monthly) | deflator for real milk price `rmilk = milk / cpi × 100`; YoY inflation control |

Rationale for the retail *average price* series rather than a CPI component:
sentiment plausibly responds to the *posted price level* consumers see weekly,
not to an abstract index. BLS's caveat (average prices measure levels, not
change) is respected: differenced/log transformations are computed by us and
the caveat is disclosed on the site.

### 3.2 Hypotheses (pre-registered in this document)

- **H1 (price → sentiment):** Lagged changes in (real) milk prices Granger-cause
  changes in consumer sentiment, controlling for headline inflation.
  Expected sign: negative.
- **H2 (sentiment → price):** Lagged sentiment changes do **not** Granger-cause
  milk price changes (retail dairy pricing is supply-chain driven at monthly
  frequency). Null expected to survive.
- **H3 (long run):** Log real milk price and sentiment are not cointegrated
  over the sample (both driven by different long-run forces). Johansen test
  expected to find rank 0; if rank ≥ 1, estimate a VECM instead of a VAR in
  differences and report the error-correction term.

Falsifiability: each hypothesis has a stated test, statistic, and rejection
rule (§3.4). Results are published whether or not they support the thesis.

### 3.3 Sample

- **Primary window:** 2020-01 through 2025-12 (72 monthly obs.) per the repo's
  stated scope. Small-sample caveats are disclosed prominently.
- **Robustness window:** 2015-01 through 2025-12 (132 obs.) to check that
  primary-window findings are not artifacts of the COVID/inflation regime.
- **Known gap:** 2025-10 is missing for BLS series (data-collection
  disruption). Handling: linear interpolation for that single interior point,
  flagged in outputs (`n_interpolated`); sensitivity re-run excluding the
  interpolated month must not flip any test conclusion, else both results are
  reported side-by-side.

### 3.4 Methods (in execution order)

1. **Descriptives:** levels, YoY, real milk price; rolling 12-month Pearson
   correlation between `Δln rmilk` and `Δ sent`.
2. **Stationarity:** ADF (H0: unit root) and KPSS (H0: stationary) on each
   candidate series/transformation. A series is treated as I(0) only when ADF
   rejects at 5% **and** KPSS fails to reject at 5%; conflicts are documented
   and the differenced form is used.
3. **Lag selection:** AIC/BIC/HQIC over p ∈ [1, 6] on the stationary system;
   BIC is the default given n = 72, with AIC reported.
4. **VAR:** bivariate (`Δln rmilk`, `Δ sent`) baseline; trivariate robustness
   adding YoY CPI inflation. Stability (all eigenvalue moduli < 1) and
   residual whiteness (Ljung–Box) are required diagnostics.
5. **Granger causality:** Wald tests both directions; α = 0.05 with results
   also reported at 0.10 to avoid threshold-gaming; p-values published, not
   just verdicts.
6. **Cointegration:** Johansen trace test on log levels (real milk, sentiment).
   Rank 0 → VAR in differences stands. Rank ≥ 1 → VECM, report EC term.
7. **Impulse responses & FEVD:** orthogonalized IRFs (Cholesky, ordering
   price → sentiment, i.e., price treated as the slower-moving/structural
   variable; reverse ordering reported as robustness), 12-month horizon,
   bootstrap CIs; forecast-error variance decomposition at h = 12.
8. **Out of scope (v1):** deep-learning models (the original stub's
   TensorFlow/Keras direction). Documented as a possible v2 extension once the
   classical baseline exists; with n = 72, an LSTM is not defensible.

### 3.5 Threats to validity (disclosed on site)

Small sample; COVID structural break inside the primary window; sentiment is
survey-based and revised; average-price series methodology caveat; national
aggregation masks regional dispersion; omitted variables (gas prices, egg
prices, media coverage). None are "fixed" silently — each maps to either a
robustness check or a limitation statement.

## 4. System architecture

```
data/raw/*.csv ──▶ milkenomics.data (load, validate, gap-handle)
                    │
                    ▼
                milkenomics.transforms (log, diff, yoy, deflate, align)
                    │
                    ▼
                milkenomics.analysis (adf/kpss, var, granger, johansen, irf, fevd)
                    │
                    ▼
                milkenomics.export ──▶ results/results.json (+ tidy CSVs)
                                            │
                                            ▼
                                     docs/  (static site reads JSON,
                                            renders with Plotly; giscus
                                            for discussion)
```

Design rules:

- **Pure functions over state.** Each module exposes functions taking/returning
  DataFrames or dataclasses; no hidden globals. Config in `milkenomics/config.py`.
- **The site is dumb.** All numbers on the site trace to `results/results.json`
  (schema in §5). No client-side statistics.
- **Snapshots are the default input**; `milkenomics.fetch` refreshes them via
  the FRED API when `FRED_API_KEY` is set. The pipeline itself never touches
  the network.
- **Determinism.** Same inputs → same JSON, bit-for-bit (bootstrap seeded).

## 5. Results schema (contract between pipeline and site)

`results/results.json` top-level keys:

- `meta`: generated_at, package version, sample windows, n_obs, n_interpolated,
  data retrieval date, series citations.
- `series`: arrays of `{date, value}` for each display series (nominal milk,
  real milk, sentiment, cpi_yoy, milk_yoy, rolling_corr_12m).
- `stationarity`: per series/transform → {adf_stat, adf_p, kpss_stat, kpss_p,
  verdict}.
- `lag_selection`: {aic: p, bic: p, hqic: p, chosen: p, criterion: "bic"}.
- `var`: {order, n, stable, max_eig_modulus, ljung_box: {...}, coefficients: [...]}.
- `granger`: [{direction, lags, wald_stat, p_value, verdict_05, verdict_10}]
  for both windows and both model sizes.
- `johansen`: {trace_stats, crit_vals_95, rank}.
- `irf`: {horizon, ordering, responses: {shock→response: [{h, value, lo, hi}]}}.
- `fevd`: {horizon, shares}.
- `hypotheses`: [{id, statement, test, result, supported}] — the site's
  headline table.

Any schema change bumps `meta.schema_version` and the site's loader guard.

## 6. Website requirements

- **Stack:** static HTML/CSS/JS in `docs/` (GitHub Pages, no build step),
  Plotly via CDN for charts, `.nojekyll` present. No frameworks — the payload
  is one JSON file and four pages.
- **Pages:** `index.html` (thesis, headline findings), `methodology.html`
  (mirrors §3, links to PRD), `results.html` (interactive charts + every test
  table), `discussion.html` (scientific-method template + giscus embed +
  direct link to GitHub Discussions).
- **Scientific-method discussion norms** (rendered on the discussion page):
  posts should state *Claim → Evidence → Method → Limitations*; replications
  and refutations are first-class; "it feels wrong" without evidence is
  flagged kindly. Category mapping: Hypotheses / Replications / Methods /
  General.
- **Accessibility/perf:** single-column readable layout, no blocking assets
  besides Plotly CDN, charts degrade to tables if JSON fails to load.

## 7. Engineering standards

- Conventional commits (`feat:`, `fix:`, `chore:`, `docs:`), small and
  frequent; each commit leaves the repo in a working state.
- Minimal diffs — do not rewrite a section when a line edit suffices.
- Python ≥ 3.10, `pandas` + `statsmodels` only for the core (no TF/keras in v1).
- Smoke test: `python -m milkenomics.pipeline` runs end-to-end from a clean
  clone and regenerates `results/results.json`.

## 8. Milestones

| # | Milestone | Definition of done |
| - | --- | --- |
| M1 | Data layer | snapshots + provenance committed; loader validates schema & gap |
| M2 | Plan docs | PRD + AGENTS.md committed |
| M3 | Analysis pipeline | all §3.4 methods implemented, deterministic JSON export |
| M4 | Results vintage 1 | `results/results.json` committed, hypotheses table populated |
| M5 | Site | four pages live from `docs/`, charts render from JSON, giscus wired |
| M6 | Ship | README rewritten, stub removed, Pages + Discussions enabled |
