"""Checker, claim 4: ALPACAUSDT in the week from Monday 2025-04-28 (panel_full.parquet and raw perp 1h bars).
What a 5% long opened at the Monday open makes to the last traded close, with real funding (a long pays a positive
rate) on marked notional and 10 bps slippage + 0.05% fee a side."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "checker"
P = pd.read_parquet(ROOT / "data" / "cache" / "round11_baskets" / "panel_full.parquet")
pan = P.xs("ALPACAUSDT", axis=1, level=1).loc["2025-04-21":"2025-05-05"]
b = pd.read_parquet(C / "perp_1h" / "ALPACAUSDT.parquet")
traded = b[b["quote_volume"] > 0]
wk = traded.loc["2025-04-28":"2025-05-05"]
o0 = float(pan.loc["2025-04-28", "open"])
last_close = float(wk["close"].iloc[-1])
hi = float(wk["high"].max())
fr = pd.concat([pd.read_parquet(p)["rate"] for p in (C / "funding" / "ALPACAUSDT.parquet", C / "funding_archive" / "ALPACAUSDT.parquet")
                if p.exists()])
fr = fr[~fr.index.duplicated()].sort_index()
s = fr[(fr.index > pd.Timestamp("2025-04-28 00:00:01", tz="UTC")) & (fr.index <= wk.index[-1] + pd.Timedelta(hours=1))]
px = traded["close"].reindex(s.index.floor("h") - pd.Timedelta(hours=1), method="ffill").to_numpy() / o0
fund_long = float(-(s.to_numpy() * px).sum())          # fraction of the opening notional
w = 0.05
cost = 0.0015 * (1 + last_close / o0)                   # fee + slippage both sides, exit on the larger notional
res = {"monday_open_2025_04_28": o0, "last_traded_bar": str(wk.index[-1]), "last_close": last_close,
       "move_x": last_close / o0, "high_in_week": hi, "high_x": hi / o0,
       "hours_traded_04_28_to_04_30": len(wk), "expected_hours": int((wk.index[-1] - wk.index[0]) / pd.Timedelta(hours=1)) + 1,
       "zero_volume_rows_after_last_trade": int((b.index > wk.index[-1]).sum()),
       "last_6_hours_quote_volume_musd": [round(v / 1e6, 1) for v in wk["quote_volume"].iloc[-6:]],
       "next_monday_open_exists": bool((traded.index >= pd.Timestamp("2025-05-05", tz="UTC")).any()),
       "settlements": len(s), "funding_long_pct_of_notional": round(100 * fund_long, 2),
       "five_pct_long_price_pct_of_equity": round(100 * w * (last_close / o0 - 1), 2),
       "five_pct_long_net_pct_of_equity": round(100 * w * (last_close / o0 - 1 + fund_long - cost), 2),
       "weight_needed_for_55pct": round(0.55 / (last_close / o0 - 1 + fund_long - cost), 4),
       "rise_needed_at_5pct_for_55pct_x": round(1 + 0.55 / w, 2)}
(OUT / "alpaca_check.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
