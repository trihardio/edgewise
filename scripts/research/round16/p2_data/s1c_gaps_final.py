"""Add the outcome to binance_gaps.csv (written by s1b_gaps.py before any download): which gaps the fill closed, and a
clearer reason for the skipped contract kinds. Rerunnable.

  .venv/bin/python -I scripts/research/round16/p2_data/s1c_gaps_final.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402

g = pd.read_csv(c.HERE / "binance_gaps.csv")
if "now_in_panel" not in g:
    inv = pd.read_csv(c.HERE / "inventory.csv").set_index("symbol")
    def outcome(r) -> str:
        s = r.symbol
        if r.gap == "not fetched":
            return "no"
        iv = r.gap.split()[0]
        return "yes" if (c.HERE / "binance" / iv / f"{s}.parquet").exists() else "no"
    g["now_in_panel"] = [outcome(r) for r in g.itertuples()]
    def why(r) -> str:
        s, reason = r.symbol, r.reason
        if r.gap == "not fetched" and s.endswith("SETTLED"):
            return "settlement tail of a delisted perp (a few final hours or days; the base symbol's own files already cover the trading life)"
        if r.gap == "not fetched" and s.endswith("BUSD"):
            return "BUSD-margined perp, not USDT"
        if s in ("ANTUSDT", "NUUSDT", "MDTUSDT"):
            return reason + "; symbol reused by a TradFi equity perp: only the crypto era is kept (reused_symbols.csv)"
        return reason
    g["reason"] = [why(r) for r in g.itertuples()]
    g.to_csv(c.HERE / "binance_gaps.csv", index=False)
print(len(g), g.now_in_panel.value_counts().to_dict())
print(g.assign(r=g.reason.str.slice(0, 60)).groupby("r").size().sort_values(ascending=False).head(8).to_dict())
