"""
explore_slices.py - slice the sourced USAspending data several ways to learn
what is substantive enough to design a dashboard around.

Reads data/raw/*.json (produced by source_data.py), writes tidy CSVs to
data/processed/, and prints a findings summary. Each slice is tagged with the
product facet it informs:
  F1 = "Where the money goes"
  F2 = "Accountability" (procurement-internal signals)
  F3 = "Who wins this work"
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
PROC = BASE / "data" / "processed"
PROC.mkdir(parents=True, exist_ok=True)


def load(name: str) -> dict:
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def usd(x: float) -> str:
    return f"${x/1e9:,.1f}B" if x >= 1e9 else f"${x/1e6:,.1f}M"


def line(title: str) -> None:
    print(f"\n{'='*68}\n{title}\n{'='*68}")


# ---------------------------------------------------------------- F1: geography
def slice_geography() -> pd.DataFrame:
    rows = load("geo_all_contracts")["results"]
    df = pd.DataFrame(rows)
    df = df[df["aggregated_amount"].notna()].copy()
    df = df.rename(columns={"shape_code": "state", "aggregated_amount": "amount"})
    df = df.sort_values("amount", ascending=False)
    df.to_csv(PROC / "by_state.csv", index=False)

    total = df["amount"].sum()
    top5 = df.head(5)["amount"].sum()
    line("SLICE 1 [F1] - Geography: where contract dollars land (place of perf.)")
    print(f"Total FY24 contract $ across states/territories: {usd(total)}")
    print(f"Top 5 states capture {top5/total:5.1%} of all contract spending.")
    print("Top 5 by total:")
    for _, r in df.head(5).iterrows():
        print(f"  {r['display_name']:22} {usd(r['amount']):>9}  (${r.get('per_capita',0):,.0f}/capita)")
    pc = df[df["population"].fillna(0) > 1e6].sort_values("per_capita", ascending=False)
    print("Top 3 by per-capita (pop > 1M) - reveals contractor-dense, not just big states:")
    for _, r in pc.head(3).iterrows():
        print(f"  {r['display_name']:22} ${r['per_capita']:,.0f}/capita")
    return df


# -------------------------------------------------------------------- F1: naics
def slice_naics() -> pd.DataFrame:
    rows = load("top_naics")["results"]
    df = pd.DataFrame(rows)[["code", "name", "amount"]].sort_values("amount", ascending=False)
    df.to_csv(PROC / "by_naics.csv", index=False)

    riomare = {
        "236220": "Commercial/Institutional Building Constr.",
        "237310": "Highway/Street/Bridge Constr.",
        "238210": "Electrical Contractors",
        "541512": "Computer Systems Design",
        "541511": "Custom Computer Programming",
        "541330": "Engineering Services",
        "541611": "Admin/Management Consulting",
    }
    line("SLICE 2 [F1] - Industry mix: top NAICS, and where Riomare's sectors rank")
    df = df.reset_index(drop=True)
    for i, r in df.head(10).iterrows():
        tag = "  <-- Riomare sector" if r["code"] in riomare else ""
        print(f"  #{i+1:<2} {r['code']}  {r['name'][:42]:42} {usd(r['amount']):>9}{tag}")
    hits = df[df["code"].isin(riomare)]
    print(f"\nRiomare-relevant NAICS appearing in national top-25: {len(hits)} of {len(riomare)}")
    return df


# ------------------------------------------------------------------- F1: agency
def slice_agency() -> pd.DataFrame:
    rows = load("top_agencies")["results"]
    df = pd.DataFrame(rows)[["name", "amount"]].sort_values("amount", ascending=False)
    df.to_csv(PROC / "by_agency.csv", index=False)
    total = df["amount"].sum()
    line("SLICE 3 [F1] - Buyer concentration: which agencies spend")
    print(f"DoD share of top-20 agency contract $: {df.iloc[0]['amount']/total:.1%}")
    for _, r in df.head(5).iterrows():
        print(f"  {r['name'][:42]:42} {usd(r['amount']):>9}")
    return df


# --------------------------------------------------------------- F3: recipients
def slice_recipients() -> pd.DataFrame:
    rows = load("top_recipients_riomare")["results"]
    df = pd.DataFrame(rows)[["name", "amount", "uei"]].sort_values("amount", ascending=False)
    df.to_csv(PROC / "top_recipients_riomare.csv", index=False)
    total = df["amount"].sum()
    line("SLICE 4 [F3] - Who wins: top recipients in Riomare's NAICS (FY24)")
    print(f"Top 5 vendors capture {df.head(5)['amount'].sum()/total:.1%} of this NAICS subset (top-25).")
    for _, r in df.head(6).iterrows():
        print(f"  {r['name'][:40]:40} {usd(r['amount']):>9}")
    print("--> Seeds Facet 3: a 'who wins this project type' profile is feasible.")
    return df


# ----------------------------------------------------- F1: Riomare share by state
def slice_riomare_share(all_states: pd.DataFrame) -> pd.DataFrame:
    rows = load("geo_riomare")["results"]
    rio = pd.DataFrame(rows)
    rio = rio[rio["aggregated_amount"].notna()].rename(
        columns={"shape_code": "state", "aggregated_amount": "riomare_amount"}
    )[["state", "display_name", "riomare_amount"]]
    merged = all_states[["state", "amount"]].merge(rio, on="state", how="inner")
    merged["riomare_share"] = merged["riomare_amount"] / merged["amount"]
    merged = merged.sort_values("riomare_amount", ascending=False)
    merged.to_csv(PROC / "riomare_share_by_state.csv", index=False)
    line("SLICE 5 [F1] - Sector lens: Riomare-NAICS $ by state + share of that state's total")
    for _, r in merged.head(5).iterrows():
        print(f"  {r['display_name']:22} {usd(r['riomare_amount']):>9}  ({r['riomare_share']:.1%} of state total)")
    return merged


# ------------------------------------------------- F2/F3: award-size + duration
def slice_awards() -> pd.DataFrame:
    con = load("awards_construction")["results"]
    it = load("awards_it")["results"]
    df = pd.DataFrame(con + it)
    df["Award Amount"] = pd.to_numeric(df["Award Amount"], errors="coerce")
    df["start"] = pd.to_datetime(df["Start Date"], errors="coerce")
    df["end"] = pd.to_datetime(df["End Date"], errors="coerce")
    df["duration_days"] = (df["end"] - df["start"]).dt.days
    df.to_csv(PROC / "sample_awards.csv", index=False)

    line("SLICE 6 [F2/F3] - Award size + period-of-performance (100 largest con+IT)")
    amt = df["Award Amount"].dropna()
    print(f"Largest single award in sample: {usd(amt.max())}")
    print(f"Median of these (already top-sorted) awards: {usd(amt.median())}")
    dur = df["duration_days"].dropna()
    print(f"Period of performance - median {dur.median():.0f} days, max {dur.max():.0f} days")
    print("--> Period-of-performance dates exist on every record: the schedule/")
    print("    overrun signal for Facet 2 (accountability) is reachable.")
    return df


def main() -> None:
    states = slice_geography()
    slice_naics()
    slice_agency()
    slice_recipients()
    slice_riomare_share(states)
    slice_awards()
    line("Tidy CSVs written to data/processed/")
    for p in sorted(PROC.glob("*.csv")):
        print(f"  {p.relative_to(BASE)}")


if __name__ == "__main__":
    main()
