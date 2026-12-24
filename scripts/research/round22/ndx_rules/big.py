"""The S&P 500 waiting room by rule, no model: outsiders big enough, profitable as filed, listed a year or more, traded enough, and not waiting for ages (that is where partnerships and foreign firms sit)."""
from fit import *
from q1 import quarter_nights
q = pd.concat([load(2011, 2018), load(2019, 2026)], ignore_index=True); q["yr"] = yr[q.s.values]; spy = etf("SPY"); YS = z["YS"].astype(str); Q = quarter_nights(); q["xo"] = q.on - spy[1][np.minimum(q.s.values + 1, T - 1)]; q["xc"] = q.r1 - spy[0][np.minimum(q.s.values + 1, T - 1)]
hot = set(q.s[q.y == 500]); q = q[q.p500 >= .1]; print("rows", len(q))
for lo in (.2, .35, .5):
    for wait in (130, 260, 520, 5000):
        u = q[(q.p500 >= lo) & (q.q1 > 0) & (q.ttm > 0) & (q.age >= 240) & (q.to > -.3) & (q.since <= wait) & (q.mlp == 0)]; o = []
        for t, m in (("quarter 13-18", u.s.isin(Q) & (u.yr < 2019)), ("quarter 19-26", u.s.isin(Q) & (u.yr >= 2019)), ("other notice 19-26", ~u.s.isin(Q) & u.s.isin(hot) & (u.yr >= 2019)), ("quiet 19-26", ~u.s.isin(hot) & ~u.s.isin(Q) & (u.yr >= 2019))):
            h = u[m]; d = h.groupby("s")[["xo", "xc"]].mean(); o.append(f"{t} d{len(d)} names {len(h)/max(len(d),1):.0f} hit {100*(h.y==500).mean():.1f}% night {1e2*d.xo.mean():+.2f}(t{d.xo.mean()/d.xo.std()*len(d)**.5:+.1f}) close {1e2*d.xc.mean():+.2f}(t{d.xc.mean()/d.xc.std()*len(d)**.5:+.1f})")
        print(lo, wait, " | ".join(o))
u = q[(q.p500 >= .35) & (q.q1 > 0) & (q.ttm > 0) & (q.age >= 240) & (q.to > -.3) & (q.since <= 520) & (q.mlp == 0) & q.s.isin(Q) & (q.yr >= 2019)]
for s, h in u.groupby("s"): print(days[s], f"{1e2*h.xo.mean():+.1f}", " ".join(f"{YS[r.j]}{'*' if r.y == 500 else '+' if r.y > 0 else ''}{1e2*r.xo:+.0f}" for r in h.sort_values("lm", ascending=False).itertuples())[:330])
miss = q[(q.y == 500) & (q.yr >= 2019)]; print("picked but outside the rule:", [(str(days[r.s]), YS[r.j], round(r.p500, 2), int(r.q1 > 0), int(r.ttm > 0), int(r.age), round(r.to, 1), int(r.since)) for r in miss.itertuples() if not (r.p500 >= .35 and r.q1 > 0 and r.ttm > 0 and r.age >= 240 and r.to > -.3 and r.since <= 520)])
