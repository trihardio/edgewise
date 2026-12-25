"""Everything the account simulator needs, small: Filing Drift events with the dead in (score over .97), daily returns of the names used, Report Day candidates, Engine A weights and legs on the same calendar -> data/acct.npz"""
import sys, numpy as np, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(H.parents[1] / "round22/review_us_dead")); from fdlib import *
E = table("new", np.load(W / "grand9_new_drop.npy")); ag = age(E["j"], E["i"]); k = np.flatnonzero(E["ok"] & (E["sc"] > .97) & (E["mc"] >= 5e7) & (E["mc"] < 2e9) & (yr[np.maximum(E["i"], 0)] >= 2014)); k = k[np.lexsort((-E["sc"][k], E["i"][k]))]
J, c = np.unique(E["j"][k], return_inverse=True); R = np.zeros((T, len(J)), "f4"); Rn = np.load(W / "Rs_new.npy", mmap_mode="r")
for q, j_ in enumerate(J): R[:, q] = np.nan_to_num(Rn[:, j_])
z = np.load(RS / "round22/us_books_2/data/eng.npz"); d = z["d"].astype("datetime64[D]"); print("engine", {q: z[q].shape for q in z.files}, d[[0, -1]], [str(x) for x in z["cols"]])
ix = pd.Series(np.arange(len(d)), d).reindex(days); print("sessions without an engine row from 2014", int((ix.isna().values & (yr >= 2014)).sum()), days[ix.isna().values & (yr >= 2014)][:5]); g = ix.fillna(-1).astype(int).values
out = {q: np.where((g >= 0)[:, None] if z[q].ndim > 1 else g >= 0, z[q][g], 0).astype("f4") for q in ("W", "ON", "ID")}
np.savez(H / "data/acct.npz", R=R, c=c, i=E["i"][k], eo=E["eo"][k], hc=E["hc"][k], sc=E["sc"][k], mc=E["mc"][k], age=ag[k], J=J, **{"e" + q: v for q, v in out.items()}, days=days, iwm=iwm, iwo=iwo, spy=spy, TB=TB); print("events", len(k), "names", len(J))
r = E; print("no opening price", np.isnan(E["eo"][k]).mean().round(3))
