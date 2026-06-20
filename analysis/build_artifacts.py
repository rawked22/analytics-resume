"""Orchestrator: pull contract + BLS data, derive analytics, write artifacts.

Run from repo root:  python -m analysis.build_artifacts
(Needs network; the dev sandbox blocks egress, so run sandbox-disabled.)

Writes:
  public/data/geo.json       per-state rows + leading indicators + BLS framing
  public/data/national.json  national KPIs (nominal + real), YoY series, movers
  public/data/insights.json  deterministic 'what this means' insights
"""
from __future__ import annotations

from analysis.adapters import bls, usaspending
from analysis.adapters.artifacts import write_artifact
from analysis.config import (
    AS_OF_DATE,
    BLS_SOURCE,
    CPI_U,
    EXTERNAL_BENCHMARKS,
    FISCAL_YEARS,
    FRAMING_YEAR,
    IT_SECTOR,
    OWNERSHIP_CATEGORIES,
    RECOMPETE_WINDOW_MONTHS,
    SET_ASIDE_GROUPS,
    SOURCE,
)
from analysis.domain.anomalies import build_anomalies
from analysis.domain.geo import (
    add_bls_framing,
    add_derived_metrics,
    build_geo_rows,
    build_insights,
    summarize_national,
)
from analysis.domain.companies import build_companies
from analysis.domain.explorer import clean_awards
from analysis.domain.forecast import build_forward
from analysis.domain.it_sector import build_it_sector
from analysis.domain.methodology import build_methodology
from analysis.domain.socioeconomic import build_socioeconomic

N_MARKETS = 20


def _pull_it_sector(federal_framing_total: float) -> tuple[dict, dict, list[str]]:
    """Pull multi-year totals + framing-year vendors for each IT market.

    Returns (it_sector_payload, recipients_by_key, all_it_codes).
    """
    by_year_by_key: dict[str, dict[str, float]] = {}
    recipients_by_key: dict[str, list[dict]] = {}
    all_codes: list[str] = []
    for m in IT_SECTOR:
        all_codes += m["codes"]
        by_year_by_key[m["key"]] = {
            str(fy): usaspending.national_total(fy, m["codes"]) for fy in FISCAL_YEARS
        }
        recipients_by_key[m["key"]] = usaspending.recipients_for_codes(FRAMING_YEAR, m["codes"])
        print(f"    {m['key']} {m['name']}: pulled", flush=True)
    sector_recipients = usaspending.recipients_for_codes(FRAMING_YEAR, all_codes, limit=10)
    payload = build_it_sector(IT_SECTOR, by_year_by_key, recipients_by_key,
                              sector_recipients, FRAMING_YEAR, federal_framing_total)
    return payload, recipients_by_key, all_codes


def _pull_companies(all_it_codes: list[str], recipients_by_key: dict, n: int = 20) -> dict:
    """Profile the top IT winners to surface what they have in common."""
    winners = usaspending.recipients_for_codes(FRAMING_YEAR, all_it_codes, limit=n)
    profiles_by_id: dict[str, dict] = {}
    for w in winners:
        rid = w["recipient_id"]
        if rid:
            profiles_by_id[rid] = usaspending.recipient_profile(rid)
    print(f"    profiled {len(profiles_by_id)} top IT winners", flush=True)
    return build_companies(winners, profiles_by_id, recipients_by_key, len(IT_SECTOR))


def _pull_socioeconomic(all_it_codes: list[str], baseline: float) -> dict:
    """Set-aside (competition vehicle) + ownership lenses over the IT sector."""
    ownership = {
        c["key"]: usaspending.national_total(
            FRAMING_YEAR, all_it_codes, {"recipient_type_names": [c["type_name"]]})
        for c in OWNERSHIP_CATEGORIES
    }
    set_asides = {
        g["key"]: usaspending.national_total(
            FRAMING_YEAR, all_it_codes, {"set_aside_type_codes": g["codes"]})
        for g in SET_ASIDE_GROUPS
    }
    return build_socioeconomic(baseline, ownership, set_asides,
                               OWNERSHIP_CATEGORIES, SET_ASIDE_GROUPS)


def _pull_forward(
    it_sector: dict, all_it_codes: list[str], all_federal_cagr: float
) -> tuple[dict, list[dict]]:
    """Forecast + benchmarks + recompete pipeline; also returns the raw awards."""
    award_list = usaspending.awards(all_it_codes, start="2021-10-01", end="2030-09-30", pages=3)
    internal = [
        {"key": "federal_it", "label": "Federal IT (this analysis)",
         "cagr": it_sector["sector_cagr"], "source": "USAspending, FY2020-2024"},
        {"key": "all_federal", "label": "All federal contracts",
         "cagr": all_federal_cagr, "source": "USAspending, FY2020-2024"},
    ]
    entrenchment = {m["key"]: m["top1_share"] for m in it_sector["markets"]}
    forward = build_forward(it_sector["sector_by_year"], award_list, internal,
                            EXTERNAL_BENCHMARKS, AS_OF_DATE, RECOMPETE_WINDOW_MONTHS,
                            entrenchment_by_code=entrenchment)
    return forward, award_list


