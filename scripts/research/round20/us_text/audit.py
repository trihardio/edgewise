"""Who made the money: P&L by name and event type for one setting of the filing-only book."""
from evbook import *
e = pd.read_parquet(W / "ev_s.parquet"); FE = feemat(); p = pick(e, "s_f", .01); H_ = 42; t = pd.read_parquet(W / "lib_t.parquet"); from k8ev import agecol; FP = agecol()
nm = duckdb.sql(f"select cik, any_value(name) nm from '{F}/cat.parquet' group by 1").df().set_index("cik").nm.to_dict() if "name" in duckdb.sql(f"select * from '{F}/cat.parquet' limit 1").df().columns else {}
a = p.ent.values; J = p.j.values; r = np.expm1(np.array([CS[min(x + H_, T), j] - CS[x + 1, j] for x, j in zip(a, J)])); p["r"] = r; p["age"] = p.k - FP[p.j]; p["src"] = SRC[p.j]; p["tag"] = t[t.o.isin(p.o)].groupby("o").ty.apply(lambda s: ",".join(x.replace("8-K ", "") for x in s if "+" not in x and "not" not in x)).reindex(p.o.values).values
for Y in range(2015, 2027): z = p[p.y == Y]; print(Y, len(z), z.j.nunique(), "mean r %.1f med %.1f fee %.1f%% fee>30%%: %.0f%% age<500: %.0f%% sec-priced %.0f%%" % (100 * z.r.mean(), 100 * z.r.median(), 100 * z.fee.mean(), 100 * (z.fee > .3).mean(), 100 * (z.age < 500).mean(), 100 * (z.src == 0).mean()), "top:", "; ".join(f"{k} {v}" for k, v in z.tag.str.split(",").explode().value_counts().head(5).items()))
z = p.sort_values(["j", "k"]); z = z[~(z.groupby("j").k.diff() < H_)]
for lab, w in (("best", z.nsmallest(14, "r")), ("worst", z.nlargest(10, "r"))):
    for x in w.itertuples(): print(lab, nm.get(ciks[x.j], ciks[x.j])[:24], days[x.k], "r %.2f cap %.0fm fee %.0f%% src %d age %d %s" % (x.r, x.mc / 1e6, 100 * x.fee, x.src, x.age, str(x.tag)[:46]))
