"""Extra validation-window checks of the two chosen versions: other random seeds, neighbour list, concentration."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, evalr, neighbors as NB, search2, versions as V
from summarize_val import load

PICK = {"F1": ("validation2.jsonl", 142, True), "F2": ("validation2.jsonl", 124, False)}

def get(name, cid, man):
    d = load(name)
    r = d[(d.id == cid) & (d.man == man)].iloc[0]
    return json.loads(r.spec)

if __name__ == "__main__":
    P = V.panel()
    res = {}
    for k, (fn, cid, man) in PICK.items():
        v = search2.as_tuples(get(fn, cid, man))
        out = {"spec": json.loads(json.dumps({a: b for a, b in v.items()}, default=list))}
        out["seeds"] = {s: {kk: round(x, 3) for kk, x in checks.random_checks(P, v, 200, s).items()} for s in (7, 11, 13, 17)}
        tr, m = checks.trades_in(P, v, "val")
        i, r = tr["i"][m], tr["r"][m]
        # concentration: best 3 entry days and best 3 months share of total R
        day_sum = {}
        for d_, x in zip(P.day[i], r):
            day_sum[d_] = day_sum.get(d_, 0) + x
        top_days = sorted(day_sum.values(), reverse=True)[:3]
        mon = {}
        for mm, x in zip(P.month[i], r):
            mon[mm] = mon.get(mm, 0) + x
        out["total_R"] = float(r.sum())
        out["top3_day_R_share"] = float(sum(top_days) / r.sum())
        out["top3_month_R"] = {a: round(b, 1) for a, b in sorted(mon.items(), key=lambda z: -z[1])[:3]}
        out["months_pos"] = [int(sum(1 for x in mon.values() if x > 0)), len(mon)]
        # half-years
        h = np.array([f"{y}H{1 if int(mm[5:]) <= 6 else 2}" for y, mm in zip(P.year[i], P.month[i])])
        out["half_year"] = {x: [int((h == x).sum()), round(float(r[h == x].mean()), 3)] for x in sorted(set(h))}
        # neighbours with their R
        nbs = []
        for w in NB.neighbors(json.loads(json.dumps(out["spec"], default=list))):
            wt = search2.as_tuples(w)
            t2, m2 = checks.trades_in(P, wt, "val")
            nbs.append(round(float(t2["r"][m2].mean()), 3) if m2.any() else None)
        out["nb_r"] = nbs
        out["train"] = {a: (round(b, 3) if isinstance(b, float) else b) for a, b in checks.train_stats_equiv(P, v).items()}
        res[k] = out
        print(k, json.dumps({a: b for a, b in out.items() if a not in ("spec", "nb_r", "train")}), "nb min", min(x for x in nbs if x is not None), "n_nb", len(nbs))
    (lib.OUT / "finalist_checks.json").write_text(json.dumps(res, indent=1, default=float))
