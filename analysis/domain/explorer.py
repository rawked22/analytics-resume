"""Pure shaping for the contract explorer (drill-down to underlying awards).

Dedupes the raw award rows, maps to a compact schema the UI can search/filter,
and keeps the largest N. No network/file I/O.
"""
from __future__ import annotations


def clean_awards(raw: list[dict], limit: int = 200) -> list[dict]:
    """Dedupe by award id (keep largest), map fields, sort by amount desc, cap."""
    seen: dict[str, dict] = {}
    for a in raw:
        award_id = a.get("Award ID") or str(a.get("generated_internal_id") or "")
        if not award_id:
            continue
        amount = a.get("Award Amount") or 0.0
        if award_id in seen and seen[award_id]["amount"] >= amount:
            continue
        seen[award_id] = {
            "award_id": award_id,
            "recipient": a.get("Recipient Name"),
            "amount": amount,
            "agency": a.get("Awarding Agency"),
            "sub_agency": a.get("Awarding Sub Agency"),
            "naics_code": str(a.get("naics_code") or ""),
            "naics": a.get("naics_description"),
            "state": a.get("Place of Performance State Code"),
            "start": (a.get("Start Date") or "")[:10],
            "end": (a.get("End Date") or "")[:10],
            "description": (a.get("Description") or "").strip(),
        }
    return sorted(seen.values(), key=lambda r: r["amount"], reverse=True)[:limit]
