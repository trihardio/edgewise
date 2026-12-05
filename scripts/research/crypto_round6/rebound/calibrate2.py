"""More calibration: sim vs the real engine on variants that use each exit mechanic."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, sim, versions as V, spec_io, engine_check as ec

P = V.panel()
base = {"uni": "top100", "qv": 0.0, "trig": [("z20","<",-1.5),("cl",">",0.3),("roc7","<",-15.0)],
        "conf": [("rvol20",">",1.5),("b_roc7","<",-8.0),("rsi14","<",30.0),("b_up200",">",0.5),("wick",">",0.4)], "min": 3,
        "stop": ("low", 0.5), "xr": ("sma", 20), "ts": 20, "tgt": None, "man": None}
vs = {
 "plain_sma10_t10": dict(base, xr=("sma", 10), ts=10),
 "atr2_target_atr2": dict(base, stop=("atr", 2.0), tgt=("atr", 2.0), xr=None, ts=15),
 "pct8_rr3": dict(base, stop=("pct", 8.0), tgt=("rr", 3.0), xr=("sma", 30), ts=30),
 "be05_trail": dict(base, stop=("low", 1.0), man={"breakeven_at_r": 0.5, "trail": {"length": 14, "mult": 3.0, "after_r": 1.5}}),
 "early_rsi": dict(base, xr=("rsi", 55), man={"take_early": {"rule": ("rsi14", ">", 60.0), "min_r": 1.0}, "partials": [{"at_r": 1.0, "pct": 40}, {"at_r": 2.0, "pct": 30}], "breakeven_at_r": 1.0}),
 "dvol_green": dict(base, trig=[("z20","<",-1.5),("roc7","<",-15.0),("green",">",0.5),("dvol30",">",3e6)], stop=("low", 0.0)),
}
spec_dir = lib.OUT / "specs"; spec_dir.mkdir(exist_ok=True)
coins = sorted(set(P.sym))
for name, v in vs.items():
    for cm_name, v_ in (("", v),):
        pass
    p = spec_dir / f"cal-{name}.yaml"
    p.write_text(spec_io.to_yaml(v, f"cal {name}", "calibration", ["calibration only"]))
    t = ec.engine_trades(str(p), coins)
    one = t[~t["x2"]]
    # sim: engine-equivalent (all entries), qv floor handled by the DSL dvol30 rule when present
    v_ = dict(v)
    if any(c[0] == "dvol30" for c in v["trig"]):
        pass
    r = V.run(P, v_, "full", 1.0, engine_equiv=True)
    ft = pd.DataFrame({"sym": P.sym[r["i"]], "entry_time": P.t[r["i"]], "r": r["r"]})
    m = ft.merge(one[["symbol", "entry_time", "r"]], left_on=["sym", "entry_time"], right_on=["symbol", "entry_time"], how="outer", suffixes=("_f", "_e"), indicator=True)
    both = m[m["_merge"] == "both"]
    d = (both["r_f"] - both["r_e"]).abs()
    print(f"{name}: engine {len(one)} sim {len(ft)} matched {len(both)} only_eng {(m._merge=='right_only').sum()} only_sim {(m._merge=='left_only').sum()} max|dR| {d.max():.1e} meanR eng {one['r'].mean():.4f} sim {ft['r'].mean():.4f}")
