# AGENTS.md — Working agreements for milkenomics-index

This file orients any agent (human or AI) contributing to this repo. Read
`docs/PRD.md` before changing anything; it is the scope contract.

## What this repo is

A reproducible multivariate time-series study of U.S. retail milk prices vs.
consumer sentiment (2020–2025), plus a static site (in `docs/`, served by
GitHub Pages) that presents results and hosts discussion via GitHub
Discussions/giscus.

## Layout

```
data/raw/            FRED snapshots (see data/README.md for citations)
src/milkenomics/     analysis package (pure functions, no network in pipeline)
results/             exported results.json + tidy CSVs (site's only data source)
docs/                PRD.md + the static website (index/methodology/results/discussion)
```

## Commands

```bash
pip install -e .                      # or: pip install pandas statsmodels
python -m milkenomics.pipeline        # regenerate results/ from data/raw/
python -m milkenomics.fetch           # refresh snapshots (needs FRED_API_KEY)
python -m http.server -d docs 8000    # preview the site locally
```

## Hard rules

1. **The site never computes statistics.** Every number rendered must come
   from `results/results.json`. If you need a new number, add it to the
   exporter, re-run the pipeline, and commit the new JSON.
2. **The pipeline never touches the network.** Only `milkenomics.fetch` may.
3. **Determinism.** Bootstrap/simulation code must be seeded from
   `config.SEED`. Same inputs ⇒ identical JSON.
4. **Pre-registration discipline.** Hypotheses H1–H3 and their rejection rules
   live in PRD §3.2/§3.4. Do not move thresholds after seeing results; add new
   analyses as clearly-labeled *exploratory* entries instead.
5. **Data edits** happen only in `data/raw/` via the fetcher, with the
   retrieval date updated in `data/README.md`. Never hand-edit observations.
6. **Minimal diffs.** Prefer a one-line fix over a rewrite. Keep modules under
   ~200 lines; split rather than sprawl.
7. **Conventional commits**: `feat(scope): …`, `fix: …`, `chore: …`,
   `docs: …`. Small, frequent, each leaving `python -m milkenomics.pipeline`
   green.
8. **Scope check after every step**: re-read PRD §2 deliverables and §8
   milestones; if what you just built is not on that list, stop and either cut
   it or amend the PRD explicitly in the same PR.

## Style

- Python ≥ 3.10, type hints on public functions, docstrings state units and
  transformations (this is econometrics; ambiguity about log vs. level is a bug).
- No TensorFlow/Keras in v1 (see PRD §3.4.8).
- Site: vanilla HTML/CSS/JS, Plotly from CDN, no build step, `.nojekyll` stays.

## Discussion etiquette (mirrored on the site)

Structure posts as **Claim → Evidence → Method → Limitations**. Replications
(successful or failed) are the most valued contribution type.
