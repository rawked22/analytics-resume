# Constitution: fed-spend-lens

## Identity
- **Name:** fed-spend-lens (working title; "Analytics_Sample" on disk)
- **Purpose:** A hyper-interactive dashboard that analyzes U.S. federal contract
  spending (USAspending.gov) and turns it into plain-English, business-level
  insight. A portfolio piece for the personal site; doubles as Riomare Group
  thought-leadership material.
- **Core Entity:** Award (a federal contract action)
- **Core Workflow:** explore where federal contract money goes, who wins it, and
  how the procurement performs after award

## Immutable Laws

### Law 1: Vertical Slices Only
Every feature ships as a complete slice: data source -> analysis -> data artifact
-> UI -> test. No orphan layers.

### Law 2: Tests Define Done
No analysis or transform exists without a test that fails if it breaks. Numbers
shown to users must be traceable to a tested transform.

### Law 3: Separation of Concerns (Hexagonal)
Pure analysis/domain logic has ZERO framework or network dependencies. All
external I/O (USAspending API, file system, OpenAI) happens through adapters.
The Python `analysis/` layer is batch/offline; the dashboard reads its artifacts.

### Law 4: Explicit Contracts
Every slice has a written spec before implementation. The shape of every data
artifact (the JSON/CSV the dashboard consumes) is defined before it is produced.

### Law 5: Honest Insight
Never imply causation the data cannot support. Accountability claims use only
procurement-internal signals (terminations, de-obligations, period-of-performance
slippage). Real-world "impact" is out of scope unless explicitly sourced and
labeled. Every figure cites its USAspending source and fiscal year.

### Law 6: Iteration Budgets
3 attempts maximum on any failing test/task. After 3 failures: STOP, document the
blocker, escalate.

## Tech Stack
- **Analysis:** Python 3.14 — requests, pandas, plotly, truststore
- **Dashboard:** React + Vite + TypeScript + Tailwind (+ framer-motion), matching
  the interactive-resume retro-terminal style guide
- **Backend:** none for v1 — Python ETL emits static JSON artifacts the dashboard
  reads. Optional Vercel serverless function for the on-demand AI-narrative layer.
- **Database:** none — versioned flat-file artifacts (data/processed, public/data)
- **Auth:** none — public data, public dashboard

## Data Source & Ethics
- **Source:** USAspending.gov public API (no auth, read-only). Cite in UI.
- **TLS note:** corporate proxy requires `truststore` to inject the OS trust store.
- **Network:** the runtime sandbox blocks egress; data pulls run sandbox-disabled
  against the public API only. No credentials are ever used or stored.

## Approved Dependencies
| Package | Purpose | Approved By | Date |
|---------|---------|-------------|------|
| requests | USAspending API calls | spike | 2026-06-14 |
| pandas | data slicing/analysis | spike | 2026-06-14 |
| plotly | interactive choropleth map | spike | 2026-06-14 |
| truststore | OS trust store for HTTPS behind proxy | spike | 2026-06-14 |

Any unlisted dependency requires explicit approval before installation.
