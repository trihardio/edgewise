"""Inputs of my rebuild: the six books at 1x and 2x costs, January weights 2022 to 2027, the plan table, dense residual days. Shared simulator of round 22, not the lab's code."""
import sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round22/portfolio"))
from mix22 import *
B = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", "fresh_d"]
R, R2, T, D = data(); O = H / "data"
R[B].to_parquet(O / "b1.parquet"); R2[B].to_parquet(O / "b2.parquet"); D[B].to_parquet(O / "dense.parquet"); T.loc[B].to_csv(O / "plan.csv")
W = {}
for fc in (1., 2.):
    for y in range(2022, 2028):
        w, m = alloc(R, y, B, C40, fc, 1.); W[f"{fc:.0f}_{y}"] = dict(w=w.to_dict(), m=m.to_dict())
json.dump(W, open(O / "weights.json", "w"), indent=1)
for fc in (1., 2.):
    x = chain(R, B, C40, fc, 1.); x2 = chain(R2, B, C40, fc, 1.); print(fc, summ(x), summ(x2)["yr"]); w, m = alloc(R, 2027, B, C40, fc, 1.); print((100 * w).round(1).to_dict(), m.round(3).to_dict())
    print("lab forward", forward(D, T, w, m, 1.))
print(T.loc[B].round(2).to_string()); print("cash", CASH, FIN, FLOOR, {b: CRASH.get(b) for b in B}); print(R.index[R.index.duplicated()].size, D.index[0], D.index[-1])
