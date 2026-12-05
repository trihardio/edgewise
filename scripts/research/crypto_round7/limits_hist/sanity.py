"""Bar sanity by year (memory: bar-sanity-before-backtest) on the 1h and 1d spot bars of every coin that is ever a member of
the point-in-time top 250 from 2020. Counts per year: pairs, bars, flat bars (high = low), open = close, bars with a zero or
missing price field, bars with high < low or an open/close outside the range, zero-volume bars, time gaps (a step longer
than one bar) and series breaks (open 1.5x off the previous close: token swaps). Only bars inside a coin's member months count (the bars the study can trade)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import OUT

import crypto_pit_data as P

M = P.pit_members(250)
coins = sorted({s for k, v in M.items() if k >= "2020-01" for s in v})
out = {}
for tf in ("1h", "1d"):
    step = pd.Timedelta(hours=1) if tf == "1h" else pd.Timedelta(days=1)
    rows = []
    for s in coins:
        d = P.load(s, tf)
        if d is None or d.empty:
            continue
        mon = d.index.strftime("%Y-%m")
        keep = np.array([s in M.get(m, ()) and m >= "2020-01" for m in mon])
        gap = pd.Series(d.index).diff().gt(step).to_numpy()
        px = d[["open", "high", "low", "close"]]
        zero = (px.fillna(0) <= 0).any(axis=1).to_numpy()
        inc = ((d["high"] < d["low"]) | (d["open"] > d["high"]) | (d["open"] < d["low"]) | (d["close"] > d["high"]) | (d["close"] < d["low"])).to_numpy()
        v = d[d["volume"] > 0]  # the series the study uses: zero-volume bars dropped, then a break = a bar opening 1.5x off the previous close
        r = (v["open"] / v["close"].shift(1)).to_numpy()
        brk = pd.Series(((r > 1.5) | (r < 1 / 1.5)), index=v.index).reindex(d.index, fill_value=False).to_numpy()
        rows.append(pd.DataFrame({"year": d.index.year, "flat": (d["high"] == d["low"]).to_numpy(), "o_eq_c": (d["open"] == d["close"]).to_numpy(),
                                  "zero_px": zero, "incons": inc, "vol0": (d["volume"] <= 0).to_numpy(), "gap": gap, "brk": brk, "sym": s})[keep])
    a = pd.concat(rows)
    g = a.groupby("year")
    t = pd.DataFrame({"coins": g["sym"].nunique(), "bars": g.size(), **{f"{k}%": (100 * g[k].mean()).round(2) for k in ("flat", "o_eq_c", "zero_px", "incons", "vol0")},
                      "gaps": g["gap"].sum().astype(int), "breaks": g["brk"].sum().astype(int)})
    print(f"\n{tf} member-month bars by year"); print(t.to_string())
    t.to_csv(OUT / f"sanity_{tf}.csv")
    out[tf] = {"bars": int(len(a)), "zero_px": int(a.zero_px.sum()), "incons": int(a.incons.sum()), "flat": int(a.flat.sum()), "gaps": int(a.gap.sum()), "breaks": int(a.brk.sum()), "break_coins": sorted(a.loc[a.brk, "sym"].unique().tolist())}
print(json.dumps(out))
