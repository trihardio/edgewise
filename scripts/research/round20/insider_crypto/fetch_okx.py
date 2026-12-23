"""OKX's own ratios (top traders' positions, top traders' accounts, all accounts), daily, about 200 days back, for coins that also trade as a Binance perp."""
import json, time, urllib.parse, urllib.request

import pandas as pd

from ev import D, panel

U = "https://www.okx.com/api/v5/"


def get(p):
    for t in range(5):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(U + p, headers={"User-Agent": "paper-research-reader"}), timeout=30))
            if r["code"] == "0":
                return r["data"]
            if r["code"] == "51001":
                return []
        except OSError as e:
            print(p[:80], e, flush=True)
        time.sleep(3 * (t + 1))
    return []


o, f, q = panel()
v = q[q.index >= "2026-05-01"].sum()
okx = {x["instId"].split("-")[0]: x["instId"] for x in get("public/instruments?instType=SWAP") if x["instId"].endswith("-USDT-SWAP")}
L = [c for c in v.sort_values(ascending=False).index if c in okx][:180]
print(len(okx), "OKX swaps, taking", len(L), flush=True)
rows = []
for k, c in enumerate(L):
    for e, n in (("long-short-position-ratio-contract-top-trader", "ttp"), ("long-short-account-ratio-contract-top-trader", "tta"), ("long-short-account-ratio-contract", "ls")):
        end = ""
        for _ in range(2):
            r = get(f"rubik/stat/contracts/{e}?instId={urllib.parse.quote(okx[c])}&period=1Dutc&limit=100{end}")
            time.sleep(.42)
            rows += [(c, n, int(x[0]), float(x[1])) for x in r]
            if len(r) < 100:
                break
            end = f"&end={r[-1][0]}"
    if k % 30 == 0:
        print(k, c, len(rows), flush=True)
x = pd.DataFrame(rows, columns=["coin", "col", "t", "v"])
x["t"] = pd.to_datetime(x.t, unit="ms")
x.to_parquet(D / "okx_ratio.parquet")
print("done", len(x), x.coin.nunique(), x.t.min(), x.t.max())
