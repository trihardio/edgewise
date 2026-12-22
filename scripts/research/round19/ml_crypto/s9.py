"""Stage 9: trees on the wide panel. (a) small coins long/short, (b) tail pickers for a long-only book, (c) long-only with a market switch."""
from opt import *
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
rk = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]; lv = [c for c in W if c[:2] in ("L_", "M_") and c[2:] not in POS]
P.uni = lambda top, *_: P.rank <= 300                                                 # slices are made through the rows below
f = lambda z: z.set_axis(z.index.tz_localize(None))  # noqa: E731
m = f(pd.read_csv(ME.parent / "flowbook/returns_flow_machine.csv", index_col=0, parse_dates=True).ret.pipe(lambda s: s if s.index.tz else s.tz_localize("UTC")))
def al(x):
    x = f(x)["2022":]; b = m.reindex(x.index).fillna(0); e = x - x.cov(b) / b.var() * b
    return f"c{x.corr(b):.2f} a{e.mean() / e.std() * len(e) ** .5:.1f}"
R = {}
L = W[W["rank"] > 100].reset_index(drop=True)
RF = dict(boosting="rf", num_leaves=16, feature_fraction=.1, min_data_in_leaf=1500)
SB = dict(learning_rate=.01, num_leaves=8, feature_fraction=.1, min_data_in_leaf=3000)
for nm, par, n, cs in (("rf ranks", RF, 200, rk), ("boost ranks", SB, 200, rk), ("boost all", SB, 200, rk + lv)):
    for h in (7, 14):
        v = roll(P, L, cs, h, "volz", par=par, rounds=n); x = pnl(P, lin(P, wide(P, L, v), H=14)); log("s9", f"small {nm} h{h} {al(x)}", x); R[f"small {nm} h{h}"] = x
# long only: classify big winners and big losers over 14 days, hold the best N by score
W["yb"] = W.y14
idx, mk = P.idx, (P.net.where(P.rank <= 100)).mean(axis=1)
btc200 = (P.c["binance:BTCUSDT"] > P.c["binance:BTCUSDT"].rolling(100).mean()).astype(float)
for top, lo in (("1-100", 0), ("101-300", 100), ("1-300", 0)):
    hi = 100 if top == "1-100" else 300
    L = W[(W["rank"] > lo) & (W["rank"] <= hi)].reset_index(drop=True); X = L[rk + lv].to_numpy(np.float32); d = L.d.to_numpy().astype(int)
    T = {"up>30": (L.y14 > .3), "up>100": (L.up14 > 1.), "dn<-30": (L.y14 < -.3), "mean": L.y14.clip(-.6, 1.5)}
    V = {k: np.full(len(L), np.nan) for k in T}
    for t0 in pd.date_range("2021-07-01", idx[-1].tz_localize(None), freq="3MS", tz="UTC"):
        i, j = idx.searchsorted(t0), min(idx.searchsorted(t0 + pd.DateOffset(months=3)), len(idx))
        tr, te = (d <= i - 18) & L.y14.notna().to_numpy() & L.up14.notna().to_numpy(), (d >= i - 1) & (d < (j - 1 if j < len(idx) else j))
        for k, y in T.items():
            par = {**LGB, **SB, "objective": "regression" if k == "mean" else "binary"}
            V[k][te] = lgb.train(par, lgb.Dataset(X[tr], y[tr].astype(float)), 200).predict(X[te], num_threads=2)
    V["up-dn"] = V["up>30"] - V["dn<-30"]
    for k, v in V.items():
        S = wide(P, L, v); r = S.rank(axis=1, ascending=False)
        if k == "dn<-30": r = S.rank(axis=1)
        for N in (10, 30):
            A = hold((r <= N).astype(float).div((r <= N).sum(axis=1).clip(lower=1), axis=0), 14)
            x = pnl(P, A); y = pnl(P, A.mul(btc200, axis=0)); q = x - mk
            log("s9", f"long {top} {k} N{N}", x); log("s9", f"   with BTC>100d", y); log("s9", f"   minus market", q); R[top, k, N] = x
pd.to_pickle(R, ME / "data/R9c.pkl")
