"""US Treasury auctions: dealers sell ahead of the 10, 20 and 30 year auctions and buy back after. TLT and IEF around auction days since 2002, against all other days."""
from pathlib import Path; import numpy as np, pandas as pd
D = Path(__file__).parent / "data/auct"; a = pd.read_csv(D / "a.tsv", sep="\t", header=None, names="d ty term orig re ann amt btc".split(), parse_dates=["d", "ann"]); px = {s: pd.read_csv(D / f"{s}.tsv", sep="\t", header=None, names=["d", "o", "c", "a"], parse_dates=["d"]).drop_duplicates("d").set_index("d") for s in ("TLT", "IEF")}; a["y"] = a.orig.str.extract(r"^(\d+)").astype(float)
for s in ("TLT", "IEF"):
    p = px[s]; r = np.log(p.a).diff().fillna(0).values; c = np.cumsum(r); ix = p.index; n = len(ix)
    for nm, q in (("30y", a.y == 30), ("20y", a.y == 20), ("10y", a.y == 10), ("7y", a.y == 7), ("10+30", a.y.isin([10, 30]))):
        k = np.unique(ix.searchsorted(a.d[q & (a.ty != "TIPS")].unique())); k = k[(k > 12) & (k < n - 12)]; f = lambda x, y: c[k + y] - c[k + x]
        print(s, nm, len(k), " ".join(f"{x}:{y} {1e4*f(x,y).mean():+.0f}bp({f(x,y).mean()/f(x,y).std()*len(k)**.5:+.1f})" for x, y in ((-10, -5), (-5, -1), (-3, -1), (-1, 0), (0, 1), (0, 3), (0, 5), (0, 10))), "| drift a day", round(1e4 * r.mean(), 1))
    k = np.unique(ix.searchsorted(a.d[a.y.isin([10, 30])].unique())); k = k[(k > 12) & (k < n - 12)]; pos = np.zeros(n); 
    for i in k: pos[i - 4:i] -= 1; pos[i + 1:i + 6] += 1
    pos = np.clip(pos, -1, 1); g = pos * r - .0002 * np.abs(np.diff(pos, prepend=0)); y = pd.Series(g, ix); print("  short 4 days before, long 5 after:", {int(q): round(100 * v, 1) for q, v in y.groupby(ix.year).sum().items()}, "sh", round(g.mean() / g.std() * 252 ** .5, 2))
