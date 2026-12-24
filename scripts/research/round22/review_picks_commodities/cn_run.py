"""China: rank facts, own simulator. Prints every fact alone and the fixed trio the lab says led every year; the yearly Western choice comes from w_choice.json when it exists."""
import json, numpy as np, pandas as pd
from pathlib import Path
from sim import *
H = Path(__file__).resolve().parent
Z = pd.read_pickle(H / "data/cn_mine.pkl"); f = lambda k: pd.DataFrame({p: z[k] for p, z in Z.items()}).sort_index()
r, rn, ca, px, tk = f("r").astype(float), f("rn").astype(float), f("carry").astype(float), f("px").astype(float), f("tick").astype(float)
ok = f("vol").astype(float).rolling(20, min_periods=20).mean() >= 10000
lock, roll = f("lock"), f("roll"); lock = lock.where(lock.notna(), True).astype(bool); roll = roll.where(roll.notna(), False).astype(bool)
cost = (tk / px + 1e-4).ffill()
F = facts(r, rn, ca); pd.to_pickle(dict(r=r, F=F, ok=ok, cost=cost, lock=lock, roll=roll), H / "data/cn_facts.pkl")
print("products counted by year", ok.sum(axis=1).groupby(ok.index.year).mean().round(0).to_dict()); print("cost a side bps, median by product", (1e4 * cost[ok].median()).round(1).describe()[["min", "50%", "max"]].to_dict())
def book(names, **k):
    S = sum(rank(F[n].where(ok & r.notna())).fillna(0) for n in names); S = S.where(S.abs() > 0)
    y, t, W = run(scale(weights(S, r), r), r, cost, roll, lock, **k); return y["2019-07-17":], t, W
if __name__ == "__main__":
    for n in F:
        y, t, _ = book([n]); s, yy = stats(y) if y.std() > 0 else ({}, ""); print(f"{n:26s}", s, "turn", round(t, 1), yy)
    trio = ["front against next 252", "trend 252 over risk", "near high 252"]
    y, t, _ = book(trio); print("lab's leading trio", *stats(y)); y2, *_ = book(trio, k=2.); print("  2x", stats(y2)[0])
    h = pd.DataFrame(np.where(ok, 1., np.nan), ok.index, ok.columns); y, t, _ = run(scale(weights(h, r), r), r, cost, roll, lock); print("hold everything", *stats(y["2019-07-17":]))
