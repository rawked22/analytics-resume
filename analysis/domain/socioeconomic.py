"""Pure transforms for the IT set-aside / ownership lens. No network/file I/O.

Two views over the same baseline (IT-sector $ in the framing year):
  - ownership: $ to small / minority / veteran / SDVOSB / woman-owned firms.
    These categories OVERLAP (a firm can be several), so shares do not sum to 100.
  - set_asides: $ competed through each set-aside vehicle. These are MUTUALLY
    EXCLUSIVE, so they sum to the total set-aside $ (rest is full & open).
"""
from __future__ import annotations


def _row(cfg: dict, amount: float, baseline: float) -> dict:
    return {
        "key": cfg["key"],
        "label": cfg["label"],
        "amount": amount,
        "share": (amount / baseline) if baseline > 0 else 0.0,
    }


def build_socioeconomic(
    baseline: float,
    ownership_amounts: dict[str, float],
    set_aside_amounts: dict[str, float],
    ownership_cfg: list[dict],
    set_aside_cfg: list[dict],
) -> dict:
    ownership = sorted(
        (_row(c, ownership_amounts.get(c["key"], 0.0), baseline) for c in ownership_cfg),
        key=lambda r: r["amount"], reverse=True,
    )
    set_asides = sorted(
        (_row(c, set_aside_amounts.get(c["key"], 0.0), baseline) for c in set_aside_cfg),
        key=lambda r: r["amount"], reverse=True,
    )
    total_set_aside = sum(r["amount"] for r in set_asides)
    set_aside_share = (total_set_aside / baseline) if baseline > 0 else 0.0

    # Headline gap: small-business ownership share vs small-business set-aside share.
    sb_own = next((r["share"] for r in ownership if r["key"] == "small_business"), 0.0)
    sb_setaside = next((r["share"] for r in set_asides if r["key"] == "small_business"), 0.0)

    return {
        "baseline": baseline,
        "ownership": ownership,
        "set_asides": set_asides,
        "total_set_aside": total_set_aside,
        "set_aside_share": set_aside_share,
        "full_and_open_share": max(0.0, 1.0 - set_aside_share),
        "small_business_ownership_share": sb_own,
        "small_business_setaside_share": sb_setaside,
    }
