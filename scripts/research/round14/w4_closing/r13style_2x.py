"""Round-13-style 2x costs for the DESIGN trades: fees doubled, every slipped fill (stop, time exit, entry C) takes 2 ticks,
resting limit fills (entry A/B, target) stay at 0 ticks. Writes work/r2x.json (mean R and net % per version)."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
from core import exit_path, tick
pool = pickle.load(open(core.WORK / "pool.pkl", "rb"))
t = pd.read_parquet(core.WORK / "trades.parquet")
t = t[(t.date <= core.DESIGN_END) & (t.cell != "DROP_corp") & t.gate]
out = {}
for cell, g in t.groupby("cell"):
    R, P = [], []
    for row in g.itertuples():
        p = pool[(row.code, row.date)]
        dn = {k: p[k].astype(float) for k in ("open", "high", "low", "close")}
        end = p["jc"] if row.D == 3 else p["s1_end"]
        fill = row.fill + (tick(row.fill - 0) if False else 0.0)
        if row.entry == "C":
            fill = row.fill + tick(row.fill)          # 1x fill carries 1 tick; 2x carries 2
        ex, _, _ = exit_path([(dn, 0, end, p["arb"])], fill, row.stop, row.target, row.entry == "C", slip_t=2, slip_target=0)
        pnl = ex - fill - 2 * (core.BUY * fill + core.SELL * ex)
        R.append(pnl / (row.fill - row.stop)); P.append(100 * pnl / fill)
    out[cell] = {"meanR_2x_r13style": round(float(np.mean(R)), 3), "net_pct_2x_r13style": round(float(np.mean(P)), 3), "n": len(R)}
json.dump(out, open(core.HERE / "r2x.json", "w"), indent=1)
print({k: v["meanR_2x_r13style"] for k, v in out.items()})
