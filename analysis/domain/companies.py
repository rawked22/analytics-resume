"""Pure company-profile transforms: what do winning federal IT contractors have
in common? No network/file I/O (Law 3).

Turns top IT recipients + their profiles into per-company rows and an aggregate
"winner archetype" summary. Breadth = how many of the IT markets a company shows
up among the top vendors of.
"""
from __future__ import annotations

from collections import Counter

DC_METRO = {"VA", "MD", "DC"}

# business_type codes worth surfacing (the rest are boilerplate). code -> label.
NOTABLE_FLAGS = {
    "small_business": "Small business",
    "woman_owned_business": "Woman-owned",
    "women_owned_small_business": "WOSB",
    "veteran_owned_business": "Veteran-owned",
    "service_disabled_veteran_owned_business": "SDVOSB",
    "minority_owned_business": "Minority-owned",
    "historically_underutilized_business_firm": "HUBZone",
    "foreign_owned": "Foreign-owned",
    "foreign_owned_and_us_located_business": "Foreign-owned",
    "nonprofit_organization": "Nonprofit",
}


def _size(business_types: list[str]) -> str:
    return "small" if "small_business" in business_types else "large"


def _flags(business_types: list[str]) -> list[str]:
    labels: list[str] = []
    for code in business_types:
        label = NOTABLE_FLAGS.get(code)
        if label and label not in labels:
            labels.append(label)
    return labels


def _is_foreign(business_types: list[str]) -> bool:
    return any("foreign_owned" in t for t in business_types)


def _norm(name: str | None) -> str:
    return (name or "").strip().upper()


def build_company_profiles(
    winners: list[dict],
    profiles_by_id: dict[str, dict],
    recipients_by_key: dict[str, list[dict]],
) -> list[dict]:
    """One row per top IT winner with HQ, size, ownership, and market breadth.

    winners: [{name, recipient_id, amount}]  (top IT-sector recipients, desc)
    profiles_by_id: {recipient_id: profile from adapter}
    recipients_by_key: {market_key: [recipient rows with recipient_id]}
    """
    # how many markets each recipient_id appears among the top vendors of
    breadth: Counter[str] = Counter()
    for recs in recipients_by_key.values():
        for r in recs:
            rid = r.get("recipient_id")
            if rid:
                breadth[rid] += 1

    out: list[dict] = []
    for w in winners:
        rid = w["recipient_id"]
        p = profiles_by_id.get(rid, {})
        types = p.get("business_types", [])
        parent = p.get("parent_name")
        out.append({
            "name": w["name"],
            "it_amount": w["amount"],
            "hq_state": p.get("hq_state"),
            "hq_city": p.get("hq_city"),
            "parent": parent,
            "consolidated": bool(parent) and _norm(parent) != _norm(w["name"]),
            "size": _size(types),
            "foreign_owned": _is_foreign(types),
            "flags": _flags(types),
            "market_breadth": breadth.get(rid, 0),
        })
    return out


def summarize_commonalities(profiles: list[dict], total_markets: int) -> dict:
    """Aggregate 'what winners have in common' + a one-line archetype."""
    n = len(profiles)
    if n == 0:
        return {}
    va = sum(1 for p in profiles if p["hq_state"] == "VA")
    dc_metro = sum(1 for p in profiles if p["hq_state"] in DC_METRO)
    large = sum(1 for p in profiles if p["size"] == "large")
    foreign = sum(1 for p in profiles if p["foreign_owned"])
    consolidated = sum(1 for p in profiles if p["consolidated"])
    breadths = [p["market_breadth"] for p in profiles]
    avg_breadth = sum(breadths) / n

    state_dist = Counter(p["hq_state"] for p in profiles if p["hq_state"])
    flag_dist = Counter(f for p in profiles for f in p["flags"])

    archetype = (
        f"a large business headquartered in the DC metro (most in Northern Virginia), "
        f"usually a subsidiary of a larger corporate parent, and - despite the giants - "
        f"specialized: active in just {avg_breadth:.0f} of the {total_markets} IT markets"
    )

    return {
        "n": n,
        "va_share": va / n,
        "dc_metro_share": dc_metro / n,
        "large_share": large / n,
        "foreign_owned": foreign,
        "consolidated_share": consolidated / n,
        "avg_breadth": avg_breadth,
        "total_markets": total_markets,
        "hq_state_dist": dict(state_dist.most_common()),
        "flag_dist": dict(flag_dist.most_common()),
        "archetype": archetype,
    }


def build_companies(
    winners: list[dict],
    profiles_by_id: dict[str, dict],
    recipients_by_key: dict[str, list[dict]],
    total_markets: int,
) -> dict:
    profiles = build_company_profiles(winners, profiles_by_id, recipients_by_key)
    return {
        "profiles": profiles,
        "commonalities": summarize_commonalities(profiles, total_markets),
    }
