"""Unit tests for the pure contract-explorer shaping."""
from __future__ import annotations

from analysis.domain.explorer import clean_awards


def _raw(aid, amount, **kw):
    base = {"Award ID": aid, "Recipient Name": "ACME", "Award Amount": amount,
            "Awarding Agency": "DoD", "naics_code": "541512", "naics_description": "CSD",
            "Place of Performance State Code": "VA", "Start Date": "2023-01-01T00:00:00",
            "End Date": "2026-01-01", "Description": "  work  "}
    base.update(kw)
    return base


def test_maps_and_trims_fields():
    out = clean_awards([_raw("A", 5e9)])
    r = out[0]
    assert r["award_id"] == "A"
    assert r["amount"] == 5e9
    assert r["state"] == "VA"
    assert r["start"] == "2023-01-01"   # trimmed to date
    assert r["description"] == "work"   # stripped


def test_dedup_keeps_largest():
    out = clean_awards([_raw("A", 3e9), _raw("A", 7e9)])
    assert len(out) == 1
    assert out[0]["amount"] == 7e9


def test_sorted_desc_and_limit():
    raw = [_raw(str(i), float(i)) for i in range(10)]
    out = clean_awards(raw, limit=3)
    assert [r["amount"] for r in out] == [9.0, 8.0, 7.0]


def test_skips_rows_without_id():
    out = clean_awards([{"Award ID": None, "generated_internal_id": None, "Award Amount": 1.0}])
    assert out == []
