"""Attacks on the exchange-era result: rolling choice, start-day scan, hold length, one session late, random stocks, concentration, sub-periods."""
from core import *
rng = np.random.default_rng(20)
a = pd.read_parquet(D / "b24_yahoo.parquet"); b = pd.read_parquet(D / "b24_exch.parquet")
B = pd.concat([a[:"2020-12-31"], b["2021-01-01":]]); ch = []; pick = {}
for y in range(2014, 2027):
    h = B["2011-01-01":f"{y-1}-12-31"]; k = (h.mean() / h.std()).idxmax(); pick[y] = k; ch.append(B.loc[str(y), k])
ch = pd.concat(ch); print("picks", pick); print("chain 2014-20", stats(ch, "2014-01-01", "2020-12-31")); print("chain 2021-26", stats(ch)); print("chain 2014-26", stats(ch, "2014-01-01"))
ch.rename("ret").to_csv(D.parent / "rebuild_rolling_chain.csv")
I = [q - 1 for q in QS if DAYS[q] >= pd.Timestamp("2021-01-01")]; s = {i: list(score(i).index) for i in I}
E = [(i, s[i]) for i in I]
sh = lambda x: (stats(x)["cagr"], stats(x)["sh"], stats(x)["dd"])
print("hold", {h: sh(run(E, hold=h)[0]) for h in (3, 5, 8, 10, 12, 15, 18, 20, 25, 30, 40, 55)})
print("late", {d: sh(run(E, delay=d)[0]) for d in (0, 1, 2, 3, 5)})
print("names", {n: sh(run(E, n=n)[0]) for n in (3, 5, 10, 15, 20, 30)})
print("floor bn", {f: sh(run([(i, list(score(i, floor=f * 1e9).index)) for i in I])[0]) for f in (2, 5, 10, 20)})
print("cost x", {c: sh(run(E, cost=c)[0]) for c in (0, 1, 2, 3)})
# start day of the window: rank at the close before it, 15 sessions held
o = {}
for k in range(-20, 45, 5): o[k] = sh(run([(i + k, list(score(i + k).index)) for i in I if 240 <= i + k < len(DAYS) - 1])[0])
print("start offset", o)
r, t = run(E); print("one trade a slot", len(t), "median", round(t.ret.median() * 100, 2), "mean", round(t.ret.mean() * 100, 2), "win", round((t.ret > 0).mean() * 100, 1))
w = t.sort_values("pnl", ascending=False); print("share of gain from best 5, 10, 20:", [round(w.pnl[:n].sum() / w.pnl.sum(), 2) for n in (5, 10, 20)], w.head(5)[["code", "buy", "ret"]].to_dict("records"))
q = t.groupby("dec").pnl.sum(); print("quarter mean", round(q.mean() * 100, 2), "t", round(q.mean() / q.std() * len(q) ** .5, 2), "by season", {k: round(v * 100, 2) for k, v in q.groupby((q.index + pd.Timedelta("20D")).month).mean().items()})
# random stocks in the true windows, same costs
z = []
for _ in range(200): z.append(run([(i, list(rng.permutation(universe(i))[:10])) for i in I])[0])
z = np.array([sh(x)[:2] for x in z]); print("random stocks cagr mean/95th", z[:, 0].mean().round(1), np.quantile(z[:, 0], .95).round(1), "sharpe", z[:, 1].mean().round(2), np.quantile(z[:, 1], .95).round(2), "beat rule", (z[:, 1] >= sh(r)[1]).mean())
