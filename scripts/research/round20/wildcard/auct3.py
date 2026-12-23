"""Auction clock, long history. Days before and after 10 to 30 year Treasury auctions since 1979. 1979-2002 from the 10 and 30 year yields (never used by any lab), later from TLT and from ZB futures.
Luck checks: the same calendar moved by 3 to 20 days, and the month's own rhythm (same days of the month without auctions)."""
from pathlib import Path; import itertools, numpy as np, pandas as pd
D = Path(__file__).parent / "data/auct"; a = pd.read_csv(D / "b.tsv", sep="\t", header=None, names="d ty term orig re ann amt btc tips".split(), parse_dates=["d", "ann"]); a["y"] = a.orig.str.extract(r"^(\d+)").astype(float); a = a[a.tips != "Yes"]
rd = lambda s, n: pd.read_csv(D / f"{s}.tsv", sep="\t", header=None, names=n, parse_dates=["d"]).drop_duplicates("d").set_index("d").dropna()
def bond(y, m):   # total daily return over cash of a par bond of maturity m rolled every day, from its yield
    y = y / 100; y0 = y.shift(1); n = 2 * m; p = y0 / y * (1 - (1 + y / 2) ** -n) + (1 + y / 2) ** -n; return (p - 1 + y0 / 252)
irx = rd("IRX", ["d", "c"]).c / 100 / 252; ty, tn = rd("TYX", ["d", "c"]).c, rd("TNX", ["d", "c"]).c; tlt = rd("TLT", ["d", "o", "c", "a"]).a.pct_change(); zb = rd("ZB=F", ["d", "o", "c", "a"]).c.pct_change()
S = {"30y yield": bond(ty, 30), "10y yield": bond(tn, 10), "TLT": tlt}; S = {k: (v.clip(-.12, .12) - irx.reindex(v.index, method="ffill").fillna(0)).dropna() for k, v in S.items()}; S["ZB future"] = zb.dropna()
def stat(r, q, w, keep=None):
    ix = r.index; k = np.unique(ix.searchsorted(q)); k = k[(k > 12) & (k < len(ix) - 12)]; k = k[(ix[k] >= pd.Timestamp(keep[0])) & (ix[k] < pd.Timestamp(keep[1]))] if keep else k; c = np.r_[0, np.cumsum(r.values)]; f = c[k + 1 + w[1]] - c[k + 1 + w[0]]; return f"{1e4*f.mean():+5.0f}({f.mean()/f.std()*len(f)**.5:+.1f},{len(f)})"
if __name__ == "__main__":
    for nm, ys in (("30y+20y", (30, 20)), ("10y", (10,)), ("10 to 30y", (10, 20, 30)), ("2 to 5y", (2, 3, 5)), ("7y", (7,))):
        q = np.sort(a.d[a.y.isin(ys)].unique())
        for s, r in S.items():
            print(f"{nm:9s} {s:10s}", " | ".join(f"{p[0][:4]}: " + " ".join(f"{w[0]}:{w[1]} {stat(r, q, w, p)}" for w in ((-5, -1), (0, 5), (0, 10))) for p in (("1979", "1990"), ("1990", "2002-07"), ("2002-07", "2010"), ("2010", "2018"), ("2018", "2027")) if (r.index < p[1]).sum() > 1200 and r.index[0] < pd.Timestamp(p[0]) + pd.Timedelta(days=900)))
