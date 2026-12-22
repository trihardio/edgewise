"""Copy the calm wallets' real positions on Binance: weights = their position over their money, gross at most 1 a wallet, set at 00:00 UTC, full costs."""
from fade import *
import vault_pick
V = load("wallet_hist.jsonl"); grid(V); X = positions(glob.glob("data/fills_w/*.json")); print(len(glob.glob("data/fills_w/*.json")), "fetched", len(X), "slow enough to follow")
R = []
for g in range(18, len(G)):
    f = vault_pick.feats(V, G[g], 2e4)
    if len(f) < 8: continue
    for i in vault_pick.SCORES["calm_up"](f).dropna().nlargest(20).index: R.append((GRID[g].tz_localize("UTC"), V[i]["a"], f.usd[i]))
A = pd.DataFrame(R, columns=["d", "a", "usd"]); A = A[A.a.isin(X)]; print(A.a.nunique(), "followed wallets")
B = pd.DataFrame(0., DAYS, P.cols); N = pd.Series(0., DAYS)
for a, g in A.groupby("a"):
    on = pd.Series(1., g.d).reindex(DAYS).ffill(limit=6).fillna(0); e = pd.Series(g.usd.to_numpy(), g.d).reindex(DAYS, method="ffill"); w = X[a].div(e, axis=0).mul(on, axis=0).replace([np.inf, -np.inf], 0).fillna(0); w = w.div(w.abs().sum(axis=1).clip(lower=1), axis=0); B[w.columns] += w; N += on
T = B.div(N.clip(lower=5), axis=0); r, c = pnl(T), cost(T); print("avg wallets", N.mean().round(1), "net", T.sum(axis=1).mean().round(2), "gross", T.abs().sum(axis=1).mean().round(2)); print("before costs", st(r)); print("after costs ", st(r - c)); b = P.net["binance:BTCUSDT"].reindex(DAYS); print("corr with BTC", (r - c).corr(b).round(2))
