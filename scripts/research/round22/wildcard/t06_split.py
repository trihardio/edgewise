"""Forward splits (3:2 and larger): what happens after the first day at the new price, and in the weeks before it when the news is out."""
from us import *
sp = duckdb.sql(f"select symbol sym, report_date::date d, split_factor sf from '{U}/defeatbeta/data/US/stock_split_events.parquet' where report_date>='2010-03-01'").df(); print(sp.head(3).to_string(), len(sp))
sp["f"] = pd.to_numeric(sp.sf.astype(str).str.split(":").str[0], errors="coerce") / pd.to_numeric(sp.sf.astype(str).str.split(":").str[1], errors="coerce").fillna(1)
sp = sp[sp.f >= 1.45]; print("forward splits", len(sp))
tk = duckdb.sql(f"select lpad(cast(cik as varchar),10,'0') cik, regexp_replace(tk,'[^A-Z]','','g') sym, max(b) b from '{U}/tk.parquet' group by 1,2").df().sort_values("b").drop_duplicates("sym", keep="last"); pos = {str(x).zfill(10): i for i, x in enumerate(ciks)}
sp = sp.merge(tk, on="sym"); sp["j"] = sp.cik.map(pos); sp = sp.dropna(subset=["j"]); sp["t"] = np.searchsorted(days, sp.d.values.astype("datetime64[D]")); sp = sp[(sp.t > 80) & (sp.t < T - 65)]
for nm, u in {"2bn+": dict(mc=(2e9, 1e13)), "300m-2bn": dict(mc=(3e8, 2e9)), "50-300m": dict(mc=(5e7, 3e8), dv=2e5, px=2)}.items():
    for a, h in ((-21, 20), (-11, 10), (0, 10), (0, 21), (0, 63)):
        r = []
        for t, j in zip(sp.t.astype(int), sp.j.astype(int)):
            m = ok(t - 22, **u)
            if m[j]: f = fwd(t + a, h); r.append((days[t], f[j] - f[m].mean()))
        r = pd.DataFrame(r, columns=["d", "x"]); y = pd.to_datetime(r.d).dt.year
        print(f"{nm} from {a} for {h}: n {len(r)} mean {r.x.mean()*1e4:+.0f}bp median {r.x.median()*1e4:+.0f} t {tst(r.x):.1f}; to 2017 {r.x[y<2018].mean()*1e4:+.0f} since {r.x[y>=2018].mean()*1e4:+.0f}", flush=True)
