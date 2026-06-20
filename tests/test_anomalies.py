"""Unit tests for the pure anomaly-detection logic."""
from __future__ import annotations

from analysis.domain.anomalies import (
    build_market_capture,
    capture_label,
    dependence_outliers,
)


def test_capture_label_thresholds():
    assert capture_label(0.90) == "monopolized"
    assert capture_label(0.50) == "monopolized"
    assert capture_label(0.30) == "dominated"
    assert capture_label(0.15) == "concentrated"
    assert capture_label(0.05) == "competitive"


def test_market_capture_shares_and_sort():
    naics = [
        {"code": "111", "name": "Captive Market", "amount": 100.0},
        {"code": "222", "name": "Open Market", "amount": 400.0},
    ]
    recs = {
        "111": [{"name": "MonopolyCo", "amount": 89.0}, {"name": "B", "amount": 6.0}],
        "222": [{"name": "Top", "amount": 20.0}, {"name": "Two", "amount": 18.0},
                {"name": "Three", "amount": 15.0}],
    }
    out = build_market_capture(naics, recs)
    # most-captured first
    assert out[0]["code"] == "111"
    assert round(out[0]["top1_share"], 2) == 0.89
    assert out[0]["capture"] == "monopolized"
    assert out[0]["top1_vendor"] == "MonopolyCo"
    # open market: top1 = 20/400 = 0.05 -> competitive
    assert out[1]["capture"] == "competitive"
    assert round(out[1]["top3_share"], 4) == round(53 / 400, 4)


def test_market_capture_skips_empty():
    naics = [{"code": "111", "name": "No Total", "amount": 0.0},
             {"code": "222", "name": "No Vendors", "amount": 50.0}]
    out = build_market_capture(naics, {"111": [{"name": "X", "amount": 1.0}], "222": []})
    assert out == []


def test_dependence_outliers_flags_high_z():
    rows = [
        {"state": "VA", "name": "Virginia", "contract_intensity": 0.34},
        {"state": "NM", "name": "New Mexico", "contract_intensity": 0.25},
        {"state": "OH", "name": "Ohio", "contract_intensity": 0.03},
        {"state": "IA", "name": "Iowa", "contract_intensity": 0.02},
        {"state": "NE", "name": "Nebraska", "contract_intensity": 0.02},
    ]
    out = dependence_outliers(rows, z_threshold=1.0)
    assert out[0]["state"] == "VA"  # highest z on top
    assert all(o["z"] >= 1.0 for o in out)


def test_dependence_outliers_ignores_unframed():
    rows = [{"state": "PR", "name": "Puerto Rico", "contract_intensity": 0.0}]
    assert dependence_outliers(rows) == []
