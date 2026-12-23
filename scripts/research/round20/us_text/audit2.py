"""Where the final book's money comes from: trades that ran the full hold against trades whose stock stopped, by event type, price source, and the largest single days."""
from final import *
e, A, F3 = pool(); p, S = book(e, A, F3, (2.5, .02), 63); d = S["trades"]; d["tot"] = d.pnl + d.hpnl; d["y"] = yr[d.k]; d["src"] = SRC[d.j]; d["end"] = LAST[d.j] < np.minimum(d.k + 63, T - 1); d["ec"] = END[d.j]
print("trades", len(d), "names", d.j.nunique(), "entry days", d.k.nunique(), "win % (short v IWM)", round(100 * (d.tot > 0).mean(), 1), "mean %.1f bp of capital" % (1e4 * d.tot.mean()), "| mean net %% of notional %.2f" % (100 * (d.tot / d.w).mean()))
for lab, q in (("full hold", d[~d.end]), ("stopped, deal", d[d.end & (d.ec != 2)]), ("stopped, unexplained", d[d.end & (d.ec == 2)]), ("yahoo priced", d[d.src == 1]), ("sec priced", d[d.src == 0])): print(f"{lab:22s} n {len(q):5d} sum {100 * q.tot.sum():6.1f}% of capital; mean on notional {100 * (q.tot / q.w).mean():6.2f}% median {100 * (q.tot / q.w).median():6.2f}% days {q.days.median():.0f}")
ty = {}; 
for t_, o in A.items(): ty.update({}) 
key = {(a, b): i for i, (a, b) in enumerate(zip(p.j.values, p.k.values))}; T_ = ["8-K 2.01+5.02", "8-K 2.01+5.03", "8-K 2.01+3.02", "8-K 3.02+1.01 not 2.03", "8-K 3.02+5.02", "form D", "form NT", "8-K 3.03+5.02"]
for t_ in T_:
    s = set(zip(e.j.reindex(A[t_]).values, e.k.reindex(A[t_]).values)); m = np.array([(a, b) in s for a, b in zip(d.j, d.k)]); q = d[m]; print(f"{t_:26s} n {m.sum():5d} sum {100 * q.tot.sum():6.1f}% mean {100 * (q.tot / q.w).mean():6.2f}% stopped early {100 * q.end.mean():3.0f}%")
mx = np.array([np.nanmin(np.clip(np.nan_to_num(np.array(R[b:b + n, a])), -1, 9)) for a, b, n in zip(d.j, d.k, d.days)]); d["day"] = mx; print("share of gross gains from trades with a single day under -40%%: %.0f%% (n %d)" % (100 * d.tot[(mx < -.4)].clip(lower=0).sum() / d.tot.clip(lower=0).sum(), (mx < -.4).sum()))
z = d.sort_values("tot", ascending=False)
for x in z.head(12).itertuples(): print("best", ciks[x.j], YS[x.j], days[x.k], "tot %.2f%% w %.3f days %d worst day %.2f src %d end %s" % (100 * x.tot, x.w, x.days, x.day, x.src, x.end))
for x in z.tail(6).itertuples(): print("worst", ciks[x.j], YS[x.j], days[x.k], "tot %.2f%% w %.3f days %d src %d" % (100 * x.tot, x.w, x.days, x.src))
s = z.tot.cumsum(); print("top 20 trades = %.0f%% of the total; without them total %.0f%%" % (100 * z.tot.head(20).sum() / z.tot.sum(), 100 * z.tot.iloc[20:].sum())); d.to_parquet(W / "final_trades.parquet")
