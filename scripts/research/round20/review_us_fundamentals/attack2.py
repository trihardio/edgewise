from book import *; import duckdb
p, g = np.load("data/ev_p.npz"), np.load("data/grand.npz"); u = g["u"]; t0, e0, j, mc, lp, src = (p[k][u] for k in ("t0", "e0", "j", "mc", "lp", "src")); a = np.load("data/ev_a.npz", allow_pickle=True); ix = p["ix"][u]; GR, ch = g["grand"], g["ch"]; x, f21 = p["x21"][u], p["f21"][u]; y = yr[t0]
q = (lp >= 2) & (ch < .015) & (e0 >= 0) & (mc >= 5e7) & (mc < 3e8) & (y >= 2014) & np.isfinite(x); pk = np.flatnonzero(q & (GR > .98)); c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); R9 = str(R19)
C = c.execute(f"describe select * from '{R9}/cat.parquet'").df().iloc[:, 0].tolist(); print(C)
A = pd.DataFrame(dict(r=pk, an=a["acc"][ix[pk]].astype(str), cik=a["ck"][ix[pk]].astype("i8"), ta=a["ta"][ix[pk]])); c.register("A", A)
an = [n for n in C if n in ("an", "acc", "accession")][0]
m = c.execute(f"select A.r, A.ta, i.fd::varchar fd, i.form from A join '{R9}/cat.parquet' i on right(regexp_replace(i.{an},'[^0-9]','','g'),18)=replace(A.an,'-','')").df(); print("picks", len(A), "found in EDGAR's full index by accession number", m.r.nunique())
if len(m): fd = pd.to_datetime(m.fd); ad = pd.to_datetime(m.ta, unit="s", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize(); print("index filing day minus acceptance day", (fd - ad).dt.days.value_counts().to_dict())
W = pd.DataFrame(dict(an=a["acc"].astype(str))); W["an"] = W.an.str.replace("-", ""); c.register("W", W)
print(c.execute(f"select year(i.fd::date) y, count(*) filings, round(avg((W.an is not null)::int),3) in_source from '{R9}/cat.parquet' i left join W on right(regexp_replace(i.{an},'[^0-9]','','g'),18)=W.an where form in ('10-Q','10-K') group by 1 order by 1").df().T.to_string())
P = np.load(R19 / "P.npy", mmap_mode="r"); O = {}
for r in pk[np.argsort(-f21[pk])[:8]]:   # raw SEC prints around the biggest winners
    ck = str(ciks[j[r]]); d0, d1 = days[e0[r] - 4], days[min(e0[r] + 24, T - 1)]
    f = c.execute(f"select s, sym, p, any_value(de) over() de from '{R9}/ftd.parquet' where cusip in (select distinct cusip from '{R9}/ftd.parquet' f join '{R9}/tk.parquet' t on regexp_replace(f.sym,'[^A-Z]','','g')=regexp_replace(t.tk,'[^A-Z]','','g') where t.cik='{ck}') and s between date '{d0}' and date '{d1}' order by s").df()
    print(ck, YS[j[r]], "fill", days[e0[r]], "at", round(float(P[e0[r], j[r]]), 2), "21-session", round(float(f21[r]), 2), "|", (f.de.iloc[0][:28] if len(f) else "no prints"), " ".join(f"{str(s)[5:10]}:{v:.2f}" for s, v in zip(f.s, f.p))[:330])
