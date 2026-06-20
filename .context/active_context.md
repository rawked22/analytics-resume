# Active Context

## Current State
- **Phase:** 1 - Flow (F1)
- **Slice:** 1 - Geo Flow Map  [COMPLETE]
- **Status:** Slice 1 built, tested, and verified (build + runtime smoke). Next: Slice 2.
- **Mode:** autonomous - drive the build; stop only for creative direction.
- **Creative direction locked:** hex-tile cartogram; default metric per-capita $;
  multi-year FY2020-FY2024; name stays fed-spend-lens.

## Session Log
| Date | Session Goal | Outcome | Next Action |
|------|--------------|---------|-------------|
| 2026-06-14 | Source data, slice it, prove a map, scaffold repo | FY24 pulled (7 datasets), 6 slices, Plotly choropleth, governance | -> Slice 1 |
| 2026-06-14 | Build Slice 1 (Geo Flow Map) | Hexagonal Python ETL (multi-year geo.json, 56 states, $3.28T); React/Vite/Tailwind hex cartogram; 7 py + 17 ts tests green; tsc + build clean; runtime smoke OK | Slice 2: Industry & Agency breakdown |
| 2026-06-14 | Rework per user feedback | (1) removed Riomare-share entirely (UI + pipeline; NAICS reserved in config). (2) swapped hex cartogram -> real geographic choropleth (d3-geo geoAlbersUsa + vendored us-atlas states-10m, FIPS->USPS join). (3) added leading indicators: YoY, 5yr CAGR, national share + share-shift, rank, HHI/top-5 concentration, national trend line, top movers (risers/decliners), growth-based diverging map coloring. national.json artifact added. 11 py + 15 ts tests green; tsc + build clean; d3 projection headless-verified | Slice 2: Industry & Agency (NAICS) |

| 2026-06-15 | Insight layer + BLS framing | Surfaced the 5 deductions as deterministic insight cards (insights.json, computed in Python, LLM-phrasing is a drop-in later). Added BLS QCEW economic framing: contract_intensity (FY24 contracts / state wages), contract_per_worker, avg_annual_pay; new map metric "Contracts / state wages" (now the default view). Added real (CPI-deflated) CAGR to KPIs; dropped jargony HHI card to footer. 15 py + 16 ts tests green; tsc + build clean | Slice 2: Industry/NAICS, or LLM-phrased insights |

| 2026-06-15 | Pivot to novelty: Anomaly Radar hero | Critical self-review -> map was generic. New hero: "Captured Markets" anomaly radar (NAICS ranked by top-1 vendor share; McKesson 89% of federal pharma = monopolized). + dependence-outlier states (z-score of contracts/wages: DC 4.1sigma, VA 3.6). Geo map DEMOTED to supporting context. New: anomalies.json, anomalies.py domain, AnomalyRadar component. Competition/no-bid signal NOT feasible (null in award-summary search; needs per-award detail or bulk download - deferred). 20 py + 17 ts tests green; tsc + build clean | LLM-phrased insights, or "who wins" explorer, or competition via bulk download |

| 2026-06-15 | IT sector deep dive | User-specified IT NAICS (541511/12/13/19, 513210, 518210, 517111/112/919, 334111, 423430) in 3 categories. Handled NAICS vintage drift by unioning legacy codes (511210->513210, 517311/12->517111/12, 517919->517810) - verified empirically (511210 still carries $6B in FY24). New: it_sector.py domain, it_sector.json, ITSector component. Federal IT = $89B FY24 (13% of federal), +6.5%/yr CAGR (2x overall), and WIDE OPEN (top sector vendor GDIT only ~4%). Core IT&Systems Design $72.7B, competitive. 25 py + 17 ts tests green; tsc + build clean | scatter/opportunity-matrix viz, or "who wins" explorer, or LLM insight phrasing |

| 2026-06-15 | Company profiles ("who wins") | New: companies.py domain, companies.json, CompanyProfiles component. Profiles top 20 federal IT winners via /recipient/{id}/ (HQ, parent, business_types, breadth). Commonalities: 80% DC-metro (70% VA - the Beltway cluster), 80% large, 55% subsidiary of a parent, avg breadth 1.5/11 markets (most specialize); small-biz winners cluster in veteran/woman-owned set-asides. "Anatomy of a Federal IT Winner" section after the IT deep dive. 29 py + 17 ts tests green; tsc + build clean | "who wins THIS" interrogative explorer; opportunity-matrix scatter; LLM insight phrasing |

| 2026-06-15 | Set-aside & ownership lens | New: socioeconomic.py domain, socioeconomic.json, SocioeconomicLens component. Two filtered-query lenses over IT sector: ownership (recipient_type_names) and set-aside vehicle (set_aside_type_codes). Findings: IT $ to small-biz 44%, minority 25%, veteran 15%, SDVOSB 14%, woman 10% (overlapping); but formal set-asides only ~9% SBA, 5% 8(a), 4% SDVOSB, 1% WOSB - i.e. diverse firms win OPEN, not via reserved contracts. 33 py + 17 ts tests green | interrogative drill-downs; opportunity-matrix scatter; LLM phrasing |

