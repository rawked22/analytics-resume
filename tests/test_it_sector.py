"""Unit tests for the pure IT-sector deep-dive transforms."""
from __future__ import annotations

from analysis.domain.it_sector import build_it_sector

MARKETS = [
    {"key": "541512", "name": "Computer Systems Design",
     "category": "Core IT & Systems Design", "codes": ["541512"]},
    {"key": "513210", "name": "Software Publishers",
     "category": "Information, Publishing & Data", "codes": ["513210", "511210"]},
]


def _build():
    by_year_by_key = {
        "541512": {"2020": 26.0, "2024": 33.0},
        "513210": {"2020": 3.0, "2024": 7.0},
    }
    recipients_by_key = {
        "541512": [{"name": "Accenture", "amount": 3.0}, {"name": "GDIT", "amount": 2.0}],
        "513210": [{"name": "Carahsoft", "amount": 5.6}, {"name": "Other", "amount": 1.0}],
    }
    sector_recipients = [{"name": "Carahsoft", "amount": 5.6}, {"name": "Accenture", "amount": 3.0}]
    return build_it_sector(MARKETS, by_year_by_key, recipients_by_key,
                           sector_recipients, framing_year=2024, federal_framing_total=400.0)


def test_market_totals_and_growth():
    s = _build()
    csd = next(m for m in s["markets"] if m["key"] == "541512")
    assert csd["total"] == 59.0          # 26 + 33
    assert csd["fy_total"] == 33.0
    # cagr over a single 4-year step (2020->2024, periods=1 since only 2 points)
    assert round(csd["cagr"], 3) == round(33 / 26 - 1, 3)


def test_capture_uses_framing_year_total():
    s = _build()
    csd = next(m for m in s["markets"] if m["key"] == "541512")
    # Accenture 3 / fy_total 33 = 0.09 -> competitive
    assert round(csd["top1_share"], 3) == round(3 / 33, 3)
    assert csd["capture"] == "competitive"
    sw = next(m for m in s["markets"] if m["key"] == "513210")
    # Carahsoft 5.6 / 7 = 0.80 -> monopolized
    assert sw["capture"] == "monopolized"


def test_markets_sorted_by_fy_total_desc():
    s = _build()
    assert [m["key"] for m in s["markets"]] == ["541512", "513210"]


def test_sector_rollups_and_share():
    s = _build()
    assert s["sector_fy_total"] == 40.0          # 33 + 7
    assert s["sector_total"] == 69.0             # (26+33) + (3+7)
    assert round(s["sector_share_of_federal"], 3) == round(40 / 400, 3)


def test_categories_grouped():
    s = _build()
    cats = {c["name"]: c for c in s["categories"]}
    assert cats["Core IT & Systems Design"]["fy_total"] == 33.0
    assert cats["Information, Publishing & Data"]["fy_total"] == 7.0
