"""Country indicators from the World Bank's open API (annual, no key).

The IMF's World Economic Outlook would add projections, but imf.org refuses scripted requests and the free mirror
stops at April 2025, so this module shows published history only.
"""

from __future__ import annotations

import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

from edgewise.data.market import DataError
from edgewise.quant.data import get_json

URL = "https://api.worldbank.org/v2/country/{codes}/indicator/{ind}"
START = 1995
COUNTRIES = (("USA", "United States"), ("IDN", "Indonesia"), ("EMU", "Euro Area"), ("CHN", "China"), ("JPN", "Japan"),
             ("DEU", "Germany"), ("GBR", "United Kingdom"), ("FRA", "France"), ("IND", "India"), ("ITA", "Italy"),
             ("BRA", "Brazil"), ("CAN", "Canada"), ("KOR", "South Korea"), ("RUS", "Russia"), ("AUS", "Australia"),
             ("ESP", "Spain"), ("MEX", "Mexico"), ("TUR", "Turkey"), ("SAU", "Saudi Arabia"), ("CHE", "Switzerland"),
             ("ARG", "Argentina"), ("ZAF", "South Africa"), ("PRT", "Portugal"),
             # added 2026-12-03: Southeast Asia, Europe, Middle East, Latin America, South Asia, Africa
             ("SGP", "Singapore"), ("MYS", "Malaysia"), ("THA", "Thailand"), ("VNM", "Vietnam"), ("PHL", "Philippines"),
             ("HKG", "Hong Kong"), ("NZL", "New Zealand"), ("NLD", "Netherlands"), ("SWE", "Sweden"), ("NOR", "Norway"),
             ("DNK", "Denmark"), ("POL", "Poland"), ("IRL", "Ireland"), ("AUT", "Austria"), ("BEL", "Belgium"),
             ("FIN", "Finland"), ("GRC", "Greece"), ("CZE", "Czechia"), ("ROU", "Romania"), ("HUN", "Hungary"),
             ("UKR", "Ukraine"), ("ISR", "Israel"), ("ARE", "United Arab Emirates"), ("QAT", "Qatar"), ("KWT", "Kuwait"),
             ("KAZ", "Kazakhstan"), ("EGY", "Egypt"), ("NGA", "Nigeria"), ("KEN", "Kenya"), ("ETH", "Ethiopia"),
             ("MAR", "Morocco"), ("DZA", "Algeria"), ("CHL", "Chile"), ("COL", "Colombia"), ("PER", "Peru"),
             ("ECU", "Ecuador"), ("VEN", "Venezuela"), ("PAK", "Pakistan"), ("BGD", "Bangladesh"),
             # added 2026-12-05: every other economy the World map's 1:110m outline draws, by World Bank region.
             # Kosovo is XKX, the World Bank's code (it has no ISO one).
             # East Asia & Pacific
             ("BRN", "Brunei"), ("KHM", "Cambodia"), ("FJI", "Fiji"), ("LAO", "Laos"), ("MNG", "Mongolia"),
             ("MMR", "Myanmar"), ("NCL", "New Caledonia"), ("PRK", "North Korea"), ("PNG", "Papua New Guinea"),
             ("SLB", "Solomon Islands"), ("TLS", "Timor-Leste"), ("VUT", "Vanuatu"),
             # Europe & Central Asia
             ("ALB", "Albania"), ("ARM", "Armenia"), ("AZE", "Azerbaijan"), ("BLR", "Belarus"),
             ("BIH", "Bosnia and Herzegovina"), ("BGR", "Bulgaria"), ("HRV", "Croatia"), ("CYP", "Cyprus"),
             ("EST", "Estonia"), ("GEO", "Georgia"), ("GRL", "Greenland"), ("ISL", "Iceland"), ("XKX", "Kosovo"),
             ("KGZ", "Kyrgyzstan"), ("LVA", "Latvia"), ("LTU", "Lithuania"), ("LUX", "Luxembourg"),
             ("MDA", "Moldova"), ("MNE", "Montenegro"), ("MKD", "North Macedonia"), ("SRB", "Serbia"),
             ("SVK", "Slovakia"), ("SVN", "Slovenia"), ("TJK", "Tajikistan"), ("TKM", "Turkmenistan"),
             ("UZB", "Uzbekistan"),
             # Latin America & Caribbean
             ("BHS", "Bahamas"), ("BLZ", "Belize"), ("BOL", "Bolivia"), ("CRI", "Costa Rica"), ("CUB", "Cuba"),
             ("DOM", "Dominican Republic"), ("SLV", "El Salvador"), ("GTM", "Guatemala"), ("GUY", "Guyana"),
             ("HTI", "Haiti"), ("HND", "Honduras"), ("JAM", "Jamaica"), ("NIC", "Nicaragua"), ("PAN", "Panama"),
             ("PRY", "Paraguay"), ("PRI", "Puerto Rico"), ("SUR", "Suriname"), ("TTO", "Trinidad and Tobago"),
             ("URY", "Uruguay"),
             # Middle East, North Africa, Afghanistan & Pakistan
             ("AFG", "Afghanistan"), ("DJI", "Djibouti"), ("IRN", "Iran"), ("IRQ", "Iraq"), ("JOR", "Jordan"),
             ("LBN", "Lebanon"), ("LBY", "Libya"), ("OMN", "Oman"), ("SYR", "Syria"), ("TUN", "Tunisia"),
             ("PSE", "West Bank and Gaza"), ("YEM", "Yemen"),
             # South Asia
             ("BTN", "Bhutan"), ("NPL", "Nepal"), ("LKA", "Sri Lanka"),
             # Sub-Saharan Africa
             ("AGO", "Angola"), ("BEN", "Benin"), ("BWA", "Botswana"), ("BFA", "Burkina Faso"), ("BDI", "Burundi"),
             ("CMR", "Cameroon"), ("CAF", "Central African Republic"), ("TCD", "Chad"), ("COG", "Congo"),
             ("CIV", "Côte d'Ivoire"), ("COD", "DR Congo"), ("GNQ", "Equatorial Guinea"), ("ERI", "Eritrea"),
             ("SWZ", "Eswatini"), ("GAB", "Gabon"), ("GMB", "Gambia"), ("GHA", "Ghana"), ("GIN", "Guinea"),
             ("GNB", "Guinea-Bissau"), ("LSO", "Lesotho"), ("LBR", "Liberia"), ("MDG", "Madagascar"),
             ("MWI", "Malawi"), ("MLI", "Mali"), ("MRT", "Mauritania"), ("MOZ", "Mozambique"), ("NAM", "Namibia"),
             ("NER", "Niger"), ("RWA", "Rwanda"), ("SEN", "Senegal"), ("SLE", "Sierra Leone"), ("SOM", "Somalia"),
             ("SSD", "South Sudan"), ("SDN", "Sudan"), ("TZA", "Tanzania"), ("TGO", "Togo"), ("UGA", "Uganda"),
             ("ZMB", "Zambia"), ("ZWE", "Zimbabwe"))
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


