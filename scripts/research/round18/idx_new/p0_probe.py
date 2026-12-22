import json, urllib.error
from get import raw, js
def t(name, path):
    try:
        b = raw(path); open(f"cache/probe/{name}", "wb").write(b)
        try:
            d = json.loads(b); k = list(d)[:8] if isinstance(d, dict) else type(d)
            rows = d.get("data") or d.get("Results") or d.get("results") or [] if isinstance(d, dict) else d
            print(name, len(b), k, "rows", len(rows), str(rows[0])[:300] if rows else "")
            if rows and isinstance(rows, list) and "Date" in rows[0]: print("   last", rows[-1]["Date"])
        except ValueError: print(name, len(b), b[:120])
    except urllib.error.HTTPError as e: print(name, "HTTP", e.code)
    except Exception as e: print(name, repr(e)[:150])
q = "periodYear=2024&periodMonth=6&periodType=monthly&isPrint=False&cumulative=false&pageSize=2000&pageNumber=1&orderBy=&search="
t("ratio_2024_6", f"/primary/DigitalStatistic/GetApiDataPaginated?urlName=LINK_FINANCIAL_DATA_RATIO&{q}")
t("ti_BBRI_big", "/primary/ListedCompany/GetTradingInfoSS?code=BBRI&start=0&length=9999")
for d in ("20200102", "20190102", "20180102", "20200615"):
    t(f"ss_{d}", f"/primary/TradingSummary/GetStockSummary?length=9999&start=0&date={d}")
t("uma_2015", "/primary/NewsAnnouncement/GetUma?indexFrom=1&dateFrom=20150101&dateTo=20231231&lang=id&pageSize=9999")
t("ann_buyback", "/primary/ListedCompany/GetAnnouncement?kodeEmiten=&emitenType=*&indexFrom=0&pageSize=20&dateFrom=20200101&dateTo=20231231&lang=id&keyword=pembelian%20kembali%20saham")
