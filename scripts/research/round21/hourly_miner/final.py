"""final.py tag bag [bag ...]: the rolling chain. Each January the account settings with the best Sharpe on the years already traded (2021 on) are used for the next year; run1.py must have saved data/v_<tag>.parquet.
Then: 2x and 3x cost, one and four hours late, random coins with the same trading, December 1-21 2026, sameness with round 20's daily miner."""
from acct import *
tag, bags = sys.argv[1], sys.argv[2:]; V = pd.read_parquet(D / f"v_{tag}.parquet"); one = V[[c for c in V if c.endswith(" 1")]]; ch = {}
for Y in range(2022, 2027): h = one[:f"{Y - 1}"]; ch[Y] = (h.mean() / h.std()).idxmax()
print("settings (lam half band edge every)", ch); chain = lambda k: pd.concat([V[ch[Y][:-1] + str(k)][str(Y)] for Y in ch])  # noqa: E731
x = chain(1); log("final", f"{tag} rolling", x); log("final", f"{tag} rolling 2x cost", chain(2)); log("final", f"{tag} rolling before cost", chain(0)); yr = (1 + x).resample("YE").prod(); b = yr.index[yr.argmax()].year; log("final", f"{tag} without best year {b}", x[x.index.year != b])
fresh = {}; ex = {n: [] for n in ("late1", "late4", "rand")}; rnd = [[] for _ in range(20)]; tu = []; g = np.random.default_rng(5); std = {0: []}
for Y in ch:
    l, h, bd, e, ev, _ = ch[Y].split(); c = Chunk(Y, dec=True); end = c.T if Y < 2026 else int(c.idx.searchsorted(DEC0)); W = target(c, bags, float(l), int(h)); a = (float(bd), int(e), int(ev))
    p, t = sim(c, W, *a, end=end); tu.append(t); assert np.allclose(p.to_numpy(), x[str(Y)].to_numpy(), atol=1e-6)
    if int(ev) > 1:
        for ph in range(int(ev)): ex.setdefault(f"phase{ph}", {})[Y] = sim(c, W, *a, phase=ph, end=end)[0]
    for n, lg in (("late1", 1), ("late4", 4)): ex[n].append(sim(c, W, *a, lag=lg, end=end)[0])
    for r in range(20):
        Q = np.zeros_like(W); Bk = 91 * 24
        for t0 in range(0, c.T, Bk): m = np.nonzero(c.u[:, t0:t0 + Bk].any(1))[0]; Q[t0:t0 + Bk][:, m] = W[t0:t0 + Bk][:, g.permutation(m)]
        Q *= c.u.T; rnd[r].append(sim(c, Q, *a, end=end)[0])
    if Y == 2026: f = sim(c, W, *a)[0]["2026-12-01":]; mk = pd.Series(np.load(c.D / "mk.npy"), c.idx)["2026-12-01":].sum(); print("December 1-21, 2026:", round(((1 + f).prod() - 1) * 100, 2), "% while the average coin made", round(mk * 100, 1), "%"); fresh = f
print("turnover a day by year", np.round(tu, 2))
for n in ("late1", "late4"): log("final", f"{tag} {n}h", pd.concat(ex[n]))
ph = [stat(pd.concat([ex[f"phase{i}"].get(Y, x[str(Y)]) for Y in ch]))["sr"] for i in range(8) if f"phase{i}" in ex]; print("every start hour, Sharpe", np.round(ph, 2), "mean", round(float(np.mean(ph)), 2) if ph else None)
s = [stat(pd.concat(r)) for r in rnd]; print("random coins, same trading: Sharpe mean", round(np.mean([a["sr"] for a in s]), 2), "best", round(max(a["sr"] for a in s), 2), "cagr mean", round(np.mean([a["cagr"] for a in s]), 1))
pd.concat([x, fresh]).rename("ret").rename_axis("date").to_csv(ME / f"returns_{tag}.csv")
w = lambda s: s.resample("W").sum()  # noqa: E731
o = {k: pd.read_csv(ME.parents[1] / f"round20/review_alpha_miner/returns_miner_{k}.csv", parse_dates=["date"], index_col="date").ret for k in ("all_corrected", "all_corrected_top100")}
for k, y in o.items():
    y.index = pd.DatetimeIndex(y.index).tz_localize(None); j = pd.concat([w(x), w(y)], axis=1, keys=list("xy")).dropna(); X = np.c_[np.ones(len(j)), j.y]; be, *_ = np.linalg.lstsq(X, j.x, rcond=None); e = j.x - X @ be; se = np.sqrt(e.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0]); print(f"against daily miner {k}: weekly correlation {j.x.corr(j.y):.2f}, slope {be[1]:.2f}, left over {be[0] * 5200:.1f}% a year (t {be[0] / se:.2f})")
print("weekly t", round(w(x).mean() / w(x).std() * len(w(x)) ** .5, 2))
