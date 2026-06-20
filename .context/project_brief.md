# Project Brief: fed-spend-lens

## Problem
Federal contract spending is public but illegible. A hiring manager, a Riomare
prospect, or a curious visitor cannot quickly see where the money goes, who wins
it, or whether the procurement performed. This dashboard makes that legible and
adds a plain-English "business analyst" narrative on top.

## Success Criteria
- [ ] Visitor can explore federal contract $ by geography, industry, agency, vendor
- [ ] At least one rich interactive feature (map) that plots awards by area
- [ ] A hybrid insight layer: deterministic stats + AI-written narrative
- [ ] Riomare's sectors (construction + IT consulting) are first-class views
- [ ] Deployed standalone (own URL), linked from interactive-resume Projects
- [ ] Every number is traceable to a tested transform and a cited source

## Users
- **Portfolio visitor / hiring manager** — wants to see analytical + engineering range
- **Riomare prospect / thought-leadership reader** — wants federal sector intelligence
- **Self (author)** — wants a reusable, honest analytics showcase

## Core Entity: Award
| Field | Source field | Notes |
|-------|--------------|-------|
| award_id | "Award ID" | FPDS PIID |
| recipient | "Recipient Name" / uei | vendor |
| amount | "Award Amount" | obligated/current |
| agency | "Awarding Agency"/Sub | buyer |
| naics | naics_code / naics_description | industry |
| state | "Place of Performance State Code" | geography |
| start/end | "Start Date"/"End Date" | period of performance |

## The Three Facets (from discovery)
- **F1 Flow** (GREEN) — where money goes: geo, NAICS, agency, vendor
- **F2 Accountability** (Tier A only) — terminations, de-obligations, slippage
- **F3 Win Profiles** (GREEN) — who wins a given project type

## Slice Roadmap
```
Phase 0: Foundation                                    [DONE - this session]
  Slice 0: Discovery spike (source, slice, map, scaffold)

Phase 1: Flow (F1)
  Slice 1: Geo Flow Map        <- START HERE  (choropleth + filters in dashboard)
  Slice 2: Industry & Agency breakdown (NAICS / agency bars, drill-down)
  Slice 3: Vendor leaderboard

Phase 2: Insight layer
  Slice 4: Deterministic insight cards (concentration, outliers, trends)
  Slice 5: AI-narrative adapter (hybrid: stats -> plain-English summary)

Phase 3: Win Profiles (F3)
  Slice 6: "Who wins this project type" profile (NAICS x agency x region x size)

Phase 4: Accountability (F2, Tier A)
  Slice 7: Terminations / de-obligations / period-of-performance slippage

Phase 5: Polish & ship
  Slice 8: Riomare sector landing view + interactive-resume link + deploy
```

## Out of Scope (v1)
- Real-world / economic "impact" of awards (Tier B accountability) — not in dataset
- Grants, loans, direct payments (contracts only for v1)
- Live per-request API calls from the browser (use pre-built artifacts)
- User accounts, saved views, auth
