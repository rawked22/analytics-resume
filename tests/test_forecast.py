"""Unit tests for the pure forward-looking transforms."""
from __future__ import annotations

from analysis.domain.forecast import (
    build_benchmarks,
    build_recompete,
    linear_forecast,
)


def test_linear_forecast_fits_perfect_line():
    by_year = {"2020": 100.0, "2021": 110.0, "2022": 120.0, "2023": 130.0, "2024": 140.0}
    f = linear_forecast(by_year, horizon=2)
    pts = f["forecast"]
    assert pts[0]["year"] == 2025
    assert pts[1]["year"] == 2026
    # perfectly linear -> next points are 150, 160
    assert round(pts[0]["forecast"], 6) == 150.0
    assert round(pts[1]["forecast"], 6) == 160.0
    # zero residuals -> zero-width interval
    assert round(pts[0]["upper"] - pts[0]["lower"], 6) == 0.0


def test_forecast_interval_widens_with_noise_and_horizon():
    noisy = {"2020": 100.0, "2021": 90.0, "2022": 130.0, "2023": 110.0, "2024": 160.0}
    f = linear_forecast(noisy, horizon=2)
    w1 = f["forecast"][0]["upper"] - f["forecast"][0]["lower"]
    w2 = f["forecast"][1]["upper"] - f["forecast"][1]["lower"]
    assert w1 > 0
    assert w2 > w1  # further out -> wider band


def test_lower_bound_clamped_nonnegative():
    decl = {"2020": 50.0, "2021": 40.0, "2022": 30.0, "2023": 20.0, "2024": 10.0}
    f = linear_forecast(decl, horizon=2)
    assert all(p["lower"] >= 0.0 for p in f["forecast"])


def test_benchmarks_sorted_desc_with_kind():
    internal = [{"key": "it", "label": "IT", "cagr": 0.065}]
    external = [{"key": "gdp", "label": "GDP", "cagr": 0.079}]
    rows = build_benchmarks(internal, external)
    assert rows[0]["key"] == "gdp"  # higher cagr first
    assert rows[0]["kind"] == "external"
    assert rows[1]["kind"] == "internal"


def _award(aid, amount, end, code="541512"):
    return {"Award ID": aid, "Recipient Name": "ACME", "Award Amount": amount,
            "Awarding Agency": "DoD", "naics_code": code, "naics_description": "CSD",
            "End Date": end}


def test_recompete_filters_to_window_and_sorts():
    awards = [
        _award("A", 5e9, "2027-01-01"),   # in window
        _award("B", 9e9, "2030-01-01"),   # too far out
        _award("C", 7e9, "2025-01-01"),   # already past
        _award("D", 8e9, "2026-12-01"),   # in window
    ]
    rows = build_recompete(awards, as_of="2026-06-15", window_months=24,
                           entrenchment_by_code={"541512": 0.08})
    assert [r["award_id"] for r in rows] == ["D", "A"]  # in-window, sorted by amount
    assert rows[0]["incumbent_entrenchment"] == 0.08


def test_recompete_dedup_keeps_largest():
    awards = [_award("A", 3e9, "2027-01-01"), _award("A", 6e9, "2027-01-01")]
    rows = build_recompete(awards, as_of="2026-06-15", window_months=24)
    assert len(rows) == 1
    assert rows[0]["amount"] == 6e9
