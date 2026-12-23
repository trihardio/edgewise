"""Fresh sample for the flow drift: the bitcoin futures fund BITO (share count every day since October 2021, ProShares' own file), two years before the spot funds existed. Same vote, same hours, same coins, nothing re-chosen.
Also: HYPE and SOL funds on their own coin, and where the weekend part comes from."""
import sys, numpy as np, pandas as pd
from lib import D, st, yr, log, ex_best
from flowlib import flows, bars, votes, hold, sim4, pc, C
def pro(t):
    d = pd.read_csv(D / f"pro/{t}.csv"); d.index = pd.to_datetime(d.Date, format="%m/%d/%Y").astype("datetime64[ns]"); d = d.sort_index(); d = d[d.index.day_of_week < 5]; s, n = d["Shares Outstanding (000)"].astype(float), d.NAV.astype(float); g = s.pct_change(); f = (s.diff() * n / 1e3); return f.where(g.abs() < .3, 0)[10:], s
o, fu = bars("2021-06"); f, s = pro("BITO"); fi, si = pro("BITI"); F = flows(); print("BITO", len(f), f.index[0].date(), f.index[-1].date(), "days without a change by year", (f == 0).groupby(f.index.year).mean().round(2).to_dict(), "biggest", f.abs().nlargest(3).round(0).to_dict()); a = pd.concat([f, F.btc], axis=1).dropna(); a.columns = ["bito", "spot"]; print("corr with spot funds, same day %.2f, BITO next day %.2f, BITO day before %.2f" % (a.bito.corr(a.spot), a.bito.shift(-1).corr(a.spot), a.bito.shift(1).corr(a.spot)))
p = np.log(o.btc[o.index.hour == 0]); r = p.diff().reindex(f.index + pd.Timedelta("1D")).set_axis(f.index); print("corr of BITO flow with BTC move of day -1, 0, +1:", [round(float(f.corr(r.shift(k))), 2) for k in (1, 0, -1)])
def book(v, idx, h=8, life=24, k=(1 / 3, 1 / 3, 1 / 3)): return pd.concat({c: hold(v, idx, h, life) * z for c, z in zip(C, k)}, axis=1)
rows = []
for lab, x in (("BITO", f), ("BITO less BITI", f.sub(fi, fill_value=0)), ("BITI (sign turned)", -fi)):
    V = votes(x); V["above0"] = V.above0.replace(0, np.nan).ffill() * 0 + V.above0; v = V.mean(axis=1).where(V.notna().all(axis=1))
    for life in (24, 72):
        for n, i0, i1 in (("before spot funds", "2021-12-20", "2024-01-10"), ("since", "2024-01-11", "2026-12-23")):
            idx = o.index[(o.index >= i0) & (o.index <= i1)]; oo, ff = o.loc[idx], fu.loc[idx]
            if v.first_valid_index() is None or v.first_valid_index() > idx[-1] - pd.Timedelta("200D"): continue
            z = sim4(book(v, idx, life=life), oo, ff); e = sim4(book(v, idx, life=life, k=(1, 0, 0)), oo, ff); rows.append(dict(name=f"{lab} {life}h {n}", **st(z), note=yr(z))); print(f"{lab:20s} {life}h {n:18s}", st(z), yr(z), "| BTC only", st(e), "| 2x cost", st(sim4(book(v, idx, life=life), oo, ff, .0014))["cagr"])
E24 = lambda c, h=8: (lambda t0: pd.Series(o[c].reindex(t0 + pd.Timedelta("1D")).to_numpy() / o[c].reindex(t0).to_numpy() - 1, f.index))(f.index + pd.Timedelta(days=1, hours=h))  # noqa: E731
for n, q in (("before", f.index < "2024-01-11"), ("since", f.index >= "2024-01-11")):
    for c in ("btc", "eth"):
        y = E24(c)[q]; x = f[q]; u = y[x > 0], y[x == 0], y[x < 0]; print(n, c, "next 24h bp after BITO in / none / out:", [f"{z.mean() * 1e4:+.0f} (n {len(z)})" for z in u], "t %.1f" % ((u[0].mean() - u[2].mean()) / np.sqrt(u[0].var() / len(u[0]) + u[2].var() / len(u[2]))))
V = votes(F.btc); v = V.mean(axis=1).where(V.notna().all(axis=1)); idx = o.index[o.index >= "2024-03-20"]; oo, ff = o.loc[idx], fu.loc[idx]; w24, w72 = book(v, idx), book(v, idx, life=72); wknd = w72 - w24; z = sim4(wknd, oo, ff); print("spot flow vote: weekend extension alone (Sunday 08:00 to Tuesday 08:00)", st(z), yr(z)); fr = v.where(v.index.day_of_week == 4); y = pd.concat({k: pd.Series(o.eth.reindex(fr.index + pd.Timedelta(days=k + 1, hours=8)).to_numpy() / o.eth.reindex(fr.index + pd.Timedelta(days=k, hours=8)).to_numpy() - 1, fr.index) * np.sign(fr) for k in (1, 2, 3)}, axis=1); print("ETH after Friday flows, signed, Sat/Sun/Mon bp", (y.mean() * 1e4).round(0).to_dict(), "t", (y.mean() / y.std() * y.count() ** .5).round(1).to_dict())
rng = np.random.default_rng(4); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; base = st(sim4(w72, oo, ff)); q = []
for i in range(N): g = votes(pd.Series(np.roll(F.btc.to_numpy(), int(rng.integers(30, len(F) - 30))), F.index)); q.append(st(sim4(book(g.mean(axis=1).where(g.notna().all(axis=1)), idx, life=72), oo, ff))["sh"])
q = np.array(q, float); print("placebo, held to next figure: ours", base, "placebo mean %.2f 95th %.2f as good %.3f" % (q.mean(), np.quantile(q, .95), (q >= base["sh"]).mean())); log("etf flow fresh sample", rows)
