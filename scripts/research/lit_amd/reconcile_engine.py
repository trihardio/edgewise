"""Reconcile sim.run against the official engine (src/edgewise/backtest/engine.py) on shared trades.

The engine runs round 13's reconciliation spec (24-bar breakout, stop 1.5 ATR, target 2R, time stop 6 bars) on NQ 1m
bars, January-March 2019 (design data), with zero costs. Each engine trade is replayed in sim.run as a market signal
on the bar before the engine's entry, with the engine's stop and target and a 6-bar hold. Per-trade R must agree.
Run: .venv/bin/python scripts/research/lit_amd/reconcile_engine.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "src"))
import lib  # noqa: E402
import sim  # noqa: E402
from edgewise.backtest import engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

E = lib.load_lse("NQ").loc["2019-01-01":"2019-03-31"]
spec = load_spec(HERE.parents[1] / "research" / "crypto_round13" / "specs" / "reconcile-btc-1h.yaml")
res = engine.run(spec, E, "BINANCE:BTCUSDT", costs=engine.Costs(0.0, 0.0, 0.0, 0.0, 0.0))
et = res.trades
t = E.index
far = t[-1] + pd.Timedelta(days=30)
sigs, keep = [], []
for x in et.itertuples():
    k = int(t.get_loc(pd.Timestamp(x.entry_time)))
    side = 1 if x.side == "long" else -1
    sigs.append(sim.Signal(i=k - 1, side=side, kind="market", level=np.nan, stop=float(x.stop),
                           target=float(x.target), flat_by=far, max_hold=pd.Timedelta(minutes=6), tag=str(k)))
    keep.append(x)
mine = sim.run(E, sigs, lambda p: 0.0, 0.25, max_gap_min=1e9)  # the engine does not stop at breaks
mine = mine[mine.filled].set_index("tag")
rows = []
for x in keep:
    k = str(int(t.get_loc(pd.Timestamp(x.entry_time))))
    if k in mine.index:
        m = mine.loc[k]
        rows.append({"engine_R": float(x.r), "mine_R": float(m.r), "engine_reason": x.reason, "mine_why": m.why,
                     # the engine's convention: P&L over the fill-to-stop distance (this sim sizes from the decision)
                     "mine_R_fill": float((m.exit - m.entry) * m.side / abs(m.entry - m.stop))})
d = pd.DataFrame(rows)
gap = (d.engine_R - d.mine_R).abs()
out = {"engine_trades": int(len(et)), "compared": int(len(d)), "engine_meanR": round(float(d.engine_R.mean()), 4),
       "mine_meanR": round(float(d.mine_R.mean()), 4), "max_abs_gap_R": round(float(gap.max()), 4),
       "share_gap_lt_0.01R": round(float((gap < 0.01).mean()), 4),
       "share_gap_lt_0.01R_engine_convention": round(float(((d.engine_R - d.mine_R_fill).abs() < 0.01).mean()), 4),
       "reasons_engine": d.engine_reason.value_counts().to_dict(), "reasons_mine": d.mine_why.value_counts().to_dict()}
lib.OUT.mkdir(parents=True, exist_ok=True)
(lib.OUT / "reconcile_engine.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
bad = d[gap >= 0.01]
if len(bad):
    print(bad.head(10).to_string())
