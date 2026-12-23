"""Day-by-day path around the expiry of a company's tender for its own shares; expiry = 20 business days after the filing (the legal minimum and the usual term)."""
from deals import *
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
def events():
    f = c.execute(f"select cik, fd from '{U}/cat.parquet' where form='SC TO-I'").df(); f = f[f.cik.isin(col)].drop_duplicates(); f["i"] = np.searchsorted(days, pd.to_datetime(f.fd).values.astype("datetime64[D]")); f["j"] = f.cik.map(col); f = f.sort_values(["j", "i"]); f = f[f.groupby("j").i.diff().fillna(999) > 60]; return f.sort_values("i")
y = duckdb.sql(f"select d,c from '{U}/yh.parquet' where sym='IWM' and d>='2009-11-25' order by d").df().drop_duplicates("d"); iwm = pd.Series(y.c.values, y.d.values.astype("datetime64[D]")).pct_change().reindex(days).fillna(0).to_numpy()
if __name__ == "__main__":
    M, rows = [], []
    for q in events().itertuples():
        i, j = q.i, q.j
        if i < 130 or i > T - 40 or LAST[j] < i + 18: continue
        r = np.asarray(R[:, j]).astype("f8"); p = np.asarray(P[i + 14:i + 21, j]); p = p[np.isfinite(p)]
        if len(p) < 3 or p[-1] < 3 or np.std(r[i - 120:i]) < .008 or np.std(r[i + 2:i + 19]) < 1e-4: continue
        ann = np.prod(1 + r[i - 1:i + 2]) - 1 - iwm[i - 1:i + 2].sum(); run = np.prod(1 + r[i - 1:i + 19]) - 1 - iwm[i - 1:i + 19].sum(); e = (r - iwm)[i:i + 40]; M.append(np.r_[e, np.zeros(40 - len(e))])
        rows.append(dict(i=i, j=j, y=days[i].astype("datetime64[Y]").astype(int) + 1970, ann=ann, run=run, src=SRC[j], vol0=np.std(r[i - 120:i]), vol1=np.std(r[i + 3:i + 18]), dv=np.nanmedian(np.asarray(DV[i - 30:i, j])) if SRC[j] else np.nan, sdend=np.isfinite(np.asarray(P[i + 19:i + 27, j])).sum()))
    M = np.array(M); x = pd.DataFrame(rows); x["w"] = M[:, 20:27].sum(1); x.to_parquet(D / "tender2.parquet"); np.save(D / "tender_paths.npy", M)
    g = (x.ann > .03).to_numpy(); print(len(x), g.sum()); print("mean a day, % (announcement 3%+), days 1..39 after the filing:", " ".join(f"{k}:{v:+.2f}" for k, v in enumerate(100 * np.clip(M[g], -.15, .15).mean(0)) if k > 0))
    x["cw"] = np.clip(M[:, 20:27], -.15, .15).sum(1)
    def line(n, z): print(f"{n:36} n {len(z):4} close d19 to d26: {100*z.w.mean():6.2f} t {z.w.mean()/z.w.std()*len(z)**.5:5.1f} capped {100*z.cw.mean():6.2f} t {z.cw.mean()/z.cw.std()*len(z)**.5:5.1f} med {100*z.w.median():5.2f} fall share {100*(z.w<0).mean():.0f}%")
    line("all", x); line("announcement under 3%", x[x.ann <= .03]); line("3%+", x[x.ann > .03]); line("3%+ Yahoo series", x[(x.ann > .03) & (x.src == 1)]); line("3%+ no Yahoo", x[(x.ann > .03) & (x.src == 0)]); line("3%+ and over $1m a day", x[(x.ann > .03) & (x.dv > 1e6)]); line("3%+, over $5m", x[(x.ann > .03) & (x.dv > 5e6)])
    q = x.vol1 / x.vol0; line("3%+ and pinned (vol under 0.6x)", x[(x.ann > .03) & (q < .6)]); line("any, pinned", x[q < .6]); line("run 3%+ since filing", x[x.run > .03]); line("run 3%+, pinned", x[(x.run > .03) & (q < .6)]); line("run 3%+, pinned, $1m+", x[(x.run > .03) & (q < .6) & (x.dv > 1e6)])
    for a, b in ((2010, 2013), (2014, 2017), (2018, 2021), (2022, 2026)): line(f"run 3%+, $1m+, {a}-{b}", x[(x.run > .03) & (x.dv > 1e6) & x.y.between(a, b)])
