"""USAspending API client adapter (the only place network I/O happens).

Public, read-only, no auth. Uses the OS trust store via truststore so HTTPS works
behind a corporate TLS-intercepting proxy.
"""
from __future__ import annotations

import time

try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:  # pragma: no cover
    pass

import requests

API = "https://api.usaspending.gov/api/v2"
CONTRACT_TYPES = ["A", "B", "C", "D"]


def _fiscal_year_window(fy: int) -> dict:
    """A federal fiscal year runs Oct 1 (prev cal yr) .. Sep 30."""
    return {"start_date": f"{fy - 1}-10-01", "end_date": f"{fy}-09-30"}


def _post(path: str, payload: dict, retries: int = 3) -> dict:
    url = f"{API}{path}"
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(url, json=payload, timeout=90)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001 - retry then surface
            last = exc
            time.sleep(2 * attempt)
    raise RuntimeError(f"USAspending POST {path} failed after {retries} tries: {last}")


def geography_by_year(fy: int, naics_codes: list[str] | None = None) -> list[dict]:
    """State-level contract spending (place of performance) for one fiscal year.

    Returns the raw `results` list: rows of {shape_code, display_name,
    aggregated_amount, population, per_capita}.
    """
    filters: dict = {
        "time_period": [_fiscal_year_window(fy)],
        "award_type_codes": CONTRACT_TYPES,
    }
    if naics_codes:
        filters["naics_codes"] = naics_codes
    payload = {"scope": "place_of_performance", "geo_layer": "state", "filters": filters}
    return _post("/search/spending_by_geography/", payload).get("results", [])


def top_naics(fy: int, limit: int = 20) -> list[dict]:
    """Top NAICS industries by contract $ for one fiscal year: {code, name, amount}."""
    payload = {
        "filters": {"time_period": [_fiscal_year_window(fy)], "award_type_codes": CONTRACT_TYPES},
        "limit": limit,
    }
    return _post("/search/spending_by_category/naics/", payload).get("results", [])


def recipients_for_codes(fy: int, naics_codes: list[str], limit: int = 6) -> list[dict]:
    """Top recipients across one or more NAICS codes (summed): {name, amount, uei}."""
    payload = {
        "filters": {
            "time_period": [_fiscal_year_window(fy)],
            "award_type_codes": CONTRACT_TYPES,
            "naics_codes": naics_codes,
        },
        "limit": limit,
    }
    return _post("/search/spending_by_category/recipient/", payload).get("results", [])


def recipients_for_naics(fy: int, naics_code: str, limit: int = 6) -> list[dict]:
    """Top recipients within one NAICS for one fiscal year."""
    return recipients_for_codes(fy, [naics_code], limit)


AWARD_FIELDS = [
    "Award ID", "Recipient Name", "Award Amount", "Awarding Agency",
    "Awarding Sub Agency", "Start Date", "End Date", "naics_code",
    "naics_description", "Place of Performance State Code", "Description",
    "generated_internal_id",
]


def awards(
    naics_codes: list[str], start: str, end: str, pages: int = 3, limit: int = 100,
) -> list[dict]:
    """Largest contract awards for a NAICS set active in [start, end] (FPDS)."""
    out: list[dict] = []
    for page in range(1, pages + 1):
        payload = {
            "filters": {
                "time_period": [{"start_date": start, "end_date": end}],
                "award_type_codes": CONTRACT_TYPES,
                "naics_codes": naics_codes,
            },
            "fields": AWARD_FIELDS,
            "page": page,
            "limit": limit,
            "sort": "Award Amount",
            "order": "desc",
        }
        out += _post("/search/spending_by_award/", payload).get("results", [])
    return out


def recipient_profile(recipient_id: str) -> dict:
    """Company attributes from the recipient profile: HQ, parent, business types."""
    r = requests.get(f"{API}/recipient/{recipient_id}/", timeout=60)
    r.raise_for_status()
    d = r.json()
    loc = d.get("location") or {}
    return {
        "hq_state": loc.get("state_code"),
        "hq_city": loc.get("city_name"),
        "parent_name": d.get("parent_name"),
        "business_types": d.get("business_types") or [],
        "total_federal": d.get("total_transaction_amount") or 0.0,
    }


def national_total(
    fy: int, naics_codes: list[str] | None = None, extra_filters: dict | None = None
) -> float:
    """Total U.S. contract $ in one fiscal year (optionally scoped to NAICS codes).

    `extra_filters` is merged into the filter object (e.g. recipient_type_names
    for ownership, set_aside_type_codes for competition vehicle).
    """
    filters: dict = {
        "time_period": [_fiscal_year_window(fy)],
        "award_type_codes": CONTRACT_TYPES,
    }
    if naics_codes:
        filters["naics_codes"] = naics_codes
    if extra_filters:
        filters.update(extra_filters)
    payload = {"scope": "place_of_performance", "geo_layer": "country", "filters": filters}
    res = _post("/search/spending_by_geography/", payload).get("results", [])
    return sum(r.get("aggregated_amount") or 0.0 for r in res)
