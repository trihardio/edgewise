"""Luck checks of the rolling chain: random shorts of the same number, days, sizes and volatility (another low-fee stock of the same volatility fifth, size third and half-year-return third, same session), through the same yearly bookkeeping; without the best year and best names; one session late; Treasury bills."""
from final import *
if __name__ == "__main__":
    e, A, F3 = pool(); z = np.load(W / "chain.npz"); t = z["t"]; ch = z["ch"]; g = pd.read_parquet(W / "grid.parquet", columns=["t", "j", "mc", "sd", "m126"]); tt = np.sort(g.t.unique()); G_ = {a: q for a, q in g.groupby("t")}; bar, H_ = (2.5, .02), 63; p, S = book(e, A, F3, bar, H_); m0 = yr[S["t"]] >= 2017; print("real 2017 on", stats(S["ret"][m0], S["t"][m0])[0][27:62])
    _, S1 = book(e, A, F3, bar, H_, delay=1); print("one session late", stats(S1["ret"][m0], S1["t"][m0])[0][27:62], flush=True)
    codes = {}
    def cell(q, sd, mc, m):
        a = [np.quantile(q.sd, [.2, .4, .6, .8]), np.quantile(q.mc, [1 / 3, 2 / 3]), np.quantile(q.m126.fillna(0), [1 / 3, 2 / 3])]; return np.searchsorted(a[0], sd) * 9 + np.searchsorted(a[1], mc) * 3 + np.searchsorted(a[2], m)
    P2 = p.sort_values("k"); idx = np.searchsorted(tt, P2.k.values) - 1; pools = []
    for i, (a, k, j, sd, mc, m) in enumerate(zip(idx, P2.k, P2.j, P2.sd60.fillna(.03), P2.mc, P2.m126.fillna(0))):
        if a not in codes: q = G_[tt[a]]; codes[a] = (q.j.values, cell(q, q.sd.values, q.mc.values, q.m126.fillna(0).values), F3[tt[a], q.j.values])
        J, c, f = codes[a]; one = G_[tt[a]]; x = J[(c == cell(one, sd, mc, m)) & (f < .03) & (LAST[J] > k)]; pools.append(x if len(x) else np.array([j]))
    rng = np.random.default_rng(1); o = []
    for n in range(60):
        jj = np.array([x[rng.integers(len(x))] for x in pools]); s = sim(jj, P2.k.values, H_, fee=F3, hedge="one", **SZ); r = s["ret"][m0]; o.append((100 * (np.prod(1 + r) ** (252 / len(r)) - 1), r.mean() / r.std() * 252 ** .5))
        if n % 20 == 19: q = np.array(o); print(n + 1, "random books: cagr mean %.1f sd %.1f max %.1f | sharpe mean %.2f max %.2f" % (q[:, 0].mean(), q[:, 0].std(), q[:, 0].max(), q[:, 1].mean(), q[:, 1].max()), flush=True)
    r = pd.Series(ch, days[t]); y = r.groupby(pd.DatetimeIndex(r.index).year).apply(lambda v: np.prod(1 + v) - 1); print("chain without its best year %.1f%% a year" % (100 * (np.prod(1 + y.drop(y.idxmax())) ** (1 / (len(y) - 1)) - 1)), "| beta to IWM %.2f SPY %.2f" % (np.polyfit(B["IWM"][t], ch, 1)[0], np.polyfit(B["SPY"][t], ch, 1)[0]))
    d = S["trades"]; d["tot"] = d.pnl + d.hpnl; n = d.groupby("j").tot.sum().sort_values(); print("names", len(n), "without the best 10 names: sum %.0f%% of %.0f%%" % (100 * n.iloc[:-10].sum(), 100 * n.sum()), "| win rate %.1f%% entry days %d weeks %d" % (100 * (d.tot > 0).mean(), d.k.nunique(), (d.k // 5).nunique()))
