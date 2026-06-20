# Initial Design: fed-spend-lens

Status: Draft for approval (Phase 0 output)
Date: 2026-06-14
Author: discovery spike

This document plans the initial design, records what the data actually supports
(grounded in a real pull, not assumptions), and proposes the build order. It is
the gate before Phase 1 (PM spec).

---

## 1. Goal

A standalone, hyper-interactive dashboard over U.S. federal **contract** spending
that answers three questions and narrates the answers in plain English:

- **F1 - Flow:** where does the money go? (geography, industry, agency, vendor)
- **F2 - Accountability:** what happened to the procurement after award?
- **F3 - Win Profiles:** who is most likely to win a given type of project?

Style inherits the interactive-resume retro-terminal look. Deployed on its own
URL, linked from the resume's Projects section. Riomare's sectors (construction +
IT consulting) are first-class.

---

## 2. Data source & feasibility (evidence from the spike)

Source: USAspending.gov API (public, read-only, no auth). Scope for the spike:
FY2024, contract award types A/B/C/D. Pull script: `analysis/source_data.py`.

| Facet | Verdict | Evidence from the pull |
|-------|---------|------------------------|
| **F1 Flow** | GREEN - fully supported | `spending_by_geography`, `.../category/naics`, `.../awarding_agency`, `.../recipient` all returned clean, aggregable data. |
| **F3 Win Profiles** | GREEN - feasible | Recipient aggregation by NAICS works; top-5 vendors already show 45.5% concentration in the construction+IT subset. |
| **F2 Accountability** | YELLOW - Tier A only | Award records carry period-of-performance start/end on every row, plus modification/de-obligation fields via FPDS. Terminations, de-obligations, and schedule slippage are reachable. **Real-world impact (Tier B) is NOT in this dataset** and is out of scope (Constitution Law 5). |

Endpoints proven this session (all POST, no auth):
`/search/spending_by_geography/`, `/search/spending_by_category/{naics|awarding_agency|recipient}/`,
`/search/spending_by_award/`.

TLS: the corporate proxy's root CA is not in certifi; `truststore.inject_into_ssl()`
fixes it. The runtime sandbox blocks egress, so pulls run sandbox-disabled against
the public API only (no credentials anywhere).

---

## 3. Slicing exploration - what is substantive (FY2024)

Six slices run in `analysis/explore_slices.py`. Each maps to a facet.

1. **Geography (F1):** $699.7B total; top-5 states = 44.7%. Virginia $109.9B (and
   $12.7k/capita - a contractor-density signal, not just size). Per-capita reframing
   is a genuinely interesting second view.
2. **Industry / NAICS (F1):** Engineering Services #1 ($52.5B); IT Systems Design
   #6 ($33.4B); Building Construction #7 ($30.8B). 5 of 7 Riomare NAICS in the
   national top-25 - the Riomare angle is real, not forced.
3. **Agency (F1):** DoD = 60.6% of top-20 agency spend. Buyer concentration is a story.
4. **Recipients (F3):** Top-5 vendors = 45.5% of the construction+IT subset
   (Booz Allen, Electric Boat, GDIT, SAIC, Deloitte). "Who wins" is viable.
5. **Sector share by state (F1):** Riomare-NAICS share ranges widely - DC 47%,
   VA 31%, MD 33% vs CA 14%. A sector-vs-total lens differentiates the dashboard.
6. **Award size + duration (F2/F3):** sample median ~ $879M (top-sorted), max single
   award $26.8B; period-of-performance median ~2,304 days. Duration math works ->
   slippage/overrun signals are computable.

Conclusion: F1 and F3 are rich enough to anchor v1. F2 is a strong differentiator
but scoped to Tier A. Keep all three; sequence F2 last.

---

## 4. The artifact contract (Python <-> dashboard)

Python emits versioned static JSON to `public/data/`. Proposed v1 artifacts:

- `geo.json` - per state: `{state, name, amount, per_capita, riomare_amount, riomare_share}`
- `naics.json` - top categories: `{code, name, amount, is_riomare}`
- `agency.json` - `{name, amount}`
- `vendors.json` - `{name, uei, amount, naics_mix[]}`
- each artifact wrapped with `{meta:{source, fiscal_year, pulled_at}, results:[...]}`

The dashboard never calls USAspending at request time; it reads these artifacts.
Refresh = re-run the Python and commit (or a scheduled job later).

---

## 5. Dashboard design (v1)

Single-page, retro-terminal, sectioned like a terminal "report":

- **Header / command line** - `> fed-spend-lens --fy 2024`, fiscal-year selector.
- **Map panel (the interactive feature)** - US choropleth of contract $ by state,
  with a toggle: *Total $* vs *Riomare-sector share*. Hover = state detail.
  Proven this session as `outputs/contract_map.html` (Plotly). In the dashboard
  this becomes a React component reading `geo.json`.
- **Industry & agency panel** - horizontal bars, Riomare sectors highlighted green;
  click a NAICS to filter the rest of the page.
- **Vendor leaderboard** - top recipients; click a vendor -> mini win-profile (F3).
- **Insight strip (hybrid)** - deterministic cards ("top 5 states = 44.7%") plus an
  AI-written one-paragraph narrative generated from the same numbers.

Style tokens (from system_patterns.md): bg `#000`, accent green `#22c55e`, teal
`#14b8a6`, Fira Code mono, `terminal-card`, green glow on hover.

---

## 6. The hybrid insight layer

- **Deterministic** (pure, tested): concentration ratios, top-N, YoY deltas,
  outliers (e.g., per-capita leaders), slippage. These are the numbers of record.
- **AI narrative** (adapter): an OpenAI call takes the computed numbers + a tight
  prompt and returns 2-4 sentences of plain-English framing. The AI never invents
  figures - it only narrates the deterministic results. v1 may pre-compute these at
  build time (cheap, cacheable) or expose a Vercel serverless endpoint for on-demand.

---

## 7. Build order (slice roadmap)

See `.context/project_brief.md`. Next gate target: **Slice 1 - Geo Flow Map**
(harden the API client into an adapter, emit `geo.json`, render the choropleth in
the React shell, with tests on the geo transform).

---

## 8. Open decisions for the user

1. **Name** - keep working title `fed-spend-lens`, or pick another?
2. **FY scope** - single fiscal year (FY24) for v1, or multi-year trend from the start?
   (Multi-year strengthens F2 slippage and YoY narrative but adds pull volume.)
3. **AI narrative timing** - pre-computed at build (simplest) vs on-demand serverless.
4. **Refresh cadence** - one-time committed snapshot vs a scheduled re-pull later.

---

## 9. What was delivered this session

- `analysis/source_data.py`, `explore_slices.py`, `build_map.py` (run, working)
- `data/raw/*.json` (7 datasets), `data/processed/*.csv` (6 tidy slices)
- `outputs/contract_map.html` (interactive choropleth, two views)
- Governance: constitution, system_patterns, active_context, project_brief, .claude
- This design plan
