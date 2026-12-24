"""Crowd clock: hold more QQQ/SPY when the money in leveraged index funds leaves, less when it arrives. Next open, 5 bp a side, T-bill on idle cash, T-bill + 0.5% on borrowed money."""
from roll import *
rf = (pd.read_parquet(Path(__file__).resolve().parents[2] / "round19/us_leverage/data/yahoo.parquet", columns=["('Close', '^IRX')"]).iloc[:, 0].reindex(IX).ffill() / 100 / 252)
FL = {"index": IDX, "stock": SEC + IDX + CTY, "ndx": ["NDX"], "spx": ["SPX"]}; LV = [(1, 1, 0), (1, .5, 0), (2, 1, 0), (1.5, 1, .5), (2, 1, .5), (3, 1.5, 0), (1, 0, 0), (2, 0, 0)]
def z_(g, n, m=500): f = P["flow"][FL[g]].sum(axis=1) / G[FL[g]].shift(1).sum(axis=1); x = f.rolling(n, min_periods=max(2, n // 2)).sum(); return (x - x.rolling(m, min_periods=120).mean()) / x.rolling(m, min_periods=120).std()
def money(w, tgt, c=5e-4, fee=.005 / 252): return w * oo[tgt] + (1 - w) * rf - (w - 1).clip(lower=0) * fee - w.diff().abs() * c
def pos(z, th, lv, hold): return pd.Series(np.select([z < -th, z > th], [lv[0], lv[2]], lv[1]), z.index, dtype=float).where(z.notna()).rolling(hold, min_periods=1).mean()
if __name__ == "__main__":
    END = "2026-12-18"; W, B = {}, {}
    for tgt in ("NDX", "SPX"):
        for g, n, th, lv, h in itertools.product(FL, (5, 10, 20, 40), (.25, .5, 1), LV, (1, 5)): k = f"{tgt}|{g}|{n}|{th}|{lv}|{h}"; w = pos(z_(g, n), th, lv, h); W[k] = w; B[k] = money(w, tgt)
    W, B = pd.DataFrame(W)["2008":END], pd.DataFrame(B)["2008":END]; W.to_pickle(D / "clockW.pkl"); B.astype("float32").to_pickle(D / "clockB.pkl"); ex = B.sub(rf.reindex(B.index), axis=0)
    rows = []
    for k in B:
        t = oo[k[:3]].reindex(B.index) - rf.reindex(B.index); rows.append((*k.split("|"), W[k].mean(), *[st(ex[k][a:b])["sharpe"] for a, b in (("2008", "2016"), ("2017", "2026"))], st(B[k])["cagr"], st(B[k])["dd"], *nw(ex[k], t), nw(ex[k][:"2016"], t[:"2016"])[1], nw(ex[k]["2017":], t["2017":])[1], W[k].diff().abs().mean() * 252))
    t = pd.DataFrame(rows, columns="tgt fl n th lv h avg sh1 sh2 cagr dd alpha t beta t1 t2 turn".split()).round(2); t.to_csv(D / "clock.csv", index=False)
    print("buy and hold excess Sharpe", {u: [st((oo[u] - rf)[a:b])["sharpe"] for a, b in (("2008", "2016"), ("2017", END))] + [st(oo[u]["2008":END])] for u in ("NDX", "SPX")})
    for by in (["tgt", "fl"], ["tgt", "n"], ["th", "h"], ["lv"]): print(t.groupby(by)[["avg", "sh1", "sh2", "cagr", "dd", "alpha", "t", "beta", "t1", "t2", "turn"]].mean().round(2).to_string())
