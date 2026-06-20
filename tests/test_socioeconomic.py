"""Unit tests for the pure set-aside / ownership lens."""
from __future__ import annotations

from analysis.domain.socioeconomic import build_socioeconomic

OWN_CFG = [
    {"key": "small_business", "label": "Small business", "type_name": "small_business"},
    {"key": "minority_owned", "label": "Minority-owned", "type_name": "minority_owned_business"},
    {"key": "woman_owned", "label": "Woman-owned", "type_name": "woman_owned_business"},
]
SA_CFG = [
    {"key": "small_business", "label": "Small Business set-aside", "codes": ["SBA"]},
    {"key": "8a", "label": "8(a) program", "codes": ["8A"]},
    {"key": "wosb", "label": "WOSB set-aside", "codes": ["WOSB"]},
]


def _build():
    baseline = 100.0
    ownership = {"small_business": 44.0, "minority_owned": 25.0, "woman_owned": 10.0}
    set_asides = {"small_business": 9.0, "8a": 5.0, "wosb": 1.0}
    return build_socioeconomic(baseline, ownership, set_asides, OWN_CFG, SA_CFG)


def test_ownership_shares_and_sort():
    s = _build()
    assert s["ownership"][0]["key"] == "small_business"   # biggest first
    assert s["ownership"][0]["share"] == 0.44
    assert s["ownership"][-1]["key"] == "woman_owned"


def test_set_aside_shares_sum_and_full_open():
    s = _build()
    assert s["total_set_aside"] == 15.0
    assert round(s["set_aside_share"], 2) == 0.15
    assert round(s["full_and_open_share"], 2) == 0.85


def test_ownership_vs_setaside_gap_exposed():
    s = _build()
    # the headline: 44% owned by small biz, only 9% via small-biz set-aside
    assert s["small_business_ownership_share"] == 0.44
    assert s["small_business_setaside_share"] == 0.09


def test_missing_category_is_zero():
    s = build_socioeconomic(100.0, {}, {}, OWN_CFG, SA_CFG)
    assert all(r["amount"] == 0.0 for r in s["ownership"])
    assert s["full_and_open_share"] == 1.0
