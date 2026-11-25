"""Country indicators from the World Bank's open API (annual, no key).

The IMF's World Economic Outlook would add projections, but imf.org refuses scripted requests and the free mirror
stops at April 2025, so this module shows published history only.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from typing import Any

from edgewise.data.market import DataError
from edgewise.quant.data import get_json

URL = "https://api.worldbank.org/v2/country/{codes}/indicator/{ind}"
START = 1995
COUNTRIES = (("USA", "United States"), ("IDN", "Indonesia"), ("EMU", "Euro Area"), ("CHN", "China"), ("JPN", "Japan"),
             ("DEU", "Germany"), ("GBR", "United Kingdom"), ("FRA", "France"), ("IND", "India"), ("ITA", "Italy"),
             ("BRA", "Brazil"), ("CAN", "Canada"), ("KOR", "South Korea"), ("RUS", "Russia"), ("AUS", "Australia"),
             ("ESP", "Spain"), ("MEX", "Mexico"), ("TUR", "Turkey"), ("SAU", "Saudi Arabia"), ("CHE", "Switzerland"),
             ("ARG", "Argentina"), ("ZAF", "South Africa"), ("PRT", "Portugal"))
# key, label, World Bank code, unit
INDICATORS = (("growth", "Real GDP growth", "NY.GDP.MKTP.KD.ZG", "%"),
              ("inflation", "Inflation", "FP.CPI.TOTL.ZG", "%"),
              ("unemployment", "Unemployment", "SL.UEM.TOTL.ZS", "%"),
              ("debt", "Central government debt", "GC.DOD.TOTL.GD.ZS", "% of GDP"),
              ("budget", "Budget balance", "GC.NLD.TOTL.GD.ZS", "% of GDP"),
              ("current", "Current account", "BN.CAB.XOKA.GD.ZS", "% of GDP"),
              ("gdp", "Nominal GDP", "NY.GDP.MKTP.CD", "USD"),
              ("gdp_pc", "GDP per capita", "NY.GDP.PCAP.CD", "USD"))


def parse(payload: Any) -> tuple[str | None, dict[str, list[list[float]]]]:
    """(last-updated date, {iso3: [[year, value], ...] oldest first}) from one World Bank response."""
    if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
        raise DataError("The World Bank returned no data.")
    out: dict[str, list[list[float]]] = {}
    for r in payload[1]:
        if r.get("value") is not None:
            out.setdefault(r["countryiso3code"], []).append([int(r["date"]), float(r["value"])])
    return payload[0].get("lastupdated"), {c: sorted(v) for c, v in out.items()}


def fetch(today: date | None = None) -> dict[str, Any]:
    params = {"format": "json", "per_page": 2000, "date": f"{START}:{(today or date.today()).year}"}
    codes = ";".join(c for c, _ in COUNTRIES)

    def one(ind: tuple[str, str, str, str]) -> tuple[str, str | None, dict[str, list[list[float]]]]:
        updated, data = parse(get_json(URL.format(codes=codes, ind=ind[2]), params))
        return ind[0], updated, data

    with ThreadPoolExecutor(max_workers=4) as pool:
        got = list(pool.map(one, INDICATORS))
    return {"source": "World Bank", "updated": max((u for _, u, _ in got if u), default=None),
            "countries": [{"code": c, "name": n} for c, n in COUNTRIES],
            "indicators": [{"key": k, "label": lb, "unit": u} for k, lb, _, u in INDICATORS],
            "series": {c: {k: data.get(c, []) for k, _, data in got} for c, _ in COUNTRIES}}
