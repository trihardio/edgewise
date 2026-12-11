"""Reconcile the W3 simulator against the official engine (engine.run) on one simple spec, price-limit rule off.
Spec: recon_spec.yaml (signal = close 4% below the prior close; entry next open; 2.5 ATR stop; 5-bar time exit).
The engine takes one position at a time per stock, so the simulator is run the same way here. Writes reconcile.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[3] / "src"))
import common as C
from edgewise.backtest import engine
from edgewise.strategies.spec import load_spec

panel = C.load_panel()
spec = load_spec(HERE / "recon_spec.yaml")
syms = ["IDX:BBRI", "IDX:TLKM", "IDX:ANTM", "IDX:ADRO", "IDX:PGAS", "IDX:BBNI", "IDX:UNVR", "IDX:INDF", "IDX:MEDC",
        "IDX:ELSA", "IDX:WIKA", "IDX:PTBA", "IDX:INCO", "IDX:LPKR", "IDX:SMGR"]
rows, gaps = [], []
for s in [x for x in syms if x in panel]:
    d = panel[s]
    df = pd.DataFrame({k: d[k] for k in ("open", "high", "low", "close", "volume")},
                      index=pd.to_datetime(d["day"].astype("int64"), unit="D", utc=True))
    df = df[df.index >= "2015-01-01"]
    eng = engine.run(spec, df, s).trades
    S = C.build_stock(s, {k: np.asarray(v) for k, v in d.items()})
    S.lock_dn[:] = False; S.full_dn[:] = False; S.open_arb[:] = False; S.open_ara[:] = False  # engine has no limits
    first = int(np.searchsorted(S.day, C.dnum("2015-01-01")))
    sig = (S.c < np.r_[np.nan, S.c[:-1]] * 0.96)
    mine, busy = [], -1
    for i in range(first, len(S.c) - 1):
        if sig[i] and i + 1 > busy:
            f = C.simulate(S, i, hold=5, last_day=10**9)
            if f.ok:
                mine.append(f); busy = int(np.searchsorted(S.day, f.exit_day))
                # the engine can re-enter on the bar it exits at (exit at the open, then a new signal fills next bar)
    e_days = [(int(t["entry_time"].timestamp() // 86400), round(float(t["r"]), 6), t["reason"]) for t in eng.to_dict("records")]
    m_days = [(f.entry_day, round(f.r, 6), f.reason) for f in mine]
    em = {a: (b, c) for a, b, c in e_days}; mm = {a: (b, c) for a, b, c in m_days}
    both = sorted(set(em) & set(mm))
    dr = [abs(em[k][0] - mm[k][0]) for k in both]
    rows.append({"sym": s, "engine": len(em), "sim": len(mm), "matched": len(both),
                 "max_abs_dR": round(max(dr), 6) if dr else None,
                 "engine_only": [C.dstr(k) for k in sorted(set(em) - set(mm))][:5],
                 "sim_only": [C.dstr(k) for k in sorted(set(mm) - set(em))][:5]})
    gaps += dr
res = {"symbols": rows, "matched_trades": len(gaps), "max_abs_dR": max(gaps) if gaps else None,
       "mean_abs_dR": float(np.mean(gaps)) if gaps else None}
json.dump(res, open(C.OUT / "reconcile.json", "w"), indent=1)
print({k: v for k, v in res.items() if k != "symbols"})
for r in rows:
    print(r["sym"], r["engine"], r["sim"], r["matched"], r["max_abs_dR"], r["engine_only"][:2], r["sim_only"][:2])
