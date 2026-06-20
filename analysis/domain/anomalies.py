"""Pure anomaly detection. No network, no file I/O (Law 3).

Two lenses for the Anomaly Radar:
  - Market capture: federal industries (NAICS) where one vendor owns an
    outsized share -> de-facto monopolies.
  - Dependence outliers: states whose economy is statistically unusually
    dependent on federal contracts (z-score of contracts / state wages).

Honesty (Law 5): concentration is measured from the TOP-N recipients we pull,
so top-1 / top-3 share are exact, but any HHI would be a lower bound -> we report
shares, not HHI, and never imply wrongdoing, only market structure.
"""
from __future__ import annotations


def capture_label(top1_share: float) -> str:
    if top1_share >= 0.50:
        return "monopolized"
    if top1_share >= 0.25:
        return "dominated"
    if top1_share >= 0.10:
        return "concentrated"
    return "competitive"


def build_market_capture(
    naics: list[dict], recipients_by_naics: dict[str, list[dict]]
) -> list[dict]:
    """One row per NAICS, sorted by top-1 vendor share (most captured first).

    naics: [{code, name, amount}]
    recipients_by_naics: {code: [{name, amount, uei}, ...]}  (top-N, desc)
    """
    out: list[dict] = []
    for cat in naics:
        code = cat["code"]
        total = cat.get("amount") or 0.0
        recs = recipients_by_naics.get(code, [])
        if total <= 0 or not recs:
            continue
        top1 = recs[0]
        top1_share = (top1.get("amount") or 0.0) / total
        top3_share = sum((r.get("amount") or 0.0) for r in recs[:3]) / total
        out.append({
            "code": code,
            "name": cat["name"],
            "total": total,
            "top1_vendor": top1["name"],
            "top1_share": top1_share,
            "top3_share": top3_share,
            "capture": capture_label(top1_share),
            "vendors": [
                {"name": r["name"], "share": (r.get("amount") or 0.0) / total}
                for r in recs[:5]
            ],
        })
    out.sort(key=lambda r: r["top1_share"], reverse=True)
    return out


def _mean_std(values: list[float]) -> tuple[float, float]:
    n = len(values)
    if n == 0:
        return 0.0, 0.0
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / n
    return mean, var ** 0.5


def dependence_outliers(rows: list[dict], z_threshold: float = 1.5) -> list[dict]:
    """States whose contract_intensity is a high outlier vs. the national norm.

    Returns {state, name, contract_intensity, z} for states above the threshold,
    sorted by z descending.
    """
    framed = [r for r in rows if r.get("contract_intensity", 0) > 0]
    vals = [r["contract_intensity"] for r in framed]
    mean, std = _mean_std(vals)
    if std == 0:
        return []
    flagged = []
    for r in framed:
        z = (r["contract_intensity"] - mean) / std
        if z >= z_threshold:
            flagged.append({
                "state": r["state"], "name": r["name"],
                "contract_intensity": r["contract_intensity"], "z": z,
            })
    flagged.sort(key=lambda r: r["z"], reverse=True)
    return flagged


def build_anomalies(
    naics: list[dict], recipients_by_naics: dict[str, list[dict]], geo_rows: list[dict]
) -> dict:
    """Compose the Anomaly Radar payload."""
    return {
        "captured_markets": build_market_capture(naics, recipients_by_naics),
        "dependence_outliers": dependence_outliers(geo_rows),
    }
