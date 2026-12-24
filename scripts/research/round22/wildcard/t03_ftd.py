"""Shares that sellers failed to deliver, as a fact about the stock. SEC prints days 1-15 at month end, days 16-end on the 15th of the next month."""
from us import *
import duckdb
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
print(c.execute(f"describe select * from '{U}/ftd.parquet'").df().column_name.tolist(), c.execute(f"select count(*),min(s),max(s) from '{U}/ftd.parquet'").fetchall())
col = c.execute(f"describe select * from '{U}/ftd.parquet'").df().column_name.tolist()
tk = c.execute(f"select lpad(cast(cik as varchar),10,'0') cik, regexp_replace(tk,'[^A-Z]','','g') tk, min(a) a, max(b) b, sum(n) n from '{U}/tk.parquet' group by 1,2").df()
c.register("tk0", tk); ix = pd.DataFrame({"cik": [str(x).zfill(10) for x in ciks], "j": range(N)}); c.register("ix", ix)
if "q" in col: src = f"(select s, regexp_replace(sym,'[^A-Z]','','g') sym, q from '{U}/ftd.parquet')"
else: src = f"(select settlement_date s, regexp_replace(symbol,'[^A-Z]','','g') sym, quantity q from '{U}/XOOMAR/sec-fails-to-deliver.csv')"
f = c.execute(f"""select ix.j, date_trunc('month', f.s)::date m, (day(f.s)>15)::int half, sum(f.q)::double q, count(*) nd, max(f.q)::double mx from {src} f join tk0 on f.sym=tk0.tk and f.s::date between tk0.a::date - 200 and tk0.b::date + 200 join ix on ix.cik=tk0.cik group by 1,2,3""").df()
f["known"] = [(pd.Timestamp(m) + pd.offsets.MonthBegin(1) + pd.Timedelta(days=1)) if h == 0 else (pd.Timestamp(m) + pd.offsets.MonthBegin(1) + pd.Timedelta(days=16)) for m, h in zip(f.m, f.half)]
f.to_parquet(D / "ftd_half.parquet"); print(len(f), f.known.min(), f.known.max())
f["t"] = np.searchsorted(days, f.known.values.astype("datetime64[D]")); f = f[(f.t > 30) & (f.t < T - 1)]
G = {t: x for t, x in f.groupby("t")}; ts = sorted(G)
def sig(kind):
    def get(t):
        x = G[t]; s = np.zeros(N); s[x.j.values] = x.q.values if kind != "days" else x.nd.values
        if kind == "days": return s
        with np.errstate(all="ignore"):
            sh = np.array(MC[t - 1]) / np.array(P[t - 1]); v = np.array(DV20[t - 1]) / np.array(P[t - 1]); return s / (sh if kind == "sh" else v * 10)
    return get
for nm, u in {"big 2bn+": dict(mc=(2e9, 1e13)), "300m-2bn": dict(mc=(3e8, 2e9)), "50-300m": dict(mc=(5e7, 3e8), dv=2e5, px=2)}.items():
    for k in ("sh", "vol", "days"):
        for h in (10, 21): show(f"FTD {k} {nm} h{h}", xsec(sig(k), ts, h, 10, **u), h, 10)
