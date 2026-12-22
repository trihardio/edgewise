"""The lab's saved scores in my simulator and panel; its daily returns against mine."""
from sim import *
import sys
LAB = ME.parent / "ml_idx"; z = np.load(LAB / "data/px.npz"); li = pd.DatetimeIndex(z["idx"]); lc = np.array([c[4:] for c in z["cols"]])
L = pd.read_parquet(LAB / "data/long.parquet", columns=["i", "j", "smooth"]); ti = days.get_indexer(li); nj = pd.Index(names).get_indexer(lc); a, b = ti[L.i], nj[L.j]; ok = (a >= 0) & (b >= 0)
pr = lambda v: pd.Series(v).groupby(L.i.to_numpy()).rank(pct=True).to_numpy()
def lab(tag="n", w=.75):
    s = np.full((T, len(names)), np.nan); v = w * np.mean([pr(np.load(LAB / f"data/pred_{tag}_{k}.npy")) for k in ("x20", "x60", "x120", "tr", "trm", "x60m")], 0) + (1 - w) * pr(L.smooth); s[a[ok], b[ok]] = v[ok]; return s
if __name__ == "__main__":
    g = np.load(ME / "data/facts.npz")["br50"]; print("rows matched", round(ok.mean(), 4), "lab sessions not in mine", (ti < 0).sum())
    mine, _ = load("a"); m = days.year >= 2011; x, y = pd.Series(lab()[m].ravel()), pd.Series(mine[m].ravel()); k = x.notna() & y.notna(); print("universe: both", int(k.sum()), "lab only", int((x.notna() & y.isna()).sum()), "mine only", int((x.isna() & y.notna()).sum()), "score corr", round(x[k].corr(y[k]), 3))
    f = lambda n: pd.read_csv(LAB / f"returns_{n}.csv", index_col=0, parse_dates=True).ret
    for nm, K, cl in (("ten", dict(), "neural_rank_book"), ("three", dict(n=3, keep=12, use_gate=False), "neural_three")):
        print(nm, "lab headline ", stat(f(cl)))
        for tag in ("n", "s2", "nd"):
            r = sim(lab(tag), g, **K); print(nm, f"lab scores {tag:3} my sim", stat(r), "corr with lab's daily", round(r.corr(f(cl)), 3), {q: round(float(v), 2) for q, v in r.attrs.items()})
