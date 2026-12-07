"""Check of the A3 computation: rebuild the six chart checks of each December bot limit trade with hunt.confirmations on
499 closed Binance perp 1h candles before the plan's `seen` time (bench = BTCUSDT perp 20-bar return on the same bar)
and compare with the flags the live scan stored in the ledger. Downloads 1h candles from 2026-11-08 (one request a coin)."""
import json

import lib  # noqa: F401
import numpy as np
import pandas as pd
from december import D1, klines, trades
from lib import OUT
from walk import FLAG_KEYS, cfg

from edgewise.screener import hunt

S0 = D1 - 23 * 86400
conf = cfg()
btc = klines("BTCUSDT", "1h", S0, 1000)
rows = []
for x in trades():
    venue, sym = x["symbol"].split(":")
    if venue != "BINANCE":
        continue
    sym = sym.removesuffix(".P")
    k = klines(sym, "1h", S0, 1000)
    seen = float(x["setup"]["seen"])
    if k is None:
        continue
    w = k[k.index + 3600 <= seen].tail(499)
    w.index = pd.to_datetime(w.index, unit="s", utc=True)
    b = btc[btc.index + 3600 <= seen]["close"]
    bench = float(b.iloc[-1] / b.iloc[-21] - 1)
    mine = hunt.confirmations(w, x["side"], conf, bench)["flags"]
    live = x["setup"]["flags"]
    rows.append({"symbol": sym, "side": x["side"], "bars": len(w), **{f"eq_{k2}": bool(mine[k2]) == bool(live[k2]) for k2 in FLAG_KEYS},
                 "met_mine": sum(bool(mine[k2]) for k2 in FLAG_KEYS), "met_live": int(x["setup"]["met"])})
d = pd.DataFrame(rows)
res = {"trades": len(d), "bars_min": int(d["bars"].min()), **{k2: round(float(d[f"eq_{k2}"].mean()), 3) for k2 in FLAG_KEYS},
       "all_six_equal": round(float(d[[f"eq_{k2}" for k2 in FLAG_KEYS]].all(axis=1).mean()), 3),
       "met6_live": int((d["met_live"] == 6).sum()), "met6_mine": int((d["met_mine"] == 6).sum()),
       "met6_both": int(((d["met_live"] == 6) & (d["met_mine"] == 6)).sum())}
(OUT / "december_flags_check.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
