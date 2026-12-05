from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib

def load(name="validation.jsonl"):
    rows = []
    for ln in open(lib.OUT / name):
        d = json.loads(ln); v = d["v"]; va = d.get("val", {}); tr = d.get("train_equiv", {}); ra = d.get("rand") or {}; nb = d.get("nb") or {}
        by = va.get("by_year", {})
        rows.append({"id": d["id"], "man": d["managed"], "fam": v["fam"], "uni": v["uni"], "n_tr": tr.get("n"), "r_tr": tr.get("r"),
                     "n": va.get("n"), "days": va.get("days"), "ev": va.get("ev_n"), "py": va.get("per_yr"), "win": va.get("win"), "be": va.get("be"),
                     "r": va.get("r"), "r2": va.get("r_x2"), "pf": va.get("pf"), "t": va.get("t"), "t_ev": va.get("t_ev"),
                     "w3c": va.get("r_wo3c"), "w3m": va.get("r_wo3m"), "w3cm": va.get("r_wo3cm"), "dd95": va.get("mc_dd95"),
                     "y_min": min((x[1] for x in by.values()), default=np.nan), "any": ra.get("any_day"), "same": ra.get("same_day"),
                     "nb_min": nb.get("min"), "nb_pos": nb.get("pos"), "nb_n": nb.get("n"), "spec": json.dumps(v)})
    d = pd.DataFrame(rows)
    d["ok_rand"] = (d["any"] >= .95) & (d["same"] >= .95)
    d["ok"] = (d.ok_rand & (d.t >= 2.5) & (d.y_min > 0) & (d.nb_min > 0) & (d.w3c > 0) & (d.w3m > 0) & (d.r2 > 0) & (d.n_tr + d.n >= 100))
    return d

if __name__ == "__main__":
    d = load(sys.argv[1] if len(sys.argv) > 1 else "validation.jsonl")
    print(len(d), "versions; any>=.95:", (d["any"] >= .95).sum(), "same>=.95:", (d["same"] >= .95).sum(), "t>=2.5:", (d.t >= 2.5).sum(), "yrs>0:", (d.y_min > 0).sum(),
          "nb>0:", (d.nb_min > 0).sum(), "w3c>0 & w3m>0:", ((d.w3c > 0) & (d.w3m > 0)).sum(), "r2>0:", (d.r2 > 0).sum(), "ALL:", d.ok.sum())
    print("val r>0:", (d.r > 0).sum(), " median val r", round(d.r.median(), 3), " median train r", round(d.r_tr.median(), 3))
    cols = ["id", "man", "fam", "uni", "n_tr", "n", "days", "ev", "py", "win", "be", "r", "r2", "t", "t_ev", "w3c", "w3m", "y_min", "any", "same", "nb_min"]
    print(d.sort_values("same", ascending=False).head(25)[cols].round(2).to_string(index=False))
