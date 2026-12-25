"""Panel once, saved: dollar returns of all books at 1x and 2x costs, plan table, dense 2016-26 days, January weights, invested shares."""
import sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round22/portfolio"))
import mix22 as M
R, R2 = M.load(1), M.load(2); (H / "data").mkdir(exist_ok=True)
R.to_parquet(H / "data/R1.parquet"); R2.to_parquet(H / "data/R2.parquet")
T = M.plan(R); T.to_parquet(H / "data/plan.parquet"); D = M.dense(R, M.N6); D.to_parquet(H / "data/dense.parquet")
print(R.shape, R.index[0], R.index[-1]); print(T.loc[M.N6].round(3).to_string())
for y in range(2022, 2028):
    w, m = M.alloc(R, y, M.N6, M.C40); print(y, w.round(3).to_dict(), m.round(3).to_dict())
print(R.loc["2022":"2026-11-30", M.N6].rolling(5).sum().corr().round(2).to_string())