| 2026-06-15 | Forward-looking layer (#2 of top-tier upgrades) | New: forecast.py domain, forward.json, ForwardLook component. (a) OLS trend forecast w/ proper 95% prediction interval (honest uncertainty, n=5): FY2026 ~$99B [96-103B]. (b) Benchmarks: federal IT CAGR vs all-federal vs GDP vs commercial IT (COVID-base caveat noted). (c) Recompete pipeline: 15 largest IT contracts expiring within 24mo (~$15B), each tagged incumbent entrenchment (open/contested/entrenched) from market capture. 39 py + 17 ts tests green. REMAINING top-tier upgrades requested: #3 rigor scaffolding (methodology/reconciliation appendix, more benchmarks/CIs), #4 interactive drill-down (click to underlying contracts, filter, search). | Build #3 then #4 |

| 2026-06-15 | Rigor (#3) + drill-down (#4) - top-tier build-out complete | #3: methodology.py domain + Methodology component (collapsible appendix: sources, methods, caveats, FY2024 reconciliation = analyzed total vs API national aggregate match%). #4: explorer.py domain (clean_awards) + ContractExplorer component - searchable/filterable table of top 200 IT contracts (search recipient/desc; filter by market/agency/state; expand row for detail). awards.json + methodology.json artifacts. 47 py + 17 ts tests green. All 3 requested top-tier upgrades (#2 forward, #3 rigor, #4 drill-down) DONE. | polish / deploy / thesis layer (#1) if desired |

| 2026-06-15 | Polish pass | Sticky in-page SectionNav (7 sections, active-section highlight via IntersectionObserver, horizontal-scroll on mobile), loading Skeleton (replaces "loading_" text), smooth-scroll + scroll-mt anchors, scrollbar-hide utility. Sections wrapped in anchor divs (overview/geography/anomalies/it-sector/who-wins/forward/explorer). Frontend-only, no data re-pull. 17 ts tests + typecheck + build clean. | deploy to Vercel; optional thesis layer (#1) | 

## Full section order (FY2024)
1 metrics+insights, 2 map & per-state, 3 anomaly radar, 4 IT deep dive, 4b company profiles, 4c set-aside/ownership lens, 5 forward look (forecast/benchmarks/recompete), 6 contract explorer (drill-down), 7 methodology appendix.

## Key framed findings (FY2024)
- Real (inflation-adj) national CAGR -2.0%/yr vs +2.8% nominal -> pool shrinking.
- Contracts as % of state wages: DC 38%, VA 34%, NM 25%, MD 21%, AK 16%, HI 15%.
- DC-metro (VA+MD+DC) = 25% of national; HHI 563 (low) -> one cluster, long tail.
- Pacific momentum: HI +24%, GU +19%, AK +18% CAGR (Indo-Pacific signal).

## Data sources now
- USAspending.gov API (contracts, geography). 
- BLS QCEW industry-10 annual file (statewide wages/employment), via [[tls-truststore-proxy]] setup.
- CPI-U annual averages embedded in config (real-dollar deflation).

## Creative-direction changes locked (2026-06-14)
- Riomare-sector share: REMOVED for now (awaiting real definition/data). NAICS list kept in config as reserved.
- Map: real geographic US choropleth (not hex). 4 metrics: per-capita $, total $, 5-yr CAGR, latest YoY (last two diverging red/green).
- Dashboard now analytics-forward: national KPI strip, trend line, momentum movers, enriched state detail.

## Slice 1 verification (gate evidence)
- pytest 7/7, ruff clean (analysis layer)
- vitest 17/17 (geo/hex/format pure logic), tsc --noEmit clean
- vite build OK: 153 KB JS / 49.8 KB gzip (custom SVG map, no Plotly bundle)
- runtime: preview serves app 200 + /data/geo.json 200

## Discovery Findings (FY2024 contracts)
- $699.7B in contract $ across states; top 5 states = 44.7% (VA #1 at $109.9B).
- Riomare sectors are top-tier: Engineering Svcs #1 ($52.5B), IT Systems Design
  #6 ($33.4B), Bldg Construction #7 ($30.8B). 5 of 7 target NAICS in national top-25.
- DoD = 60.6% of top-20 agency contract spend.
- Win concentration: top 5 vendors hold 45.5% of the Riomare-NAICS subset
  (Booz Allen, Electric Boat, GDIT, SAIC, Deloitte) -> Facet 3 is feasible.
- Period-of-performance dates present on every award -> Facet 2 (Tier A
  accountability: terminations/de-obligations/slippage) is reachable; real-world
  impact (Tier B) is NOT in this data and stays out of scope.

## Verify Command (TBD once tests exist)
```
ruff check analysis && pytest -q
```

## Blockers
None. (Runtime sandbox blocks network; pulls run sandbox-disabled vs public API.)

## Decisions
| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-06-14 | Standalone repo, linked from interactive-resume Projects | Own portfolio artifact + Riomare reuse |
| 2026-06-14 | Static JSON artifacts, no DB/live backend for v1 | Cheap, fast, Vercel-friendly, public data |
| 2026-06-14 | truststore for HTTPS | Corporate proxy CA not in certifi |
| 2026-06-14 | Facet 2 scoped to procurement-internal signals only | Avoid causation overreach (Law 5) |

## Technical Debt
- `data/raw/` JSON kept as samples; decide gitignore policy at first commit.
- source_data.py is a spike (broad try/except); harden into adapters at Slice 1.

---
*Last Updated: 2026-06-14*
*Next Action: Approve scope, then PM spec for Slice 1 (Geo Flow Map)*
