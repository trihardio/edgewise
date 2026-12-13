"""Fetch Deribit public series into cache/: delivery prices, DVOL hourly, perpetual hourly closes (BTC, ETH).

Run: .venv/bin/python -I scripts/research/round14/w3_options/fetch_deribit.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from common import CACHE, DERIBIT, get_json  # noqa: E402

START = pd.Timestamp("2019-01-01", tz="UTC")
END = pd.Timestamp("2026-12-11 12:00", tz="UTC")


def delivery(index: str) -> pd.Series:
    rows, off = [], 0
    while True:
        res = get_json(DERIBIT, "get_delivery_prices", {"index_name": index, "offset": off, "count": 1000})
        data = res["data"]
        rows += data
        off += len(data)
        if not data or off >= res["records_total"]:
            break
    s = pd.Series({pd.Timestamp(r["date"], tz="UTC") + pd.Timedelta(hours=8): float(r["delivery_price"]) for r in rows})
    return s.sort_index()


def dvol_hourly(cur: str) -> pd.Series:
    rows: dict[int, float] = {}
    to = int(END.timestamp() * 1000)
    st = int(pd.Timestamp("2021-03-01", tz="UTC").timestamp() * 1000)
    while True:
        res = get_json(DERIBIT, "get_volatility_index_data",
                       {"currency": cur, "start_timestamp": st, "end_timestamp": to, "resolution": "3600"})
        if not isinstance(res.get("data"), list):
            raise RuntimeError("DVOL payload without data")
        rows |= {int(x[0]): float(x[4]) for x in res["data"]}
        nxt = res.get("continuation")
        if not nxt or nxt >= to or not res["data"]:
            break
        to = int(nxt)
    s = pd.Series(rows, dtype=float).sort_index()
    s.index = pd.to_datetime(s.index, unit="ms", utc=True) + pd.Timedelta(hours=1)  # stamp at candle CLOSE
    return s


def perp_hourly(inst: str) -> pd.Series:
    out = {}
    t0 = START
    while t0 < END:
        t1 = min(t0 + pd.Timedelta(days=40), END)
        res = get_json(DERIBIT, "get_tradingview_chart_data",
                       {"instrument_name": inst, "start_timestamp": int(t0.timestamp() * 1000),
                        "end_timestamp": int(t1.timestamp() * 1000), "resolution": "60"})
        if res.get("status") not in ("ok", "no_data"):
            raise RuntimeError(f"chart payload status {res.get('status')}")
        for tk, op in zip(res.get("ticks", []), res.get("open", [])):
            out[int(tk)] = float(op)  # open of the bar starting at tk = price at tk
        t0 = t1
    s = pd.Series(out, dtype=float).sort_index()
    s.index = pd.to_datetime(s.index, unit="ms", utc=True)
    return s


if __name__ == "__main__" and len(sys.argv) == 1:
    for cur, idx in (("BTC", "btc_usd"), ("ETH", "eth_usd")):
        d = delivery(idx)
        d.rename("delivery").to_csv(CACHE / f"delivery_{cur}.csv")
        v = dvol_hourly(cur)
        v.rename("dvol").to_csv(CACHE / f"dvol_1h_{cur}.csv")
        p = perp_hourly(f"{cur}-PERPETUAL")
        p.rename("perp_open").to_csv(CACHE / f"perp_1h_{cur}.csv")
        print(cur, "delivery", len(d), d.index.min().date(), d.index.max().date(),
              "| dvol", len(v), v.index.min(), v.index.max(), "| perp", len(p), p.index.min().date(), p.index.max().date())


def funding(inst: str) -> pd.Series:
    """Hourly perpetual funding (interest_8h) from Deribit, 2021-01 on; used as the carry (basis) proxy."""
    out = {}
    t0 = pd.Timestamp("2021-01-01", tz="UTC")
    while t0 < END:
        t1 = min(t0 + pd.Timedelta(days=30), END)
        res = get_json(DERIBIT, "get_funding_rate_history",
                       {"instrument_name": inst, "start_timestamp": int(t0.timestamp() * 1000),
                        "end_timestamp": int(t1.timestamp() * 1000)})
        if not isinstance(res, list):
            raise RuntimeError("funding payload is not a list")
        out |= {int(r["timestamp"]): float(r["interest_8h"]) for r in res}
        t0 = t1
    s = pd.Series(out, dtype=float).sort_index()
    s.index = pd.to_datetime(s.index, unit="ms", utc=True)
    return s


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "funding":
    for cur in ("BTC", "ETH"):
        f = funding(f"{cur}-PERPETUAL")
        f.rename("interest_8h").to_csv(CACHE / f"funding_{cur}.csv")
        print(cur, "funding", len(f), f.index.min(), f.index.max(), "median ann.", round(float(f.median() * 3 * 365), 4))
