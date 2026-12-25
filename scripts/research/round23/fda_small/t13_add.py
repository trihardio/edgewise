"""What the short adds: to round 22's aggressive plan as tested, and to each US book. usage: after bad_news.py"""
from bad_news import *; import book
def rd(p): x = pd.read_csv(p); x.columns = ["date", "ret"] + list(x.columns[2:]); return pd.Series(x.ret.values, pd.to_datetime(x.date))
d = events(); q = d[(d.f2 < .5)]; A = {H: sim(q, H) for H in HOLD}; C = {H: sim(q, H, cost=2, borrow=2) for H in HOLD}; show("10% gap, opening, holds 5/10/21", avg(A), avg(C)); r = avg(A)["ret"]; pd.DataFrame({"date": days[D0:], "ret": r[D0:]}).to_csv(ME / "returns_bad_news_short.csv", index=False)
s = pd.Series(r, pd.to_datetime(days)); s2 = pd.Series(avg(C)["ret"], pd.to_datetime(days)); P = RS / "round22/portfolio"; al = {}
for nm, f in (("steady", P / "returns_steady.csv"), ("aggressive", P / "returns_aggressive.csv"), ("moonshot", P / "returns_moonshot.csv"), ("Filing Drift fresh hedged", RS / "round22/review_us_dead/returns_filing_drift_fresh_hedged_dead_in.csv"), ("Paper Sellers", RS / "round20/us_text/returns_paper_sellers.csv")):
    if not f.exists(): print("no", f.name); continue
    b = rd(f); b = b[b.index >= "2012"]; x = s.reindex(b.index).fillna(0); xx = s2.reindex(b.index).fillna(0); st = lambda v: (lambda e: (100 * (e.iloc[-1] ** (365.25 / (v.index[-1] - v.index[0]).days) - 1), 100 * (1 - e / e.cummax()).max()))((1 + v).cumprod()); w = lambda v: v.resample("W").sum()
    print(nm, b.index[0].date(), "corr daily", round(b.corr(x), 2), "weekly", round(w(b).corr(w(x)), 2)); c0, d0 = st(b)
    for k in (.5, 1, 1.5, 2):
        c1, d1 = st(b + k * x); lo, hi = 0, 3
        for _ in range(30): m = (lo + hi) / 2; (lo, hi) = (m, hi) if st(m * (b + k * x))[1] < d0 else (lo, m)
        print(f"   +{k}x: {c0:.1f}% fall {d0:.1f} -> {c1:.1f}% fall {d1:.1f}; at the same fall {st(lo * (b + k * x))[0]:.1f}%; at 2x costs of the short {st(b + k * xx)[0]:.1f}%")
g = r[D0:]; dd = pd.Series(g, pd.to_datetime(days[D0:])); print("green days", round(100 * (g[g != 0] > 0).mean()), "weeks", round(100 * (dd.resample("W").sum() > 0).mean()), "months", round(100 * (dd.resample("ME").sum() > 0).mean()), "worst day", round(100 * g.min(), 1), days[D0:][g.argmin()], "days", q.k.nunique(), "events", len(q), "companies", q.j.nunique()); t = avg(A)["tr"]; print("R", round(t.net.mean() / t.net[t.net < 0].abs().mean(), 2), "years without best", round(min(stats(np.delete(g, np.flatnonzero(yr[D0:] == u)), 0)["cagr"] for u in range(2012, 2027)), 1))
rng = np.random.default_rng(0); D = pd.read_parquet(W / "e_gd.parquet"); D = D[(D.p >= 1) & (D.mc >= 2e7) & (D.mc < 2e9) & (D.op == 1) & (D.dv > 3e5) & D["items"].str.contains("8.01|7.01") & ~D["items"].str.contains("2.02|3.02|1.01") & (D.gap.abs() < .05) & (D.fee < .5)]; res = []
for i in range(40): z = pd.concat([D[D.y == y].sample(min(n, (D.y == y).sum()), random_state=int(rng.integers(1e9))) for y, n in q.groupby("y").size().items()]); res.append(stats(avg({H: sim(z, H) for H in HOLD})["ret"])["cagr"]); book._p.clear()
print("40 books shorting as many quiet-news mornings of drug companies: mean", round(np.mean(res), 1), "best", round(max(res), 1))
for x in (.9, .85, .8, .7):
    for m in (2e8, 5e8, 2e9): v = avg({H: sim(q[(q.gap < np.log(x)) & (q.mc < m)], H) for H in HOLD}); show(f"gap {x} cap<{m/1e6:.0f}m", v)
