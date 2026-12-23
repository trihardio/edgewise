"""Where my book and the lab's part: swap the lab's fee, then its type names, into my own pipeline."""
from book import *
L = Path(__file__).parents[1] / "us_text/data"; J = z["J"]; a = Y0[2015]
m = pd.read_parquet(HH / "meas.parquet"); m["fee_mine"] = m.fee; f3 = np.load(L / "fee3.npy", mmap_mode="r"); m["fee_lab"] = 100 * f3[m.k.values, J[m.i.values]].astype("f8")
m["age"] = m.k - z["first"][m.i.values]; m.to_parquet(HH / "meas2.parquet")
print("share under 3%: mine", (m.fee_mine < 3).mean().round(3), "lab", (m.fee_lab < 3).mean().round(3), "both", ((m.fee_mine < 3) & (m.fee_lab < 3)).mean().round(3)); print(pd.crosstab(pd.cut(m.fee_mine, [0, .5, 1, 1.5, 3, 10, 999]), pd.cut(m.fee_lab, [-1, .5, 1, 1.5, 3, 10, 999])).to_string())
e = pd.read_parquet(HH / "ev.parquet"); e = e[(e.since > 21) & ~e.ty.str.startswith("x")]; names = set(duckdb.sql(f"select distinct ty from '{L}/lib_t.parquet'").df().ty)
for nm, col, ns in (("lab fee", "fee_lab", None), ("lab fee + lab names", "fee_lab", names), ("my fee, lab names", "fee_mine", names)):
    q = m[(m[col] < 3) & (m.st >= 0)].copy(); q["fee"] = q[col]; E = e.merge(q, on=["i", "k"]); p, info = choose(E, names=ns)
    for b in ((2.5, .02), (3, .02)):
        r, g, tr = run(E, p, b, 63); print(nm, b, stats(r[a:]), "gross", round(g[a:].mean(), 2), "n", len(tr), years(r), flush=True)
        if b == (2.5, .02): tr.to_parquet(HH / f"tr_{nm.replace(' ', '_')}.parquet"); print(sorted(p[(b, 2027)]))
