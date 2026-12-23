"""All of OKX's daily ratio history (from 2024-03-22) for every coin that was among the 100 most traded Binance perps in any month since March 2024.
Coins OKX no longer lists are asked for too; those it refuses are written down. Random order, resumes per coin."""
import json, random, time, urllib.parse, urllib.request
from pathlib import Path

import pandas as pd

from ev import D, panel

U = "https://www.okx.com/api/v5/rubik/stat/contracts/"
OUT = D / "okx"
OUT.mkdir(exist_ok=True)


def get(p):
    for t in range(6):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(U + p, headers={"User-Agent": "paper-research-reader"}), timeout=30))
            if r["code"] == "0":
                return r["data"]
            if r["code"] in ("51001", "51000"):
                return None
        except OSError as e:
            print(p[:90], e, flush=True)
        time.sleep(3 * (t + 1))
    return None


o, f, q = panel()
m = q[q.index >= "2024-02-01"].resample("MS").sum()
L = sorted({c for _, r in m.iterrows() for c in r.nlargest(100).index})
random.Random(4).shuffle(L)
print(len(L), "coins", flush=True)
for k, c in enumerate(L):
    if (OUT / f"{c}.parquet").exists() or (OUT / f"{c}.none").exists():
        continue
    rows = []
    for e, n in (("long-short-position-ratio-contract-top-trader", "ttp"), ("long-short-account-ratio-contract-top-trader", "tta"), ("long-short-account-ratio-contract", "ls")):
        end = ""
        while True:
            r = get(f"{e}?instId={urllib.parse.quote(c)}-USDT-SWAP&period=1Dutc&limit=100{end}")
            time.sleep(.41)
            if not r:
                break
            rows += [(n, int(x[0]), float(x[1])) for x in r]
            if len(r) < 100:
                break
            end = f"&end={r[-1][0]}"
        if not rows:
            break
    if rows:
        x = pd.DataFrame(rows, columns=["col", "t", "v"])
        x["t"] = pd.to_datetime(x.t, unit="ms")
        x.to_parquet(OUT / f"{c}.parquet")
    else:
        (OUT / f"{c}.none").touch()
    if k % 20 == 0:
        print(k, c, len(rows), flush=True)
print("done", len(list(OUT.glob("*.parquet"))), "with data,", len(list(OUT.glob("*.none"))), "without", flush=True)
