from roll import *
eng = "T"; X = pd.read_pickle(H / "data/X_T_1.pkl"); SG = pickle.load(open(H / "data/signals.pkl", "rb"))
r, P = chain(X, 2021, "2019-07-01"); e = r["ens"]; f = lambda v: " ".join(f"{a}={b}" for a, b in st(v).items())
hold = .5 * sum(pd.Series(np.r_[0, coin(c).S[1:] / coin(c).S[:-1] - 1], coin(c).ix) for c in ("BTC", "ETH")).loc[e.index]; k = e.std() / hold.std()
print("ens", f(e)); print("hold 50/50", f(hold), "| at same vol", f(hold * k), yr(hold * k)); b = np.cov(e, hold)[0, 1] / hold.var(); a = e - b * hold; print("beta", round(b, 2), "alpha/yr %", round(a.mean() * 36500, 1), "t", round(a.mean() / a.std() * len(a) ** .5, 2))
cal = pd.Series([v[0] for v in P.values()]); print("pick t", round(sharpe(r["pick"]) * len(e) ** .5, 2), "ens t", round(sharpe(e) * len(e) ** .5, 2)); y = (1 + e).groupby(e.index.year).prod(); print("ens w/o best year", f(e[e.index.year != y.idxmax()]))
for nm, S in (("fresh 2019-07..2020", slice("2019-07-01", "2020-12-31")), ("2021-24", slice("2021", "2024")), ("2025-26", slice("2025", "2026-12-21"))):
    Z = X.loc[S]; print(nm, "HI median sharpe", round(float((sharpe(Z[[k for k in X if k[0] == 'hi']]) * 365 ** .5).median()), 2), "LO", {s: round(float((sharpe(Z[[k for k in X if k[0] == 'lo' and k[1] == s]]) * 365 ** .5).median()), 2) for s in ("STD", "STG25", "STDh", "CP")})
# placebo: shift the percentile signal in time (same exposure, wrong weeks)
rng = np.random.default_rng(1); out = []
for n in range(60):
    k = int(rng.integers(60, 1300)); G = {}
    for c, D in SG.items():
        G[c] = D.copy()
        for w in WS: v = D[f"p{w}"].dropna(); G[c][f"p{w}"] = pd.Series(np.roll(v.to_numpy(), k // 7 * 7), v.index).reindex(D.index)
    Y, _ = build(eng, 1.0, G); Y.columns = Y.columns.to_flat_index(); q, _ = chain(Y, 2021, "2019-07-01"); out.append([st(q[j])[m] for j in ("ens", "pick") for m in ("cagr", "sh")])
out = np.array(out); print("placebo p5/50/95 ens cagr", np.percentile(out[:, 0], [5, 50, 95]).round(1), "sh", np.percentile(out[:, 1], [5, 50, 95]).round(2), "| share beating ens: cagr", (out[:, 0] >= st(e)["cagr"]).mean().round(3), "sh", (out[:, 1] >= st(e)["sh"]).mean().round(3), "| pick", (out[:, 2] >= st(r["pick"])["cagr"]).mean().round(3), (out[:, 3] >= st(r["pick"])["sh"]).mean().round(3))
