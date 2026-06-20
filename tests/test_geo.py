"""Unit tests for the pure geo transforms + derived analytics."""
from __future__ import annotations

import math

from analysis.domain.geo import (
    add_bls_framing,
    add_derived_metrics,
    build_geo_rows,
    build_insights,
    summarize_national,
)


def _g(code, name, amount, population=None):
    return {"shape_code": code, "display_name": name,
            "aggregated_amount": amount, "population": population}


# --------------------------------------------------------------- build_geo_rows
def test_aggregates_amounts_across_years():
    rows = build_geo_rows({
        2023: [_g("VA", "Virginia", 100.0, 8_000_000)],
        2024: [_g("VA", "Virginia", 150.0, 8_700_000)],
    })
    va = rows[0]
    assert va["total"] == 250.0
    assert va["by_year"] == {"2023": 100.0, "2024": 150.0}


def test_null_amount_is_zero():
    rows = build_geo_rows({2024: [_g("WY", "Wyoming", None, 580_000)]})
    assert rows[0]["total"] == 0.0


def test_filters_non_state_codes():
    rows = build_geo_rows({2024: [
        _g("CA", "California", 100.0, 39_000_000),
        _g("USA", "Whole country", 999.0, 0),
        _g(None, "Unknown", 5.0, 0),
    ]})
    assert [r["state"] for r in rows] == ["CA"]


def test_latest_population_and_per_capita():
    rows = build_geo_rows({
        2023: [_g("MD", "Maryland", 100.0, 6_000_000)],
        2024: [_g("MD", "Maryland", 100.0, 6_200_000)],
    })
    assert rows[0]["population"] == 6_200_000
    assert rows[0]["per_capita"] == 200.0 / 6_200_000


def test_sorted_by_total_descending():
    rows = build_geo_rows({2024: [
        _g("RI", "Rhode Island", 10.0, 1_000_000),
        _g("CA", "California", 500.0, 39_000_000),
        _g("OH", "Ohio", 100.0, 11_000_000),
    ]})
    assert [r["state"] for r in rows] == ["CA", "OH", "RI"]


# ----------------------------------------------------------- add_derived_metrics
def _two_state_rows():
    return build_geo_rows({
        2022: [_g("AA", "Alpha", 100.0, 1_000_000), _g("BB", "Beta", 100.0, 1_000_000)],
        2024: [_g("AA", "Alpha", 400.0, 1_000_000), _g("BB", "Beta", 100.0, 1_000_000)],
    })


def test_rank_and_national_share():
    rows = add_derived_metrics(_two_state_rows())
    aa = next(r for r in rows if r["state"] == "AA")
    bb = next(r for r in rows if r["state"] == "BB")
    assert aa["rank"] == 1 and bb["rank"] == 2
    # totals: AA 500, BB 200, national 700
    assert math.isclose(aa["national_share"], 500 / 700)


def test_cagr_and_yoy():
    rows = add_derived_metrics(_two_state_rows())
    aa = next(r for r in rows if r["state"] == "AA")
    # only two years present (2022, 2024) -> periods = 1, cagr = 400/100 - 1 = 3.0
    assert math.isclose(aa["cagr"], 3.0)
    # yoy_latest compares the two most recent present years
    assert math.isclose(aa["yoy_latest"], 3.0)


def test_share_shift_positive_for_gainer():
    rows = add_derived_metrics(_two_state_rows())
    aa = next(r for r in rows if r["state"] == "AA")
    # AA share of national rose 50% -> 80% => +30pp
    assert math.isclose(aa["share_shift_pp"], 30.0, abs_tol=1e-6)


def test_cagr_zero_when_no_base():
    rows = add_derived_metrics(build_geo_rows({
        2022: [_g("ZZ", "Zeta", 0.0, 1_000_000)],
        2024: [_g("ZZ", "Zeta", 50.0, 1_000_000)],
    }))
    assert rows[0]["cagr"] == 0.0


# ----------------------------------------------------------- summarize_national
def test_national_summary_core_kpis():
    rows = add_derived_metrics(_two_state_rows())
    nat = summarize_national(rows, mover_min_total=0.0)
    assert nat["total"] == 700.0
    assert nat["fiscal_years"] == [2022, 2024]
    # national by_year: 2022 -> 200, 2024 -> 500; latest yoy = 1.5
    assert math.isclose(nat["latest_yoy"], 1.5)
    assert nat["risers"][0]["state"] == "AA"  # fastest grower on top
    assert 0 < nat["hhi"] <= 10000


def test_movers_threshold_excludes_small():
    rows = add_derived_metrics(_two_state_rows())
    nat = summarize_national(rows, mover_min_total=1e9)  # both far below -> excluded
    assert nat["risers"] == []


def test_real_cagr_below_nominal_under_inflation():
    rows = add_derived_metrics(build_geo_rows({
        2020: [_g("AA", "Alpha", 100.0, 1_000_000)],
        2024: [_g("AA", "Alpha", 110.0, 1_000_000)],
    }))
    cpi = {2020: 100.0, 2024: 120.0}  # 20% cumulative inflation
    nat = summarize_national(rows, mover_min_total=0.0, cpi=cpi)
    assert nat["national_cagr"] > 0          # +10% nominal over the window
    assert nat["real_cagr"] < 0              # real terms negative after deflation


# ------------------------------------------------------------- add_bls_framing
def test_bls_framing_intensity_and_per_worker():
    rows = add_derived_metrics(build_geo_rows({
        2024: [_g("AA", "Alpha", 200.0, 1_000_000)],
    }))
    bls = {"AA": {"employment": 1000, "wages": 1000, "avg_pay": 50000}}
    add_bls_framing(rows, bls, framing_year=2024)
    r = rows[0]
    assert r["contract_intensity"] == 0.2          # 200 / 1000 wages
    assert r["contract_per_worker"] == 0.2         # 200 / 1000 workers
    assert r["avg_annual_pay"] == 50000


def test_bls_framing_missing_state_is_zeroed():
    rows = add_derived_metrics(build_geo_rows({2024: [_g("ZZ", "Zeta", 5.0, 1_000)]}))
    add_bls_framing(rows, {}, framing_year=2024)
    assert rows[0]["contract_intensity"] == 0.0
    assert rows[0]["state_wages"] == 0


# --------------------------------------------------------------- build_insights
def test_build_insights_returns_expected_ids():
    rows = add_derived_metrics(build_geo_rows({
        2020: [_g("VA", "Virginia", 100.0, 8_000_000), _g("HI", "Hawaii", 5.0, 1_400_000)],
        2024: [_g("VA", "Virginia", 130.0, 8_000_000), _g("HI", "Hawaii", 12.0, 1_400_000)],
    }))
    add_bls_framing(rows, {"VA": {"employment": 4_000_000, "wages": 300, "avg_pay": 70000}}, 2024)
    nat = summarize_national(rows, mover_min_total=0.0, cpi={2020: 100.0, 2024: 121.0})
    insights = build_insights(rows, nat, framing_year=2024)
    ids = {i["id"] for i in insights}
    assert "real-decline" in ids
    assert "wage-intensity" in ids
    assert "pacific-pivot" in ids  # Hawaii is a riser
    assert all({"id", "kind", "title", "body"} <= set(i) for i in insights)
