"""Pure transforms for the federal IT-sector deep dive. No network/file I/O.

Builds a per-market view (each market = one or more unioned NAICS codes) with
multi-year totals, growth, and vendor capture, grouped by category, plus
sector-level rollups. Capture share is measured at the framing year (the year
the recipient breakdown was pulled for), not the multi-year total.
"""
from __future__ import annotations

from analysis.domain.anomalies import capture_label


def _cagr(first: float, last: float, periods: int) -> float:
    if first <= 0 or periods < 1:
        return 0.0
    return (last / first) ** (1 / periods) - 1


def build_it_sector(
    markets: list[dict],
    by_year_by_key: dict[str, dict[str, float]],
    recipients_by_key: dict[str, list[dict]],
    sector_recipients: list[dict],
    framing_year: int,
    federal_framing_total: float,
) -> dict:
    """Compose the IT-sector payload.

    markets: config rows [{key, name, category, codes}]
    by_year_by_key: {key: {"2020": amt, ...}}
    recipients_by_key: {key: [{name, amount, uei}, ...]} (framing-year, desc)
    sector_recipients: top recipients across ALL IT codes (framing-year)
    federal_framing_total: all-federal contract $ in the framing year (for share)
    """
    fy = str(framing_year)
    out_markets: list[dict] = []

    for m in markets:
        by_year = by_year_by_key.get(m["key"], {})
        years = sorted(by_year)
        total = sum(by_year.values())
        fy_total = by_year.get(fy, 0.0)
        cagr = _cagr(by_year[years[0]], by_year[years[-1]], len(years) - 1) if len(years) > 1 else 0.0

        recs = recipients_by_key.get(m["key"], [])
        top1 = recs[0] if recs else None
        top1_share = (top1["amount"] / fy_total) if (top1 and fy_total > 0) else 0.0
        out_markets.append({
            "key": m["key"], "name": m["name"], "category": m["category"], "codes": m["codes"],
            "by_year": by_year, "total": total, "fy_total": fy_total, "cagr": cagr,
            "top1_vendor": top1["name"] if top1 else None,
            "top1_share": top1_share,
            "capture": capture_label(top1_share) if top1 else "competitive",
            "vendors": [
                {"name": r["name"], "share": (r["amount"] / fy_total) if fy_total > 0 else 0.0}
                for r in recs[:5]
            ],
        })

    out_markets.sort(key=lambda r: r["fy_total"], reverse=True)

    # sector rollups
    all_years = sorted({y for bk in by_year_by_key.values() for y in bk})
    sector_by_year = {y: sum(bk.get(y, 0.0) for bk in by_year_by_key.values()) for y in all_years}
    sector_total = sum(sector_by_year.values())
    sector_fy = sector_by_year.get(fy, 0.0)
    sector_cagr = (
        _cagr(sector_by_year[all_years[0]], sector_by_year[all_years[-1]], len(all_years) - 1)
        if len(all_years) > 1 else 0.0
    )

    top_vendors = [
        {"name": r["name"], "amount": r["amount"],
         "share": (r["amount"] / sector_fy) if sector_fy > 0 else 0.0}
        for r in sector_recipients[:8]
    ]

    categories = []
    for cat in dict.fromkeys(m["category"] for m in markets):
        cat_markets = [r for r in out_markets if r["category"] == cat]
        categories.append({
            "name": cat,
            "fy_total": sum(r["fy_total"] for r in cat_markets),
            "market_keys": [r["key"] for r in cat_markets],
        })

    return {
        "markets": out_markets,
        "categories": categories,
        "sector_total": sector_total,
        "sector_by_year": sector_by_year,
        "sector_fy_total": sector_fy,
        "sector_cagr": sector_cagr,
        "sector_share_of_federal": (sector_fy / federal_framing_total) if federal_framing_total else 0.0,
        "top_vendors": top_vendors,
        "framing_year": framing_year,
    }
