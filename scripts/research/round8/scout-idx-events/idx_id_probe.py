"""Scout round 8: verify the www.idx.id endpoints documented in vault/80-Data-Sources/IDX Stock Analysis Sources.md reach back far enough
for event research (dividend calendar, LQ45 evaluations, per-day stock lists, issued-share history).

Access rule copied from that note: www.idx.id (NOT www.idx.co.id, which returns 403 to scripts), plain GET, client named "Edgewise", no login,
no forged headers, one request a second. Only dates 2018-01-01 or later are requested. Raw replies go to the scratchpad, not the repo.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import requests

BASE = "https://www.idx.id"
UA = {"User-Agent": "Edgewise"}
SCR = Path("/private/tmp/claude-501/s/262340811227/scratchpad/idxid")
SCR.mkdir(parents=True, exist_ok=True)


def get(path: str, tag: str):
    time.sleep(1.1)
    r = requests.get(BASE + path, headers=UA, timeout=60)
    ok = r.status_code == 200 and "json" in r.headers.get("content-type", "")
    (SCR / f"{tag}.raw").write_bytes(r.content)
    print(f"[{tag}] HTTP {r.status_code} {len(r.content)} B {r.headers.get('content-type','')[:25]}")
    return r.json() if ok else None


def keys(o, n=12):
    if isinstance(o, dict):
        return list(o.keys())[:n]
    if isinstance(o, list) and o:
        return keys(o[0], n)
    return None


def main() -> None:
    for ym in ("20250501", "20220501", "20190501"):
        j = get(f"/primary/Home/GetCalendar?start=0&length=9999&range=m&date={ym}&code=&lang=id&search=", f"cal_{ym}")
        if j is None:
            continue
        rows = j.get("data") or j.get("Data") or j.get("Results") or j
        print("  keys", list(j.keys())[:8] if isinstance(j, dict) else type(j), "| n rows", len(rows) if hasattr(rows, "__len__") else "?")
        if isinstance(rows, list) and rows:
            print("  row keys", keys(rows))
            kinds = {}
            for x in rows:
                k = str(x.get("Title") or x.get("title") or x.get("Jenis") or x.get("Type") or x.get("Description") or "")[:28]
                kinds[k] = kinds.get(k, 0) + 1
            print("  top kinds", sorted(kinds.items(), key=lambda t: -t[1])[:6])
            print("  sample", json.dumps(rows[0], ensure_ascii=False)[:260])
    for yr in (2019, 2022):
        j = get(f"/secondary/get/StockData/GetStockUploader?typeIndex=LQ45&year={yr}&table=stockIndex&locale=id", f"lq45_{yr}")
        if j is not None:
            rows = j.get("data") or j.get("Data") or j.get("Results") or j
            print("  type", type(rows).__name__, "n", len(rows) if hasattr(rows, "__len__") else "?", "keys", keys(rows) if rows else None)
            if isinstance(rows, list) and rows:
                print("  sample", json.dumps(rows[0], ensure_ascii=False)[:300])
    j = get("/primary/TradingSummary/GetStockSummary?length=9999&start=0&date=20190614", "stocksummary_20190614")
    if j is not None:
        rows = j.get("data") or j.get("Data") or j
        print("  n rows", len(rows), "keys", keys(rows, 8))
    j = get("/primary/ListingActivity/GetIssuedHistory?caType=&dateFrom=20180101&dateTo=20261205&start=0&length=9999&language=id-id", "issued")
    if j is not None:
        rows = j.get("data") or j.get("Data") or j
        print("  n rows", len(rows), "keys", keys(rows, 12))
        types = {}
        for x in rows:
            t = str(x.get("CAType") or x.get("caType") or x.get("Type") or x.get("Jenis") or "")
            types[t] = types.get(t, 0) + 1
        print("  types", sorted(types.items(), key=lambda t: -t[1])[:10])


if __name__ == "__main__":
    sys.exit(main())
