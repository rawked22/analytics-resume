"""Unit tests for the methodology / reconciliation appendix."""
from __future__ import annotations

from analysis.domain.methodology import build_methodology


def test_reconciliation_match_ratio():
    m = build_methodology(analyzed_fy_total=700.0, api_fy_total=700.0, fy=2024)
    assert m["reconciliation"]["match"] == 1.0
    assert m["reconciliation"]["fiscal_year"] == 2024


def test_reconciliation_handles_mismatch():
    m = build_methodology(analyzed_fy_total=700.0, api_fy_total=770.0, fy=2024)
    assert round(m["reconciliation"]["match"], 4) == round(700 / 770, 4)


def test_contains_sources_methods_caveats():
    m = build_methodology(1.0, 1.0, 2024)
    assert len(m["sources"]) >= 3
    assert len(m["methods"]) >= 3
    assert any("Obligations" in c for c in m["caveats"])


def test_zero_totals_safe():
    m = build_methodology(0.0, 0.0, 2024)
    assert m["reconciliation"]["match"] == 0.0
