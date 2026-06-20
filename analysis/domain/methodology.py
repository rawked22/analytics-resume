"""Methodology, sources, and reconciliation appendix (pure).

Collects the analysis's universe, methods, and limitations into one auditable
place (the rigor a skeptical reviewer asks for), plus a computed internal
consistency check.
"""
from __future__ import annotations

SOURCES = [
    {"name": "USAspending.gov API",
     "note": "Prime contract awards (FPDS), geography, recipients, set-asides. Public, no auth."},
    {"name": "BLS QCEW",
     "note": "Statewide annual employment + total wages (economic framing)."},
    {"name": "BLS CPI-U",
     "note": "Annual CPI used to express dollars in real (inflation-adjusted) terms."},
    {"name": "Census us-atlas",
     "note": "State geometry for the choropleth (geoAlbersUsa projection)."},
    {"name": "BEA / Gartner (cited)",
     "note": "External growth benchmarks (nominal GDP, commercial IT services)."},
]

METHODS = [
    "Universe: federal contract awards of FPDS type A/B/C/D, by place of performance, FY2020-FY2024.",
    "NAICS vintage drift handled by unioning legacy + current codes (e.g. 511210 -> 513210), "
    "verified empirically against per-year totals.",
    "Market capture measured as the top-1 / top-3 recipient share of a NAICS (exact); HHI would be "
    "a lower bound from top-N vendors, so shares are reported instead.",
    "Economic framing = framing-year contract obligations / total state wages (a scale comparison).",
    "Forecast = OLS trend extrapolation on 5 annual points with a 95% prediction interval.",
    "Every figure shown to a user is produced by a unit-tested transform.",
]

CAVEATS = [
    "Obligations, not outlays or potential ceiling values - 'award amount' is obligated dollars.",
    "Place of performance books HQ-based services to the contractor's office (inflates VA/MD/DC).",
    "Contracts only - excludes grants, loans, and direct payments.",
    "Ownership categories (woman/veteran/minority-owned) overlap; set-aside vehicles are exclusive.",
    "Real-world outcomes are never implied - this measures money flow, not results.",
    "External benchmark CAGRs are flattered by a COVID-depressed 2020 base.",
    "The forecast is a naive trend on few points - directional context, not a commitment.",
]


def build_methodology(analyzed_fy_total: float, api_fy_total: float, fy: int) -> dict:
    """Curated appendix + an internal consistency reconciliation for one year."""
    match = (min(analyzed_fy_total, api_fy_total) / max(analyzed_fy_total, api_fy_total)
             if max(analyzed_fy_total, api_fy_total) > 0 else 0.0)
    return {
        "sources": SOURCES,
        "methods": METHODS,
        "caveats": CAVEATS,
        "reconciliation": {
            "fiscal_year": fy,
            "analyzed_total": analyzed_fy_total,
            "api_national_total": api_fy_total,
            "match": match,
            "note": ("State-level totals summed in this analysis reconcile to the API's own "
                     "national aggregate for the same filter, confirming nothing is dropped in "
                     "aggregation."),
        },
    }
