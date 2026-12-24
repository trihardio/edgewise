"""What could break the pick book. Rule: flow+floww, top 200, 10 a side, 7 days, stop at the 1-in-50-week level, target at the 1-in-20-week level, size by range, ban list on longs."""
import sys

from f1_book import *

KW = dict(stop=.98, target=.95, size="range")
show = lambda n, r: print(f"{n:36s}", st(r["2022":]), flush=True)
base, t = run(**KW)
show("the rule", base)
base["2022":].rename("ret").rename_axis("date").to_csv(H / "data/rule.csv")
t.to_parquet(H / "data/rule_trades.parquet")
show("2x costs", run(**KW, cost=2.)[0])
show("one day late", run(**KW, late=1)[0])
show("two days late", run(**KW, late=2)[0])
show("no ban list", run(**KW, ban=None)[0])
show("causal top 100", run(**KW, top=100)[0])
show("taker flow only", run("tk", **KW)[0])
sc = combined(COMBOS["flow+floww"], TOP[200])
show("no memecoins", run(sc=np.where(coins.cls.eq("meme").to_numpy(), np.nan, sc), **KW)[0])
liq = pd.DataFrame(np.nan_to_num(daily("qv"))).rolling(30, min_periods=15).median().to_numpy()
show("coins over $20M a day only", run(sc=pct(np.where(liq >= 2e7, sc, np.nan)), **KW)[0])
g = t.assign(w=t.net).groupby("i").net.sum().sort_values(ascending=False)
top = g.index[:10]
x = sc.copy()
x[:, top] = np.nan
print("its 10 best coins", [keys[i].split(":")[1] for i in top])
show("without its 10 best coins", run(sc=x, **KW)[0])
print("December 2026, 1st to 20th (fresh for the score):", round(100 * float((1 + base["2026-12":]).prod() - 1), 1), "% | October to 20 December", round(100 * float((1 + base["2026-10":]).prod() - 1), 1), "%")
print("half years", {f"{a.year}H{1 + (a.month > 6)}": round(100 * float((1 + v).prod() - 1), 1) for a, v in base["2022":].groupby(pd.Grouper(freq="6MS"))})
b = base["2022":]
wk, mo = b.resample("W").sum(), b.resample("ME").sum()
print("green days/weeks/months %", [round(100 * float((v > 0).mean()), 1) for v in (b, wk, mo)], "worst day/week/month %", [round(100 * float(v.min()), 1) for v in (b, wk, mo)], "weeks", len(wk), "without best year", st(b[b.index.year != 2025]))
# against Flow Book v2 on the same days
f = pd.read_csv(RS / "round19/flowbook/returns_flow_v2.csv", index_col=0, parse_dates=True).iloc[:, 0]
f.index = f.index.tz_localize(None)
j = pd.concat([b, f], axis=1, keys=["p", "f"]).dropna()
import statsmodels.api as sm
o = sm.OLS(j.p, sm.add_constant(j.f)).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
print("Flow Book v2 same days", st(j.f), "| picks", st(j.p), "| picks = a + b x flow: a a year %.1f%% (t %.1f), b %.2f" % (36500 * o.params.iloc[0], o.tvalues.iloc[0], o.params.iloc[1]))
btc = pd.Series(P4F[1:, keys.index("binance:BTCUSDT")] / P4F[:-1, keys.index("binance:BTCUSDT")] - 1, days)["2022":"2026-12-19"]
btc = btc * b.std() / btc.std()
print("Bitcoin held at the same swings", st(btc))
rng = np.random.default_rng(2)
q = []
for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40):  # same persistence and turnover: every coin wears another coin's score for good
    p = rng.permutation(np.flatnonzero(isbin))
    z = np.full_like(sc, np.nan)
    z[:, np.flatnonzero(isbin)] = sc[:, p]
    fill = rng.random(sc.shape[1])
    z = np.where(np.isfinite(sc), np.where(np.isfinite(z), z, fill[None, :]), np.nan)
    q.append(st(run(sc=z, **KW)[0]["2022":]))
q = pd.DataFrame(q)
print(len(q), "random twins: a year mean %.1f, 95%% %.1f, best %.1f | Sharpe mean %.2f, 95%% %.2f, best %.2f" % (q.cagr.mean(), q.cagr.quantile(.95), q.cagr.max(), q.sharpe.mean(), q.sharpe.quantile(.95), q.sharpe.max()))
