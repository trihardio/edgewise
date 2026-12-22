"""Task 3b: Bybit linear USDT perp klines (1h, 15m) and funding history for every Bybit perp whose coin Binance never
listed as a USDT perp (provisional "Bybit-only"; renamed tickers are reclassified later by s3c). Public v5 endpoints, no key.
Live and Closed instruments (Bybit still serves bars for Closed ones). Bars clipped to the panel end (2026-12-01 exclusive).
Writes bybit/{1h,15m,funding}/SYM.parquet, columns as the Binance files (taker = NaN: Bybit has no taker split).
Resumable: an output file means that series is complete.

  .venv/bin/python -I scripts/research/round16/p2_data/s3b_bybit_fetch.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

sys.path.insert(0, str(c.ROOT / "src"))
from edgewise.data.crypto_universe import not_a_coin  # noqa: E402
from s1b_gaps import norm_base  # noqa: E402

API = "https://api.bybit.com/v5/market"
PANEL_END = pd.Timestamp("2026-12-01", tz="UTC")
IV = {"1h": "60", "15m": "15"}
LOG = c.HERE / "logs" / "bybit_fetch_log.csv"


def bybit_base(sym: str) -> str:
    """1000PEPEUSDT -> PEPE, SHIB1000USDT -> SHIB, 1000000BABYDOGEUSDT -> BABYDOGE."""
    b = norm_base(sym)
    return re.sub(r"(1000|10000)$", "", b) if len(b) > 6 else b


def call(path: str) -> dict:
    for k in range(8):
        raw = c.get(f"{API}/{path}")
        d = json.loads(raw or b"{}")
        if d.get("retCode") == 0 and isinstance(d.get("result", {}).get("list"), list):
            time.sleep(0.1)
            return d["result"]
        if d.get("retCode") in (10006, 10016, 10018):  # rate limit or a transient server error: wait it out and retry
            time.sleep(5.0 * (k + 1))
            continue
        raise RuntimeError(f"bybit refused {path}: {str(d)[:160]}")
    raise RuntimeError(f"bybit rate limit never cleared: {path}")


def klines(sym: str, iv: str, end: pd.Timestamp) -> pd.DataFrame:
    rows, cur = [], int(end.timestamp() * 1000) - 1
    for _ in range(600):
        lst = call(f"kline?category=linear&symbol={sym}&interval={IV[iv]}&end={cur}&limit=1000")["list"]
        if not lst:
            break
        rows += lst
        if len(lst) < 1000:
            break
        cur = int(lst[-1][0]) - 1
    if not rows:
        return pd.DataFrame(columns=c.KEEP)
    df = pd.DataFrame(rows).iloc[:, :7]
    df.columns = ["t", "open", "high", "low", "close", "volume", "quote_volume"]
    df = df.apply(pd.to_numeric, errors="coerce")
    df.index = pd.DatetimeIndex(pd.to_datetime(df.pop("t").astype("int64"), unit="ms", utc=True)).as_unit("us")
    df.index.name = "time"
    df["taker"] = np.nan
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df[(df.index < end)][c.KEEP]


def funding(sym: str, end: pd.Timestamp) -> pd.DataFrame:
    rows, cur = [], int(end.timestamp() * 1000) - 1
    for _ in range(400):
        lst = call(f"funding/history?category=linear&symbol={sym}&endTime={cur}&limit=200")["list"]
        if not lst:
            break
        rows += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in lst]
        if len(lst) < 200:
            break
        cur = min(int(x["fundingRateTimestamp"]) for x in lst) - 1
    d = pd.DataFrame(rows, columns=["t", "rate"])
    d.index = pd.DatetimeIndex(pd.to_datetime(d.pop("t"), unit="ms", utc=True)).as_unit("us")
    d.index.name = "t"
    return d[~d.index.duplicated(keep="last")].sort_index()


def one(item: tuple[str, str, pd.Timestamp]) -> dict:
    sym, what, end = item
    out = c.HERE / "bybit" / what / f"{sym}.parquet"
    if out.exists():
        return {}
    try:
        df = funding(sym, end) if what == "funding" else klines(sym, what, end)
    except RuntimeError as e:
        return {"sym": sym, "iv": what, "rows": -1, "note": str(e)[:150]}
    if df.empty:
        return {"sym": sym, "iv": what, "rows": 0, "note": "no bars served"}
    c.atomic_parquet(df, out)
    return {"sym": sym, "iv": what, "rows": len(df), "first": df.index[0], "last": df.index[-1]}


def candidates() -> pd.DataFrame:
    ins = pd.read_csv(c.HERE / "bybit" / "instruments.csv", parse_dates=["launchTime", "deliveryTime"])
    ins["symbolType"] = ins["symbolType"].fillna("")
    ins["marketRegion"] = ins["marketRegion"].fillna("")
    perp = ins[(ins.contractType == "LinearPerpetual") & (ins.quoteCoin == "USDT")].copy()
    perp["base"] = perp.symbol.map(bybit_base)
    bases = set(perp.base)
    perp["is_coin_type"] = perp.symbolType.isin(["", "innovation"]) & (perp.marketRegion == "")
    perp["not_a_coin"] = [not_a_coin(b, bases) or not t for b, t in zip(perp.base, perp.is_coin_type)]
    binv = pd.read_csv(c.HERE / "inventory.csv")
    bin_bases = set(binv.loc[(binv["kind"] == "usdt_perp") & (binv["class"] == "coin"), "norm_base"].map(
        lambda b: re.sub(r"(1000|10000)$", "", b) if len(b) > 6 else b))
    perp["on_binance"] = perp.base.isin(bin_bases)
    return perp


def main() -> None:
    perp = candidates()
    perp.to_csv(c.HERE / "bybit" / "perps_classified.csv", index=False)
    pool = perp[(~perp.not_a_coin) & (~perp.on_binance) & perp.status.isin(["Trading", "Closed"])]
    print("bybit usdt perps", len(perp), "coins", int((~perp.not_a_coin).sum()), "bybit-only candidates", len(pool), flush=True)
    items = []
    for r in pool.itertuples():
        end = min(r.deliveryTime, PANEL_END) if pd.notna(r.deliveryTime) and r.status == "Closed" else PANEL_END
        for what in ("1h", "15m", "funding"):
            items.append((r.symbol, what, end))
    new = not LOG.exists()
    t0 = time.time()
    with ThreadPoolExecutor(8) as ex, LOG.open("a", newline="") as fh:
        wr = csv.DictWriter(fh, ["sym", "iv", "rows", "first", "last", "note"])
        if new:
            wr.writeheader()
        for k, res in enumerate(ex.map(one, items), 1):
            if res:
                wr.writerow(res)
                fh.flush()
            if k % 60 == 0:
                print(k, len(items), f"{time.time() - t0:.0f}s", flush=True)
    print("done", f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
