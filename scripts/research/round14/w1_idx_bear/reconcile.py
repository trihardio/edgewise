"""Reconcile this folder's simulator (common.simulate) against the official engine on round 13 W3's recon_spec.yaml
(close 4% below the prior close; next open; 2.5 ATR stop; 5-session time exit), limits off, one position at a time,
14 liquid stocks on 2015-2026 and on 2005-2014 (the years with copied opens). Writes out/reconcile.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
from regime_table import stock_frame  # noqa: E402

from edgewise.backtest import engine  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

spec = load_spec(C.ROOT / "scripts/research/idx_round13/w3_events/recon_spec.yaml")
SYMS = ["IDX:BBRI", "IDX:BBCA", "IDX:BMRI", "IDX:TLKM", "IDX:ASII", "IDX:ADRO", "IDX:ANTM", "IDX:UNVR", "IDX:INDF",
        "IDX:PGAS", "IDX:PTBA", "IDX:SMGR", "IDX:BBNI", "IDX:INCO"]
res = {}
for a, b in (("2005-01-01", "2014-12-31"), ("2015-01-01", "2026-12-11")):
    diffs, eng_only, sim_only, n = [], 0, 0, 0
    for s in SYMS:
        d = C.panel()[s].loc[a:b]
        df = stock_frame(s, d)
        et = engine.run(spec, df, s).trades
        S = C.build_stock(s, d)
        sig = np.r_[False, S.c[1:] < S.c[:-1] * 0.96]
        sim, busy = {}, -1
        for i in np.flatnonzero(sig):
            if i <= busy:
                continue
            f = C.simulate(S, int(i), hold=5, stop_atr=2.5, limits_on=False)
            if f.ok:
                sim[C.dstr(f.entry_day)] = f.r
                busy = f.exit_pos - 1  # a new signal on the exit bar's eve fills at the exit open, as the engine
        eng = {str(t.date()): float(r) for t, r in zip(et["entry_time"].dt.tz_convert(None), et["r"])
               if t.tz_localize(None) < pd.Timestamp(b)}
        both = sorted(set(sim) & set(eng))
        diffs += [abs(sim[k] - eng[k]) for k in both]
        eng_only += len(set(eng) - set(sim))
        sim_only += len(set(sim) - set(eng))
        n += len(both)
    res[f"{a[:4]}-{b[:4]}"] = {"matched": n, "mean_abs_dr": round(float(np.mean(diffs)), 5) if diffs else None,
                               "max_abs_dr": round(float(np.max(diffs)), 4) if diffs else None,
                               "engine_only": eng_only, "sim_only": sim_only}
C.OUT.mkdir(exist_ok=True)
(C.OUT / "reconcile.json").write_text(json.dumps(res, indent=1))
print(res)