ATTEMPTS = 3
# The World Bank's origin can take 20-60 s on a query shape it has not answered before (it then keeps the answer, so the
# next call takes 0.1 s). Giving up after 15 s never lets it finish; waiting does.
ATTEMPT_TIMEOUT = 45.0
CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "quant" / "countries.json"  # git-ignored


def _get(params: dict[str, Any], url: str) -> Any:
    err: Exception | None = None
    for _ in range(ATTEMPTS):
        try:
            return get_json(url, params, timeout=ATTEMPT_TIMEOUT)
        except Exception as e:  # noqa: BLE001  a timeout, a reset or bad JSON all deserve the same retry
            err = e
    raise DataError(f"The World Bank did not answer after {ATTEMPTS} tries ({type(err).__name__}).") from err


def _save(out: dict[str, Any]) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE.with_name(f".{uuid.uuid4().hex}.tmp")  # readers never see a half-written file
    tmp.write_text(json.dumps(out, allow_nan=False), encoding="utf-8")
    tmp.replace(CACHE)


def _saved() -> dict[str, Any] | None:
    try:
        return {**json.loads(CACHE.read_text(encoding="utf-8")), "live": False}
    except (OSError, ValueError):
        return None


def fetch(today: date | None = None) -> dict[str, Any]:
    year = (today or date.today()).year
    # one row per country and year: the page must hold them all, or the tail countries silently lose their data
    params = {"format": "json", "per_page": len(COUNTRIES) * (year - START + 1), "date": f"{START}:{year}"}
    codes = ";".join(c for c, _ in COUNTRIES)

    def one(ind: tuple[str, str, str, str]) -> tuple[str, str | None, dict[str, list[list[float]]]]:
        updated, data = parse(_get(params, URL.format(codes=codes, ind=ind[2])))
        return ind[0], updated, data

    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            got = list(pool.map(one, INDICATORS))
    except DataError:
        saved = _saved()  # annual figures: the copy from the last good read beats an empty screen
        if saved is None:
            raise
        return saved
    out = {"source": "World Bank", "live": True, "updated": max((u for _, u, _ in got if u), default=None),
           "countries": [{"code": c, "name": n} for c, n in COUNTRIES],
           "indicators": [{"key": k, "label": lb, "unit": u} for k, lb, _, u in INDICATORS],
           "series": {c: {k: data.get(c, []) for k, _, data in got} for c, _ in COUNTRIES}}
    _save(out)
    return out
