"""An insider who sold in this calendar month in both of the last two years and does not sell this time: is the silence good news? (Hong and Li)"""
from us import *
f = D / "sells.parquet"
if not f.exists():
    c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2; set timezone='UTC'; set preserve_insertion_order=false")
    c.execute(f"""copy (select issuer_cik cik, insider_cik ins, transaction_code code, (year(event_date)*12+month(event_date)-1)::int ym, min(knowledge_date)::date kd, sum(shares*price)::double val, bool_or(is_officer) off, bool_or(is_director) dir, bool_or(is_10b5_1) plan
      from read_parquet('{U}/ZipLime/data/pit/knowledge_year=*/*.parquet', union_by_name=true) where transaction_code in ('P','S') and not is_derivative and amendment_status='original' and shares>0 group by 1,2,3,4) to '{f}'""")
s = pd.read_parquet(f); print(len(s), s.kd.min(), s.kd.max(), s.groupby("code").size().to_dict())
pos = {str(x).zfill(10): i for i, x in enumerate(ciks)}; s["j"] = s.cik.astype(str).str.zfill(10).map(pos); s = s.dropna(subset=["j", "ins"]); s["j"] = s.j.astype(int)
S = s[s.code == "S"]; key = lambda x: x.ins.astype(str) + "_" + x.j.astype(str); have = {m: set(k) for m, k in key(S).groupby(S.ym)}
val = S.assign(k=key(S)).groupby(["ym", "k"]).val.sum()
def form(ym):   # first session at least 5 days after the month's end
    d = np.datetime64(f"{ym // 12:04d}-{ym % 12 + 1:02d}", "M") + 1; return int(np.searchsorted(days, d.astype("datetime64[D]") + 5))
sel = {}
for ym in range(2011 * 12, 2026 * 12 + 11):
    a, b, now = have.get(ym - 12, set()), have.get(ym - 24, set()), have.get(ym, set()); r = a & b
    if not r: continue
    g = pd.DataFrame({"j": [int(k.rsplit("_", 1)[1]) for k in r], "q": [k not in now for k in r]}).groupby("j").q.agg(["mean", "size"]); sel[form(ym)] = g
ts = sorted(t for t in sel if t < T - 70)
for nm, u in {"2bn+": dict(mc=(2e9, 1e13)), "300m-2bn": dict(mc=(3e8, 2e9)), "50-300m": dict(mc=(5e7, 3e8), dv=2e5, px=2)}.items():
    for h in (21, 63):
        o = []
        for t in ts:
            m = ok(t, **u); fw = fwd(t, h); g = sel[t]; j = g.index.values; k = m[j]; j, q = j[k], g["mean"].values[k]
            if len(j) < 10: continue
            b = fw[m].mean(); o.append((days[t], fw[j[q == 1]].mean() - b if (q == 1).any() else np.nan, fw[j[q == 0]].mean() - b if (q == 0).any() else np.nan, (q == 1).sum(), (q == 0).sum()))
        o = pd.DataFrame(o, columns="d sil go ns ng".split()); y = pd.to_datetime(o.d).dt.year; k = (h / 21) ** .5; df = o.sil - o.go
        print(f"{nm} h{h}: months {len(o)}, silent {o.ns.mean():.0f} names {o.sil.mean()*1e4:+.0f}bp t {tst(o.sil)/k:.1f}; still selling {o.ng.mean():.0f} names {o.go.mean()*1e4:+.0f}bp t {tst(o.go)/k:.1f}; difference {df.mean()*1e4:+.0f} t {tst(df)/k:.1f}; to 2017 {df[y<2018].mean()*1e4:+.0f}, since {df[y>=2018].mean()*1e4:+.0f}", flush=True)
