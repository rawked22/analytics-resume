"""Shared constants for the analysis layer."""
from __future__ import annotations

# Multi-year scope for v1 (creative direction: FY2020-FY2024).
FISCAL_YEARS = [2020, 2021, 2022, 2023, 2024]

# Year used to frame contract magnitude against the economy (latest with both
# USAspending and BLS QCEW annual data).
FRAMING_YEAR = 2024

# Reserved for a future Riomare-sector view (definition pending from user).
CONSTRUCTION_NAICS = ["236220", "237310", "238210"]
IT_CONSULTING_NAICS = ["541512", "541511", "541330", "541611"]
RIOMARE_NAICS = CONSTRUCTION_NAICS + IT_CONSULTING_NAICS

# Federal IT sector deep dive. Each market unions current + legacy NAICS codes
# because agencies migrate slowly across NAICS vintages (e.g. Software Publishers
# 511210 -> 513210 in 2022; the old code still carries most dollars). Verified
# empirically against FY2020 vs FY2024 totals.
IT_SECTOR = [
    {"key": "541511", "name": "Custom Computer Programming",
     "category": "Core IT & Systems Design", "codes": ["541511"]},
    {"key": "541512", "name": "Computer Systems Design",
     "category": "Core IT & Systems Design", "codes": ["541512"]},
    {"key": "541513", "name": "Computer Facilities Management",
     "category": "Core IT & Systems Design", "codes": ["541513"]},
    {"key": "541519", "name": "Other Computer Related",
     "category": "Core IT & Systems Design", "codes": ["541519"]},
    {"key": "513210", "name": "Software Publishers",
     "category": "Information, Publishing & Data", "codes": ["513210", "511210"]},
    {"key": "518210", "name": "Data Processing & Hosting",
     "category": "Information, Publishing & Data", "codes": ["518210"]},
    {"key": "517111", "name": "Wired Telecom Carriers",
     "category": "Telecom & Infrastructure", "codes": ["517111", "517311"]},
    {"key": "517112", "name": "Wireless Telecom Carriers",
     "category": "Telecom & Infrastructure", "codes": ["517112", "517312"]},
    {"key": "517919", "name": "Other Telecommunications",
     "category": "Telecom & Infrastructure", "codes": ["517919", "517810"]},
    {"key": "334111", "name": "Electronic Computer Manufacturing",
     "category": "Telecom & Infrastructure", "codes": ["334111"]},
    {"key": "423430", "name": "IT Equipment & Software Wholesalers",
     "category": "Telecom & Infrastructure", "codes": ["423430"]},
]

# Socioeconomic lenses for the IT sector.
# Ownership = recipient business status (categories OVERLAP; a firm can be several).
OWNERSHIP_CATEGORIES = [
    {"key": "small_business", "label": "Small business", "type_name": "small_business"},
    {"key": "minority_owned", "label": "Minority-owned", "type_name": "minority_owned_business"},
    {"key": "veteran_owned", "label": "Veteran-owned", "type_name": "veteran_owned_business"},
    {"key": "sdvosb", "label": "Service-disabled veteran-owned",
     "type_name": "service_disabled_veteran_owned_business"},
    {"key": "woman_owned", "label": "Woman-owned", "type_name": "woman_owned_business"},
]
# Set-aside = how the contract was competed (vehicles are MUTUALLY EXCLUSIVE).
SET_ASIDE_GROUPS = [
    {"key": "small_business", "label": "Small Business set-aside", "codes": ["SBA", "SBP"]},
    {"key": "8a", "label": "8(a) program", "codes": ["8A", "8AN"]},
    {"key": "sdvosb", "label": "SDVOSB set-aside", "codes": ["SDVOSBC", "SDVOSBS"]},
    {"key": "wosb", "label": "WOSB set-aside", "codes": ["WOSB", "WOSBSS", "EDWOSB", "EDWOSBSS"]},
    {"key": "hubzone", "label": "HUBZone set-aside", "codes": ["HZC", "HZS"]},
]

# External growth benchmarks for the forecast (cited; rough, for context only).
# NOTE: 2020 is a COVID-depressed base, which flatters multi-year growth rates.
EXTERNAL_BENCHMARKS = [
    {"key": "us_gdp", "label": "U.S. nominal GDP", "cagr": 0.079,
     "source": "BEA nominal GDP, FY2020-2024 (2020 COVID-depressed base)"},
    {"key": "commercial_it", "label": "Commercial IT services (global)", "cagr": 0.080,
     "source": "Gartner IT-services spend, approx. 2020-2024"},
]

# As-of date for the forward look (recompete window is measured from here).
AS_OF_DATE = "2026-06-15"
RECOMPETE_WINDOW_MONTHS = 24

SOURCE = "USAspending.gov API (contract award types A/B/C/D, place of performance)"
BLS_SOURCE = "BLS QCEW (statewide all-industry annual totals)"

# CPI-U, US city average, all items, annual average index (BLS series CUUR0000SA0).
# Used to express contract dollars in real (inflation-adjusted) terms.
CPI_U = {2020: 258.811, 2021: 270.970, 2022: 292.655, 2023: 304.702, 2024: 313.689}

# 2-digit state FIPS -> USPS (QCEW area_fips is "<FIPS>000").
FIPS_TO_USPS = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO",
    "09": "CT", "10": "DE", "11": "DC", "12": "FL", "13": "GA", "15": "HI",
    "16": "ID", "17": "IL", "18": "IN", "19": "IA", "20": "KS", "21": "KY",
    "22": "LA", "23": "ME", "24": "MD", "25": "MA", "26": "MI", "27": "MN",
    "28": "MS", "29": "MO", "30": "MT", "31": "NE", "32": "NV", "33": "NH",
    "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND", "39": "OH",
    "40": "OK", "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD",
    "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA",
    "54": "WV", "55": "WI", "56": "WY", "72": "PR", "78": "VI",
}
