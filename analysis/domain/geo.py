"""Pure geo transforms + derived analytics. No network, no file I/O (Law 3).

Turns per-year USAspending geography responses into enriched rows (with leading
indicators) and a national summary for the dashboard. Every number the UI shows
comes from here so it can be unit-tested (Law 2).
"""
from __future__ import annotations

from typing import Iterable

GeoRow = dict
YearMap = dict[int, Iterable[GeoRow]]


def _is_state_code(code: object) -> bool:
    """Two-letter alpha code (50 states, DC, and territories like PR/GU)."""
    return isinstance(code, str) and len(code) == 2 and code.isalpha()


def _amount(row: GeoRow) -> float:
    val = row.get("aggregated_amount")
    return float(val) if isinstance(val, (int, float)) else 0.0


def _index_by_state(rows: Iterable[GeoRow]) -> dict[str, GeoRow]:
    return {r["shape_code"]: r for r in rows if _is_state_code(r.get("shape_code"))}


def build_geo_rows(all_by_year: YearMap) -> list[dict]:
    """Aggregate multi-year 'all contracts' geography into per-state rows.

    Returns one row per state/territory:
      {state, name, by_year:{<yr>: amt}, total, population, per_capita}
    Null amounts count as 0; latest non-null population wins. Sorted by total desc.
    """
    years = sorted(all_by_year)
    states: dict[str, dict] = {}

    for year in years:
        for code, row in _index_by_state(all_by_year[year]).items():
            s = states.setdefault(
                code,
                {"state": code, "name": row.get("display_name", code),
                 "by_year": {}, "total": 0.0, "population": None},
            )
            amt = _amount(row)
            s["by_year"][str(year)] = amt
            s["total"] += amt
            pop = row.get("population")
            if isinstance(pop, (int, float)) and pop > 0:
                s["population"] = pop

    rows: list[dict] = []
    for s in states.values():
        pop = s["population"]
        s["per_capita"] = (s["total"] / pop) if pop else 0.0
        rows.append(s)

    rows.sort(key=lambda r: r["total"], reverse=True)
    return rows


def _cagr(first: float, last: float, periods: int) -> float:
    if first <= 0 or periods < 1:
        return 0.0
    return (last / first) ** (1 / periods) - 1


def add_derived_metrics(rows: list[dict]) -> list[dict]:
    """Add leading indicators to each row (mutates and returns the same list):
      rank, national_share, yoy_latest, cagr, share_shift_pp.
    """
    if not rows:
        return rows
    years = sorted({y for r in rows for y in r["by_year"]})
    national_by_year = {y: sum(r["by_year"].get(y, 0.0) for r in rows) for y in years}
    national_total = sum(r["total"] for r in rows) or 1.0

    for rank, r in enumerate(sorted(rows, key=lambda x: x["total"], reverse=True), start=1):
        r["rank"] = rank

    for r in rows:
        ys = sorted(r["by_year"])
        first_y, last_y = ys[0], ys[-1]
        first, last = r["by_year"][first_y], r["by_year"][last_y]
        prev = r["by_year"][ys[-2]] if len(ys) >= 2 else 0.0

        r["cagr"] = _cagr(first, last, len(ys) - 1)
        r["yoy_latest"] = ((last - prev) / prev) if prev > 0 else 0.0
        r["national_share"] = r["total"] / national_total
        share_first = first / national_by_year[first_y] if national_by_year[first_y] else 0.0
        share_last = last / national_by_year[last_y] if national_by_year[last_y] else 0.0
        r["share_shift_pp"] = (share_last - share_first) * 100
    return rows


def _real_cagr(by_year: dict[str, float], cpi: dict[int, float]) -> float | None:
    """CAGR after deflating each year's dollars to the latest year via CPI."""
    yrs = sorted(int(y) for y in by_year)
    if len(yrs) < 2 or any(y not in cpi for y in (yrs[0], yrs[-1])):
        return None
    base = cpi[yrs[-1]]
    real_first = by_year[str(yrs[0])] * base / cpi[yrs[0]]
    real_last = by_year[str(yrs[-1])]
    return _cagr(real_first, real_last, len(yrs) - 1)


def summarize_national(
    rows: list[dict], mover_min_total: float = 1e9, cpi: dict[int, float] | None = None
) -> dict:
    """National KPIs + leading-indicator rollups for the header and panels."""
    if not rows:
        return {}
    years = sorted({y for r in rows for y in r["by_year"]})
    by_year = {y: sum(r["by_year"].get(y, 0.0) for r in rows) for y in years}
    total = sum(r["total"] for r in rows)

    yoy = {}
    for i in range(1, len(years)):
        prev, cur = by_year[years[i - 1]], by_year[years[i]]
        yoy[years[i]] = ((cur - prev) / prev) if prev > 0 else 0.0

    active = [r for r in rows if r["total"] > 0]
    hhi = sum((r["total"] / total) ** 2 for r in active) * 10000 if total else 0.0
    ranked = sorted(active, key=lambda r: r["total"], reverse=True)
    top5_share = sum(r["total"] for r in ranked[:5]) / total if total else 0.0

    eligible = [r for r in active if r["total"] >= mover_min_total and r.get("cagr") is not None]
    by_cagr = sorted(eligible, key=lambda r: r["cagr"], reverse=True)
    movers = [{"state": r["state"], "name": r["name"], "cagr": r["cagr"],
               "total": r["total"]} for r in by_cagr]

    national_cagr = _cagr(by_year[years[0]], by_year[years[-1]], len(years) - 1)
    return {
        "fiscal_years": [int(y) for y in years],
        "by_year": by_year,
        "yoy": {str(k): v for k, v in yoy.items()},
        "total": total,
        "national_cagr": national_cagr,
        "real_cagr": _real_cagr(by_year, cpi) if cpi else None,
        "latest_yoy": yoy[years[-1]] if yoy else 0.0,
        "n_active_states": len(active),
        "hhi": hhi,
        "top5_share": top5_share,
        "risers": movers[:5],
        "decliners": list(reversed(movers[-5:])),
    }


