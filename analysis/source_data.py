"""
source_data.py - USAspending data-sourcing spike.

Pulls a small, representative slice of federal CONTRACT data from the public,
read-only USAspending API (no auth required) to inform initial design.

Scope for the spike:
- Fiscal year FY2024 (2023-10-01 .. 2024-09-30)
- Contract award types only (A, B, C, D)
- A "Riomare-relevant" NAICS subset (construction + IT consulting) alongside
  the all-contracts picture, so we can compare sector vs. total.

Outputs raw JSON + tidy CSVs under data/raw and data/processed.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

# Use the OS trust store so corporate TLS-intercepting proxies (whose root CA
# is not in certifi's bundle) don't break HTTPS. No-op on machines without one.
try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:  # pragma: no cover - optional dependency
    pass

import requests

API = "https://api.usaspending.gov/api/v2"
BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
PROC = BASE / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROC.mkdir(parents=True, exist_ok=True)

FY24 = [{"start_date": "2023-10-01", "end_date": "2024-09-30"}]
CONTRACTS = ["A", "B", "C", "D"]  # FPDS contract award types

# Riomare-relevant NAICS: construction (23x) + IT/engineering consulting (541x)
CONSTRUCTION_NAICS = ["236220", "237310", "238210"]  # bldg, highway/bridge, electrical
IT_CONSULTING_NAICS = ["541512", "541511", "541330", "541611"]  # sys design, programming, eng, mgmt consulting
RIOMARE_NAICS = CONSTRUCTION_NAICS + IT_CONSULTING_NAICS


def post(path: str, payload: dict, retries: int = 3) -> dict:
    url = f"{API}{path}"
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(url, json=payload, timeout=60)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001 - spike: surface and retry
            print(f"  [warn] {path} attempt {attempt}/{retries}: {exc}")
            if attempt == retries:
                raise
            time.sleep(2 * attempt)
    return {}


def save_raw(name: str, data: dict) -> None:
    (RAW / f"{name}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"  saved data/raw/{name}.json")


def geography(name: str, filters: dict) -> dict:
    payload = {"scope": "place_of_performance", "geo_layer": "state", "filters": filters}
    data = post("/search/spending_by_geography/", payload)
    save_raw(name, data)
    return data


def category(cat: str, name: str, filters: dict, limit: int = 20) -> dict:
    payload = {"filters": filters, "limit": limit}
    data = post(f"/search/spending_by_category/{cat}/", payload)
    save_raw(name, data)
    return data


def awards_sample(name: str, filters: dict, limit: int = 50) -> dict:
    fields = [
        "Award ID", "Recipient Name", "Award Amount", "Awarding Agency",
        "Awarding Sub Agency", "Start Date", "End Date",
        "Place of Performance State Code", "naics_code", "naics_description",
        "Description",
    ]
    payload = {
        "filters": filters,
        "fields": fields,
        "page": 1,
        "limit": limit,
        "sort": "Award Amount",
        "order": "desc",
    }
    data = post("/search/spending_by_award/", payload)
    save_raw(name, data)
    return data


def main() -> None:
    base_filters = {"time_period": FY24, "award_type_codes": CONTRACTS}
    riomare_filters = {**base_filters, "naics_codes": RIOMARE_NAICS}

    print("[1/6] Geography - all contracts by state ...")
    geography("geo_all_contracts", base_filters)

    print("[2/6] Geography - Riomare NAICS by state ...")
    geography("geo_riomare", riomare_filters)

    print("[3/6] Top NAICS overall ...")
    category("naics", "top_naics", base_filters, limit=25)

    print("[4/6] Top awarding agencies ...")
    category("awarding_agency", "top_agencies", base_filters, limit=20)

    print("[5/6] Top recipients (Riomare NAICS) ...")
    category("recipient", "top_recipients_riomare", riomare_filters, limit=25)

    print("[6/6] Largest awards - construction + IT samples ...")
    awards_sample("awards_construction",
                  {**base_filters, "naics_codes": CONSTRUCTION_NAICS}, limit=50)
    awards_sample("awards_it",
                  {**base_filters, "naics_codes": IT_CONSULTING_NAICS}, limit=50)

    print("\nDone. Raw JSON in data/raw/.")


if __name__ == "__main__":
    main()
