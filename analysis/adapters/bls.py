"""BLS QCEW adapter (network I/O). Public, no auth.

Pulls one annual 'all industries' (industry 10) file and extracts statewide
total wages + employment per state, to frame contract magnitude against each
state's economy.
"""
from __future__ import annotations

import csv
import io

try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:  # pragma: no cover
    pass

import requests

from analysis.config import FIPS_TO_USPS

QCEW = "https://data.bls.gov/cew/data/api/{year}/a/industry/10.csv"


def state_economy(year: int) -> dict[str, dict]:
    """Return {USPS: {employment, wages, avg_pay}} for statewide all-industry totals.

    Filters the QCEW industry-10 annual file to statewide rows (agglvl_code 50)
    across all ownerships (own_code 0).
    """
    url = QCEW.format(year=year)
    r = requests.get(url, timeout=180, headers={"User-Agent": "fed-spend-lens"})
    r.raise_for_status()
    rows = csv.DictReader(io.StringIO(r.text))

    out: dict[str, dict] = {}
    for row in rows:
        if row.get("agglvl_code") != "50" or row.get("own_code") != "0":
            continue
        fips = row["area_fips"][:2]
        usps = FIPS_TO_USPS.get(fips)
        if not usps:
            continue
        out[usps] = {
            "employment": int(row["annual_avg_emplvl"] or 0),
            "wages": int(row["total_annual_wages"] or 0),
            "avg_pay": int(row["avg_annual_pay"] or 0),
        }
    return out
