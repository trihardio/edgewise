"""Engine demo figures for the parsimony-round and baseline survivors; adds rank-bucket R (train and validation)."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, versions as V, checks, search2, spec_io
from engine_report import engine_val
from summarize_val import load

def buckets(P, v):
    out = {}
    tr, _ = checks.trades_in(P, v, "val")
    i = tr["i"]
    x = P.X
    top = [("1-40", x["top40"]), ("41-100", x["top100"] & ~x["top40"]), ("101-150", x["top150"] & ~x["top100"]), ("151-250", x["top250"] & ~x["top150"])]
    for win, w in (("train", P.in_train), ("val", P.in_val)):
        for name, f in top:
            m = f[i] & w[i] & x[v["uni"]][i]
            out[f"{win}:{name}"] = [int(m.sum()), round(float(tr["r"][m].mean()), 3) if m.any() else None]
    return out

if __name__ == "__main__":
    P = V.panel()
    res = []
    for name in ("validation.jsonl", "validation2.jsonl", "validation_base.jsonl"):
        d = load(name)
        g = d[d.ok | d.id.isin(range(200, 210))].sort_values(["id", "man"])
        for _, r in g.iterrows():
            v = json.loads(r.spec)
            row = {"file": name, "id": int(r.id), "man": bool(r.man), "uni": v["uni"], "fam": v["fam"], "buckets": buckets(P, search2.as_tuples(v))}
            if any(c[0] in spec_io.NEEDS_NEW_DSL for c in v["trig"] + v["conf"]):
                row["needs_new_dsl"] = True
            elif name != "validation.jsonl":
                e = engine_val(f"rb-c{r.id}{'m' if r.man else 'p'}", v, P)
                e.pop("years", None)
                row.update({k: e.get(k) for k in ("engine_n", "engine_r", "x2_r", "pf", "win_pct", "demo_pct", "demo_dd", "demo_taken", "demo_skipped", "grade", "score", "coins")})
            res.append(row)
            print(json.dumps(row), flush=True)
    (lib.OUT / "engine_survivors2.json").write_text(json.dumps(res, indent=1))
