"""Scout round 8, part 2: depth of www.idx.id history (same access rule as idx_id_probe.py; dates >= 2018 only)."""
import json, time, sys
from collections import Counter
from pathlib import Path
import requests

B = "https://www.idx.id"; UA = {"User-Agent": "Edgewise"}


def get(p):
    time.sleep(1.1)
    r = requests.get(B + p, headers=UA, timeout=60)
    return r.json() if r.status_code == 200 and "json" in r.headers.get("content-type", "") else None


print("calendar depth (ResultCount):")
for ym in ("20240101", "20240201", "20240301"):
    j = get(f"/primary/Home/GetCalendar?start=0&length=9999&range=m&date={ym}&code=&lang=id&search=")
    print(" ", ym, None if j is None else j.get("ResultCount"))
print("per-day stock list (recordsTotal):")
for d in ("20190614", "20200615", "20201001"):
    j = get(f"/primary/TradingSummary/GetStockSummary?length=9999&start=0&date={d}")
    print(" ", d, None if j is None else j.get("recordsTotal"))
print("LQ45 evaluations per year (Date, Description):")
for yr in range(2018, 2027):
    j = get(f"/secondary/get/StockData/GetStockUploader?typeIndex=LQ45&year={yr}&table=stockIndex&locale=id")
    if not isinstance(j, list): print(" ", yr, "type", type(j).__name__, str(j)[:80]); continue
    print(" ", yr, len(j), [(x["Date"][:10], x["Description"][:38]) for x in j][:6])
j = get("/primary/ListingActivity/GetIssuedHistory?caType=&dateFrom=20180101&dateTo=20261205&start=0&length=9999&language=id-id")
rows = j["data"] if isinstance(j, dict) and "data" in j else j
rows = rows if isinstance(rows, list) else j.get("Results", [])
c = Counter(str(x["JenisTindakan"]) for x in rows)
print("issued-history types since 2018:", c.most_common(12))
yrs = Counter((str(x["TanggalPencatatan"])[:4], str(x["JenisTindakan"])) for x in rows if "plit" in str(x["JenisTindakan"]) or "onus" in str(x["JenisTindakan"]))
print("splits/bonus by (year,type):", sorted(yrs.items())[:24])
