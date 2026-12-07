"""Market-direction tables for condition A1, one row per UTC day, stamped with the time the day's candle closes.

btc_up / btc_dn: Bitcoin's daily close (Binance spot BTCUSDT) above / below BOTH its 200-day simple average and its
  50-day EMA (edgewise.ta.indicators.ema). Mixed = neither.
breadth: share of the point-in-time top-100 perps of that month (perp_members_100.json, ranked on the 30 days before
  the month) whose daily close is above their own 50-day EMA. Daily close = the last 1h perp close of the UTC day, the
  day counted only with >= 20 traded hours; the EMA runs over the coin's own counted days (>= 50 needed). The day's
  breadth needs >= 20 coins counted, else it is undefined (no long, no short).
A plan made at time T reads the last row with close_ts <= T (an asof merge), so only closed days are used.
"""
from __future__ import annotations

import lib  # noqa: F401
import numpy as np
import pandas as pd
from lib import OUT

import crypto_perp_data as perp
import gen
from edgewise.ta import indicators as ind


def btc() -> pd.DataFrame:
    b = gen.frame("BTCUSDT", "1d")["close"]
    sma200, ema50 = b.rolling(200).mean(), ind.ema(b, 50)
    out = pd.DataFrame({"btc_up": (b > sma200) & (b > ema50), "btc_dn": (b < sma200) & (b < ema50)})
    out.index = out.index + pd.Timedelta("1D")  # stamped at the close of the day
    return out


def breadth() -> pd.DataFrame:
    mem = perp.members(100)
    coins = sorted({c for v in mem.values() for c in v})
    above = {}
    for c in coins:
        d = perp.load(c, "1h")
        if d is None or d.empty:
            continue
        cl = d["close"].resample("1D").last()
        cnt = d["close"].resample("1D").count()
        cl = cl[cnt >= 20]
        e = ind.ema(cl, 50)
        above[c] = (cl > e).where(e.notna())
    A = pd.DataFrame(above)  # NaN = not counted that day
    rows = []
    for day, r in A.iterrows():
        m = f"{day:%Y-%m}"
        if m not in mem:
            continue
        v = r.reindex(mem[m]).dropna()
        rows.append((day + pd.Timedelta("1D"), float(v.mean()) if len(v) >= 20 else np.nan, len(v)))
    return pd.DataFrame(rows, columns=["close", "breadth", "n_breadth"]).set_index("close")


if __name__ == "__main__":
    t = btc().join(breadth(), how="left")
    t.index.name = "close"
    t["close_ts"] = t.index.as_unit("s").asi8
    t.to_parquet(OUT / "regime_daily.parquet")
    d = t[t.close_ts < lib.CUT]
    print(len(t), "days;", t.index.min().date(), t.index.max().date(),
          "| design: btc_up", round(d.btc_up.mean(), 3), "btc_dn", round(d.btc_dn.mean(), 3),
          "breadth>60", round((d.breadth > 0.6).mean(), 3), "<40", round((d.breadth < 0.4).mean(), 3),
          "undefined", int(d.breadth.isna().sum()), "first defined", d.breadth.first_valid_index())
