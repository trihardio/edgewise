"""Pinned deals whose price drops: snapback or break? Enter the close after the drop. Closed deals pay their last print (books -50% only if the last print is >10% under the pin)."""
from deals import *
E = pd.read_parquet(D / "deal_ev.parquet"); E = E[(E.pin < .005) & (E.pe > 2) & (E.forms != "8K101") & (E.jump < 3)].reset_index(drop=True)
Rm = np.asarray(R); spy = None
import duckdb as dd; U_ = U; y = dd.sql(f"select d,c from '{U}/yh.parquet' where sym='SPY' and d>='2009-11-25' order by d").df(); y = y.drop_duplicates("d"); spy = pd.Series(y.c.values, y.d.values.astype("datetime64[D]")).pct_change().reindex(days).fillna(0).to_numpy()
print("pinned deals", len(E), E.y.value_counts().sort_index().to_dict()); rows = []; base = []
for q in E.itertuples():
    r = Rm[:, q.j].copy(); L = min(q.last, T - 1); lv = np.ones(T); lv[q.e:] = np.cumprod(np.r_[1, 1 + r[q.e + 1:]]); endlv = lv[L]
    if q.last < T - 5 and endlv < .9 and q.end == 2 and L + 1 < T: r[L + 1] = -.5
    n = min(L, q.e + 250); base.append((q.y, lv[n] - 1, n - q.e, q.last <= q.e + 250))
    top = np.maximum.accumulate(lv[q.e:]); dd_ = lv[q.e:] / top - 1
    for x in (.03, .06, .12, .2):
        k = np.flatnonzero(dd_ <= -x)
        if len(k) and q.e + k[0] + 1 < L:
            i = q.e + k[0]; m = r[i + 2:min(i + 2 + 250, T)]; one = r[i]
            rows.append(dict(x=x, j=q.j, i=i, y=days[i].astype("datetime64[Y]").astype(int) + 1970, one=one, spy5=np.prod(1 + spy[i - 4:i + 1]) - 1, dd=dd_[k[0]], pe=q.pe * lv[i], **{f"r{h}": np.prod(1 + m[:h]) - 1 for h in (5, 20, 60, 120)}, s60=np.prod(1 + spy[i + 2:i + 62]) - 1, gone=q.last < i + 250, src=q.src))
B = pd.DataFrame(base, columns=["y", "r", "n", "gone"]); print("hold to the end: mean %.2f%% in %.0f sessions, closed %.2f, a year %.1f%%, worst 5%% %.1f" % (100 * B.r.mean(), B.n.mean(), B.gone.mean(), 100 * B.r.sum() / B.n.sum() * 252, 100 * B.r.quantile(.05)))
print("by year, % a year of time held:", {int(k): round(float(100 * g.r.sum() / g.n.sum() * 252), 1) for k, g in B.groupby("y")})
X = pd.DataFrame(rows); X.to_parquet(D / "deal_dip.parquet")
def line(n, g): print(f"{n:28} n {len(g):3} days {g.i.nunique():3} closed {g.gone.mean():.2f} " + " ".join(f"r{h} {100*g['r%d'%h].mean():6.1f}/{100*g['r%d'%h].median():5.1f}" for h in (5, 20, 60, 120)) + f" spy60 {100*g.s60.mean():.1f}")
for x in (.03, .06, .12, .2):
    g = X[X.x == x]; line(f"drop {x}", g); line("  market fell 4%+ in 5 days", g[g.spy5 < -.04]); line("  calm market, slow drop", g[(g.spy5 >= -.04) & (g.one > -.6 * x)]); line("  calm market, one-day drop", g[(g.spy5 >= -.04) & (g.one <= -.6 * x)])
g = X[X.x == .06]; print(g.groupby("y").r60.agg(["count", "mean", "median"]).round(3).T.to_string())
