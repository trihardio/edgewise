"""How fast is each kind of evidence? t-rate = mean / swing x sqrt(365): the evidence of a year grows with its square. By year; dead signals beside it; correlation with the money; best mix; December."""
from c import *
z = np.load(D / "e1.npz", allow_pickle=True); di = pd.DatetimeIndex(z["days"]); C = list(z["cols"]); f = lambda k: pd.DataFrame(z[k], di, C)["2022":]; X = f("real"); Q = [f(f"dead{k}") for k in range(24)]; H = [f(f"half{k}") for k in range(24)]
v = X.ret.rolling(60, min_periods=20).std().shift(1).fillna(X.ret.std())
def feats(x):
    v = x.ret.rolling(60, min_periods=20).std().shift(1).fillna(x.ret.std()); gp = x.ret + x.cost
    return pd.DataFrame(dict(ret=x.ret, ret_vol=x.ret / v, before_cost=gp, price=x.price, ic150=x.ic150, ic100=x.ic100, zic=x.zic, zic_cost=x.zic - x.cost / x.cost.mean() * 0, cost=x.cost, fund=x.fund))
E = feats(X); DQ = [feats(q) for q in Q]; yr = lambda s: " ".join(f"{y%100}:{sh(g):.1f}" for y, g in s.groupby(s.index.year))
for c in E:
    if c == "zic_cost": continue
    print(f"{c:12s} t-rate {sh(E[c]):6.2f} | by year {yr(E[c]):42s} | dead middle {np.median([sh(q[c]) for q in DQ]):6.2f} best {max(sh(q[c]) for q in DQ):5.2f} | with ret {E[c].corr(E.ret):.2f} | auto(1) {E[c].autocorr(1):+.2f} | Dec {E[c]['2026-12'].mean():+.4f} vs {E[c].mean():+.4f}", flush=True)
for g in ("flowM", "carryM", "crowd", "flowOI"):
    s = pd.DataFrame(z["s_" + g], di, ["ic", "zic"])["2022":]; print(f"signal {g:7s} ic {sh(s.ic):.2f} zic {sh(s.zic):.2f} | zic by year {yr(s.zic)} | Dec zic mean {s.zic['2026-12'].mean():+.4f} vs {s.zic.mean():+.4f}"); E["s_" + g] = s.zic
A = ["ret_vol", "zic", "ic150"]; S = E[A].cov().to_numpy(); mu = E[A].mean().to_numpy() - np.mean([q[A].mean().to_numpy() for q in DQ], 0); w = np.linalg.solve(S, mu); print("best straight-line mix of", A, "weights in swings", (w * np.sqrt(np.diag(S)) / np.abs(w * np.sqrt(np.diag(S))).sum()).round(2), "distance alive to dead a year", round(float((mu @ w) ** .5 * 365 ** .5), 2), "each alone", (mu / np.sqrt(np.diag(S)) * 365 ** .5).round(2))
print("cost / money before costs by year", {y: round(float(g.cost.sum() / (g.ret + g.cost).sum()), 2) for y, g in X.groupby(X.index.year)}, "| trailing 180 days, quantiles 5 50 95 real", np.nanpercentile((X.cost.rolling(180).sum() / (X.ret + X.cost).rolling(180).sum()), [5, 50, 95]).round(2))
print("half dead Sharpe middle", round(np.median([sh(h.ret) for h in H]), 2)); print("mean a year", round(X.ret.mean() * 36500, 1), "swing", round(X.ret.std() * 1910.5, 1), "dead", round(np.mean([q.ret.mean() for q in Q]) * 36500, 1), "half", round(np.mean([q.ret.mean() for q in H]) * 36500, 1), "last day", X.index[-1].date())
log([["evidence", c, round(sh(E[c]), 2), "t-rate a year"] for c in E])