def build() -> None:
    all_by_year: dict[int, list[dict]] = {}
    for fy in FISCAL_YEARS:
        print(f"  FY{fy}: contracts by state ...", flush=True)
        all_by_year[fy] = usaspending.geography_by_year(fy)

    print(f"  BLS QCEW {FRAMING_YEAR}: state wages + employment ...", flush=True)
    econ = bls.state_economy(FRAMING_YEAR)

    print(f"  Market capture: top {N_MARKETS} NAICS + their vendors ...", flush=True)
    naics = usaspending.top_naics(FRAMING_YEAR, limit=N_MARKETS)
    recipients_by_naics = {
        cat["code"]: usaspending.recipients_for_naics(FRAMING_YEAR, cat["code"], limit=6)
        for cat in naics
    }

    rows = add_derived_metrics(build_geo_rows(all_by_year))
    add_bls_framing(rows, econ, FRAMING_YEAR)
    national = summarize_national(rows, cpi=CPI_U)
    anomalies = build_anomalies(naics, recipients_by_naics, rows)
    insights = build_insights(rows, national, FRAMING_YEAR,
                              captured_markets=anomalies["captured_markets"])

    print("  IT sector deep dive: per-market multi-year + vendors ...", flush=True)
    federal_fy_total = national["by_year"].get(str(FRAMING_YEAR), 0.0)
    it_sector, recipients_by_key, all_it_codes = _pull_it_sector(federal_fy_total)

    print("  Company profiles: who wins federal IT + commonalities ...", flush=True)
    companies = _pull_companies(all_it_codes, recipients_by_key)

    print("  Set-aside / ownership lens ...", flush=True)
    socioeconomic = _pull_socioeconomic(all_it_codes, it_sector["sector_fy_total"])

    print("  Forward look: forecast + benchmarks + recompete pipeline ...", flush=True)
    forward, award_list = _pull_forward(it_sector, all_it_codes, national["national_cagr"])
    explorer = clean_awards(award_list, limit=200)

    print("  Methodology + reconciliation ...", flush=True)
    api_fy_total = usaspending.national_total(FRAMING_YEAR)  # all contracts, same filter
    methodology = build_methodology(
        national["by_year"].get(str(FRAMING_YEAR), 0.0), api_fy_total, FRAMING_YEAR)

    meta = {
        "source": SOURCE,
        "bls_source": BLS_SOURCE,
        "fiscal_years": FISCAL_YEARS,
        "framing_year": FRAMING_YEAR,
        "per_capita_note": "cumulative total $ over all fiscal years / latest population",
    }
    write_artifact("geo", rows, meta)
    write_artifact("national", [national], meta)
    write_artifact("anomalies", [anomalies], meta)
    write_artifact("insights", insights, meta)
    write_artifact("it_sector", [it_sector], meta)
    write_artifact("companies", [companies], meta)
    write_artifact("socioeconomic", [socioeconomic], meta)
    write_artifact("forward", [forward], meta)
    write_artifact("awards", explorer, meta)
    write_artifact("methodology", [methodology], meta)

    mono = [m for m in anomalies["captured_markets"] if m["top1_share"] >= 0.5]
    print(f"\ngeo.json: {len(rows)} states | national.json: real CAGR "
          f"{national['real_cagr']*100:+.1f}%/yr (nominal {national['national_cagr']*100:+.1f}%)")
    print(f"anomalies.json: {len(anomalies['captured_markets'])} markets "
          f"({len(mono)} monopolized), {len(anomalies['dependence_outliers'])} dependence outliers")
    print(f"insights.json: {len(insights)} insights -> {[i['id'] for i in insights]}")
    print(f"it_sector.json: ${it_sector['sector_fy_total']/1e9:.0f}B in FY{FRAMING_YEAR} "
          f"({it_sector['sector_share_of_federal']*100:.0f}% of federal), "
          f"{it_sector['sector_cagr']*100:+.1f}%/yr CAGR")
    c = companies["commonalities"]
    print(f"companies.json: {c['n']} winners profiled | {c['dc_metro_share']*100:.0f}% DC-metro, "
          f"{c['large_share']*100:.0f}% large, avg breadth {c['avg_breadth']:.1f} markets")
    se = socioeconomic
    print(f"socioeconomic.json: small-biz {se['small_business_ownership_share']*100:.0f}% owned vs "
          f"{se['small_business_setaside_share']*100:.0f}% set-aside | total set-aside "
          f"{se['set_aside_share']*100:.0f}% of IT")
    fc = forward["forecast"]["forecast"][-1]
    print(f"forward.json: FY{fc['year']} forecast ${fc['forecast']/1e9:.0f}B "
          f"[{fc['lower']/1e9:.0f}-{fc['upper']/1e9:.0f}B] | {len(forward['recompete'])} recompetes "
          f"worth ${forward['recompete_total']/1e9:.0f}B")
    print(f"awards.json: {len(explorer)} contracts for the explorer")
    print(f"methodology.json: FY{FRAMING_YEAR} reconciliation match "
          f"{methodology['reconciliation']['match']*100:.1f}%")


if __name__ == "__main__":
    print(f"Building artifacts for FY{FISCAL_YEARS[0]}-FY{FISCAL_YEARS[-1]} ...")
    build()
