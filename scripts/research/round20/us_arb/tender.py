"""(a) Companies tendering for their own shares (SC TO-I): the stock against IWM between filing and expiry (about 20 sessions) and after. (b) Closed-end funds that cut or raise the payout."""
from deals import *
import sys
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
f = c.execute(f"select cik, fd from '{U}/cat.parquet' where form='SC TO-I'").df(); f = f[f.cik.isin(col)].drop_duplicates(); f["i"] = np.searchsorted(days, pd.to_datetime(f.fd).values.astype("datetime64[D]")); f["j"] = f.cik.map(col); f = f.sort_values("i"); f = f[f.groupby("j").i.diff().fillna(999) > 60]
y = duckdb.sql(f"select d,c from '{U}/yh.parquet' where sym='IWM' and d>='2009-11-25' order by d").df().drop_duplicates("d"); iwm = pd.Series(y.c.values, y.d.values.astype("datetime64[D]")).pct_change().reindex(days).fillna(0).to_numpy(); ci = np.r_[0, np.cumsum(iwm)]; rows = []
for q in f.itertuples():
    i, j = q.i, q.j
    if i < 40 or i > T - 30 or LAST[j] < i: continue
    r = np.asarray(R[:, j]); p = np.asarray(P[i - 5:i + 3, j]); p = p[np.isfinite(p)]
    if len(p) < 3 or p[-1] < 2: continue
    o = np.asarray(P[i + 1:i + 23, j]); 
    if np.isfinite(o).sum() < 10: continue
    e = lambda a, b: np.prod(1 + r[a:b]) - 1 - (ci[b] - ci[a])
    rows.append(dict(j=j, y=days[i].astype("datetime64[Y]").astype(int) + 1970, ann=e(i - 1, i + 2), hold=e(i + 2, min(T, i + 21)), after=e(min(T, i + 21), min(T, i + 27)), aft60=e(min(T, i + 27), min(T, i + 87)), sd=np.std(r[max(0, i - 120):i]), dv=np.nanmedian(np.asarray(DV[i - 30:i, j])) if SRC[j] else np.nan))
x = pd.DataFrame(rows); x.to_parquet(D / "tender.parquet")
def line(n, g): print(f"{n:34} n {len(g):4} announce {100*g.ann.mean():5.2f} | hold to expiry {100*g.hold.mean():5.2f} med {100*g.hold.median():5.2f} t {g.hold.mean()/g.hold.std()*len(g)**.5:4.1f} | week after {100*g.after.mean():5.2f} t {g.after.mean()/g.after.std()*len(g)**.5:4.1f} | next 60 {100*g.aft60.mean():5.2f}")
line("all own-share tenders", x); line("announcement +3% or more", x[x.ann > .03]); line("announcement +8% or more", x[x.ann > .08]); line("announcement under 0", x[x.ann < 0]); line("moving stocks only (sd > 1%)", x[x.sd > .01]); line("sd > 1% and announcement 3%+", x[(x.sd > .01) & (x.ann > .03)])
for a, b in ((2010, 2014), (2015, 2019), (2020, 2026)): line(f"sd>1%, ann 3%+, {a}-{b}", x[(x.sd > .01) & (x.ann > .03) & x.y.between(a, b)])
