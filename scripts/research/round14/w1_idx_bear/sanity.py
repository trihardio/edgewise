"""Round 14 W1: bar sanity of the panel, by year (data facts only, no strategy result). Writes cache/sanity.json.
Liquid stock-days = 20-session mean value (close x volume) >= Rp 5 bn (the live scan floor)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
p = pd.read_parquet(HERE / "cache" / "panel.parquet")
p = p.sort_values(["sym", "day"])
g = p.groupby("sym", sort=False)
p["val20"] = (p["close"] * p["volume"]).groupby(p["sym"]).transform(lambda s: s.rolling(20, min_periods=20).mean())
p["pc"] = g["close"].shift(1)
p["liq"] = p["val20"] >= 5e9
p["year"] = p["day"].dt.year
p["open_eq_close"] = np.isclose(p["open"], p["close"])
p["flat"] = np.isclose(p["high"], p["low"])
p["zero_vol"] = p["volume"] <= 0
p["zero_open"] = p["open"] <= 0
p["jump50"] = (p["close"] / p["pc"] - 1).abs() > 0.5
rows = []
for y, d in p.groupby("year"):
    L = d[d["liq"]]
    rows.append({"year": int(y), "stocks_with_bars": int(d["sym"].nunique()), "stock_days": int(len(d)),
                 "liquid_stocks_mean_per_day": round(float(L.groupby("day").size().mean()), 1) if len(L) else 0,
                 "liquid_open_eq_close_pct": round(100 * float(L["open_eq_close"].mean()), 1) if len(L) else None,
                 "liquid_flat_pct": round(100 * float(L["flat"].mean()), 2) if len(L) else None,
                 "all_zero_vol_pct": round(100 * float(d["zero_vol"].mean()), 1),
                 "zero_open": int(d["zero_open"].sum()), "liquid_jump50": int(L["jump50"].sum()) if len(L) else 0})
last = p.groupby("sym")["day"].max()
out = {"by_year": rows, "stocks_last_bar_before_2026_12_01": int((last < "2026-12-01").sum()),
       "nan_rows": int(p[["open", "high", "low", "close"]].isna().any(axis=1).sum()),
       "high_below_low": int((p["high"] < p["low"]).sum())}
(HERE / "cache" / "sanity.json").write_text(json.dumps(out, indent=1))
print(pd.DataFrame(rows).to_string(index=False))
print({k: v for k, v in out.items() if k != "by_year"})
