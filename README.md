# milkenomics-index

A reproducible multivariate time-series analysis of U.S. retail milk prices
and consumer sentiment, 2020–2025 — with results published to a static site
where they can be inspected, replicated, and debated under scientific-method
norms.

**Site:** https://ezrazhang7.github.io/milkenomics-index/
**Plan:** [`docs/PRD.md`](docs/PRD.md) · **Working agreements:** [`AGENTS.md`](AGENTS.md)

## Question

The shelf price of a gallon of milk is one of the most frequently observed
prices in American life. Does it carry predictive content for aggregate
consumer sentiment beyond headline inflation? Three hypotheses (H1–H3) were
pre-registered in the PRD before estimation.

## Headline result (vintage 2026-07-30)

Over 2020–2025, in a trivariate VAR controlling for CPI inflation:

- **H1 — not supported.** Real milk price changes do **not** Granger-cause
  sentiment changes (p ≈ 0.31).
- **H2 — supported.** No reverse causality from sentiment to milk prices
  (p ≈ 0.94).
- **H3 — supported.** No cointegration between log real milk price and log
  sentiment (Johansen rank 0).

Verdicts are unchanged in the 2015–2025 robustness window and when the
interpolated 2025-10 gap month is excluded. A published null is still a
result; effect sizes, IRFs, FEVD, and all diagnostics are on the
[results page](https://ezrazhang7.github.io/milkenomics-index/results.html).

## Reproduce

```bash
git clone https://github.com/ezrazhang7/milkenomics-index
cd milkenomics-index
pip install -e .                    # pandas + statsmodels
python -m milkenomics.pipeline      # regenerates results/results.json (deterministic)
python -m http.server -d docs 8000  # preview the site locally
```

To refresh data snapshots (new vintage): set `FRED_API_KEY` and run
`python -m milkenomics.fetch` (see [`data/README.md`](data/README.md) for
sources, the 2025-10 gap, and required citations).

## Layout

```
data/raw/          FRED snapshots (BLS milk price, UMCSENT, CPIAUCSL)
src/milkenomics/   pipeline: data → transforms → VAR/Granger/Johansen/IRF → JSON
results/           results.json — the single source of truth for every number
docs/              PRD + the static site (GitHub Pages); site computes nothing
```

## Discussing / disputing the results

Open a thread in
[Discussions](https://github.com/ezrazhang7/milkenomics-index/discussions)
(also embedded on the site's discussion page). House format:
**Claim → Evidence → Method → Limitations.** Replications — successful or
failed — are the most valued contribution.

## Data citations

Required citations for BLS and University of Michigan (copyrighted) series
are listed in [`data/README.md`](data/README.md).
