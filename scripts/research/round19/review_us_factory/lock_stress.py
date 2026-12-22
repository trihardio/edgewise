"""How few trades carry the lock-up chain, and what is left without them."""
import warnings; warnings.filterwarnings("ignore")
import pickle, numpy as np, pandas as pd
import lock_book as lb
from lock_book import *
C = pd.read_pickle(O / "cands.pkl"); B = [sim(C, v) for v in VERS]; pickle.dump(B, open(O / "B.pkl", "wb")); s, Y, pk, out = chain(B)
pd.DataFrame({"date": days[yr >= 2014], "ret": out[yr >= 2014].round(6)}).to_csv(O / "own_lock.csv", index=False)
rows = []
for y, vs in pk.items():
    for v in vs:
        g = []; sim(C, v, log=g); rows += [(y, a, str(b)[:10], str(e)[:10], -r) for a, b, e, r, _ in g if int(str(b)[:4]) == y]
G = pd.DataFrame(rows, columns=["y", "tk", "ent", "ex", "r"]); i0 = np.searchsorted(days, np.array(G.ent.tolist(), "datetime64[D]")); i1 = np.searchsorted(days, np.array(G.ex.tolist(), "datetime64[D]")); cu = np.cumsum(np.log1p(hr)); G["net"] = G.r + np.expm1(cu[i1] - cu[i0]) - .004 - .25 * (days[i1] - days[i0]).astype(int) / 365
Q = G.groupby(["y", "tk"]).net.agg(["mean", "size"]).reset_index(); Q["w"] = Q["mean"] * Q["size"] / 5; mo = G.groupby(G.ent.str[:7]).net.mean()
print("distinct stocks traded", len(Q), Q.groupby("y").size().to_dict()); print("mean net per stock", Q["mean"].mean().round(4), "median", Q["mean"].median().round(4), "win", (Q["mean"] > 0).mean().round(2), "entry months", len(mo), "t by month", round(mo.mean() / mo.std() * len(mo) ** .5, 2))
post = Q[Q.y >= 2022]; print("2022 on", len(post), post["mean"].mean().round(4), "t", round(post["mean"].mean() / post["mean"].std() * len(post) ** .5, 2))
top = Q.sort_values("w", ascending=False).tk.tolist(); print("top 10", top[:10])
for k in (3, 5, 10): C1 = C[~C.tk.isin(top[:k])]; print("without best", k, "stocks (versions chosen as before)", st(np.where(yr >= 2014, sum(np.where(yr == y, np.mean([sim(C1, v) for v in vs], 0), 0) for y, vs in pk.items()), 0), yr >= 2014))
r = out[yr >= 2014]; b = hr[yr >= 2014]; print("beta to IWM", round(np.cov(r, b)[0, 1] / b.var(), 2), "2022 on", st(out, yr >= 2022), "ex 2019-21", st(out, (yr >= 2014) & ((yr < 2019) | (yr > 2021))))
top1 = [k for k, v in enumerate(VERS) if v[2] in ("big", "all")]; s2, Y2, p2, o2 = chain([B[k] for k in top1], vers=[VERS[k] for k in top1]); print("without the 30% gain filter", s2, Y2)
pd.DataFrame({"date": days[yr >= 2014], "ret": o2[yr >= 2014].round(6)}).to_csv(O.parent / "returns_lockup_no_gain_filter.csv", index=False)