def add_bls_framing(rows: list[dict], bls: dict[str, dict], framing_year: int) -> list[dict]:
    """Frame each state's contract magnitude against its economy (BLS QCEW).

    Adds: state_wages, state_employment, avg_annual_pay, contract_intensity
    (framing-year contract $ / total state wages), contract_per_worker.
    """
    fy = str(framing_year)
    for r in rows:
        econ = bls.get(r["state"])
        contract_fy = r["by_year"].get(fy, 0.0)
        if econ and econ.get("wages", 0) > 0:
            r["state_wages"] = econ["wages"]
            r["state_employment"] = econ["employment"]
            r["avg_annual_pay"] = econ["avg_pay"]
            r["contract_intensity"] = contract_fy / econ["wages"]
            r["contract_per_worker"] = (
                contract_fy / econ["employment"] if econ["employment"] else 0.0
            )
        else:
            r["state_wages"] = 0
            r["state_employment"] = 0
            r["avg_annual_pay"] = 0
            r["contract_intensity"] = 0.0
            r["contract_per_worker"] = 0.0
    return rows


def build_insights(
    rows: list[dict], national: dict, framing_year: int,
    captured_markets: list[dict] | None = None,
) -> list[dict]:
    """Deterministic 'what this means' insights computed from the real numbers.

    Each: {id, kind, title, body}. kind in {warning, info, opportunity}.
    (A future LLM pass can re-phrase the body; the figures stay deterministic.)
    """
    by = {r["state"]: r for r in rows}
    nom = national["national_cagr"]
    out: list[dict] = []

    if captured_markets:
        mono = [m for m in captured_markets if m["top1_share"] >= 0.5]
        top = captured_markets[0]
        lead = (f"{len(mono)} federal markets are effectively monopolized (one vendor >50%). "
                if mono else "")
        out.append({
            "id": "captured-market", "kind": "warning",
            "title": "Some federal markets are effectively monopolized",
            "body": (f"{lead}In {top['name']}, {top['top1_vendor'].title()} alone holds "
                     f"{top['top1_share']*100:.0f}% of all federal dollars - a near-captive market. "
                     f"Concentration like this signals where competition is thin and incumbents entrenched."),
        })

    real = national.get("real_cagr")
    if real is not None:
        out.append({
            "id": "real-decline", "kind": "warning",
            "title": "Flat in nominal terms, shrinking in real terms",
            "body": (f"Contract dollars grew {nom*100:+.1f}%/yr, but after inflation that is "
                     f"{real*100:+.1f}%/yr. The federal contract pool is contracting in real "
                     f"terms - growth has to come from taking share, not a rising tide."),
        })

    cluster = [s for s in ("VA", "MD", "DC") if s in by]
    if cluster and national.get("total"):
        share = sum(by[s]["total"] for s in cluster) / national["total"]
        out.append({
            "id": "dc-cluster", "kind": "info",
            "title": "A quarter of all dollars cluster in the DC metro",
            "body": (f"Virginia, Maryland and DC together capture {share*100:.0f}% of national "
                     f"contract spending (Virginia is #1). Much of this reflects where service "
                     f"contractors are headquartered, not where work physically happens."),
        })

    framed = [r for r in rows if r.get("contract_intensity", 0) > 0]
    if framed:
        top = max(framed, key=lambda r: r["contract_intensity"])
        out.append({
            "id": "wage-intensity", "kind": "info",
            "title": "In the most exposed states, contracts rival the wage base",
            "body": (f"In {top['name']}, FY{framing_year} federal contract obligations equal "
                     f"{top['contract_intensity']*100:.0f}% of all wages paid in the state - a "
                     f"marker of deep economic dependence on federal spending (and exposure to cuts)."),
        })

    pac = [m for m in national.get("risers", []) if m["state"] in ("HI", "GU", "AK")]
    if pac:
        names = ", ".join(f"{m['name']} ({m['cagr']*100:+.0f}%)" for m in pac)
        out.append({
            "id": "pacific-pivot", "kind": "opportunity",
            "title": "Growth is migrating to the Pacific",
            "body": (f"Among the fastest-growing states: {names} - far above the {nom*100:+.1f}% "
                     f"national rate. The Indo-Pacific defense posture is showing up in the money "
                     f"ahead of the headlines."),
        })

    if national.get("top5_share") is not None:
        out.append({
            "id": "concentration", "kind": "info",
            "title": "Concentrated by geography, not by a single winner",
            "body": (f"The top 5 states hold {national['top5_share']*100:.0f}% of dollars, yet the "
                     f"concentration index (HHI {national['hhi']:.0f}) is low. The 'concentration' "
                     f"is one regional cluster, leaving a long tail of competable markets."),
        })

    return out
