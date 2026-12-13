"""Gap drift U / E2 / E4 real signals at 5x costs (US: 2 bps slippage a side x5 = 10 bps) -> out/us_costs5.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import us_controls as UC  # noqa: E402

if __name__ == "__main__":
    UC.init()
    syms = sorted(pd.read_pickle(C.OUT / "us_trades.pkl").query("rule == 'gap-drift'").sym.unique())
    D = {s: p for s in syms if (p := UC.prep(s)) is not None}
    out = {}
    for v in UC.VARS:
        for k in (1.0, 5.0):
            rows = []
            for s, d in D.items():
                idx = [int(i) for i in np.flatnonzero(d[v]["sig"]["long_entry"].to_numpy(bool))]
                if idx:
                    tt = UC.forced(d, v, idx, k=k)
                    if len(tt):
                        cost = (tt["entry"] * tt["qty"]).abs()
                        rows.append(tt.assign(pct=100 * tt["pnl"] / cost, sig_day=d["days"][d["df"].index.get_indexer(tt["entry_time"]) - 1], sym=s))
            a = pd.concat(rows)
            for per, mm in (("design", a.sig_day < UC.SPLIT), ("validation", a.sig_day >= UC.SPLIT)):
                out[f"{v}|{int(k)}x|{per}"] = {"n": int(mm.sum()), "mean_r": round(float(a[mm].r.mean()), 3), "mean_pct": round(float(a[mm].pct.mean()), 2)}
    json.dump(out, open(C.OUT / "us_costs5.json", "w"), indent=1)
    for k, v in out.items():
        print(k, v)
