"""Books from the tree scores: worst 1-2% short v IWM, with and without a fee ceiling, capped weights by volatility."""
from pbook import *
g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); fee = FE[g.t.values, g.j.values]
for nm in ("price", "forms", "both"):
    s = np.load(W / f"s_gbm_{nm}.npy")
    for sh, bd, fc in ((.01, .02, .2), (.01, .02, 9.), (.02, .04, .2), (.01, .01, .2)):
        S = run(lists(g, s, sh, bd, -1, ok=fee < fc), -1, cap=.05, fee=FE); l, o, by = stats(S["ret"], S["t"], f"{nm} {sh}/{bd} fee<{fc}"); np.save(W / f"r_{nm}_{sh}_{bd}_{fc}.npy", np.c_[S["t"], S["ret"]]); print(l, f"| n {S['n'].mean():.0f} g {S['gross'].mean():.2f} borrow {S['borrow'].mean() * 25200:.1f}%", flush=True)
