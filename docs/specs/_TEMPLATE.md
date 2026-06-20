# Slice [N]: [NAME]

## Metadata
- **Category:** [Skeleton | Flow | Insight | WinProfile | Accountability | Polish]
- **Status:** [Draft | Approved | In Progress | Complete]
- **Facet:** [F1 | F2 | F3]
- **Dependencies:** [slices]
- **Blocks:** [slices]

## User Story
As a [visitor | Riomare reader | author], I want to [action] so that [benefit].

## Contract
### User Action
> [what the user does]
### System Response
> [what the user observes]

### Data Artifact (the Python -> dashboard contract)
- File: `public/data/[name].json`
- Shape: `{ meta:{source, fiscal_year, pulled_at}, results:[ {field: type} ] }`

## Analysis (pure, tested)
- Transform: [function] in `analysis/domain/[module].py`
- Inputs: [raw/processed], Outputs: [artifact fields]

## Test Scenarios
### Happy Path
```gherkin
Given [tidy input rows]
When [transform runs]
Then [expected aggregate]
```
### Error: [bad/missing data]
```gherkin
Given [rows with nulls]
When [transform runs]
Then [bad rows are dropped and counted, no crash]
```

## UI (if applicable)
- [ ] [Component]: [purpose] (style: retro-terminal tokens)

## Completion Criteria
- [ ] Transform has passing unit tests
- [ ] Artifact matches the documented shape
- [ ] Every shown number traces to a tested transform
- [ ] Source + fiscal year cited in UI
- [ ] verify command passes

## Out of Scope
- [explicit exclusions]
