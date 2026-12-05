"""Ablation of the finalist 1013658 (train and validation, engine-equivalent, same exits)."""
import json, copy, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, evalr, versions as V
P = V.panel()
v0 = next(json.loads(ln)["v"] for ln in open(lib.OUT / "validation_all.jsonl") if json.loads(ln)["id"] == 1013658)
def show(name, v):
    out = []
    for win in ("train", "val"):
        tr, m = checks.trades_in(P, v, win)
        s = evalr.full_stats(P, tr, m, (lib.CUT - lib.VAL_START).days / 365.25 if win == "val" else 4.83)
        out.append(f"{win}: n={s.get('n')} r={s.get('r', float('nan')):.3f} win={s.get('win', 0):.1f} t={s.get('t', float('nan')):.2f}")
    print(f"{name:40s}", " | ".join(out), flush=True)
show("1013658 as frozen", v0)
def mod(**kw):
    v = copy.deepcopy(v0)
    for k, x in kw.items():
        v[k] = x
    return v
show("no BTC>50d gate", mod(conf=[v0["conf"][1]], min=1))
show("no close-location condition", mod(conf=[v0["conf"][0]], min=1))
show("neither", mod(conf=[], min=0))
show("z180 < -1.5", mod(trig=[["zb180", "<", -1.5]]))
show("z180 < -2.5", mod(trig=[["zb180", "<", -2.5]]))
show("z120 < -2 (window step)", mod(trig=[["zb120", "<", -2.0]], xr=["f", "zb120", ">", 0.5]))
show("own drawdown hh100<-0.5 instead of ratio", mod(trig=[["hh100", "<", -0.5]], xr=None))
show("own roc30<-30 instead of ratio", mod(trig=[["roc30", "<", -30.0]], xr=None))
show("ratio vs basket20 z60<-2 (other leg)", mod(trig=[["zk60", "<", -2.0]], xr=["f", "zk60", ">", 0.5]))
for u in ("top40", "top100", "perp"):
    show(f"same rules, universe {u}", mod(uni=u))
