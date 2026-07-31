# Data Provenance

All raw series in `data/raw/` are point-in-time snapshots retrieved from FRED
(Federal Reserve Bank of St. Louis) on **2026-07-30**. Snapshots begin at
2014-01 to support pre-sample lag construction and robustness windows around
the primary 2020–2025 study period. Missing observations are stored as empty
cells (notably **2025-10**, when BLS data collection was disrupted; the
pipeline handles this explicitly — see `docs/PRD.md` §6.3).

| File | Series ID | Description | Units | Source |
| --- | --- | --- | --- | --- |
| `raw/APU0000709112.csv` | APU0000709112 | Average Price: Milk, Fresh, Whole, Fortified (per gallon), U.S. City Average | USD, NSA, monthly | U.S. Bureau of Labor Statistics via FRED |
| `raw/UMCSENT.csv` | UMCSENT | University of Michigan: Consumer Sentiment | Index 1966:Q1=100, NSA, monthly | University of Michigan, Surveys of Consumers via FRED |
| `raw/CPIAUCSL.csv` | CPIAUCSL | Consumer Price Index for All Urban Consumers: All Items | Index 1982-84=100, SA, monthly | U.S. Bureau of Labor Statistics via FRED |

## Refreshing the data

Snapshots are static by design (reproducibility). To refresh, obtain a free
FRED API key (https://fred.stlouisfed.org/docs/api/api_key.html), export it as
`FRED_API_KEY`, and run:

```bash
python -m milkenomics.fetch
```

This overwrites `data/raw/*.csv` with the latest vintages. Re-running the
pipeline on refreshed data constitutes a new *vintage* of results; record the
retrieval date when reporting.

## Required citations

- U.S. Bureau of Labor Statistics, Average Price: Milk, Fresh, Whole, Fortified
  (Cost per Gallon/3.8 Liters) in U.S. City Average [APU0000709112], retrieved
  from FRED, Federal Reserve Bank of St. Louis.
- Surveys of Consumers, University of Michigan, University of Michigan:
  Consumer Sentiment © [UMCSENT], retrieved from FRED, Federal Reserve Bank of
  St. Louis (accessed 2026-07-30). Copyright 2016, Surveys of Consumers,
  University of Michigan. Reprinted with permission. This series is
  copyrighted; the excerpt here is redistributed solely for research
  reproducibility with the citation required by the source.
- U.S. Bureau of Labor Statistics, Consumer Price Index for All Urban
  Consumers: All Items in U.S. City Average [CPIAUCSL], retrieved from FRED,
  Federal Reserve Bank of St. Louis.

## Notes on measurement

BLS cautions that *average price* series measure the price **level** in a
given month; CPI component indexes are preferred for measuring price
**change**. We use APU0000709112 because the level of the shelf price of a
gallon of milk is precisely the salience object of interest (see PRD §3), and
we cross-check dynamics against CPI-deflated (real) transformations.
