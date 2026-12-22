"""Pick Hyperliquid wallets on their past only, follow their next month. No copying cost yet: this is the ceiling."""
from vault_pick import *
V = load("wallet_hist.jsonl"); I, J, E, K, L = grid(V); print(len(V), "wallets, lifetime losers", round(np.mean([v["pnl"] < 0 for v in V]), 2))
rows = []
for g in range(18, len(G) - 4, 4):
    f = feats(V, G[g], 2e4)
    if len(f) < 25: continue
    f["fwd"] = np.clip(np.exp(I[f.index, g + 4] - I[f.index, g]) - 1, -1, 3); f["up"] = [np.interp(G[g + 4], V[i]["t"], np.cumsum(np.r_[0, np.diff([float(x[1]) for x in V[i]["all"]["pnlHistory"]])])) - np.interp(G[g], V[i]["t"], np.cumsum(np.r_[0, np.diff([float(x[1]) for x in V[i]["all"]["pnlHistory"]])])) > 0 for i in f.index]; f["g"] = g; rows.append(f.reset_index())
A = pd.concat(rows); A.to_parquet("data/wallet_panel.parquet"); act = A.fwd != 0; print(len(A), "wallet-months; mean", round(A.fwd.mean() * 100, 2), "median", round(A.fwd.median() * 100, 2), "months up", round(A.up[act].mean(), 2))
for k in ("r30", "r90", "sr", "mdd", "dd", "age", "usd"):
    A["q"] = A.groupby("g")[k].rank(pct=True).mul(5).clip(upper=4.99).astype(int); m = A.groupby(["g", "q"]).fwd.mean().unstack(); md = A.groupby("q").fwd.median(); u = A[act].groupby("q").up.mean()
    print(f"{k:4s} fifths mean %/month {(m.mean() * 100).round(1).tolist()} t {(m.mean() / m.std() * len(m) ** .5).round(1).tolist()} median {(md * 100).round(1).tolist()} up {u.round(2).tolist()}")
for mine in (2e4, 1e5):
    for k in ("sharpe", "r90", "calmar", "sharpe_old", "calm_up", "biggest", "all", "worst30"): print(f"min ${mine / 1e3:.0f}k top20 {k:10s}", stat(run(V, I, SCORES[k], 20, mine, fee=0)))
