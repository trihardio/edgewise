"""The 2026 and 2027 versions of the strongest-coin rotation and its BTC/ETH sleeve, chosen with the lab's own code
(trend/rot.py, core.py, lab.rolling): the 20 of 6,720 and the 20 of 1,458 versions with the best Sharpe on all earlier days.

The 2027 choice uses the lab's panel, which ends 2026-12-21. Run: python heavy.py python wiring_rotation/pick_2027.py
Writes config/round19/coin_rotation.json. Nothing in trend/ is written."""
import json
import os
import sys
import time
from pathlib import Path

os.environ["KIND"] = "spotx"
R19 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R19 / "trend"))
import core
import lab
import numpy as np
import pandas as pd
import rot

G = lab.grid(U=(2, 5, 10, 20, 50, 100, 200), K=(1, 2, 3, 5, 10), lb=tuple(rot.LBS), gate=("none", "btc100", "both", "alt50"), H=(1, 7),
             inv=("eq", "vt"), adj=(False, True))
G = [g for g in G if g["K"] <= g["U"] and not (g["U"] == 2 and g["gate"] in ("both", "alt50"))]
t, R = time.time(), np.empty((len(rot.M.idx), len(G)), np.float32)
for i, g in enumerate(G):
    R[:, i] = rot.pnl(rot.w_rot(**g)).to_numpy(np.float32)
    if i % 1000 == 0:
        print(i, round(time.time() - t), flush=True)
pk = lab.rolling(pd.DataFrame(R, rot.M.idx), 2026, 2027, k=20, how="sharpe")[1] if (rot.M.idx.year == 2027).any() else {
    y: list(np.argsort(-lab.crit(R[rot.M.idx.year < y].astype(np.float64), "sharpe"), kind="stable")[:20]) for y in (2026, 2027)}
C = np.column_stack([core.pnl(core.weights(**g)).to_numpy() for g in core.G]).astype(np.float32)
ck = {y: list(np.argsort(-lab.crit(C[core.r.index.year < y].astype(np.float64), "sharpe"), kind="stable")[:20]) for y in (2026, 2027)}
saved = json.loads((R19 / "trend/picks.json").read_text())
old = pd.read_parquet(R19 / "trend/data/sw_core.parquet")
_, lp = lab.rolling(old, 2026, 2026, k=20, how="sharpe")
clean = lambda g: {k: list(v) if isinstance(v, tuple) else v for k, v in g.items()}
out = {"data_to": str(rot.M.idx[-1].date()), "rotation": {y: [clean(G[i]) for i in b] for y, b in pk.items()},
       "trend": {y: [clean(core.G[i]) for i in b] for y, b in ck.items()}}
print("rotation 2026 is the lab's:", out["rotation"][2026] == saved["2026"], "| 2027 in common with the lab's provisional 20:",
      sum(g in saved["2027"] for g in out["rotation"][2027]))
print("trend 2026 is the lab's:", [str(i) for i in ck[2026]] == list(map(str, lp[2026])), "| last day", out["data_to"])
f = R19.parents[2] / "config/round19/coin_rotation.json"
f.write_text(json.dumps(out, indent=1, default=lambda v: v.item()) + "\n", encoding="utf-8")
for y in (2026, 2027):
    print(y, pd.DataFrame(out["trend"][y]).to_string())
