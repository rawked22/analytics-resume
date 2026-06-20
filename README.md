# fed-spend-lens

A hyper-interactive dashboard that reads five years of U.S. federal **contract**
spending (USAspending.gov, FY2020–FY2024) and turns it into plain-English,
business-level insight — with every number traceable to a tested transform and a
cited source.

Standalone portfolio piece, linked from the interactive-resume Projects section;
doubles as federal-sector thought-leadership material (federal IT consulting is a
first-class deep dive).

## What it shows

A single-page dashboard over seven sections:

1. **Overview** — national KPI strip (total awarded, nominal & inflation-adjusted
   CAGR, latest YoY, top-5 state concentration) plus deterministic insight cards.
2. **Geography** — a real geographic US choropleth (d3-geo `geoAlbersUsa`) with
   four metrics, per-state detail, a national trend line, and top movers.
3. **Anomaly Radar** — "captured markets" ranked by top-vendor share (e.g. one
   vendor holding ~89% of federal pharma) and dependence-outlier states by
   z-score of contracts-to-wages.
4. **Federal IT deep dive** — the IT sector sized and trended, plus company
   profiles ("anatomy of a federal IT winner") and a set-aside / ownership lens.
5. **Forward look** — an OLS trend forecast with an honest 95% prediction
   interval, growth benchmarks, and a recompete pipeline of expiring contracts.
6. **Contract explorer** — a searchable, filterable drill-down table of the
   largest IT awards.
7. **Methodology** — sources, methods, caveats, and an FY2024 reconciliation that
   checks the analyzed total against the API's national aggregate.

## Headline findings (FY2020–FY2024 contracts)

- **$3.28T** in contract dollars across 56 states/territories; the top 5 states
  capture **44.6%**.
- The pool is **shrinking in real terms**: +2.8%/yr nominal CAGR but **−2.0%/yr**
  after CPI-U deflation.
- The DC-metro cluster (VA + MD + DC) is ~25% of national spend; contracts run as
  high as ~38% of total state wages in DC.
- Federal IT is large, growing faster than the overall pool, and comparatively
  wide open (no single vendor dominates the sector).

All figures are obligated contract dollars. No real-world outcome is implied; see
the in-app Methodology section and the Constitution (Law 5).

## Architecture

Hexagonal, two layers that meet at a data artifact:

```
Python (batch/offline)            React/Vite (browser)
  adapters/  -> domain/  ->  public/data/*.json  ->  domain/ -> components/
  (network)    (pure)         (the contract)         (pure)     (charts/map)
```

Python pulls and slices the data offline and emits static JSON into
`public/data/`. The dashboard reads those artifacts at runtime — no database, no
live backend. Every number the UI shows comes from a pure, unit-tested function.
See `.context/system_patterns.md`.

## Quick start

### Dashboard (no network needed — artifacts are committed)

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # production build into dist/
npm test           # vitest
npm run typecheck  # tsc --noEmit
```

### Rebuild the data artifacts (needs network)

The public read-only USAspending API requires no key. The dev sandbox blocks
egress, so run pulls outside the sandbox.

```bash
pip install -r requirements.txt
python -m analysis.build_artifacts   # pull + slice + write public/data/*.json
pytest -q                            # analysis tests
```

## Deploy

Static build — deploys to Vercel as-is (`vercel.json` included; framework Vite,
output `dist/`). Connect the GitHub repo in Vercel or run `vercel` from the
project root.

## Process

Built with the Agentic Engineering System (sequential gating: PM → Architect →
Adversarial → QA → Dev → Review). Project state is tracked in `.context/`.

## Data source

USAspending.gov API — public, read-only, no authentication. Economic framing
uses BLS QCEW statewide annual totals; real-dollar figures are deflated by CPI-U.
Every figure cites its source and fiscal year.
