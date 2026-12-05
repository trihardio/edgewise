"""Scout round 8: plain GET probes (python requests, honest default-ish User-Agent, no spoofing, no retry) of candidate sources.
Prints status, bytes, content-type and the first 80 chars of text. A 403/captcha is reported and left alone.
"""
from __future__ import annotations

import sys

import requests

UA = "Mozilla/5.0 (compatible; edgewise-research/0.1)"  # plain client identifier, not a browser disguise
URLS = sys.argv[1:] or [
    "https://e-ipo.co.id/",
    "https://www.idx.co.id/en/listed-companies/company-profiles/",
    "https://www.idx.co.id/primary/ListedCompany/GetCompanyProfiles?start=0&length=5",
    "https://www.idx.co.id/primary/StockData/GetSecuritiesStock?start=0&length=5&code=&sector=&board=&language=en",
    "https://en.wikipedia.org/wiki/LQ45",
    "https://id.wikipedia.org/wiki/Indeks_LQ45",
    "https://en.wikipedia.org/wiki/IDX_Composite",
    "https://www.ksei.co.id/",
    "https://www.msci.com/indexes/index/705300",
]


def main() -> None:
    for u in URLS:
        try:
            r = requests.get(u, headers={"User-Agent": UA}, timeout=20)
            print(r.status_code, len(r.content), r.headers.get("content-type", "")[:30], "|", u[:80], "|",
                  r.text[:80].replace("\n", " "))
        except Exception as e:  # noqa: BLE001
            print("ERR", u[:80], repr(e)[:80])


if __name__ == "__main__":
    main()
