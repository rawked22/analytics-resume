"""Pure forward-looking transforms: forecast, benchmarks, recompete pipeline.

No network/file I/O (Law 3). The forecast is a deliberately simple OLS trend
extrapolation with a proper 95% prediction interval, so the uncertainty is shown
honestly rather than hidden behind a single line (only 5 annual points -> wide
bands, which is the point).
"""
from __future__ import annotations

from datetime import date

# Two-sided t critical value, 95%, df = n-2 = 3 (we have 5 fiscal years).
_T_95_DF3 = 3.182


def linear_forecast(by_year: dict[str, float], horizon: int, t_crit: float = _T_95_DF3) -> dict:
    """OLS trend forecast with 95% prediction intervals for `horizon` years."""
    years = sorted(int(y) for y in by_year)
    n = len(years)
    xs = list(range(n))
    ys = [by_year[str(y)] for y in years]
    xbar = sum(xs) / n
    ybar = sum(ys) / n
    sxx = sum((x - xbar) ** 2 for x in xs)
    sxy = sum((xs[i] - xbar) * (ys[i] - ybar) for i in range(n))
    slope = sxy / sxx if sxx else 0.0
    intercept = ybar - slope * xbar
    sse = sum((ys[i] - (intercept + slope * xs[i])) ** 2 for i in range(n))
    s = (sse / (n - 2)) ** 0.5 if n > 2 else 0.0

    out: list[dict] = []
    for h in range(1, horizon + 1):
        x0 = n - 1 + h
        pred = intercept + slope * x0
        se = s * (1 + 1 / n + ((x0 - xbar) ** 2 / sxx)) ** 0.5 if sxx else 0.0
        margin = t_crit * se
        out.append({
            "year": years[-1] + h,
            "forecast": pred,
            "lower": max(0.0, pred - margin),
            "upper": pred + margin,
        })
    return {
        "history": {str(y): by_year[str(y)] for y in years},
        "forecast": out,
        "n": n,
        "method": "OLS trend extrapolation, 95% prediction interval (n=5 annual points)",
    }


def build_benchmarks(internal: list[dict], external: list[dict]) -> list[dict]:
    """Combine internal (computed) + external (cited) CAGRs, sorted desc."""
    rows = [{**r, "kind": "internal"} for r in internal] + [
        {**r, "kind": "external"} for r in external
    ]
    rows.sort(key=lambda r: r["cagr"], reverse=True)
    return rows


def _parse_date(s: object) -> date | None:
    if not isinstance(s, str) or len(s) < 10:
        return None
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        return None


def build_recompete(
    awards: list[dict],
    as_of: str,
    window_months: int,
    entrenchment_by_code: dict[str, float] | None = None,
    limit: int = 15,
) -> list[dict]:
    """Largest contracts whose period of performance ends within the window.

    entrenchment_by_code maps NAICS code -> top-1 vendor share, so each
    opportunity carries how locked-in its market is (low = more winnable).
    """
    start = date.fromisoformat(as_of)
    end_limit = date(start.year + window_months // 12, start.month, start.day)
    entrenchment_by_code = entrenchment_by_code or {}

    seen: dict[str, dict] = {}
    for a in awards:
        end = _parse_date(a.get("End Date"))
        if not end or not (start <= end <= end_limit):
            continue
        award_id = a.get("Award ID") or a.get("internal_id")
        amount = a.get("Award Amount") or 0.0
        if award_id in seen and seen[award_id]["amount"] >= amount:
            continue
        code = str(a.get("naics_code") or "")
        seen[award_id] = {
            "award_id": award_id,
            "recipient": a.get("Recipient Name"),
            "amount": amount,
            "agency": a.get("Awarding Agency"),
            "naics": a.get("naics_description"),
            "end_date": end.isoformat(),
            "incumbent_entrenchment": entrenchment_by_code.get(code),
        }
    rows = sorted(seen.values(), key=lambda r: r["amount"], reverse=True)[:limit]
    return rows


def build_forward(
    sector_by_year: dict[str, float],
    awards: list[dict],
    internal_benchmarks: list[dict],
    external_benchmarks: list[dict],
    as_of: str,
    window_months: int,
    entrenchment_by_code: dict[str, float] | None = None,
) -> dict:
    recompete = build_recompete(awards, as_of, window_months, entrenchment_by_code)
    return {
        "forecast": linear_forecast(sector_by_year, horizon=2),
        "benchmarks": build_benchmarks(internal_benchmarks, external_benchmarks),
        "recompete": recompete,
        "recompete_total": sum(r["amount"] for r in recompete),
        "as_of": as_of,
        "window_months": window_months,
    }
