from book22 import *
o = pd.read_parquet(W / "thrift.parquet"); u = o[(o.end == 2) & o.dead]; c = duckdb.connect(); k8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "items"])
cat = c.execute(f"select cik, form, fd::date d from '{F19}/cat.parquet' where form in ('DEFM14A','PREM14A','25-NSE','15-12G','15-12B','425','25','15-15D','10-K','10-Q') ").df(); cat["j"] = cat.cik.map(JX); cat["k"] = np.searchsorted(days, cat.d.values.astype("datetime64[D]"))
g = c.execute(f"select distinct sym from '{F19}/yh.parquet'").df().sym
for r in u.head(45).itertuples():
    L_ = LAST[r.j]; x = cat[(cat.j == r.j) & (cat.k > L_ - 200)]; f = " ".join(f"{a}@{b-L_:+d}" for a, b in x[~x.form.isin(["10-K", "10-Q"])].groupby("form").k.min().items()); per = x[x.form.isin(["10-K", "10-Q"])].k.max(); q = k8[(k8.j == r.j) & (k8.k > L_ - 60)]; it = sorted(set(",".join(q["items"].fillna("")).split(",")) & {"2.01", "3.01", "5.01", "1.01", "3.03"})
    p = np.array(P[:, r.j]); print(ciks[r.j][-7:], str(days[r.k]), "last", str(days[L_]), "px %.2f" % pd.Series(p).ffill().values[L_], "src", SRC[r.j], f, "lastrep", "" if per != per else f"{per-L_:+.0f}", it)
