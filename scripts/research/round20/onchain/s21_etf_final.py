"""Spot ETF flow follow, final form and rolling proof. Position = average vote of five definitions, held until the next figure (or 24 hours), entry 04:00 or 08:00 UTC, BTC, ETH, SOL or all three: 16 versions, netted on the 4-hour grid.
Every half year from January 2025 the versions with the best Sharpe so far are traded. Placebo: the whole procedure on flows moved in time. Random sides with the same number of flips. Costs twice. Leverage."""
import sys, numpy as np, pandas as pd
from lib import D, H, st, yr, log, ex_best
from flowlib import flows, bars, votes, book, sim4, hold
F = flows(); o, fu = bars(); idx = o.index[o.index >= "2024-03-20"]; oo, ff = o.loc[idx], fu.loc[idx]; KS = {"all": (1 / 3, 1 / 3, 1 / 3), "btc": (1, 0, 0), "eth": (0, 1, 0), "sol": (0, 0, 1)}
def vote(f): V = votes(f); return V.mean(axis=1).where(V.notna().all(axis=1))
def grid(v): return {f"{k}|{h}h|{'next' if l > 24 else '24h'}": book(v, idx, h, l, KS[k]) for k in KS for h in (4, 8) for l in (24, 72)}
def chain(W, R, K, cost=.0007, start="2025-01-01", freq="6MS"):
    w = pd.DataFrame(0., idx, oo.columns); pk = {}
    for s in pd.date_range(start, idx[-1], freq=freq): p = R[R.index < s]; k = (p.mean() / p.std()).astype(float).nlargest(K).index; m = (idx >= s) & (idx < s + pd.DateOffset(months=int(freq[:-2]))); w[m] = sum(W[i] for i in k)[m] / K; pk[str(s.date())[:7]] = k[0]
    x = sim4(w[start:], oo[start:], ff[start:], cost); return x, pk, w[start:]
v = vote(F.btc); W = grid(v); R = pd.DataFrame({k: sim4(w, oo, ff) for k, w in W.items()}); print("16 versions, all days: Sharpe", {k: st(R[k])["sh"] for k in R}); log("etf flow final grid", [dict(name=k, **st(R[k]), note=yr(R[k])) for k in R])
for K in (1, 4, 16):
    x, pk, w = chain(W, R, K); x2 = chain(W, R, K, .0014)[0]; m = (1 + x).resample("QE").prod() - 1; print(f"ROLLING best {K}", st(x), yr(x), "| 2x cost", st(x2), "| ex best year", ex_best(x), "| quarters", (m * 100).round(0).tolist(), pk if K == 1 else "")
    if K == 4: X, WX = x, w
print("chosen form: days", len(X), "days with a position", int((WX.abs().sum(axis=1).groupby(WX.index.normalize()).max() > 0).sum()), "flow figures", int(v["2025":].notna().sum()), "win days", round(float((X[X != 0] > 0).mean()), 3), "t", round(float(X.mean() / X.std() * len(X) ** .5), 2), "gross %.2f" % WX.abs().sum(axis=1).mean(), "| December", round(float((1 + X["2026-12":]).prod() - 1) * 100, 1), "| without best 5 days", st(X.drop(X.nlargest(5).index))["cagr"], "| without best 10", st(X.drop(X.nlargest(10).index))["cagr"])
hd = sim4(pd.DataFrame(1 / 3, idx, oo.columns)["2025":], oo["2025":], ff["2025":]); k = X.std() / hd.std(); print("hold all three at the same swing", st(hd * k), yr(hd * k)); full = R["all|8h|next"]; print("vote, all three, 08:00, to next figure, whole sample", st(full), yr(full), "halves", st(full[:len(full) // 2])["sh"], st(full[len(full) // 2:])["sh"])
trips = v.dropna(); s = np.sign(trips); run = (s != s.shift()).cumsum(); L_ = pd.Series(oo.mean(axis=1), idx); e8 = lambda d: d + pd.Timedelta(days=1, hours=8)  # noqa: E731
b = pd.DataFrame({"a": trips.index.to_series().groupby(run).first(), "s": s.groupby(run).first()}); b["z"] = b.a.shift(-1); b = b[(b.s != 0) & b.z.notna()]; t = b.s * (np.mean([oo[c].reindex(e8(b.z)).to_numpy() / oo[c].reindex(e8(b.a)).to_numpy() - 1 for c in oo], axis=0)); t = t.dropna() - .0014; print("one trade = until the vote turns: n", len(t), "win %.0f%%" % ((t > 0).mean() * 100), "avg %.2f%%" % (t.mean() * 100), "avg win/loss %.1f%% / %.1f%%" % (t[t > 0].mean() * 100, t[t < 0].mean() * 100))
rng = np.random.default_rng(8); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; q, rs = [], []
for i in range(N):
    g = vote(pd.Series(np.roll(F.btc.to_numpy(), int(rng.integers(30, len(F) - 30))), F.index)); wg = grid(g); rg = pd.DataFrame({k: sim4(w, oo, ff) for k, w in wg.items()}); z = chain(wg, rg, 4)[0]; q.append((st(z)["sh"], st(z)["cagr"], st(rg["all|8h|next"])["sh"], max(st(rg[k])["sh"] for k in rg)))
q = np.array(q, float); print("placebo", N, "rolling: mean Sharpe %.2f, 95th %.2f, as good %.3f | whole-sample rule as good %.3f | best of 16 as good %.3f" % (q[:, 0].mean(), np.quantile(q[:, 0], .95), (q[:, 0] >= st(X)["sh"]).mean(), (q[:, 2] >= st(full)["sh"]).mean(), (q[:, 3] >= max(st(R[k])["sh"] for k in R)).mean()))
def half(x, lev, n=3000, days=1095, fin=.10): r = (x * lev - max(lev - 1, 0) * fin / 365).to_numpy(); g = np.random.default_rng(1); s = g.integers(0, len(r) - 20, (n, days // 20 + 1)); p = np.cumprod(1 + r[(s[:, :, None] + np.arange(20)).reshape(n, -1)[:, :days]], axis=1); return round(float((p.min(axis=1) < .5).mean()) * 100)
for l in (1, 2, 3): y = X * l - max(l - 1, 0) * .10 / 365; print(f"{l}x", st(y), yr(y), "chance of losing half in 3 years %", half(X, l))
X.index.name = "date"; X.to_frame("ret").to_csv(H / "returns_etf_flow_follow.csv"); full.index.name = "date"; full.to_frame("ret").to_csv(D / "etf_vote_all.csv"); log("etf flow rolling final", [dict(name="rolling best 4", **st(X), note=yr(X))])
