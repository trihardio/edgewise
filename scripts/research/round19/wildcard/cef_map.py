"""Which discount facts pay? Top fifth against the average fund; signal at close t (NAV of t), bought at close t+1. Gross and net of 0.20% a side."""
from cef_lib import *
X = panel(); C, N, A, O, V = (X[k] for k in ("C", "N", "A", "O", "V")); N = N.ffill(limit=5); q = (C / N - 1); jump = (np.log(N).diff() - np.log(C).diff()).abs() > .25; q = q.where(q.abs() < .45).mask(jump.rolling(250, min_periods=1).max() > 0)
r = A.pct_change(fill_method=None).clip(-.4, .4); usd = (C * V).rolling(60, min_periods=30).median(); ok = (usd > 5e5) & q.notna() & (q.rolling(250, min_periods=120).count() >= 120)
na = X["NA"].ffill(limit=5); F = {f"z{n}": -(q - q.rolling(n, min_periods=int(n * .6)).mean()) / q.rolling(n, min_periods=int(n * .6)).std() for n in (20, 60, 120, 250)}
F["dev60"] = q.rolling(60, min_periods=40).mean() - q; F["dev250"] = q.rolling(250, min_periods=150).mean() - q; F["disc"] = -q; F["chg5"] = q.shift(5) - q; F["chg1"] = q.shift(1) - q; F["rev5"] = -A.pct_change(5, fill_method=None); F["navmom"] = na.pct_change(60, fill_method=None); F["dev60+disc"] = F["dev60"] - .2 * q
if __name__ == "__main__":
    print("eligible", ok.sum(axis=1).groupby(ok.index.year).mean().round().to_dict()); b = r.where(ok.shift(2, fill_value=False)).mean(axis=1); print("average fund, % a year", (100 * b.groupby(b.index.year).sum()).round().astype(int).to_dict()); sr = lambda x: x.mean() / x.std() * 252 ** .5
    for k, f in F.items():
        f = f.where(ok); rk = f.rank(axis=1, pct=True)
        for H in (1, 5, 20):
            w = (rk > .8).astype(float); w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0).rolling(H).mean(); W = w.shift(2); g = (W * r).sum(axis=1) - b; c = W.diff().abs().sum(axis=1) * .002; n = (g - c)["2001":]; g = g["2001":]
            print(f"{k:10} H{H:2} gross {252*g.mean()*100:5.1f} sr{sr(g):5.2f} net {252*n.mean()*100:6.1f} sr{sr(n):5.2f} turn{252*W.diff().abs().sum(axis=1).mean()/2:5.0f} | " + " ".join(f"{a}:{252*100*v.mean():+.1f}" for a, v in n.groupby(pd.cut(n.index.year, [2000, 2006, 2010, 2015, 2019, 2022, 2026], labels=["01-06", "07-10", "11-15", "16-19", "20-22", "23-26"]))))
