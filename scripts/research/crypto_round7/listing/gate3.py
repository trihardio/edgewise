"""Family G stage 2: validation of the best training age gates on Donchian v3 / Crash Rebound v2 (real-engine trades).
Selection (fixed): per parent, the 8 gates with the highest training t among those that raise training t above the ungated
parent's and keep n >= 40 trades. Checks as in val.py; random checks draw ungated parent trades instead (any day: same coin,
another parent trade in the window; same day: another coin's parent trade the same entry day), 200 draws, equal count."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, sim, gate2

EPOCH = gate2.EPOCH
V0 = (lib.VAL_START - EPOCH).days; V1 = (lib.VAL_END - EPOCH).days
tr = pd.DataFrame([json.loads(l) for l in open(lib.OUT / "gate_train.jsonl")])
P = sim.Panel()
out = []
rng = np.random.default_rng(7)
def tstat(t):
    g = t.groupby("day").r.mean()
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) >= 3 and g.std(ddof=1) > 0 else float("nan")
for pk, (path, hold) in gate2.PARENTS.items():
    t = gate2.trades_with_age(P, path)
    t = t[(t.day >= V0) & (t.day <= V1)]
    t1, t2 = t[~t.x2], t[t.x2]
    x = tr[(tr.parent == pk)]
    base_t = float(x[x.gate.isna()].t.iloc[0])
    g = x[x.gate.notna() & (x.n >= 40) & (x.t > base_t)].sort_values("t", ascending=False).head(8)
    cands = [None] + [r for r in g.gate]
    for gate in cands:
        m1 = np.ones(len(t1), bool) if gate is None else gate2.gate_mask(t1, gate).to_numpy()
        m2 = np.ones(len(t2), bool) if gate is None else gate2.gate_mask(t2, gate).to_numpy()
        s1, s2 = t1[m1], t2[m2]
        if len(s1) < 5:
            continue
        r = s1.r.to_numpy(); yrs = s1.entry_time.dt.year
        py = {int(y): (int((yrs == y).sum()), round(float(s1.r[yrs == y].mean()), 3)) for y in sorted(set(yrs))}
        rec = {"parent": pk, "gate": gate, "n": len(s1), "days": int(s1.day.nunique()), "avg_r": round(float(r.mean()), 4), "win": round(100*(r>0).mean(), 1),
               "t": round(tstat(s1), 3), "r2x": round(float(s2.r.mean()), 4) if len(s2) else None, "by_year": py,
               "years_ok": all(py.get(y, (0, 0))[0] >= 3 and py[y][1] > 0 for y in (2022, 2023, 2024))}
        top = s1.groupby("symbol").r.sum().nlargest(3).index; rec["wo_best3_coins"] = round(float(s1[~s1.symbol.isin(top)].r.mean()), 4)
        mon = s1.entry_time.dt.strftime("%Y-%m"); topm = s1.groupby(mon).r.sum().nlargest(3).index
        rec["wo_best3_months"] = round(float(s1[~mon.isin(topm)].r.mean()), 4)
        if gate is not None:
            nbs = []
            for dN in (-1, 1):
                k = gate2.NS.index(gate["N"]) + dN
                if 0 <= k < len(gate2.NS):
                    gg = {**gate, "N": gate2.NS[k]}; mm = gate2.gate_mask(t1, gg).to_numpy()
                    nbs.append(float(t1[mm].r.mean()) if mm.sum() >= 5 else float("nan"))
            rec["nb_ok"] = bool(all(x > 0 for x in nbs if x == x)) and len(nbs) > 0
        # random checks from the ungated parent trades
        pool_sym = {s: g_.r.to_numpy() for s, g_ in t1.groupby("symbol")}
        pool_day = {d: g_ for d, g_ in t1.groupby("day")}
        res = {}
        for name in ("any", "same"):
            means = []
            for _ in range(200):
                pk_r = []
                for s, d in zip(s1.symbol, s1.day):
                    if name == "any":
                        pool = pool_sym[s]
                    else:
                        gd = pool_day[d]; pool = gd[gd.symbol != s].r.to_numpy()
                    if len(pool):
                        pk_r.append(pool[rng.integers(len(pool))])
                if pk_r:
                    means.append(np.mean(pk_r))
            res[f"{name}_pct"] = round(100 * float((np.asarray(means) < r.mean()).mean()), 1)
        rec.update(res)
        out.append(rec)
        print(pk, "base" if gate is None else gate, {k: rec[k] for k in ("n","days","avg_r","win","t","r2x","years_ok","wo_best3_coins","wo_best3_months","any_pct","same_pct")}, rec.get("nb_ok"))
with open(lib.OUT / "gate_val.jsonl", "w") as fh:
    for r in out: fh.write(json.dumps(r, default=str) + "\n")
