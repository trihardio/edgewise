"""Daily spot bars from Gate, KuCoin and Bybit for perp coins that Binance spot does not (or did not yet, or no longer) trade.
Saves data/sp_<venue>/<coin>.parquet with open high low close quote_volume at 00:00 UTC days, then the panels p_gs/ks/bs_*."""
import sys
import time

import numpy as np
import pandas as pd

import dl
import panel

D = dl.D
MS = 86_400_000


def need():
    so = pd.read_parquet(D / "p_spot_o.parquet").notna()
    out = {}
    for v in ("bn", "by", "hl"):
        q = pd.read_parquet(D / f"p_{v}_q.parquet").rolling(30, min_periods=15).median() >= 2e6
        for c in q:
            m = q[c] & ~(so[c] if c in so else False)
            if m.sum() >= 30 and c.isascii():
                out[c] = out.get(c, 0) + int(m.sum())
    return sorted(out, key=out.get, reverse=True)


def bars(rows, cols, unit):
    d = pd.DataFrame(rows).iloc[:, : len(cols)].astype(float)
    d.columns = cols
    d.index = pd.to_datetime(d.pop("t"), unit=unit, utc=True)
    return d[~d.index.duplicated()].sort_index()[["open", "high", "low", "close", "quote_volume"]]


def gs(c):
    rows, to = [], int(pd.Timestamp("2026-12-22", tz="UTC").timestamp())
    while True:
        z = dl.js(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={c}_USDT&interval=1d&limit=900&to={to}")
        rows += z or []
        if not z or len(z) < 900:
            break
        to = int(z[0][0]) - 86400
    return bars([[r[0], r[1], r[2], r[3], r[4], r[5]] for r in rows], ["t", "quote_volume", "close", "high", "low", "open"], "s") if rows else None


def ks(c):
    rows, to = [], int(pd.Timestamp("2026-12-23", tz="UTC").timestamp())
    while True:
        z = (dl.js(f"https://api.kucoin.com/api/v1/market/candles?type=1day&symbol={c}-USDT&startAt={to - 1400 * 86400}&endAt={to}") or {}).get("data") or []
        rows += z
        if len(z) < 1300:
            break
        to = int(z[-1][0])
    return bars([[r[0], r[1], r[2], r[3], r[4], r[6]] for r in rows], ["t", "open", "close", "high", "low", "quote_volume"], "s") if rows else None


def bs(c):
    z = ((dl.js(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={c}USDT&interval=D&limit=1000") or {}).get("result") or {}).get("list") or []
    return bars([[r[0], r[1], r[2], r[3], r[4], r[6]] for r in z], ["t", "open", "high", "low", "close", "quote_volume"], "ms") if z else None


def main(v):
    def one(c):
        f = D / f"sp_{v}/{c}.parquet"
        if f.exists() or f.with_suffix(".none").exists():
            return None
        f.parent.mkdir(exist_ok=True)
        d = globals()[v](c)
        time.sleep(.3)
        if d is None or not len(d):
            f.with_suffix(".none").touch()
            return None
        d.to_parquet(f)
        return f"{c} {len(d)}"
    L = need()
    print(v, len(L), "coins", flush=True)
    dl.pool(one, L, 3)
    panel.put(v, {f.stem: pd.read_parquet(f) for f in sorted((D / f"sp_{v}").glob("*.parquet"))}, {})


if __name__ == "__main__":
    for v in sys.argv[1:]:
        main(v)
