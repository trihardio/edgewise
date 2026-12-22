"""Live Deribit quotes: true half-spread by delta and tenor (bp of index). No historical quotes exist."""
import json, urllib.request, numpy as np, pandas as pd
from extract import black
from scipy.special import ndtr
rows = []
for c in ["BTC", "ETH"]:
    r = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://www.deribit.com/api/v2/public/get_book_summary_by_currency?currency={c}&kind=option", headers={"User-Agent": "research"}), timeout=30).read())["result"]
    for x in r:
        n = x["instrument_name"].split("-")
        if n[0] != c or not x.get("bid_price") or not x.get("ask_price"): continue
        e = pd.to_datetime(n[1], format="%d%b%y", utc=True) + pd.Timedelta(hours=8); T = (e - pd.Timestamp.now("UTC")).total_seconds() / 86400
        F, K, s, cp = x["underlying_price"], float(n[2]), x["mark_iv"] / 100, 1 if n[3] == "C" else -1
        v = s * (T / 365) ** .5; d = cp * ndtr(cp * (np.log(F / K) / v + v / 2))
        rows.append((c, T, e.dayofweek, abs(d), cp, (x["ask_price"] - x["bid_price"]) / 2 * 1e4, x["mark_price"] * 1e4, x["open_interest"]))
q = pd.DataFrame(rows, columns="c T dow ad cp half mark oi".split()); q.to_csv("data/quotes.csv", index=False)
q = q[(q["T"] > 2) & (q["T"] < 50) & (q.ad < .6)]
q["db"] = pd.cut(q.ad, [.05, .15, .28, .4, .6]); q["Tb"] = pd.cut(q["T"], [2, 9, 16, 32, 50]); q["pct"] = 100 * q.half / q.mark
print(pd.Timestamp.now("UTC")); print(q.groupby(["c", "Tb", "db"], observed=True)[["half", "mark", "pct"]].median().round(2).join(q.groupby(["c", "Tb", "db"], observed=True).size().rename("n")).to_string())
