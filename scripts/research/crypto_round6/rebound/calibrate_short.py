from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, versions as V, spec_io, engine_check as ec
P = V.panel()
base = {"side": "short", "uni": "top100", "qv": 0.0, "trig": [("roc7", ">", 30.0), ("z20", ">", 2.0), ("rsi14", ">", 70.0)],
        "conf": [("rvol20", ">", 1.5), ("uwick", ">", 0.3), ("b_up200", ">", 0.5)], "min": 2, "stop": ("high", 0.5), "xr": ("sma", 20), "ts": 20, "tgt": None, "man": None}
vs = {"short_plain": base,
      "short_atr_tgt": dict(base, stop=("atr", 2.0), tgt=("atr", 2.0), xr=None, ts=10),
      "short_managed": dict(base, trig=[("roc7", ">", 20.0), ("z20", ">", 1.5)], man={"partials": [{"at_r": 1.0, "pct": 40}], "breakeven_at_r": 0.5, "lock": [{"at_r": 2.0, "to_r": 0.5}], "trail": {"length": 14, "mult": 3.0, "after_r": 1.5}}),
      "short_early": dict(base, trig=[("roc7", ">", 20.0), ("z20", ">", 1.5)], man={"take_early": {"rule": ("rsi14", "<", 45.0), "min_r": 0.5}})}
coins = sorted(set(P.sym))
for name, v in vs.items():
    p = lib.OUT / "specs" / f"cal-{name}.yaml"
    p.write_text(spec_io.to_yaml(v, f"cal {name}", "calibration", ["calibration"]))
    t = ec.engine_trades(str(p), coins)
    for cm, x2 in ((1.0, False), (2.0, True)):
        e = t[t["x2"] == x2]
        r = V.run(P, v, "full", cm, engine_equiv=True)
        ft = pd.DataFrame({"sym": P.sym[r["i"]], "entry_time": P.t[r["i"]], "r": r["r"]})
        m = ft.merge(e[["symbol", "entry_time", "r"]], left_on=["sym", "entry_time"], right_on=["symbol", "entry_time"], how="outer", suffixes=("_f", "_e"), indicator=True)
        both = m[m["_merge"] == "both"]
        print(name, "2x" if x2 else "1x", f"engine {len(e)} sim {len(ft)} matched {len(both)} max|dR| {(both.r_f - both.r_e).abs().max():.1e} meanR eng {e.r.mean():.4f} sim {ft.r.mean():.4f}")
