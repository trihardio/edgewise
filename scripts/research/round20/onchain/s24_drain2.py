"""Drain book, second look. Signal fixed after s22: 60-day net flow as a share of the balance, thirds, 21-day sleeves. Exchanges loaded after that choice (Gate, KuCoin, Crypto.com, Binance) are the fresh proof.
Then: coin age, perps on both sides, short side only against BTC and ETH, rolling choice from 2024, Treasury bills."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import st, yr, log, ex_best, D
from cexlib import load, universe, clean, Px, book, IDX
L = np.log; X = load(); U = universe(X); P = Px(U); S0 = "2023-03-01"; OLD = [e for e in ("bitfinex", "bitget", "bybit", "htx", "okx") if e in X]; NEW = [e for e in X if e not in OLD]; nz = lambda x: x.where(x > 0)  # noqa: E731
def share(sub, n=60, floor=1e6): f, b = clean({e: X[e] for e in sub}, U); return (-(f.rolling(n).sum() / nz(b.rolling(n).mean()))).where(b * P.c.shift(1) > floor)
def ls(s, **k): a, b, w = book(s, P, **{"hold": 21, **k}); return ((a + b) / 2)[S0:], a[S0:], b[S0:], w[S0:]
cnt = lambda s: int(s.where(P.live).notna().sum(axis=1)[S0:].mean())  # noqa: E731
print("old", OLD, "FRESH", NEW, "coins", len(U)); rows = []
for e in OLD + NEW:
    s = share([e], floor=5e5); z = ls(s)[0]; z3 = ls(share([e], 30, 5e5))[0]; z9 = ls(share([e], 90, 5e5))[0]; rows.append(dict(name=f"drain only {e}", **st(z), note=yr(z))); print(f"  {'FRESH' if e in NEW else 'old':5s} {e:12s} coins {cnt(s):3d}", st(z), yr(z), "| 30d", st(z3)["sh"], "90d", st(z9)["sh"])
sets = {"old five": OLD, "fresh": NEW, "all": OLD + NEW, "all but Bybit": [e for e in X if e != "bybit"], "all but Binance": [e for e in X if e != "binance-cex"]}
for n, sub in sets.items():
    if sub: s = share(sub); z, a, b, w = ls(s); rows.append(dict(name=f"drain {n}", **st(z), note=yr(z))); print(f"{n:16s} coins {cnt(s):3d}", st(z), yr(z), "| 2x cost", st(ls(s, cost=.004)[0])["cagr"], "| liquid over $5M", st(ls(s, u=P.live & (P.liq > 5e6))[0]))
G = share(OLD + NEW); each = {e: share([e], floor=5e5).where(P.live).rank(axis=1, pct=True) for e in X}; mean = sum(x.fillna(.5) for x in each.values()).where(sum(x.notna() * 1 for x in each.values()) >= 1); z = ls(mean)[0]; print("average rank over exchanges", st(z), yr(z)); rows.append(dict(name="drain average rank", **st(z), note=yr(z)))
z, a, b, w = ls(G); age = P.c.notna().cumsum(); pre = pd.Series({c: 0 for c in U}); ag = L(age.where(P.live) + 30); lc = L(nz(P.c)); K = {"age": ag, "low vol": -lc.diff().rolling(60).std().shift(1), "mom30": lc.diff(30).shift(1), "small": -L(P.liq)}
def fm(cols, h=21):
    y = P.r.rolling(h).sum().shift(-h + 1).where(P.live); b = []
    for d in IDX[(IDX >= S0) & (IDX <= IDX[-1] - pd.Timedelta(days=h))][::7]:
        f = pd.DataFrame({**{c: s.loc[d] for c, s in cols.items()}, "y": y.loc[d]}).dropna()
        if len(f) >= 25: b.append(np.linalg.lstsq(np.c_[np.ones(len(f)), (f[list(cols)].rank(pct=True) - .5).to_numpy()], f.y.to_numpy(), rcond=None)[0][1:])
    b = np.array(b); return {c: (int(round(b[:, i].mean() * 1e4)), round(float(b[:, i].mean() / b[:, i].std() * (len(b) * 7 / h) ** .5), 1)) for i, c in enumerate(cols)}
g = G.shift(1); print("21-day bp top to bottom rank (t): alone", fm({"drain": g}), "| with", fm({"drain": g, **K})); q = ls(ag, lag=0)[0]; print("control: old less young coins", st(q), yr(q), "corr %.2f" % q.corr(z)); young = age < 270; z_ = ls(G.where(~young))[0]; print("without coins listed under 9 months", st(z_), yr(z_))
pr, fu = P.pr.fillna(0), P.fu; has = P.pr.notna(); E = pd.Timestamp("2026-11-29"); s = G.where(has); a, b, w = book(s, P, hold=21); w = w.where(has, 0)[S0:E]; pp = (w * (pr - fu)).sum(axis=1)[S0:E] - .0015 * w.diff().abs().sum(axis=1); print("perps on both sides, funding in, to 29 November", st(pp), yr(pp), "| funding earned a year %.1f%%" % (-(w * fu).sum(axis=1).mean() * 36500), "| 2x cost", st(pp - .0015 * w.diff().abs().sum(axis=1))["cagr"]); rows.append(dict(name="drain perps both sides", **st(pp), note=yr(pp)))
from flowlib import bars
o4, f4 = bars("2022-11"); hd = o4[["btc", "eth"]][o4.index.hour == 0]; mk = (hd.shift(-1) / hd - 1).mean(axis=1).reindex(IDX); sh = w.clip(upper=0) * 2; bt = -(sh.sum(axis=1)); so = (sh * (pr - fu)).sum(axis=1)[S0:E]; beta = (so.rolling(90, min_periods=30).cov(mk.reindex(so.index)) / mk.reindex(so.index).rolling(90, min_periods=30).var()).shift(1).clip(-2.5, 0).fillna(-1.2); hb = (so - beta * mk.reindex(so.index)) / 2 - .0015 * sh.diff().abs().sum(axis=1) / 2 - .0007 * beta.diff().abs() / 2; print("piling-up coins short, BTC and ETH long at their beta, gross about 1", st(hb), yr(hb)); rows.append(dict(name="drain short v BTC ETH", **st(hb), note=yr(hb)))
R, W = {}, {}
for n in (20, 30, 45, 60, 90, 120):
    s = share(OLD + NEW, n)
    for h in (7, 21, 42):
        for f in (.2, 1 / 3): z_, _, _, w_ = ls(s, hold=h, frac=f); R[f"{n}_{h}_{f:.2f}"] = z_; W[f"{n}_{h}_{f:.2f}"] = w_
R = pd.DataFrame(R); rows += [dict(name=f"drain all {k}", **st(R[k])) for k in R]
for kk in (1, 6): c = pd.concat([R.loc[R.index.year == Y, (R[R.index.year < Y].mean() / R[R.index.year < Y].std()).astype(float).nlargest(kk).index].mean(axis=1) for Y in (2024, 2025, 2026)]); print("ROLLING 2024 on, best", kk, st(c), yr(c), "ex best", ex_best(c))
rng = np.random.default_rng(2); q = []; N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
for i in range(N): p = rng.permutation(len(U)); x = pd.DataFrame(np.where(G.notna(), G.to_numpy()[:, p], np.nan), IDX, U); q.append(st(ls(x)[0])["sh"])
q = np.array(q, float); print("names shuffled", N, "mean %.2f 95th %.2f as good %.3f" % (q.mean(), np.quantile(q, .95), (q >= st(z)["sh"]).mean())); log("slow drain second look", rows); pp.index.name = "date"; pp.to_frame("ret").to_csv(D / "drain_perps.csv"); c.index.name = "date"; c.to_frame("ret").to_csv(D / "drain_roll.csv")
