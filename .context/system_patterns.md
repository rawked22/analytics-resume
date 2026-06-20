# System Patterns: fed-spend-lens

## Architecture: Hexagonal, two layers that meet at a data artifact

```
  +------------------ PYTHON (batch / offline) ------------------+
  |  adapters/secondary        domain                            |
  |  - USAspending client  ->  - slice & metric functions  ->    |
  |  - file writer             (pure pandas, no network)         |
  +-----------------------------+--------------------------------+
                                |
                       data/processed/*.csv
                       public/data/*.json   <-- the contract
                                |
  +------------------ DASHBOARD (React/Vite) -------------------+
  |  adapters/primary          domain (pure TS)                 |
  |  - fetch artifact      ->  - format/derive  ->  components   |
  |  - Plotly/map view                              (charts/map) |
  +-------------------------------------------------------------+
```

The JSON artifact in `public/data/` is the single contract between the Python
analysis and the dashboard. Change the artifact shape only via a spec.

## Repo Layout
- `analysis/` — Python: `source_data.py` (pull), `explore_slices.py` (slice),
  `build_map.py` (interactive map). Future: `domain/` (pure metrics),
  `adapters/` (api client, artifact writer).
- `data/raw/` — untouched API responses (gitignored if large; sample kept)
- `data/processed/` — tidy CSVs from slicing
- `public/data/` — JSON artifacts the dashboard consumes
- `outputs/` — generated HTML/PNG (e.g., contract_map.html)
- `src/` — React dashboard (added at the dashboard slice)
- `docs/specs|adrs|design/` — specs, ADRs, design notes
- `tests/` — pytest (analysis) + vitest (dashboard)

## Naming Conventions
- Python: `snake_case.py`, functions `snake_case`, tests `test_*.py`
- TypeScript: components `PascalCase.tsx`, utils `camelCase.ts`, tests `*.test.tsx`
- Data artifacts: `by_<dimension>.csv` / `<view>.json`
- Slugs: lowercase-hyphenated, <= 3 words (e.g., `geo-map`, `win-profiles`)

## Code Patterns
- **Pure metrics:** every number the UI shows comes from a pure function in a
  `domain` module that takes a DataFrame/array and returns values — unit-testable
  with no network or file I/O.
- **Adapter boundary:** network (USAspending), disk, and OpenAI calls live in
  adapter functions only. Domain never imports them.
- **Result over throw** for expected data conditions (missing state, null amount):
  filter and report counts; do not crash a whole view on one bad row.
- **Source-tagged outputs:** each artifact embeds `{source, fiscal_year, pulled_at}`.

## Style Guide (inherited from interactive-resume)
- Retro terminal: bg `#000000`, surface `#0a0a0a`/`#111111`, border `#1e1e1e`
- Accent green `#22c55e` (+ dark `#16a34a`, light `#4ade80`); teal `#14b8a6`;
  blue `#3b82f6`; error `#ef4444`
- Text `#e0e0e0` / muted `#888888` / `#666666`
- Fonts: Fira Code / Share Tech Mono (mono everywhere); headings uppercase, tracked
- `terminal-card` surfaces, green glow on hover/active, `>` command-line prefixes

## Tooling
- Lint/format: `ruff` (Python), `eslint` + `prettier` (TS)
- Typecheck: `mypy` (Python, domain modules), `tsc --noEmit` (TS)
- Test: `pytest` (analysis), `vitest` (dashboard)
- Verify command (must pass every change): see active_context.md

## Anti-Patterns (DO NOT)
- Network or file I/O inside a metric/domain function
- Numbers in the UI not backed by a tested transform
- Causation language on correlational data (Law 5)
- Committing secrets or credentials (there are none — keep it that way)
