"""Is having an OKX value a signal? OKX answers only for coins it lists today, so coins it dropped are missing from its past. Compare members with and without a value, among the coins OKX traded that day."""
from c3_one import *
import crowd as cr
O = np.isfinite(cr.V["O_ls"].to_numpy()); jj = np.array([cr.C.index(c) for c in cols]); o_ = cr.d.get_indexer(days[sl]); O = O[np.ix_(o_, jj)]; Lk = np.load(ME / "data/okx_listed.npy")[sl]; M = L["M"][sl] & al; D = days[sl]
A, B_ = M & Lk & O, M & Lk & ~O
for y in (2024, 2025, 2026): w = (D.year == y) & (D >= "2024-04-01"); print(y, "members a day", M[w].sum(1).mean().round(1), "OKX traded", (M & Lk)[w].sum(1).mean().round(1), "with a value", A[w].sum(1).mean().round(1), "without", B_[w].sum(1).mean().round(1))
f = lambda X: pd.Series(np.where(X.sum(1) > 0, (X * net).sum(1) / np.maximum(X.sum(1), 1), np.nan), d)["2024-04":]
q = (f(A) - f(B_)).dropna(); print(f"coins with a value less coins without, a day: {q.mean() * 1e4:+.1f} bps, t {q.mean() / q.std() * len(q) ** .5:+.1f}, days {len(q)}", (q.groupby(q.index.year).mean() * 36500).round(0).to_dict())
W = {s: np.load(ME / f"data/w_{s}.npz")["W"][sl].astype(float) for s in ("O_all", "G_all", "B_all", "G_okx")}; BN = flags()
for nm, X in (("OKX third", W["O_all"]), ("Gate third", W["G_all"]), ("Binance third", W["B_all"])):      # the same weights moved among coins inside the group: does the group itself carry the return?
    r = np.random.default_rng(0); z = []
    for _ in range(20):
        Y = np.zeros(X.shape)
        for t in range(len(X)):
            g = np.flatnonzero((A if nm[0] == "O" else M)[t]);
            if t % 5 == 0: p_ = r.permutation(X.shape[1])
            Y[t, g[np.argsort(p_[g])]] = X[t, g]
        z.append(st(go(Y, "cost", 0.)[0]["2024-04":])["sr"])
    print(nm, "Sharpe before costs", round(st(go(X, "cost", 0.)[0]["2024-04":])["sr"], 2), "| shuffled inside its own coins", round(np.mean(z), 2), "best of 20", round(max(z), 2))
# the mix without OKX's own numbers: Binance and Gate in halves, and Gate read twice, once on OKX's coins (listed that day, dropped ones included)
b2 = go(W["B_all"] * 0 + np.load(ME / "data/w_BG_all.npz")["W"][sl], "cost")[0]
for nm, X in (("Binance and Gate in halves, two separate reads", (W["B_all"] + W["G_all"]) / 2), ("Binance, Gate, Gate on OKX's coins", (W["B_all"] + W["G_all"] + W["G_okx"]) / 3), ("Binance, Gate, OKX", (W["B_all"] + W["G_all"] + W["O_all"]) / 3)): x, tn = go(ban(X, BN), "cost"); line(nm, x["2024-04":], b2["2024-04":], tn); line("   from November 2023", x)
