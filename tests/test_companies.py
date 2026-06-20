"""Unit tests for the pure company-profile transforms."""
from __future__ import annotations

from analysis.domain.companies import (
    build_company_profiles,
    summarize_commonalities,
)

WINNERS = [
    {"name": "GDIT", "recipient_id": "id-gdit", "amount": 3.3e9},
    {"name": "ACCENTURE FEDERAL", "recipient_id": "id-acc", "amount": 3.0e9},
    {"name": "FCN, INC.", "recipient_id": "id-fcn", "amount": 0.5e9},
]
PROFILES = {
    "id-gdit": {"hq_state": "VA", "hq_city": "FALLS CHURCH", "parent_name": "GENERAL DYNAMICS CORP",
                "business_types": ["other_than_small_business", "us_owned_business"]},
    "id-acc": {"hq_state": "VA", "hq_city": "ARLINGTON", "parent_name": "NOVETTA",
               "business_types": ["other_than_small_business", "foreign_owned"]},
    "id-fcn": {"hq_state": "MD", "hq_city": "ROCKVILLE", "parent_name": "FCN, INC.",
               "business_types": ["small_business", "woman_owned_business", "women_owned_small_business"]},
}
RECIPIENTS_BY_KEY = {
    "541512": [{"recipient_id": "id-gdit"}, {"recipient_id": "id-acc"}],
    "541519": [{"recipient_id": "id-gdit"}, {"recipient_id": "id-fcn"}],
    "541511": [{"recipient_id": "id-gdit"}],
}


def test_profile_size_flags_breadth():
    profiles = build_company_profiles(WINNERS, PROFILES, RECIPIENTS_BY_KEY)
    gdit = next(p for p in profiles if p["name"] == "GDIT")
    assert gdit["size"] == "large"
    assert gdit["hq_state"] == "VA"
    assert gdit["consolidated"] is True          # parent differs from name
    assert gdit["market_breadth"] == 3           # appears in all three markets
    fcn = next(p for p in profiles if p["name"] == "FCN, INC.")
    assert fcn["size"] == "small"
    assert "Woman-owned" in fcn["flags"]
    assert fcn["consolidated"] is False          # parent == name
    assert fcn["market_breadth"] == 1


def test_foreign_flag():
    profiles = build_company_profiles(WINNERS, PROFILES, RECIPIENTS_BY_KEY)
    acc = next(p for p in profiles if p["name"] == "ACCENTURE FEDERAL")
    assert acc["foreign_owned"] is True


def test_commonalities_summary():
    profiles = build_company_profiles(WINNERS, PROFILES, RECIPIENTS_BY_KEY)
    s = summarize_commonalities(profiles, total_markets=11)
    assert s["n"] == 3
    assert round(s["va_share"], 2) == round(2 / 3, 2)
    assert s["dc_metro_share"] == 1.0            # VA + MD all in metro
    assert round(s["large_share"], 2) == round(2 / 3, 2)
    assert s["foreign_owned"] == 1
    assert s["total_markets"] == 11
    assert "DC metro" in s["archetype"]


def test_empty_profiles():
    assert summarize_commonalities([], total_markets=11) == {}
