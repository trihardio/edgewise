"""Ablation of the finalist 55980: same exits, drop or swap the relative condition (train and validation, engine-equivalent)."""
import json, copy, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, evalr, versions as V
P = V.panel()
v0 = None
for ln in open(lib.OUT / "validation.jsonl"):
    d = json.loads(ln)
    if d["id"] == 55980:
        v0 = d["v"]; break
def stats(v, win):
    tr, m = checks.trades_in(P, v, win)
    yrs = (lib.CUT - lib.VAL_START).days / 365.25 if win == "val" else 4.83
    s = evalr.full_stats(P, tr, m, yrs)
    return s
def show(name, v):
    out = []
    for win in ("train", "val"):
        s = stats(v, win)
        out.append(f"{win}: n={s.get('n')} r={s.get('r', float('nan')):.3f} win={s.get('win', 0):.1f} t={s.get('t', float('nan')):.2f}")
    print(f"{name:34s}", " | ".join(out), flush=True)
show("55980 (ETH ratio 100d high)", v0)
for name, trig0, xr0 in (("no ratio condition", None, None), ("BTC ratio 100d high", "ddb100", "ddb50"), ("ETH ratio 50d high", "dde50", "dde50"),
                         ("basket20 ratio 100d high", "ddk100", "ddk50"), ("basket40 ratio 100d high", "ddK100", "ddK50"), ("ETH ratio 20d high", "dde20", "dde20")):
    v = copy.deepcopy(v0)
    v["trig"] = [v0["trig"][1]] if trig0 is None else [[trig0, ">", -0.0005], v0["trig"][1]]
    v["xr"] = None if xr0 is None else ["f", xr0, "<", -0.2]
    show(name, v)
for u in ("top40", "top100", "perp"):
    v = copy.deepcopy(v0); v["uni"] = u
    show(f"same rules, universe {u}", v)
