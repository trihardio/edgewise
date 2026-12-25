"""IDX picks, the four learned scores (24 facts of newrank.py, as shipped): many refits of every January instead of two seeds of one.
Each refit takes another seed and another third of the days. Also last year's and the year before's forests on this year's rows. -> data/refit_<Y>.npz (rows x refits, 4 goals)"""
import sys, time
from common import H, RES
P0 = RES / "round22/picks_idx"; sys.path.insert(0, str(P0)); sys.argv = ["lean.py"]
import numpy as np, pandas as pd
src = (P0 / "lean.py").read_text(encoding="utf-8"); src = src.split("def walk()")[0]
exec(src, globals())                       # its rows(), goals(), fit() and settings, nothing else is run
NS = 12
if __name__ == "__main__":
    t0 = time.time(); u, X = rows(); Y4 = goals(u); ok = u.f20.notna().to_numpy(); i = u.i.to_numpy(); print("rows", len(u), "facts", X.shape[1], round(time.time() - t0), "s", flush=True)
    a_ = lambda Y: days.searchsorted(pd.Timestamp(Y, 1, 1))
    for Y in range(2012, 2027):
        f = H / f"data/refit_{Y}.npz"
        if f.exists(): continue
        te = np.flatnonzero((i >= a_(Y)) & (i < a_(Y + 1))); la = np.flatnonzero((i >= a_(Y + 1)) & (i < a_(Y + 3))); o = {}
        for k, (ob, y) in Y4.items():
            A, B = np.zeros((NS, len(te)), "float32"), np.zeros((2, len(la)), "float32")
            for sd in range(NS):
                tr = np.flatnonzero(ok & (i < a_(Y) - 22) & (i % 3 == (0 if sd < 2 else sd % 3))); m = fit(X, y, ob, tr, sd); A[sd] = m.predict(X.iloc[te], raw_score=True)
                if sd < 2 and len(la): B[sd] = m.predict(X.iloc[la], raw_score=True)
            o[k], o[k + "_late"] = A, B.mean(0)
        np.savez(H / "data/tmp.npz", te=te, la=la, **o); (H / "data/tmp.npz").rename(f); print(Y, round(time.time() - t0), "s", flush=True)
