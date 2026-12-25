"""Opening Auction Pairs, picks of every day: the reviewer's own models (five draws of the 09:27 miss, 0.19 ATR) and the lab's scores (its own second draw). Keeps the first ten names a side a day with everything a fee or margin sum needs.
Nothing is refitted; code and models are round 22's review."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve().parent; RV = H.parents[1] / "round22/review_ndx_stocks_in_play"; sys.path.insert(0, str(RV))
import numpy as np, pandas as pd, pyarrow.parquet as pq, fit as F, cmp as C
from night import true_price
D = C.D; O = []
def keep(o, rk, tag):
    A = []
    for side in (-1, 1):
        z = o[~o.noshort] if side < 0 else o; r = z.groupby("d")[rk].rank(method="first", ascending=side < 0); z = z[r <= 10].assign(rk=r[r <= 10].astype("int8"), side=side, src=tag); A.append(z[["d", "sym", "side", "rk", "x0", "e", "oc", "sday", "atr", "raw", "adv", "src"]])
    return pd.concat(A)
for yr in range(2013, 2027):
    z = np.load(D / f"day2_{yr}.npz", allow_pickle=True); v = F.load("day2", yr, yr); v = v[v.adv >= 5e7].reset_index(drop=True); o = v[["sym", "d", "adv", "atr", "raw", "gap", "nq", "oc", "sday"]].copy(); o["e"] = v.oc - v.sday
    o["plow"] = pq.read_table(D / "p.parquet", columns=["sym", "d", "plow"], filters=[("d", ">=", pd.Timestamp(f"{yr}-01-01")), ("d", "<", pd.Timestamp(f"{yr+1}-01-01")), ("adv", ">=", 5e7)]).to_pandas().merge(o[["sym", "d"]], on=["sym", "d"], how="right").plow.values
    o["noshort"] = (o.plow <= -.10) | (o.gap <= -.08); E, Q = list(z["E"]), list(z["Q"]); T = (z["f"], z["b"], z["v"])
    def sc(g): X = F.day2_x(v, g); return F.gb_pred(F.codes(X, E), T), F.ridge_pred(F.codes(X, Q), z["w"])
    ok = true_price(o) >= 5; a, b = sc(v.gap.values); m = lambda q: q - pd.Series(q).groupby(o.d.values).transform("mean").values; o["x0"] = (m(a) + m(b)) / 2 * o.atr.values * 1e4
    for i in range(5):
        a, b = sc(v.gap.values + np.random.default_rng(100 * i + yr).normal(size=len(v)) * .19 * v.atr.values); o["m"] = pd.Series(a).groupby(o.d.values).rank(pct=True).values + pd.Series(b).groupby(o.d.values).rank(pct=True).values
        O.append(keep(o[ok & o.nq], "m", f"own{i}"))
    print(yr, len(o), flush=True)
x = C.lab(); x["oc"] = x.c / x.o - 1; x = C.score(x); x = x[(true_price(x) >= 5) & x.nq]; O.append(keep(x, "m2", "lab")); x = pd.concat(O, ignore_index=True); x.to_parquet(H / "data/auc_picks.parquet"); print(len(x), x.d.nunique(), x.groupby("src").size().to_dict())
