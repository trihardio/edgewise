"""Venue Fade: the January choice of one version among 128 is a coin toss; hold the average of the best n instead.  Judged on eleven entry hours and two costs."""
import numpy as np, pandas as pd, pickle
import veto as X
from veto import *
from late import moved, F
def table(E, mult=1.0):
    X.LEG.clear(); return pd.DataFrame({g: X.book2(E, g[1], g[2], g[3], g[4], g[0], None, mult)[0] for g in GRID})
def top(R, n):
    out = []
    for y in range(2022, 2027):
        p = R[:str(y - 1)]; s = (p.mean() / p.std()).replace([np.inf, -np.inf], np.nan).fillna(-9).sort_values(ascending=False, kind="stable"); out.append(R.loc[str(y), s.index[:n]].mean(axis=1))
    return pd.concat(out)
if __name__ == "__main__":
    A = {}; f = pd.read_parquet(D / "fills.parquet")
    for k in (0, -12, -6, -3, -2, -1, 1, 2, 3, 6, 12): A[k] = table(F if k == 0 else moved(k))
    two = table(F, 2.0); pickle.dump({"A": A, "two": two}, open(D / "grid.pkl", "wb"))
    print("n | 00:00 entry | 2x cost | over eleven entry hours: mean, lowest, highest a year; mean Sharpe; mean worst fall")
    for n in (1, 3, 5, 10, 20, 40, 64, 128):
        z = {k: st(top(R, n)) for k, R in A.items()}; c = [v["cagr"] for v in z.values()]; b = top(A[0], n)
        print(n, "|", {k: float(v) for k, v in z[0].items()}, {k: float(v) for k, v in yr(b).items()}, "| 2x", float(st(top(two, n))["cagr"]), "|", round(np.mean(c), 1), min(c), max(c), round(np.mean([v["sh"] for v in z.values()]), 2), round(np.mean([v["dd"] for v in z.values()]), 1), flush=True)
        b.rename("ret").rename_axis("date").to_csv(D / f"top{n}.csv")
    R = A[0]["2022":]; s = pd.Series({g: st(R[g])["sh"] for g in GRID}); print("Sharpe of the 128 versions since 2022: quarters", s.quantile([0, .25, .5, .75, 1]).round(2).tolist(), "above 0:", int((s > 0).sum()))
    g = pd.DataFrame(list(GRID), columns=["ven", "days", "hedge", "stop", "jump"]).assign(s=s.to_numpy()); [print(c, g.groupby(c).s.mean().round(2).to_dict()) for c in g.columns[:5]]
