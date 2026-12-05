"""Check 1: our feature pipeline + engine reproduces the app's own strategy-file run (v2, v5; BTC, ETH, SOL; 1h; training).
Check 2: running the engine on entry windows only gives the same trades as the whole frame."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core, data as D, versions as V

V2 = {"tf": "1h", "side": "both", "sweep": {"flags": ["swl3"], "lb": 12}, "cisd": {"flags": ["cb2"], "lb": 6}, "poi": ["ob_bull", "fvg_bull", "dem"],
      "conf": ["disc", "fib_up>=0.5", "ses_london|ses_ny_am", "e200>0"], "min_conf": 1,
      "stop": {"kind": "swept", "L": 12, "k": 0.1}, "rr": 2.5, "tstop": 48, "manage": {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1}}
V5 = {**V2, "min_conf": 3}
V3 = {**V2, "stop": {"kind": "nbar", "L": 4, "k": 0.1}, "rr": 3, "manage": None}
V4 = {**V3, "manage": {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1}}
lo, hi = D.START, D.TRAIN_END
if __name__ == "__main__":
    import baseline as B
    for name, v, spec in (("v2", V2, "ict-sweep-cisd-poi-v2.yaml"), ("v5", V5, "ict-sweep-cisd-poi-v5.yaml"),
                          ("v3", V3, "ict-sweep-cisd-poi-v3.yaml"), ("v4", V4, "ict-sweep-cisd-poi-v4.yaml")):
        for sym in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
            u = {sym: {f"{m:%Y-%m}" for m in pd.date_range("2019-09-01", "2024-06-01", freq="MS")}}
            a = V.trades(v, u, lo, hi, compress=True)
            b = V.trades(v, u, lo, hi, compress=False)
            ref = B.run(str(B.ST / spec), sym, lo, hi)
            ref = ref[ref["entry_time"] >= lo]
            same = (len(a) == len(b)) and (a.empty or ((a["entry_time"].values == b["entry_time"].values).all() and abs(a["r"].values - b["r"].values).max() < 1e-12))
            print(f"{name} {sym}: ours n={len(a)} mean_r={a['r'].mean():.4f} | full-frame n={len(b)} identical={same} | app-spec run n={len(ref)} mean_r={ref['r'].mean():.4f}", flush=True)
