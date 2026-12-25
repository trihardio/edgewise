"""Can it be bought? Report Day's order against the opening auction (LSE prints) and the stock's daily money; the account with every order capped, by account size. Luck: shuffled scores inside the account. -> data/a9.npz"""
import acct; from rdlib import *
F = H.parents[1] / "round19/us_factory/data"; DV = np.load(F / "DV20.npy", mmap_mode="r"); Rn = np.load(H.parents[1] / "round22/review_us_dead/data/Rs_new.npy", mmap_mode="r"); E = cand(); d0 = E.e0.values; d = np.maximum(d0, 0); J = E.j.values; S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; m = yr >= 2016; hs = E.hsc.values
ok = (E.ok & (E.yr >= 2014)).values & (d0 > 0) & np.isfinite(E.r1.values); w = weights(d, ok, S); okS = ((E.mc >= 5e8) & (hs < .005) & (E.px >= 2) & (E.age < 3) & E.pm & (E.mn < 930) & (E.yr >= 2014)).values & (d0 > 0) & (d0 < T - 1); ws = weights(d, okS, S)
u = np.flatnonzero((w > 0) | (ws > 0)); adv = np.full(len(E), np.nan); adv[u] = [DV[d0[q] - 1, J[q]] for q in u]; a = pd.read_parquet(H / "data/auct_old.parquet"); r = pd.Series(adv, E.row.values).reindex(a.index); q = a["size"] / r; print("opening auction (largest LSE print) over the stock's daily money: quantiles 10 25 50 75", (100 * q.quantile([.1, .25, .5, .75])).round(2).tolist(), "% | daily money of the picks, quantiles 10 25 50 $m", (pd.Series(adv[w > 0]).quantile([.1, .25, .5]) / 1e6).round(1).tolist(), "missing", np.isnan(adv[w > 0]).mean().round(3))
lim = 0.001 * np.nan_to_num(adv)   # a tenth of a typical opening auction of 1% of the daily money
def rd(W, c): return rdarr(E, W, E.r1.values - c * .0025)
def ss(W, c): k = np.flatnonzero(W > 0); k = k[np.argsort(d0[k], kind="stable")]; return d0[k] + 1, W[k], np.array([np.nan_to_num(Rn[d0[q] + 1, J[q]]) for q in k]) - c * .002, np.ones(len(k))
ALL = list(range(54)); Yh = {Y: (0., 0) if Y < 2016 else (1., 2) if Y < 2020 else (1., 0) if Y == 2026 else (1., 3) for Y in range(2014, 2027)}; MG = dict(small=1., eng=.9, rd=.5, short=.3); out = {}; b = run(ALL, 3, hedge=Yh, marg=MG)[0]
for x in (1, 2):
    for A in (3e4, 1e5, 3e5, 1e6):
        W, V = np.minimum(w * x, lim / A), np.minimum(ws * x, 3 * lim / A); r_, v = run(ALL, 3, hedge=Yh, marg=MG, rd=rd(W, 1), sess=ss(V, 1)); show(f"x{x}, account ${A:,.0f}, orders capped at 0.1% of daily money", r_); print("      share of the wanted money bought: Report Day %.2f, Session %.2f" % (W.sum() / (w * x).sum(), V.sum() / (ws * x).sum())); out[f"x{x}_{A:.0f}"] = r_
g = np.random.default_rng(23); z = []; vv, vs = np.flatnonzero(ok), np.flatnonzero(okS)
for _ in range(60): p = np.arange(len(E)); p[vv] = vv[g.permutation(len(vv))]; p[vs] = vs[g.permutation(len(vs))]; Q = {k: S[k][p] for k in "zsg"}; z.append(stats(run(ALL, 3, hedge=Yh, marg=MG, rd=rd(weights(d, ok, Q), 1), sess=ss(weights(d, okS, Q), 1))[0])["cagr"])
print("60 shuffled scores, x1, whole account: mean %.1f, best %.1f, Filing Drift alone %.1f" % (np.mean(z), np.max(z), stats(b)["cagr"])); np.savez(H / "data/a9.npz", **out)
