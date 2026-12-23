"""Auction clock for long Treasuries: rolling choice of the days short before and long after the 10, 20 and 30 year auctions (TLT, 0.02% a side, short pays 1% borrow and the dividend)."""
from pathlib import Path; import itertools, numpy as np, pandas as pd
D = Path(__file__).parent / "data/auct"; a = pd.read_csv(D / "a.tsv", sep="\t", header=None, names="d ty term orig re ann amt btc".split(), parse_dates=["d"]); a["y"] = a.orig.str.extract(r"^(\d+)").astype(float)
p = pd.read_csv(D / "TLT.tsv", sep="\t", header=None, names=["d", "o", "c", "a"], parse_dates=["d"]).drop_duplicates("d").set_index("d"); sh = pd.read_csv(D / "SHY.tsv", sep="\t", header=None, names=["d", "o", "c", "a"], parse_dates=["d"]).drop_duplicates("d").set_index("d").a.reindex(p.index).pct_change().fillna(0).values
r = p.a.pct_change().fillna(0).values; ix = p.index; n = len(ix); yr = ix.year.values; B = {}
for ys, pre, skip, post, side in itertools.product(((10, 30), (10, 20, 30), (7, 10, 20, 30)), (0, 2, 4, 6), (0, 1), (3, 5, 8, 10), ("both", "long")):
    k = np.unique(ix.searchsorted(a.d[a.y.isin(ys)].unique())); k = k[k < n - 1]; w = np.zeros(n)
    for i in k: w[i + 1 - skip:i + 1 + post] = 1
    if side == "both":
        for i in k: s = slice(max(0, i + 1 - skip - pre), i + 1 - skip); w[s] = np.where(w[s] == 0, -1, w[s] - 1)
    w = np.clip(w, -1, 1); B[(ys, pre, skip, post, side)] = w * (r - sh) - .0002 * np.abs(np.diff(w, prepend=0)) - (w < 0) * .01 / 252
K = list(B); M = np.array([B[k] for k in K]); st = lambda x: f"{100*((1+x).prod()**(252/len(x))-1):5.1f}% sh {x.mean()/x.std()*252**.5:.2f}"; out = np.zeros(n)
for y in range(2010, 2027): t = yr < y; q = np.argsort(-M[:, t].mean(1) / M[:, t].std(1))[:10]; out[yr == y] = M[q][:, yr == y].mean(0)
a0 = np.argmax(yr == 2010); print(len(K), "versions, positive", (M[:, a0:].mean(1) > 0).mean().round(2)); print("ROLLING top 10, over cash", st(out[a0:]), {y: round(100 * ((1 + out[yr == y]).prod() - 1), 1) for y in range(2010, 2027)}, "last picks", [K[i] for i in q[:3]]); x = r - sh; print("TLT over cash", st(x[a0:]), "2022-26 rolling", st(out[yr >= 2022]), "TLT", st(x[yr >= 2022])); f = np.cumprod(1 + out[a0:]); print("worst fall", round(100 * (1 - f / np.maximum.accumulate(f)).max(), 1))
